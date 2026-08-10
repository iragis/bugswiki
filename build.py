#!/usr/bin/env python3
"""
Static site generator for bugswiki.com

Zero dependencies. Reads content/*.md (front matter + a markdown subset)
and writes a fully static site into public/.

    python build.py
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "assets"
STATIC = ROOT / "static"
OUT = ROOT / "public"

SITE = "https://bugswiki.com"
SITE_NAME = "Bugs Wiki"
TAGLINE = "Known bugs and real fixes for AI coding tools"
BUILD_DATE = date.today().isoformat()

# Newsletter signup. Set ACCOUNT to your provider username/form id to activate;
# while it is empty the form renders in a disabled "coming soon" state instead of
# silently posting subscribers into the void.
#
# Switching provider: change PROVIDER and ACCOUNT. The endpoint and the email field
# name differ per provider, which is why they are looked up rather than hardcoded.
NEWSLETTER = {
    "provider": "buttondown",
    "account": "",  # e.g. "bugswiki"
}

NEWSLETTER_PROVIDERS = {
    # provider: (form action template, email input name)
    "buttondown": ("https://buttondown.com/api/emails/embed-subscribe/{account}", "email"),
    "kit": ("https://app.kit.com/forms/{account}/subscriptions", "email_address"),
    "mailerlite": ("https://assets.mailerlite.com/jsonp/{account}/subscribe", "fields[email]"),
    "beehiiv": ("https://embeds.beehiiv.com/{account}", "email"),
}

# Third-party analytics, injected before </body> on every page. Empty string disables it.
ANALYTICS = (
    '<script type="text/javascript" '
    'src="//api.wukongtongji.com/c?_=940240761124274176" async></script>'
)

# Upstream links for the products documented here. Surfaced in the footer so the site
# never pretends to be official for any of them.
REPO = "https://github.com/pingdotgg/t3code"
CODEX_REPO = "https://github.com/openai/codex"
CLAUDE_REPO = "https://github.com/anthropics/claude-code"
OFFICIAL_DOCS = "https://pingdotgg-t3code.mintlify.app/introduction"
DISCORD = "https://discord.gg/jn4EGJjrvv"

NAV = [
    ("Start here", [
        ("/", "Home"),
        ("/troubleshooting/", "Error index"),
        ("/docs/quickstart/", "Quickstart"),
        ("/docs/install/", "Installation"),
        ("/faq/", "FAQ"),
    ]),
    ("T3 Code install", [
        ("/docs/install/npx/", "npx t3 (no install)"),
        ("/docs/install/windows/", "Windows"),
        ("/docs/install/macos/", "macOS"),
        ("/docs/install/linux/", "Linux"),
    ]),
    ("T3 Code guides", [
        ("/docs/runtime-modes/", "Runtime modes"),
        ("/docs/worktrees-and-git/", "Worktrees, diffs & PRs"),
        ("/docs/remote-access/", "Remote access"),
        ("/docs/mobile/", "Phone & tablet access"),
        ("/docs/mobile/ios/", "iPhone & iPad"),
        ("/docs/mobile/android/", "Android"),
        ("/docs/updates/", "Updates & nightly builds"),
    ]),
    ("T3 Code reference", [
        ("/docs/cli/", "CLI reference"),
        ("/docs/configuration/", "Configuration & ports"),
        ("/docs/architecture/", "Architecture"),
    ]),
    ("Providers", [
        ("/providers/", "All providers"),
        ("/providers/codex/", "Codex"),
        ("/providers/claude-code/", "Claude Code"),
        ("/providers/cursor/", "Cursor"),
        ("/providers/opencode/", "OpenCode"),
        ("/providers/gemini/", "Gemini & others"),
    ]),
    ("Troubleshooting", [
        ("/troubleshooting/", "All errors"),
        ("/troubleshooting/timed-out-waiting-for-initialize/", "Timed out waiting for initialize"),
        ("/troubleshooting/codex-not-found/", "'codex' not found"),
        ("/troubleshooting/port-3773-in-use/", "Port 3773 in use"),
        ("/troubleshooting/update-failing/", "Provider update fails"),
        ("/troubleshooting/remote-session-id-missing/", "Remote sessionId missing"),
    ]),
    ("Codex", [
        ("/codex/download/", "Download Codex"),
        ("/troubleshooting/codex-download-install-failing/", "Download or install fails"),
        ("/codex/app-server/", "app-server protocol"),
        ("/codex/app-server/vs-mcp/", "vs MCP / ACP / SDK"),
        ("/codex/app-server/sdk/", "SDKs: TS, Python, Go"),
        ("/troubleshooting/failed-to-start-codex-app-server/", "Failed to start app-server"),
        ("/troubleshooting/codex-manifest-entry-missing/", "Manifest entry is missing"),
        ("/troubleshooting/codex-process-not-available/", "Process is not available"),
        ("/troubleshooting/codex-mobile-not-connecting/", "Mobile won't connect"),
        ("/troubleshooting/codex-couldnt-set-up-sandbox/", "Couldn't set up sandbox"),
        ("/troubleshooting/codex-429-exceeded-retry-limit/", "429 / exceeded retry limit"),
    ]),
    ("Claude Code", [
        ("/providers/claude-code/", "Setup & providers"),
        ("/troubleshooting/claude-code-unable-to-connect-to-api/", "Unable to connect to API"),
        ("/troubleshooting/claude-code-exit-codes/", "Exit codes 1/126/127/137"),
        ("/troubleshooting/claude-code-stuck/", "Stuck / hanging"),
        ("/troubleshooting/claude-code-hook-errors/", "Hook errors"),
        ("/troubleshooting/claude-code-api-errors/", "API errors 400-529"),
    ]),
    ("Compare", [
        ("/compare/", "T3 Code alternatives"),
        ("/compare/t3-code-vs-codex-app/", "vs Codex app"),
        ("/compare/t3-code-vs-claude-code/", "vs Claude Code CLI"),
        ("/compare/t3-code-vs-conductor/", "vs Conductor"),
        ("/compare/t3-code-vs-cursor/", "vs Cursor"),
        ("/compare/t3-code-vs-vibe-kanban/", "vs Vibe Kanban"),
    ]),
    ("News", [
        ("/news/", "All updates"),
        ("/news/claude-opus-5-support/", "Claude Opus 5 support"),
        ("/news/diff-panel-improvements/", "Diff panel improvements"),
        ("/news/tailscale-dev-instances/", "Tailscale dev instances"),
        ("/news/15k-stars/", "15k GitHub stars"),
    ]),
]


# --------------------------------------------------------------------------
# Markdown subset renderer
# --------------------------------------------------------------------------

INLINE_CODE = re.compile(r"`([^`]+)`")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD = re.compile(r"\*\*([^*]+)\*\*")
EM = re.compile(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])")


def slugify(text: str) -> str:
    s = re.sub(r"<[^>]+>", "", text).lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    return re.sub(r"\s+", "-", s.strip())[:60]


def inline(text: str) -> str:
    placeholders: list[str] = []

    def stash(markup: str) -> str:
        placeholders.append(markup)
        return f"\x00{len(placeholders) - 1}\x00"

    text = INLINE_CODE.sub(lambda m: stash(f"<code>{html.escape(m.group(1))}</code>"), text)
    text = html.escape(text)

    def link(m: re.Match) -> str:
        label, href = m.group(1), m.group(2)
        ext = href.startswith("http") and SITE not in href
        attrs = ' target="_blank" rel="noopener nofollow"' if ext else ""
        return f'<a href="{href}"{attrs}>{label}</a>'

    text = LINK.sub(link, text)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    text = EM.sub(r"<em>\1</em>", text)
    for i, markup in enumerate(placeholders):
        text = text.replace(f"\x00{i}\x00", markup)
    return text


def split_row(line: str) -> list[str]:
    """Split a markdown table row on unescaped pipes, then unescape `\\|` to `|`."""
    cells = re.split(r"(?<!\\)\|", line.strip())
    if cells and not cells[0].strip():
        cells = cells[1:]
    if cells and not cells[-1].strip():
        cells = cells[:-1]
    return [c.strip().replace("\\|", "|") for c in cells]


def render_markdown(md: str) -> tuple[str, list[tuple[int, str, str]], list[tuple[str, str]]]:
    """Return (html, toc, faq_pairs)."""
    lines = md.split("\n")
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    faqs: list[tuple[str, str]] = []
    i = 0
    in_faq = False
    pending_q: str | None = None
    pending_a: list[str] = []

    def flush_faq() -> None:
        nonlocal pending_q, pending_a
        if pending_q and pending_a:
            faqs.append((pending_q, " ".join(pending_a).strip()))
        pending_q, pending_a = None, []

    while i < len(lines):
        line = lines[i]

        # fenced code
        if line.startswith("```"):
            lang = line[3:].strip()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            code = html.escape("\n".join(buf))
            label = f'<span class="code-lang">{html.escape(lang)}</span>' if lang else ""
            out.append(
                f'<div class="code-block">{label}'
                f'<button class="copy" type="button" aria-label="Copy code">Copy</button>'
                f"<pre><code>{code}</code></pre></div>"
            )
            continue

        # callouts  :::note Title
        if line.startswith(":::"):
            kind = line[3:].strip().split(" ", 1)
            variant = kind[0] or "note"
            title = kind[1] if len(kind) > 1 else variant.title()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith(":::"):
                buf.append(lines[i])
                i += 1
            i += 1
            body, _, _ = render_markdown("\n".join(buf))
            out.append(
                f'<aside class="callout callout-{variant}">'
                f'<p class="callout-title">{html.escape(title)}</p>{body}</aside>'
            )
            continue

        # headings
        m = re.match(r"^(#{2,4})\s+(.*)$", line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            anchor = slugify(text)
            if level == 2:
                in_faq = slugify(text) in {"faq", "frequently-asked-questions", "common-questions"}
                flush_faq()
            elif in_faq and level == 3:
                flush_faq()
                pending_q = re.sub(r"<[^>]+>", "", inline(text))
            toc.append((level, anchor, re.sub(r"<[^>]+>", "", inline(text))))
            out.append(
                f'<h{level} id="{anchor}">{inline(text)}'
                f'<a class="anchor" href="#{anchor}" aria-label="Link to this section">#</a></h{level}>'
            )
            i += 1
            continue

        # table
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1]):
            header = split_row(line)
            i += 2
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in header)
            tb = "".join(
                "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows
            )
            out.append(f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
            continue

        # lists
        if re.match(r"^\s*[-*]\s+", line) or re.match(r"^\s*\d+\.\s+", line):
            ordered = bool(re.match(r"^\s*\d+\.\s+", line))
            items = []
            pattern = r"^\s*\d+\.\s+" if ordered else r"^\s*[-*]\s+"
            while i < len(lines) and re.match(pattern, lines[i]):
                items.append(re.sub(pattern, "", lines[i]))
                i += 1
                # continuation lines (indented)
                while i < len(lines) and re.match(r"^\s{2,}\S", lines[i]) and not re.match(pattern, lines[i]):
                    items[-1] += " " + lines[i].strip()
                    i += 1
            tag = "ol" if ordered else "ul"
            body = "".join(f"<li>{inline(it)}</li>" for it in items)
            out.append(f"<{tag}>{body}</{tag}>")
            if in_faq and pending_q:
                pending_a.extend(re.sub(r"<[^>]+>", "", inline(it)) for it in items)
            continue

        # blockquote
        if line.startswith("> "):
            buf = []
            while i < len(lines) and lines[i].startswith("> "):
                buf.append(lines[i][2:])
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(buf))}</p></blockquote>")
            continue

        if line.strip() == "---":
            out.append("<hr>")
            i += 1
            continue

        # raw HTML block: a line starting with a block-level tag passes through
        # verbatim until the next blank line. Used for interactive widgets.
        if re.match(r"^<(div|section|aside|figure|table|form|ul|ol|p)\b", line):
            buf = []
            while i < len(lines) and lines[i].strip():
                buf.append(lines[i])
                i += 1
            out.append("\n".join(buf))
            continue

        if not line.strip():
            i += 1
            continue

        # paragraph
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(
            r"^(#{2,4}\s|```|:::|>\s|\||\s*[-*]\s|\s*\d+\.\s|---$)", lines[i]
        ):
            buf.append(lines[i].strip())
            i += 1
        para = " ".join(buf)
        out.append(f"<p>{inline(para)}</p>")
        if in_faq and pending_q:
            pending_a.append(re.sub(r"<[^>]+>", "", inline(para)))

    flush_faq()
    return "\n".join(out), toc, faqs


# --------------------------------------------------------------------------
# Front matter
# --------------------------------------------------------------------------

def parse_page(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---"):
        raise SystemExit(f"{path}: missing front matter")
    _, fm, body = raw.split("---", 2)
    meta: dict = {}
    for line in fm.strip().split("\n"):
        if not line.strip() or ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    meta["body"] = body.strip()
    meta["source"] = path.name
    for key in ("title", "description", "slug"):
        if key not in meta:
            raise SystemExit(f"{path}: front matter missing '{key}'")
    return meta


# --------------------------------------------------------------------------
# Templates
# --------------------------------------------------------------------------

# Populated in main() before any page is rendered; used to avoid linking crumbs
# for hub pages that don't exist.
BUILT_SLUGS: set[str] = set()


def nav_html(current: str) -> str:
    parts = []
    for group, links in NAV:
        items = []
        for href, label in links:
            cls = ' class="active"' if href == current else ""
            items.append(f'<li><a href="{href}"{cls}>{html.escape(label)}</a></li>')
        parts.append(f'<div class="nav-group"><p class="nav-title">{group}</p><ul>{"".join(items)}</ul></div>')
    return "".join(parts)


def breadcrumbs(slug: str, title: str) -> tuple[str, list[dict]]:
    crumbs = [("Home", "/")]
    segs = [s for s in slug.strip("/").split("/") if s]
    path = ""
    for seg in segs[:-1] if len(segs) > 1 else segs:
        path += f"/{seg}"
        crumbs.append((seg.replace("-", " ").title(), path + "/"))
    if segs:
        crumbs.append((title, f"/{slug}/" if slug else "/"))
    seen, uniq = set(), []
    for label, href in crumbs:
        if href in seen:
            continue
        seen.add(href)
        uniq.append((label, href))
    # Only link a crumb if that page actually exists; the current page is never a link.
    def crumb(label: str, href: str) -> str:
        if href == f"/{slug}/" or (BUILT_SLUGS and href.strip("/") not in BUILT_SLUGS):
            return f"<span>{html.escape(label)}</span>"
        return f'<a href="{href}">{html.escape(label)}</a>'

    trail = " <span aria-hidden='true'>/</span> ".join(crumb(l, h) for l, h in uniq)
    ld = [
        {"@type": "ListItem", "position": n + 1, "name": l, "item": SITE + h}
        for n, (l, h) in enumerate(uniq)
    ]
    return f'<nav class="crumbs" aria-label="Breadcrumb">{trail}</nav>', ld


def page_html(meta: dict, body: str, toc: list, faqs: list, related: str) -> str:
    slug = meta["slug"].strip("/")
    url = f"{SITE}/{slug}/" if slug else f"{SITE}/"
    canonical = url
    title = meta["title"]
    desc = meta["description"]
    h1 = meta.get("h1", title)
    updated = meta.get("updated", BUILD_DATE)
    is_home = slug == ""

    crumb_html, crumb_ld = breadcrumbs(slug, meta.get("crumb", h1))

    toc_items = "".join(
        f'<li class="toc-l{lvl}"><a href="#{anchor}">{html.escape(text)}</a></li>'
        for lvl, anchor, text in toc
        if lvl in (2, 3)
    )
    toc_block = (
        f'<aside class="toc"><p class="toc-title">On this page</p><ul>{toc_items}</ul></aside>'
        if toc_items
        else ""
    )

    ld: list[dict] = [
        {
            "@context": "https://schema.org",
            "@type": "TechArticle",
            "headline": h1,
            "description": desc,
            "url": canonical,
            "dateModified": updated,
            "inLanguage": "en",
            "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": SITE},
            "about": {
                "@type": "SoftwareApplication",
                "name": "T3 Code",
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Windows, macOS, Linux",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "url": REPO,
            },
        },
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumb_ld},
    ]
    if faqs:
        ld.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in faqs
            ],
        })
    if is_home:
        ld.append({
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": SITE_NAME,
            "url": SITE,
            "description": desc,
        })

    ld_json = "\n".join(
        f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld
    )

    keywords = meta.get("keywords", "")
    kw_meta = f'<meta name="keywords" content="{html.escape(keywords)}">' if keywords else ""

    # Optional per-page script, e.g. `script: download.js` in the front matter.
    script = meta.get("script", "").strip()
    page_script = f'<script src="/{script}" defer></script>' if script else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{kw_meta}
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta property="og:type" content="{'website' if is_home else 'article'}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{SITE}/og.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css">
{ld_json}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="banner">Community-run reference. Not affiliated with OpenAI, Anthropic, Ping Labs or t3.gg.
Every fix here links to its upstream issue.</div>
<header class="site-header">
  <a class="brand" href="/"><span class="logo">BW</span><span><b>Bugs Wiki</b><small>{TAGLINE}</small></span></a>
  <button class="menu-toggle" type="button" aria-label="Toggle navigation" aria-expanded="false">Menu</button>
  <div class="header-right">
    <label class="search-wrap"><input type="search" id="search" placeholder="Search an error message…" autocomplete="off" aria-label="Search"><div id="results" role="listbox"></div></label>
  </div>
</header>
<div class="shell">
  <nav class="sidebar" aria-label="Documentation">{nav_html('/' + slug + '/' if slug else '/')}</nav>
  <main id="main">
    {crumb_html}
    <article class="prose">
      <h1>{html.escape(h1)}</h1>
      <p class="lede">{html.escape(desc)}</p>
      <p class="meta">Last reviewed <time datetime="{updated}">{updated}</time> &middot; verified against the
      <a href="{REPO}" target="_blank" rel="noopener nofollow">pingdotgg/t3code</a> repo</p>
      {body}
      {newsletter_html()}
      {related}
    </article>
  </main>
  {toc_block}
</div>
<footer class="site-footer">
  <div>
    <p><b>{SITE_NAME}</b> &mdash; an independent, community-maintained record of known bugs and
    working fixes for AI coding tools: Codex, Claude Code, Cursor, OpenCode and T3 Code.</p>
    <p class="fine">Not affiliated with, endorsed by or sponsored by OpenAI, Anthropic, Cursor,
    Ping Labs or t3.gg. All product names belong to their respective owners. Every page traces its
    claims to an upstream issue or release; for canonical information always check the vendor's own
    docs and trackers &mdash;
    <a href="{CODEX_REPO}" target="_blank" rel="noopener nofollow">openai/codex</a> &middot;
    <a href="{CLAUDE_REPO}" target="_blank" rel="noopener nofollow">anthropics/claude-code</a> &middot;
    <a href="{REPO}" target="_blank" rel="noopener nofollow">pingdotgg/t3code</a>.</p>
  </div>
  <div class="foot-links">
    <a href="/docs/quickstart/">Quickstart</a><a href="/docs/install/">Install</a>
    <a href="/troubleshooting/">Troubleshooting</a><a href="/compare/">Alternatives</a>
    <a href="/news/">News</a><a href="/faq/">FAQ</a>
  </div>
</footer>
<script src="/search.js" defer></script>
{page_script}
{ANALYTICS}
</body>
</html>
"""


