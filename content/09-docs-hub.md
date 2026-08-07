---
slug: docs
title: T3 Code Documentation — Complete Guide Index
h1: T3 Code documentation
crumb: Docs
description: Every T3 Code guide in one place — installation, quickstart, runtime modes, worktrees, remote access, the CLI reference and architecture.
keywords: t3 code documentation, t3code docs, t3 code docs, t3 code guide, t3 code manual, t3 code reference
updated: 2026-07-27
related: docs/quickstart, docs/install, docs/remote-access, docs/architecture
---

The full guide index. If you're new, [start with the quickstart](/docs/quickstart/) — everything else
makes more sense once you have a thread running.

## Getting started

- [**Quickstart**](/docs/quickstart/) — provider setup, `npx t3`, first thread, in about two minutes
- [**Installation**](/docs/install/) — every method compared, and what to install first
  - [npx t3](/docs/install/npx/) — zero install, and the route for servers
  - [Windows](/docs/install/windows/) — winget, the `.exe`, and the PATH gotcha
  - [macOS](/docs/install/macos/) — Homebrew cask, Apple Silicon, Gatekeeper
  - [Linux](/docs/install/linux/) — AUR, AppImage, systemd
- [**FAQ**](/faq/) — cost, requirements, privacy, and what it isn't

## Guides

- [**Runtime modes**](/docs/runtime-modes/) — Full Access vs Supervised, and what the boundary
  actually is
- [**Worktrees, diffs and pull requests**](/docs/worktrees-and-git/) — the git plumbing that makes
  parallel agents work
- [**Remote access**](/docs/remote-access/) — `t3 serve`, Tailscale, SSH tunnels, pairing tokens
- [**Phone and tablet access**](/docs/mobile/) — no native app, but the browser route works
- [**Updates and nightly builds**](/docs/updates/) — whether to ride nightly or pin a version

## Reference

- [**CLI reference**](/docs/cli/) — `t3`, `t3 serve`, `t3 auth`, `t3 project`, dev commands
- [**Configuration and ports**](/docs/configuration/) — 3773, 9234, binding, dev instances
- [**Architecture**](/docs/architecture/) — WebSocket to Node server to provider CLI, and how to
  debug by layer

## Providers

- [**All providers**](/providers/) — the four supported agents, compared
- [Codex](/providers/codex/) · [Claude Code](/providers/claude-code/) ·
  [Cursor](/providers/cursor/) · [OpenCode](/providers/opencode/)
- [Gemini, Ollama and others](/providers/gemini/) — what's supported and what isn't

## Troubleshooting

- [**All fixes**](/troubleshooting/) — indexed by error message, with a layer-by-layer diagnostic
- The four most common: [initialize timeout](/troubleshooting/timed-out-waiting-for-initialize/),
  [`'codex' not found`](/troubleshooting/codex-not-found/),
  [port 3773 in use](/troubleshooting/port-3773-in-use/),
  [app-server won't start](/troubleshooting/failed-to-start-codex-app-server/)

## Comparisons

- [**T3 Code alternatives**](/compare/) — where it sits among agent GUIs, orchestrators and editors
- vs [the Codex app](/compare/t3-code-vs-codex-app/) ·
  [Claude Code CLI](/compare/t3-code-vs-claude-code/) ·
  [Conductor](/compare/t3-code-vs-conductor/) · [Cursor](/compare/t3-code-vs-cursor/) ·
  [Vibe Kanban](/compare/t3-code-vs-vibe-kanban/)

## Keeping current

- [**News and changelog digest**](/news/) — what changed in recent builds, in English

---

## A note on scope

This is a community reference, not the official documentation. It exists because T3 Code moves fast —
nightly builds most days — and there's value in a stable place for the practical details: exact
commands per platform, what actually happens on a remote box, and the error messages that send people
to GitHub issues.

Every page records when it was last checked against the
[repository](https://github.com/pingdotgg/t3code). For anything canonical, use the
[official docs](https://pingdotgg-t3code.mintlify.app/introduction), the
[repository](https://github.com/pingdotgg/t3code), or the
[Discord](https://discord.gg/jn4EGJjrvv).

## FAQ

### Where is the official T3 Code documentation?

The official docs are hosted at pingdotgg-t3code.mintlify.app, with additional markdown files in the
`docs` directory of the pingdotgg/t3code GitHub repository. This site is an independent community
reference.

### Is there a T3 Code manual or handbook?

There's no printed manual. The official documentation plus the repository's docs directory are the
canonical sources; this site organises the practical material by task and by error message.

### How do I search the T3 Code docs?

Use the search box at the top of any page on this site, or press `/` to focus it. It searches page
titles, descriptions and content across all guides.
