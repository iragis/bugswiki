---
slug: troubleshooting/claude-code-stuck
title: Fix Claude Code Stuck on Thinking, Compacting or Connectivity
h1: Claude Code is stuck
crumb: Stuck / hanging
description: Which word Claude Code freezes on tells you the cause. Connectivity is a proxy bug with a fix, thinking is a stalled stream, compacting is something else again.
keywords: claude code stuck, claude code stuck on compacting, claude code stuck on checking connectivity, claude code stuck thinking, claude code hanging freezing
updated: 2026-08-07
related: troubleshooting/claude-code-unable-to-connect-to-api, troubleshooting/claude-code-api-errors, providers/claude-code, troubleshooting
---

Claude Code freezing looks like one problem. It isn't — **the word it's stuck on identifies the
cause**, and the three common ones have nothing in common.

| Stuck on | Cause | Fixable by you? |
| --- | --- | --- |
| `Checking connectivity…` | Proxy-unaware startup check | ✅ **Yes — update** |
| `Thinking` / `Almost done thinking` | Stalled response stream | ⚠️ Partly |
| `Compacting conversation` | Compaction rejects thinking blocks | ⚠️ Workaround only |
| Loading models, reading files | Usually the same stream stall | ⚠️ Partly |

## Stuck on "Checking connectivity"

**This one has a real fix.** If Claude Code hangs at startup before you can type anything —
[#15615](https://github.com/anthropics/claude-code/issues/15615) on macOS,
[#25888](https://github.com/anthropics/claude-code/issues/25888) on a fresh CLI install — the
startup connectivity check was **not proxy-aware**. It used a different transport from the one API
requests use, so behind an HTTPS proxy it hung forever while everything else would have worked.

That has since been fixed to use the same proxy-aware transport as API requests. So:

```bash
npm i -g @anthropic-ai/claude-code@latest
claude --version
```

If you're behind a corporate proxy and still stuck after updating, the certificate path is the next
suspect — Claude Code is compiled with Bun, so `NODE_EXTRA_CA_CERTS` is often ignored.
[Full proxy and certificate guide →](/troubleshooting/claude-code-unable-to-connect-to-api/)

## Stuck on "Thinking" for minutes

[#26224](https://github.com/anthropics/claude-code/issues/26224) documents sessions hanging **5–20
minutes or more** on ordinary prompts.

The reporter did the diagnostic work that makes this identifiable:

> Token usage does not go up during this time, and packet inspection shows it hanging waiting for SSE
> events from Anthropic.

Both halves matter:

- **Flat token usage** means the model isn't working. It isn't a hard problem taking a long time —
  nothing is happening.
- **Waiting on SSE events** means the response stream opened and then went silent. The client is
  holding a connection that will never deliver.

### How to tell this apart from a slow prompt

Watch the token counter. If it climbs, the model is working and you're just impatient. If it's frozen
while the spinner turns, the stream has stalled.

### What actually helps

**Interrupt and resend.** `Esc` or `Ctrl-C`, then send again. A stalled stream will not recover on its
own, and waiting costs you the difference.

**Keep sessions shorter.** `/clear` between unrelated tasks. Long sessions correlate with stalls,
which is the same pattern behind the
[ECONNRESET connection-pool reports](/troubleshooting/claude-code-unable-to-connect-to-api/).

**Update.** Stream handling changes between builds.

```bash
npm i -g @anthropic-ai/claude-code@latest
```

**Check status before debugging your own setup.** A stalled stream can be upstream capacity rather
than anything local — see [529 overloaded](/troubleshooting/claude-code-api-errors/) and
[status.anthropic.com](https://status.anthropic.com).

## Stuck on "Compacting conversation"

Compaction summarises an over-long conversation so the session can continue. When it fails, the
session can't move forward.

[#13086](https://github.com/anthropics/claude-code/issues/13086) reports the specific failure:

```text
Cannot modify thinking blocks during message compaction
```

The constraint behind it is that `thinking` and `redacted_thinking` blocks in the latest assistant
message **must remain exactly as they were in the original response**. Compaction tries to rewrite
history, hits those immutable blocks, and fails.
[#15213](https://github.com/anthropics/claude-code/issues/15213) reports `/compact` failing to
compact at all.

**What to do:** don't fight it. Start a fresh session and carry over only what matters.

```bash
/clear
```

Then paste a short summary of the state you need. That is faster and more reliable than repeatedly
retrying a compaction that will keep hitting the same immutable blocks.

:::tip Compact before you're forced to
Compaction fails more often when it's triggered automatically at a hard context limit than when you
run `/compact` early by choice. If a session is getting long and still going well, compacting at a
natural break point is cheaper than having it fail mid-task.
:::

## Stuck in VS Code specifically

If the CLI works and only the extension hangs, the fault is in the integration rather than Claude
Code itself. Reload the window, and confirm the CLI works standalone in a terminal:

```bash
claude --version
claude
```

That one check separates "Claude Code is broken" from "the extension is broken", and they get fixed
in different places.

## General recovery order

```bash
# 1. is anything actually happening? watch the token counter, then interrupt
#    Esc or Ctrl-C

# 2. update — stream and connectivity handling change between builds
npm i -g @anthropic-ai/claude-code@latest
claude --version

# 3. start clean rather than resuming a stalled session
claude
```

```bash
# 4. confirm the API is reachable at all
curl -sS -o /dev/null -w "%{http_code}\n" https://api.anthropic.com/v1/messages
```

A `405` there is success — you reached Anthropic. If that works while Claude Code hangs, the problem
is in the client, not your network.
[Full connection diagnostic →](/troubleshooting/claude-code-unable-to-connect-to-api/)

## FAQ

### Why is Claude Code stuck on "Checking connectivity"?

The startup connectivity check wasn't proxy-aware and used a different transport from API requests, so
it hung indefinitely behind an HTTPS proxy. This has been fixed — update with
`npm i -g @anthropic-ai/claude-code@latest`.

### Why does Claude Code hang on "Thinking" for 10 minutes?

The response stream stalled. The tell is that token usage stays flat while the spinner turns, and
packet inspection shows the client waiting on SSE events that never arrive. A stalled stream won't
recover, so interrupt and resend rather than waiting.

### How do I fix Claude Code stuck on compacting?

Compaction can fail because `thinking` blocks in the latest assistant message cannot be modified.
Rather than retrying, run `/clear` and start a fresh session with a short summary of the state you
need to keep.

### Is Claude Code stuck or just slow?

Watch the token counter. If it's increasing, the model is working. If it's frozen while the spinner
animates, the stream has stalled and waiting won't help.

### Claude Code hangs in VS Code but works in the terminal — why?

That points at the extension's integration rather than Claude Code itself. Reload the VS Code window;
if the terminal CLI works standalone, report it against the extension.
