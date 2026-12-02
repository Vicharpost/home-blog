#!/usr/bin/env python3
"""Static site builder.

Reads site.yml, data/*.yml, content/posts/*.md and content/pages/*.md
and writes the finished website into docs/ (GitHub Pages serves that folder).

Usage:  python build.py
"""
import datetime
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml_escape

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"

SPECIAL_LINK_RE = re.compile(r"\]\((amazon|aff):([^)\s]+)\)")
ANCHOR_RE = re.compile(r'<a href="([^"]+)"')


def load_yaml(rel, default=None):
    path = ROOT / rel
    if not path.exists():
        return default
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return default if data is None else data


def split_front_matter(text, name):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{name}: missing front matter block")
    meta = yaml.safe_load(m.group(1)) or {}
    return meta, m.group(2)


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def resolve_special_links(body, site, links, problems, name):
    """Turn (amazon:ASIN) and (aff:key) into real URLs. Returns new body and the set of URLs used."""
    used = set()

    def repl(m):
        kind, value = m.group(1), m.group(2)
        if kind == "amazon":
            url = f"https://{site['amazon_domain']}/dp/{value}?tag={site['amazon_tag']}"
        else:
            entry = links.get(value)
            if not entry or not entry.get("url"):
                problems.append(f"{name}: unknown affiliate link key '{value}' (add it to data/links.yml)")
                return "](#missing-link)"
            url = entry["url"]
        used.add(url)
        return f"]({url})"

    return SPECIAL_LINK_RE.sub(repl, body), used


def mark_affiliate_anchors(html_text, affiliate_hosts, used_urls):
    def repl(m):
        href = m.group(1)
        host = urlparse(href).netloc.lower()
        if href in used_urls or host in affiliate_hosts:
            return f'<a href="{href}" rel="sponsored nofollow noopener" target="_blank"'
        return m.group(0)

    return ANCHOR_RE.sub(repl, html_text)


def render_markdown(body):
    md = markdown.Markdown(extensions=["tables", "fenced_code", "attr_list", "sane_lists"])
    return md.convert(body)


def word_count(text):
    return len(re.findall(r"\w+", text))


def to_date(value):
    if isinstance(value, datetime.date):
        return value
    return datetime.date.fromisoformat(str(value))


