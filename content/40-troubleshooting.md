---
slug: troubleshooting
title: AI Coding Tool Errors — Full Troubleshooting Index
h1: Error index
crumb: Troubleshooting
description: Every error documented here, indexed by the message you actually see — Codex, Claude Code and T3 Code, each traced to its upstream issue.
keywords: codex error, claude code error, t3 code error, ai coding tool troubleshooting, coding agent errors
updated: 2026-08-07
related: troubleshooting/timed-out-waiting-for-initialize, troubleshooting/codex-not-found, troubleshooting/port-3773-in-use, docs/architecture
---

Before anything else, try these three. They resolve the majority of reported problems.

```bash
# 1. update your provider CLI — the single highest-yield fix
npm i -g @openai/codex@latest
codex --version

# 2. confirm the provider works on its own
codex login

# 3. make sure nothing else holds the port
lsof -ti:3773            # macOS / Linux
netstat -ano | findstr :3773   # Windows
```

If you're still stuck, find your symptom below.

## Error index

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Timed out waiting for initialize` | Outdated provider CLI | [Fix →](/troubleshooting/timed-out-waiting-for-initialize/) |
| `'codex' not found` but it works in your shell | PATH not inherited | [Fix →](/troubleshooting/codex-not-found/) |
| `EADDRINUSE` / server won't start | Port 3773 or 9234 taken | [Fix →](/troubleshooting/port-3773-in-use/) |
| `failed to start codex app-server` | Spawn or path failure, often Windows | [Fix →](/troubleshooting/failed-to-start-codex-app-server/) |
| `manifest entry is missing required path` | Stale native-messaging manifest after an update | [Fix →](/troubleshooting/codex-manifest-entry-missing/) |
| `Codex process is not available` | App-server launched, then crashed | [Fix →](/troubleshooting/codex-process-not-available/) |
| `Couldn't set up admin/non-admin sandbox` | Windows sandbox ACL failure | [Fix →](/troubleshooting/codex-couldnt-set-up-sandbox/) |
| `exceeded retry limit, last status: 429` | Quota, auth or provider — read the status code | [Fix →](/troubleshooting/codex-429-exceeded-retry-limit/) |
| `Unable to connect to API (ECONNRESET)` | Claude Code: proxy, or an open client bug | [Fix →](/troubleshooting/claude-code-unable-to-connect-to-api/) |
| Bash tool `exit code 1` with no output | Claude Code: shell resolution, often Windows | [Fix →](/troubleshooting/claude-code-exit-codes/) |
| Stuck on `Checking connectivity` / `Thinking` | Claude Code: proxy bug, or a stalled stream | [Fix →](/troubleshooting/claude-code-stuck/) |
| `Stop hook error: JSON validation failed` | Claude Code: Stop validates strictly | [Fix →](/troubleshooting/claude-code-hook-errors/) |
| `API Error 529 Overloaded` | Anthropic capacity, not your quota | [Fix →](/troubleshooting/claude-code-api-errors/) |
| Provider update loops forever | npm permissions or stale lock | [Fix →](/troubleshooting/update-failing/) |
| `Missing key at ["thread"]["sessionId"]` | Remote adapter mismatch | [Fix →](/troubleshooting/remote-session-id-missing/) |
| Can't add a project on a remote server | Known GUI limitation | Use `t3 project` on the server — [details](/docs/remote-access/) |

## Diagnose by layer

Almost every failure belongs to one layer, and knowing which one narrows the fix immediately:

```text
Browser  ──ws──►  Node server  ──JSON-RPC──►  Provider CLI  ──https──►  Model
   1                   2                          3                       4
```

| What you see | Layer | Meaning |
| --- | --- | --- |
| Page loads, spinner forever | 1→2 | Server not reachable, or WebSocket blocked |
| Server won't start at all | 2 | Port conflict |
| Server fine, session won't start | 2→3 | Provider CLI missing, old, or unauthenticated |
| Session starts then dies mid-run | 3→4 | Auth expired, rate limit, quota |
| Rate limit / billing messages | 4 | Your provider account, not T3 Code |

[Architecture in full →](/docs/architecture/)

