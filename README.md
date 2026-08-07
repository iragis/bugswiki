# bugswiki.com

**Bugs Wiki** — an independent, community-maintained record of known bugs and working fixes for
AI coding tools: Codex, Claude Code, Cursor, OpenCode and T3 Code.

Static site. Zero runtime dependencies. Python 3 is the only build requirement.

> Previously published at `t3codedocs.com`. That domain 301-redirects here — see
> [Migration](#migration-from-t3codedocscom).

---

## How deployment works

Push to `main` → GitHub Actions builds and publishes. No manual upload.

```
git add . && git commit -m "..." && git push
```

The workflow ([.github/workflows/deploy.yml](.github/workflows/deploy.yml)):

1. `python build.py` — renders `content/*.md` into `public/`
2. `python verify.py` — **fails the deploy** if the build is broken
3. Publishes `public/` to GitHub Pages

`public/` is **not** committed. It is generated on every run, so the repo only ever holds source.

### verify.py is the safety net

Because deploys are automatic, a broken build would otherwise ship silently. `verify.py` blocks on:

- broken internal links
- invalid JSON-LD
- missing `<title>`, meta description, canonical, or a page with ≠ 1 `<h1>`
- duplicate titles or descriptions across pages
- unrendered markdown leaking into output (`:::` markers, escaped raw HTML)
- missing `CNAME`, `.nojekyll`, `sitemap.xml`, `robots.txt`, `404.html`, `style.css`
- `CNAME` not matching the canonical host
- sitemap URL count ≠ page count

Over-length titles/descriptions are warnings, not failures.

Run it locally before pushing:

```bash
python build.py && python verify.py
```

## Local development

```bash
python build.py
python -m http.server 4173 --directory public
# http://localhost:4173
```

```bash
python make_og.py   # regenerate assets/og.png (needs Pillow); only if the card changes
```

## Project layout

```
build.py             generator: front matter + markdown subset -> HTML
verify.py            pre-deploy checks; CI fails on error
make_og.py           one-off: renders the 1200x630 social card
content/*.md         one file per page; filename prefix controls build order only
assets/              style.css, search.js, download.js, favicon.svg, og.png
static/              copied verbatim to the site root, survives every rebuild
migration/           301 redirect config for the old domain
_research/           keyword-mining scripts (data dumps are gitignored)
public/              build output — generated, not committed
```

### static/

Anything in `static/` lands at the site root untouched. Use it for files that must survive a
rebuild and can't be generated — e.g. `BingSiteAuth.xml`, or a `google<hash>.html` if you ever
switch from DNS to file-based Search Console verification.

## Adding a page

Create `content/NN-name.md`:

```markdown
---
slug: troubleshooting/some-error
title: Title used in <title> and og:title
h1: Heading shown on the page
crumb: Short breadcrumb label
description: One or two sentences. Meta description and on-page lede.
keywords: comma, separated, target, keywords
updated: 2026-08-07
related: troubleshooting, providers/codex
script: download.js      # optional, per-page script
---

Body content.
```

Then add it to `NAV` in `build.py` if it belongs in the sidebar. `related` slugs are validated at
build time; breadcrumbs only link to pages that exist.

### Markdown subset

Headings (`##`–`####`, auto-anchored), paragraphs, ordered/unordered lists, fenced code blocks with
language label and copy button, tables (escape a literal pipe as `\|`), blockquotes, `---` rules,
raw HTML blocks (a line starting with `<div`, `<section`, … passes through until a blank line), and
inline `**bold**`, `*italic*`, `` `code` ``, `[links](/path/)`.

Callouts — variants `note`, `tip`, `warn`, `danger`:

```markdown
:::warn Optional title
Body.
:::
```

### FAQ schema

An `## FAQ` section whose `###` headings are questions is emitted as `FAQPage` JSON-LD. Keep answers
in the one or two paragraphs directly under each question.

## What the build generates

| File | Purpose |
| --- | --- |
| `CNAME` | Binds the custom domain on GitHub Pages |
| `.nojekyll` | Stops Jekyll silently dropping `_headers` and other `_`-prefixed files |
| `sitemap.xml` | Every URL with `lastmod` from each page's `updated` |
| `robots.txt` | Allow-all plus sitemap reference |
| `llms.txt` | Structured summary for AI crawlers, with the unaffiliated disclaimer |
| `search-index.json` | Client-side search index |
| `404.html` | From `content/_404.md`; GitHub Pages serves it on unknown paths |
| `_headers` | Netlify / Cloudflare Pages only — **ignored by GitHub Pages** |
| `.htaccess` | Apache only — **ignored by GitHub Pages** |

Per page: canonical, Open Graph, Twitter card, and `TechArticle` + `BreadcrumbList` JSON-LD (plus
`FAQPage` where applicable).

## One-time GitHub Pages setup

1. Push this repo to GitHub.
2. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
3. **Settings → Pages → Custom domain:** `bugswiki.com`, then tick **Enforce HTTPS** once the
   certificate is issued (can take up to an hour).
4. DNS for `bugswiki.com` — the domain's nameservers are at **Aliyun**, not the host:

   | Type | Name | Value |
   | --- | --- | --- |
   | A | `@` | `185.199.108.153` |
   | A | `@` | `185.199.109.153` |
   | A | `@` | `185.199.110.153` |
   | A | `@` | `185.199.111.153` |
   | CNAME | `www` | `<user>.github.io` |

## Migration from t3codedocs.com

The old domain must keep 301-redirecting for **at least 6–12 months**. Google needs to see the
redirect repeatedly before it transfers ranking signals; removing it early discards the equity the
migration exists to preserve.

Upload [`migration/OLD-DOMAIN-htaccess.txt`](migration/OLD-DOMAIN-htaccess.txt) as `.htaccess` into
`public_html/` on the old Hostinger site. Paths map 1:1, so every ranking URL lands on its exact
counterpart rather than the homepage.

Then in Search Console: add `bugswiki.com` as a property, verify it, submit the new sitemap, and use
**Settings → Change of address** on the old property to declare the move formally.

## Editorial rules

Not affiliated with OpenAI, Anthropic, Cursor, Ping Labs or t3.gg. The banner, footer and `llms.txt`
all say so. Keep it that way — the site's only real asset is being trusted.

- Every factual claim traces to an upstream issue, release changelog, or official doc. If it can't
  be traced, it doesn't go in.
- Many documented bugs are **open and unfixed**. Say so plainly, link the issue, and list what
  people have already tried that doesn't work. That honesty is why these pages rank.
- Never invent a release, version number, or fix.
- Each page carries an `updated` date shown as "last reviewed". Bump it when you re-verify, not when
  you fix a typo.
- Don't rehost vendor binaries. Link to official sources; a stale mirror creates the version-skew
  bugs this site documents.
- These tools ship fast, so version-specific detail rots. Prefer describing behaviour, and tell
  readers to check `--help` on their build.

## Content map

| Cluster | Primary intent |
| --- | --- |
| Codex errors | `codex app-server manifest entry is missing`, `process is not available`, sandbox, 429 |
| Codex download | `codex download not microsoft store`, install failures |
| Codex app-server | protocol, SDKs, vs MCP/ACP |
| T3 Code docs | install, quickstart, worktrees, remote access, mobile |
| Compare | `t3 code vs …`, alternatives |
| News | changelog digest |
