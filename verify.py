#!/usr/bin/env python3
"""
Pre-deploy checks for the built site in public/.

Runs in CI before publishing. Exits non-zero on any hard failure so a broken
build never reaches production. Soft issues print as warnings.

    python verify.py
"""
from __future__ import annotations

import html as H
import json
import os
import re
import sys
from pathlib import Path

OUT = Path(__file__).parent / "public"

# SERP truncation limits. Not fatal, but worth surfacing.
MAX_TITLE = 62
MAX_DESC = 168

# Assets that are referenced but are not pages.
NON_PAGE_ASSETS = {
    "/style.css", "/search.js", "/download.js",
    "/favicon.svg", "/og.png", "/search-index.json",
}

errors: list[str] = []
warnings: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def main() -> int:
    if not OUT.is_dir():
        print("FATAL: public/ does not exist — run build.py first")
        return 1

    pages = sorted(OUT.rglob("index.html"))
    if not pages:
        print("FATAL: no pages found in public/")
        return 1

    # Map every built page to its URL path.
    urls: set[str] = set()
    for f in pages:
        rel = f.relative_to(OUT).parent.as_posix()
        urls.add("/" if rel == "." else f"/{rel}/")

    titles: dict[str, list[str]] = {}
    descs: dict[str, list[str]] = {}

    for f in pages:
        rel = f.relative_to(OUT).parent.as_posix()
        url = "/" if rel == "." else f"/{rel}/"
        doc = f.read_text(encoding="utf-8")

        # --- internal links resolve ---
        for href in re.findall(r'href="(/[^"#]*)"', doc):
            target = href.split("#")[0]
            if target in NON_PAGE_ASSETS:
                continue
            if target not in urls:
                fail(f"broken internal link {target} on {url}")

        # --- JSON-LD parses ---
        for block in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', doc, re.S
        ):
            try:
                json.loads(block)
            except json.JSONDecodeError as e:
                fail(f"invalid JSON-LD on {url}: {e}")

        # --- required head elements ---
        m_title = re.search(r"<title>(.*?)</title>", doc, re.S)
        m_desc = re.search(r'<meta name="description" content="(.*?)">', doc, re.S)
        if not m_title:
            fail(f"missing <title> on {url}")
        if not m_desc:
            fail(f"missing meta description on {url}")
        if 'rel="canonical"' not in doc:
            fail(f"missing canonical on {url}")

        if doc.count("<h1>") != 1:
            fail(f"expected exactly one <h1> on {url}, found {doc.count('<h1>')}")

        if m_title and m_desc:
            title = H.unescape(m_title.group(1))
            desc = H.unescape(m_desc.group(1))
            titles.setdefault(title, []).append(url)
            descs.setdefault(desc, []).append(url)
            if len(title) > MAX_TITLE:
                warn(f"title {len(title)} chars (>{MAX_TITLE}) on {url}")
            if len(desc) > MAX_DESC:
                warn(f"description {len(desc)} chars (>{MAX_DESC}) on {url}")

        # --- unrendered markdown leaking into output ---
        if re.search(r"^:::", doc, re.M):
            fail(f"unrendered callout marker (:::) on {url}")
        if "&lt;div" in doc:
            fail(f"raw HTML block was escaped instead of passed through on {url}")

    # --- duplicate metadata hurts SERP clustering ---
    for title, where in titles.items():
        if len(where) > 1:
            fail(f"duplicate <title> {title!r} on {where}")
    for desc, where in descs.items():
        if len(where) > 1:
            fail(f"duplicate description on {where}")

    # --- files the deploy depends on ---
    required = {
        "CNAME": "custom domain would break without it",
        ".nojekyll": "Jekyll would drop underscore-prefixed files such as _headers",
        "sitemap.xml": "search engines need it",
        "robots.txt": "search engines need it",
        "404.html": "GitHub Pages serves this on unknown paths",
        "search-index.json": "site search depends on it",
        "style.css": "the site would render unstyled",
    }
    for name, why in required.items():
        if not (OUT / name).exists():
            fail(f"missing {name} — {why}")

    # --- CNAME must match the canonical host ---
    cname_path = OUT / "CNAME"
    if cname_path.exists():
        cname = cname_path.read_text(encoding="utf-8").strip()
        sample = pages[0].read_text(encoding="utf-8")
        m = re.search(r'<link rel="canonical" href="https://([^/"]+)', sample)
        if m and m.group(1) != cname:
            fail(f"CNAME is {cname!r} but canonical host is {m.group(1)!r}")

    # --- sitemap covers every page ---
    sm = (OUT / "sitemap.xml")
    if sm.exists():
        locs = set(re.findall(r"<loc>([^<]+)</loc>", sm.read_text(encoding="utf-8")))
        if len(locs) != len(urls):
            fail(f"sitemap has {len(locs)} URLs but {len(urls)} pages were built")

    # --- report ---
    print(f"checked {len(pages)} pages")
    for w in warnings:
        print(f"  WARN  {w}")
    for e in errors:
        print(f"  FAIL  {e}")

    if errors:
        print(f"\n{len(errors)} error(s) — refusing to deploy")
        return 1
    print(f"\nOK ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
