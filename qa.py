#!/usr/bin/env python3
"""Quality gate. Run after build.py, before anything is published.

Usage:
  python qa.py                 check every article in content/posts/
  python qa.py content/drafts  check every article in another folder (drafts are checked as-is)
  python qa.py --launch        also check that placeholders are filled in (run once before going live)

Exit code 0 = pass, 1 = errors found. Warnings never block publishing.
"""
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parent

errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load_yaml(rel, default):
    p = ROOT / rel
    if not p.exists():
        return default
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    return default if data is None else data


def split_front_matter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return None, text
    return (yaml.safe_load(m.group(1)) or {}), m.group(2)


def shingles(text, n=6):
    words = re.findall(r"[a-z0-9']+", text.lower())
    return {" ".join(words[i:i + n]) for i in range(max(0, len(words) - n + 1))}


ASIN_RE = re.compile(r"^[A-Z0-9]{10}$")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)")
BARE_URL_RE = re.compile(r"https?://[^\s)\"'>]+")
SPECIAL_RE = re.compile(r"\((amazon|aff):([^)\s]+)\)")
TESTED_RE = re.compile(r"\b(i|we|our team)\s+(have\s+)?(personally\s+)?(tested|tried|used|bought|purchased|owned|own|reviewed|slept|installed)\b", re.I)
PRICE_RE = re.compile(r"\$\s?\d")
HYPE_RE = re.compile(r"\b(guarantee[sd]?|#1|number one|best ever|miracle|cure[sd]?|clinically proven|risk[- ]free)\b", re.I)


def check_post(path, site, links, all_shingles):
    name = path.name
    text = path.read_text(encoding="utf-8")
    meta, body = split_front_matter(text)
    if meta is None:
        err(f"{name}: missing front matter (--- block at the top)")
        return
    for key in ("title", "description", "date", "category"):
        if not meta.get(key):
            err(f"{name}: front matter is missing '{key}'")
    title = str(meta.get("title", ""))
    desc = str(meta.get("description", ""))
    if len(title) > 70:
        warn(f"{name}: title is {len(title)} characters (aim for 60 or fewer)")
    if desc and not (90 <= len(desc) <= 170):
        warn(f"{name}: description is {len(desc)} characters (aim for 110-160)")

    words = len(re.findall(r"\w+", body))
    if words < 700:
        err(f"{name}: only {words} words (minimum 700, aim for 1000+)")
    elif words < 1000:
        warn(f"{name}: {words} words (aim for 1000+)")

    if len(re.findall(r"^##\s+\S", body, re.M)) < 3:
        err(f"{name}: needs at least 3 '## ' section headings")

    special = SPECIAL_RE.findall(body)
    if not special:
        err(f"{name}: no affiliate links found (use (amazon:ASIN) or (aff:key))")
    if len(special) > 18:
        warn(f"{name}: {len(special)} affiliate links; Pinterest and Amazon prefer moderation")
    seen = set()
    for kind, value in special:
        if kind == "amazon" and not ASIN_RE.match(value):
            err(f"{name}: '{value}' is not a valid Amazon ASIN (10 letters/numbers)")
        if kind == "aff" and value not in links:
            err(f"{name}: affiliate key '{value}' is not in data/links.yml")
        if (kind, value) in seen:
            warn(f"{name}: affiliate link '{kind}:{value}' appears more than once")
        seen.add((kind, value))

    hosts = {h.lower() for h in site.get("affiliate_hosts", [])}
    urls = set(MD_LINK_RE.findall(body)) | set(BARE_URL_RE.findall(body))
    for url in urls:
        if url.startswith(("amazon:", "aff:")):
            continue
        host = urlparse(url).netloc.lower()
        if host in hosts:
            err(f"{name}: raw affiliate URL {url[:60]} - use (amazon:ASIN) or (aff:key) instead")

    if re.search(r"!\[\s*\]\(", body):
        err(f"{name}: an image has no alt text")
    if TESTED_RE.search(body):
        err(f"{name}: claims hands-on testing/ownership ('{TESTED_RE.search(body).group(0)}'). Do not invent personal experience.")
    if PRICE_RE.search(body):
        warn(f"{name}: contains a dollar price; Amazon requires prices to be current. Prefer price ranges like 'budget' / 'mid-range'.")
    hype = HYPE_RE.search(body)
    if hype:
        warn(f"{name}: hype or claim wording '{hype.group(0)}' - check it can be supported")
    if "lorem ipsum" in body.lower() or "TODO" in body or "[INSERT" in body.upper():
        err(f"{name}: contains placeholder text")

    mine = shingles(body)
    for other, sh in all_shingles.items():
        if not mine or not sh:
            continue
        overlap = len(mine & sh) / max(1, min(len(mine), len(sh)))
        if overlap > 0.35:
            err(f"{name}: {int(overlap * 100)}% overlap with {other} (duplicate content)")
    all_shingles[name] = mine


def check_built_disclosure(posts_dir):
    docs = ROOT / "docs"
    if not docs.exists():
        warn("docs/ does not exist yet; run build.py first so the disclosure placement can be checked")
        return
    for path in posts_dir.glob("*.md"):
        page = docs / path.stem / "index.html"
        if not page.exists():
            continue  # drafts are not built
        html = page.read_text(encoding="utf-8")
        first_link = html.find('rel="sponsored')
        marker = html.find("data-disclosure")
        if first_link != -1 and (marker == -1 or marker > first_link):
            err(f"{path.name}: the affiliate disclosure must appear before the first affiliate link")


def check_launch(site):
    for key in ("contact_email", "amazon_tag"):
        if "CHANGE_ME" in str(site.get(key, "")):
            err(f"site.yml: '{key}' is still CHANGE_ME")
    if not site.get("url"):
        err("site.yml: 'url' is empty (set it to https://yourdomain.com)")
    for slug in ("about", "privacy", "contact", "affiliate-disclosure"):
        if not (ROOT / "docs" / slug / "index.html").exists():
            err(f"required page '{slug}' was not built")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    launch = "--launch" in sys.argv
    posts_dir = ROOT / (args[0] if args else "content/posts")
    site = load_yaml("site.yml", {})
    links = load_yaml("data/links.yml", {}) or {}

    files = sorted(posts_dir.glob("*.md"))
    all_shingles = {}
    # compare drafts against already published posts too
    if posts_dir.name != "posts":
        for other in sorted((ROOT / "content/posts").glob("*.md")):
            _, b = split_front_matter(other.read_text(encoding="utf-8"))
            all_shingles[other.name] = shingles(b)
    titles = {}
    for path in files:
        check_post(path, site, links, all_shingles)
        meta, _ = split_front_matter(path.read_text(encoding="utf-8"))
        t = str((meta or {}).get("title", "")).strip().lower()
        if t:
            if t in titles:
                err(f"{path.name}: same title as {titles[t]}")
            titles[t] = path.name
    if posts_dir.name == "posts":
        check_built_disclosure(posts_dir)
    if launch:
        check_launch(site)

    print(f"Checked {len(files)} article(s) in {posts_dir.relative_to(ROOT)}")
    for w in warnings:
        print("  warning:", w)
    for e in errors:
        print("  ERROR:  ", e)
    if errors:
        print(f"\nFAILED with {len(errors)} error(s).")
        sys.exit(1)
    print("\nPASSED" + (f" with {len(warnings)} warning(s)." if warnings else "."))


if __name__ == "__main__":
    main()