def newsletter_html() -> str:
    """Signup card shown at the end of every article.

    Deliberately framed around the agent-GUI category rather than T3 Code alone, so the
    list stays useful (and the subscribers stay relevant) if T3 Code ever fades.
    """
    account = NEWSLETTER.get("account", "").strip()
    provider = NEWSLETTER.get("provider", "buttondown")

    heading = "Keep up with the agent-GUI space"
    pitch = (
        "T3 Code ships nightly and the whole category moves weekly. Occasional email when "
        "something actually changes — releases worth knowing about, provider support, and "
        "how the alternatives stack up."
    )

    if not account or provider not in NEWSLETTER_PROVIDERS:
        # No endpoint configured yet — render inert rather than dropping addresses.
        return (
            '<section class="newsletter newsletter-off" aria-label="Newsletter">'
            f"<h2 id=\"newsletter\">{heading}</h2><p>{pitch}</p>"
            '<p class="newsletter-note"><em>Signup opens shortly.</em> '
            "In the meantime, the <a href=\"/news/\">changelog digest</a> tracks the same ground.</p>"
            "</section>"
        )

    action_tpl, field = NEWSLETTER_PROVIDERS[provider]
    action = action_tpl.format(account=account)

    return f"""<section class="newsletter" aria-label="Newsletter">
<h2 id="newsletter">{heading}</h2>
<p>{pitch}</p>
<form class="newsletter-form" action="{action}" method="post" target="_blank">
  <label class="sr-only" for="nl-email">Email address</label>
  <input id="nl-email" type="email" name="{field}" placeholder="you@example.com"
         autocomplete="email" required>
  <input type="hidden" name="embed" value="1">
  <button type="submit">Subscribe</button>
</form>
<p class="newsletter-note">No spam, no sharing your address, unsubscribe in one click.
Typically a few emails a month — often fewer.</p>
</section>"""