:::tip The terminal has the real error
Launch with `npx t3` from a terminal and keep it visible. Subprocess spawn failures print there. The
browser only shows a generic connection error — chasing that instead of the terminal output wastes a
lot of time.
:::

## Codex errors that aren't T3 Code errors

A large share of what people bring here originates in the **Codex CLI**, not in T3 Code — T3 Code just
[launches it as a subprocess](/docs/architecture/), so Codex's failures surface inside T3 Code's UI.

These are worth separating out, because the fix always belongs at the Codex layer and several of
them are open upstream bugs with no official fix yet:

| Error | What it means |
| --- | --- |
| [`failed to start codex app-server`](/troubleshooting/failed-to-start-codex-app-server/) | Never launched — path resolution, or Microsoft Store ACLs |
| [`manifest entry is missing required path`](/troubleshooting/codex-manifest-entry-missing/) | Stale native-messaging manifest left behind by a plugin update |
| [`Codex process is not available`](/troubleshooting/codex-process-not-available/) | Launched, then crashed — usually an unknown feature key |
| [`Couldn't set up the sandbox`](/troubleshooting/codex-couldnt-set-up-sandbox/) | Windows ACL/ownership failure — one variant corrupts your repo |
| [`exceeded retry limit, last status: 429`](/troubleshooting/codex-429-exceeded-retry-limit/) | The status code is the real error; 429, 401 and 503 differ |

The diagnostic that settles it: **run a plain `codex` session in a terminal.** If that fails too, it was
never a T3 Code problem.

## Claude Code errors

Same principle, different vendor. These originate in the Claude Code CLI:

| Error | What it means |
| --- | --- |
| [`Unable to connect to API`](/troubleshooting/claude-code-unable-to-connect-to-api/) | ECONNRESET, ECONNREFUSED and certificate failures — three unrelated causes |
| [Bash tool exit codes](/troubleshooting/claude-code-exit-codes/) | 1, 126, 127, 137, 143 — and why 126 doesn't mean what it usually means |
| [Stuck / hanging](/troubleshooting/claude-code-stuck/) | The word it freezes on identifies the cause |
| [Hook errors](/troubleshooting/claude-code-hook-errors/) | Stop hooks validate strictly; other events don't |
| [API error codes](/troubleshooting/claude-code-api-errors/) | 429 is your quota, 529 is their capacity |

## Things that aren't bugs

- **The GUI can't add projects on a remote server.** Documented limitation. Use `t3 project` on the
  server machine.
- **Breaking changes between nightlies.** The project is explicitly very early stage and ships most
  days. [Pin a version](/docs/updates/) if you need stability.
- **Agent quality complaints.** How good the code is comes from Codex or Claude, not from T3 Code.
  T3 Code is the interface.
- **Rate limits.** Your provider account. Agentic runs consume far more tokens than chat.

## Escalating

If none of this helps:

1. Search [existing issues](https://github.com/pingdotgg/t3code/issues) — this project moves fast and
   your problem is often already fixed on a newer build
2. Ask in [Discord](https://discord.gg/jn4EGJjrvv), where breakage surfaces first
3. Open an issue with your **T3 Code version, provider CLI version, OS, and the terminal output** —
   without those four, the answer will just be "update your CLI"

## FAQ

### Why is T3 Code not working?

The most common causes are an outdated provider CLI, a provider binary that isn't on the PATH T3 Code
inherited, or another process holding port 3773. Update the CLI first — it resolves the largest share
of reported problems.

### Where are T3 Code's error logs?

The most useful output goes to the terminal where you launched `npx t3`. Subprocess spawn failures
appear there, while the browser typically shows only a generic connection error.

### Is T3 Code stable enough to rely on?

It's usable for daily development, but the project describes itself as very early stage with expected
bugs and breaking changes, and ships nightly builds. Pin a version if you need reproducibility.

### Should I report a T3 Code bug or a provider bug?

Check whether the provider CLI works on its own first. If `codex --version` or a plain `codex` session
fails, it's a provider problem. If the CLI works standalone but fails through T3 Code, report it to
T3 Code with both version numbers.