def main():
    problems = []
    site = load_yaml("site.yml", {})
    links = load_yaml("data/links.yml", {}) or {}
    site.setdefault("integrations", {})
    base = (site.get("base_path") or "").rstrip("/")
    site_url = (site.get("url") or "").rstrip("/")
    affiliate_hosts = {h.lower() for h in site.get("affiliate_hosts", [])}

    env = Environment(
        loader=FileSystemLoader(str(ROOT / "templates")),
        autoescape=select_autoescape(["html"]),
    )
    year = datetime.date.today().year

    def render(template, **ctx):
        ctx.update(site=site, base=base, year=year, nav_pages=nav_pages, categories=category_list)
        return env.get_template(template).render(**ctx)

    # ---- pages ----
    pages = []
    for path in sorted((ROOT / "content/pages").glob("*.md")):
        meta, body = split_front_matter(path.read_text(encoding="utf-8"), path.name)
        for token, value in (
            ("{{site_name}}", site["name"]),
            ("{{contact_email}}", site["contact_email"]),
            ("{{site_url}}", site_url or "this website"),
        ):
            body = body.replace(token, str(value))
        body = body.replace("](/", f"]({base}/")  # internal links respect base_path
        slug = meta.get("slug") or path.stem
        pages.append({
            "slug": slug,
            "title": meta.get("title", slug.title()),
            "description": meta.get("description", ""),
            "html": render_markdown(body),
            "nav": bool(meta.get("nav", True)),
            "order": int(meta.get("order", 50)),
        })
    nav_pages = [p for p in sorted(pages, key=lambda p: p["order"]) if p["nav"]]

    # ---- posts ----
    posts = []
    for path in sorted((ROOT / "content/posts").glob("*.md")):
        try:
            meta, body = split_front_matter(path.read_text(encoding="utf-8"), path.name)
            body = body.replace("](/", f"]({base}/")  # internal links respect base_path
            body, used = resolve_special_links(body, site, links, problems, path.name)
            html_body = mark_affiliate_anchors(render_markdown(body), affiliate_hosts, used)
            date = to_date(meta["date"])
            posts.append({
                "slug": path.stem,
                "title": meta["title"],
                "description": meta["description"],
                "category": meta.get("category", "General"),
                "date": date,
                "updated": to_date(meta["updated"]) if meta.get("updated") else None,
                "image": meta.get("image"),
                "html": html_body,
                "words": word_count(body),
                "has_affiliate": bool(used) or "rel=\"sponsored" in html_body,
            })
        except (KeyError, ValueError) as exc:
            problems.append(f"{path.name}: {exc}")
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)

    categories = {}
    for p in posts:
        categories.setdefault(p["category"], []).append(p)
    category_list = sorted(categories)

    # ---- write output ----
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copy(ROOT / "static/style.css", OUT / "style.css")
    (OUT / ".nojekyll").write_text("")
    if site.get("domain"):
        (OUT / "CNAME").write_text(site["domain"].strip() + "\n")

    def write(rel, content):
        target = OUT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def abs_url(path):
        return f"{site_url}{base}{path}" if site_url else ""

    write("index.html", render("index.html", posts=posts, canonical=abs_url("/")))
    write("404.html", render("page.html", page={"title": "Page not found", "html": "<p>Sorry, that page does not exist. <a href=\"%s/\">Back to the homepage</a>.</p>" % base, "description": ""}, canonical=""))

    for p in posts:
        related = [q for q in categories[p["category"]] if q["slug"] != p["slug"]][:4]
        write(f"{p['slug']}/index.html", render("post.html", post=p, related=related, canonical=abs_url(f"/{p['slug']}/")))
    for pg in pages:
        write(f"{pg['slug']}/index.html", render("page.html", page=pg, canonical=abs_url(f"/{pg['slug']}/")))
    for cat, items in categories.items():
        write(f"category/{slugify(cat)}/index.html",
              render("category.html", category=cat, posts=items, canonical=abs_url(f"/category/{slugify(cat)}/")))

    # sitemap, feed, robots
    if site_url:
        urls = [abs_url("/")] + [abs_url(f"/{p['slug']}/") for p in posts] + \
               [abs_url(f"/{pg['slug']}/") for pg in pages] + \
               [abs_url(f"/category/{slugify(c)}/") for c in categories]
        sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
                   '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        sitemap += [f"<url><loc>{xml_escape(u)}</loc></url>" for u in urls]
        sitemap.append("</urlset>")
        write("sitemap.xml", "\n".join(sitemap))

        items = []
        for p in posts[:20]:
            items.append(
                "<item><title>%s</title><link>%s</link><guid>%s</guid><pubDate>%s</pubDate><description>%s</description></item>"
                % (xml_escape(p["title"]), abs_url(f"/{p['slug']}/"), abs_url(f"/{p['slug']}/"),
                   p["date"].strftime("%a, %d %b %Y 00:00:00 +0000"), xml_escape(p["description"])))
        feed = ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
                f"<title>{xml_escape(site['name'])}</title><link>{abs_url('/')}</link>"
                f"<description>{xml_escape(site['tagline'])}</description>" + "".join(items) + "</channel></rss>")
        write("feed.xml", feed)
        write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {abs_url('/sitemap.xml')}\n")
    else:
        write("robots.txt", "User-agent: *\nAllow: /\n")

    print(f"Built {len(posts)} posts, {len(pages)} pages, {len(categories)} categories -> docs/")
    if problems:
        print("\nBUILD PROBLEMS:")
        for line in problems:
            print(" -", line)
        sys.exit(1)


if __name__ == "__main__":
    main()
