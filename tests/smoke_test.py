#!/usr/bin/env python3
"""Smoke test: copies the project to a temp folder and checks that build.py and qa.py behave.

Run:  python tests/smoke_test.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
adjectives = ["sturdy", "slim", "foldable", "stackable", "lightweight", "compact", "sleek", "roomy"]
rooms = ["a tiny bedroom", "a studio kitchen", "a narrow hallway", "a shared closet", "a small bathroom"]
reasons = ["fits under low furniture", "folds flat when empty", "hangs on a standard door", "uses vertical space",
           "slides into a gap beside the fridge", "stacks without tipping"]


def body_text(seed, links, extra=""):
    parts = [f"## Quick answer {seed}\n\nIf you only have a minute, start with the picks below, because small rooms reward careful choices."]
    for i in range(3):
        parts.append(f"\n## Section {seed}-{i}\n")
        for j in range(18):
            n = i * 18 + j
            parts.append(
                f"Idea {seed}{n} is a {adjectives[(n + len(seed)) % 8]} option for {rooms[(n * 3) % 5]} because it "
                f"{reasons[(n * 5 + len(seed)) % 6]} and keeps item number {n * 7 + len(seed)} within easy reach. "
            )
        parts.append("\n")
    parts.append("\nPicks: " + " ".join(links) + "\n")
    parts.append(extra)
    return "".join(parts)


def front(title, extra_meta=""):
    desc = "A practical, research-based look at storage ideas that fit small spaces, with product picks for every budget."
    return f'---\ntitle: "{title}"\ndescription: "{desc}"\ndate: "2026-12-10"\ncategory: "Bedroom"\n{extra_meta}---\n\n'


def run(tmp, *args):
    return subprocess.run([sys.executable, *args], cwd=tmp, capture_output=True, text=True)


def main():
    tmp = Path(tempfile.mkdtemp())
    try:
        for item in ["build.py", "qa.py", "site.yml", "requirements.txt"]:
            shutil.copy(ROOT / item, tmp / item)
        for folder in ["templates", "static", "content", "data"]:
            shutil.copytree(ROOT / folder, tmp / folder)
        site = yaml.safe_load((tmp / "site.yml").read_text())
        site.update({"contact_email": "hello@example.com", "amazon_tag": "testtag-20", "url": "https://example.com",
                     "domain": "example.com"})
        (tmp / "site.yml").write_text(yaml.safe_dump(site))
        (tmp / "data/links.yml").write_text(yaml.safe_dump({"wayfair-test": {"url": "https://www.anrdoezrs.net/click-1-2?url=x"}}))

        good = front("Smoke Test Storage Ideas for Small Bedrooms") + body_text(
            "alpha", ["[Bin](amazon:B0ABCDEFGH)", "[Rug](aff:wayfair-test)"])
        (tmp / "content/posts/smoke-test-storage.md").write_text(good)

        r = run(tmp, "build.py")
        assert r.returncode == 0, f"build failed:\n{r.stdout}{r.stderr}"
        html = (tmp / "docs/smoke-test-storage/index.html").read_text()
        assert "https://www.amazon.com/dp/B0ABCDEFGH?tag=testtag-20" in html, "amazon tag not added"
        assert "anrdoezrs.net" in html, "network link not resolved"
        assert html.count('rel="sponsored nofollow noopener"') == 2, "affiliate links not marked sponsored"
        assert html.find("data-disclosure") < html.find('rel="sponsored'), "disclosure must come first"
        for page in ["about", "privacy", "contact", "affiliate-disclosure"]:
            assert (tmp / f"docs/{page}/index.html").exists(), f"missing page {page}"
        for f in ["sitemap.xml", "feed.xml", "robots.txt", "CNAME", "index.html", "style.css"]:
            assert (tmp / "docs" / f).exists(), f"missing {f}"

        r = run(tmp, "qa.py", "--launch")
        assert r.returncode == 0, f"qa should pass on a good post:\n{r.stdout}"

        def expect_qa_fail(name, text, needle):
            (tmp / "content/posts" / f"{name}.md").write_text(text)
            r = run(tmp, "qa.py")
            (tmp / "content/posts" / f"{name}.md").unlink()
            assert r.returncode == 1 and needle in r.stdout, f"{name}: expected failure containing '{needle}':\n{r.stdout}"

        expect_qa_fail("raw", front("Raw URL Test Post One") + body_text("beta", ["[Bin](https://www.amazon.com/dp/B0ABCDEFGH?tag=x)"]), "raw affiliate URL")
        expect_qa_fail("tested", front("Fake Testing Claim Post Two") + body_text("gamma", ["[Bin](amazon:B0ABCDEFGH)"], "\nI tested every one of these.\n"), "hands-on testing")
        expect_qa_fail("dup", good.replace("Smoke Test Storage Ideas for Small Bedrooms", "A Different Title Entirely Here"), "duplicate content")
        expect_qa_fail("short", front("Too Short Post Three") + "## One\n\n## Two\n\n## Three\n\n[Bin](amazon:B0ABCDEFGH)\n", "minimum 700")
        expect_qa_fail("badasin", front("Bad ASIN Post Four") + body_text("delta", ["[Bin](amazon:123)"]), "valid Amazon ASIN")

        (tmp / "content/posts/missing.md").write_text(front("Missing Key Post Five") + body_text("epsilon", ["[X](aff:does-not-exist)"]))
        r = run(tmp, "build.py")
        assert r.returncode == 1 and "does-not-exist" in r.stdout, "build must fail on unknown link key"

        print("smoke test: ALL CHECKS PASSED")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