def related_block(meta: dict, index: dict) -> str:
    rel = [s.strip() for s in meta.get("related", "").split(",") if s.strip()]
    if not rel:
        return ""
    cards = []
    for slug in rel:
        page = index.get(slug.strip("/"))
        if not page:
            print(f"  ! related slug not found: {slug} (in {meta['source']})")
            continue
        cards.append(
            f'<a class="card" href="/{slug.strip("/")}/"><b>{html.escape(page.get("h1", page["title"]))}</b>'
            f'<span>{html.escape(page["description"])}</span></a>'
        )
    if not cards:
        return ""
    return f'<section class="related"><h2 id="keep-reading">Keep reading</h2><div class="cards">{"".join(cards)}</div></section>'


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------

def main() -> None:
    # Clear the contents rather than the directory itself, so a running dev
    # server holding a handle on public/ doesn't break the build on Windows.
    OUT.mkdir(parents=True, exist_ok=True)
    for child in OUT.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()

    # files prefixed with "_" are special (404) and are not part of the sitemap
    pages = [parse_page(p) for p in sorted(CONTENT.glob("*.md")) if not p.name.startswith("_")]
    index = {p["slug"].strip("/"): p for p in pages}
    BUILT_SLUGS.update(index)
    search_index = []

    for meta in pages:
        body, toc, faqs = render_markdown(meta["body"])
        rel = related_block(meta, index)
        doc = page_html(meta, body, toc, faqs, rel)

        slug = meta["slug"].strip("/")
        target = OUT if not slug else OUT / slug
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(doc, encoding="utf-8")

        text = re.sub(r"<[^>]+>", " ", body)
        text = re.sub(r"\s+", " ", html.unescape(text)).strip()
        search_index.append({
            "t": meta.get("h1", meta["title"]),
            "u": f"/{slug}/" if slug else "/",
            "d": meta["description"],
            "k": (meta.get("keywords", "") + " " + text[:1200]).lower(),
        })
        print(f"  + /{slug}/")

    # assets
    for name in ("style.css", "search.js", "download.js", "favicon.svg", "og.png"):
        src = ASSETS / name
        if src.exists():
            shutil.copy(src, OUT / name)

    # static/ is copied verbatim into the site root — search-console verification
    # files, ads.txt, and anything else that must survive a rebuild unchanged.
    if STATIC.exists():
        for src in STATIC.rglob("*"):
            if src.is_file() and src.name != ".gitkeep":
                dest = OUT / src.relative_to(STATIC)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(src, dest)
                print(f"  = /{src.relative_to(STATIC).as_posix()} (static)")

    (OUT / "search-index.json").write_text(
        json.dumps(search_index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

    # sitemap
    urls = []
    for meta in pages:
        slug = meta["slug"].strip("/")
        loc = f"{SITE}/{slug}/" if slug else f"{SITE}/"
        prio = "1.0" if not slug else ("0.9" if slug.count("/") == 0 else "0.8")
        urls.append(
            f"  <url><loc>{loc}</loc><lastmod>{meta.get('updated', BUILD_DATE)}</lastmod>"
            f"<changefreq>weekly</changefreq><priority>{prio}</priority></url>"
        )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n",
        encoding="utf-8",
    )

    # GitHub Pages: CNAME binds the custom domain, .nojekyll stops Jekyll from
    # silently dropping underscore-prefixed files like _headers.
    (OUT / "CNAME").write_text(SITE.split("//")[1] + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8"
    )

    # llms.txt — helps AI crawlers cite the site correctly
    lines = [f"# {SITE_NAME}", "", f"> {TAGLINE}. Independent community record of known bugs and "
             f"working fixes for AI coding tools — Codex, Claude Code, Cursor, OpenCode and "
             f"T3 Code. Every claim traces to an upstream issue. Not affiliated with any vendor.", ""]
    for group, links in NAV:
        lines.append(f"## {group}")
        for href, label in links:
            page = index.get(href.strip("/"))
            d = f": {page['description']}" if page else ""
            lines.append(f"- [{label}]({SITE}{href}){d}")
        lines.append("")
    (OUT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")

    # 404
    nf = parse_page(CONTENT / "_404.md") if (CONTENT / "_404.md").exists() else None
    if nf:
        b, t, f = render_markdown(nf["body"])
        (OUT / "404.html").write_text(page_html(nf, b, t, f, ""), encoding="utf-8")

    # host config
    (OUT / "_headers").write_text(
        "/*\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: DENY\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "/style.css\n  Cache-Control: public, max-age=604800\n"
        "/search-index.json\n  Cache-Control: public, max-age=3600\n",
        encoding="utf-8",
    )
    (OUT / ".htaccess").write_text(
        "Options -Indexes\nErrorDocument 404 /404.html\n"
        "<IfModule mod_deflate.c>\n  AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json\n</IfModule>\n",
        encoding="utf-8",
    )

    print(f"\nBuilt {len(pages)} pages -> {OUT}")


if __name__ == "__main__":
    main()
