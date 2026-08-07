---
slug: codex/app-server/sdk
title: Codex SDKs — TypeScript, Python and Go
h1: Codex SDKs
crumb: SDKs
description: The official TypeScript and Python SDKs plus community Go packages — and the distinction that matters: wrapping the CLI versus speaking to the app-server.
keywords: codex app server sdk, codex python sdk, codex sdk pypi, codex typescript sdk, codex app server golang, openai codex sdk
updated: 2026-08-04
related: codex/app-server, codex/app-server/vs-mcp, providers/codex, docs/architecture
---

Two official SDKs, several community ones. The important distinction between them isn't language —
it's **whether they wrap the CLI or speak to the [app-server](/codex/app-server/) directly**, because
that decides what you can reach.

## Official SDKs

| | TypeScript | Python |
| --- | --- | --- |
| Package | `@openai/codex-sdk` | `openai-codex` |
| Install | `npm install @openai/codex-sdk` | `pip install openai-codex` |
| Minimum | Node.js 18+ | Python 3.10+ |
| Notes | Server-side only | Bundles a pinned Codex CLI runtime |

```bash
npm install @openai/codex-sdk
pip install openai-codex
```

:::note Package naming trips people up
On PyPI the SDK is **`openai-codex`**. There is a separate `openai-codex-cli-bin` package that ships
the CLI binary, and various experimental packages have circulated under other names. If you're
following an older post, check the package name against the
[official SDK docs](https://learn.chatgpt.com/docs/codex-sdk) before installing.
:::

### What both SDKs give you

- Start new threads programmatically
- Continue a conversation on an existing thread
- Resume a previous thread by id
- Sandbox presets: read-only, workspace-write, full-access
- Per-turn filesystem access control

The TypeScript SDK additionally supports streaming, **structured output with Zod schemas**, thread
resumption and image attachments. It spawns the CLI and exchanges JSONL events over stdin/stdout.

### Python, minimal example

```python
from openai_codex import Codex, Sandbox

with Codex() as codex:
    thread = codex.thread_start(sandbox=Sandbox.workspace_write)
    result = thread.run("Make a plan to diagnose and fix CI failures")
    print(result.final_response)
```

Note the sandbox preset is set at thread start. Choose deliberately —
`Sandbox.full_access` on a CI runner with cloud credentials is the kind of decision worth making
consciously rather than by copy-paste. The same
[reasoning as runtime modes](/docs/runtime-modes/) applies.

## Community Go SDKs

No official Go SDK. Four community packages exist, and they differ in a way that matters more than
their APIs:

| Package | Transport | Reaches |
| --- | --- | --- |
| [`pmenglund/codex-sdk-go`](https://pkg.go.dev/github.com/pmenglund/codex-sdk-go) | Spawns `codex app-server`, JSON-RPC | Accounts, models, threads, turns, streaming; raw client via `(*Codex).Client()` |
| [`hishamkaram/codex-agent-sdk-go`](https://pkg.go.dev/github.com/hishamkaram/codex-agent-sdk-go) | Spawns app-server, JSON-RPC 2.0 over stdio | Typed API for threads, turns, streaming, approvals, MCP config |
| [`godeps/codex-sdk-go`](https://pkg.go.dev/github.com/godeps/codex-sdk-go) | Wraps the CLI, JSONL over stdin/stdout | CLI-level surface |
| [`fanwenlin/codex-go-sdk`](https://github.com/fanwenlin/codex-go-sdk) | Both modes | Bundles `codex-webtest` for browser testing |

:::warn Community, not supported
None of these are OpenAI packages. They track a fast-moving API on volunteer time. Check recent commit
activity before depending on one, and pin your version.
:::

## The distinction that actually matters

**CLI wrappers** spawn `codex` and parse its output. Simple, but limited to what the CLI exposes.

**App-server clients** speak JSON-RPC directly and reach APIs the CLI never surfaces — model listing,
thread enumeration, plugin management, per-item streaming, the approval flow.

If you've hit a wall with a CLI wrapper because you couldn't enumerate threads or handle approvals
properly, that's the ceiling you found. Moving to an app-server client removes it.

## Which should you use?

| Situation | Choice |
| --- | --- |
| Node or Python, automating something | Official SDK |
| Need structured output against a schema | TypeScript SDK, with Zod |
| CI pipeline | Official SDK |
| Go, and CLI-level control is enough | `godeps/codex-sdk-go` |
| Go, and you need threads/approvals/models | `pmenglund` or `hishamkaram` |
| Building an interactive GUI | [App-server directly](/codex/app-server/) |
| Another language entirely | App-server directly — it's JSON-RPC over stdio, any language can do it |

**Default to an official SDK.** They're maintained by the people who ship Codex, and version skew with
the CLI is [a real and recurring source of
breakage](/troubleshooting/timed-out-waiting-for-initialize/). An official SDK that pins its runtime
removes an entire class of that.

## Rolling your own

The protocol is JSON-RPC 2.0 over stdio. Any language that can spawn a process and read lines can be a
client. Two things save real time:

```bash
# generate types matching your exact Codex version
codex app-server generate-ts --out DIR
codex app-server generate-json-schema --out DIR
```

Do not hand-write these. The schema changes between releases, and generated artifacts are the only
way to keep a client honest about which version it targets.

Also remember the wire quirk: **the `"jsonrpc": "2.0"` field is omitted**, which breaks strict
JSON-RPC libraries. [Protocol details →](/codex/app-server/)

## FAQ

### Is there an official Codex Python SDK?

Yes. Install it with `pip install openai-codex`. It requires Python 3.10 or newer and bundles a pinned
Codex CLI runtime dependency.

### What is the Codex SDK package on npm?

`@openai/codex-sdk`, installed with `npm install @openai/codex-sdk`. It requires Node.js 18+ and is
server-side only.

### Is there a Go SDK for the Codex app server?

Not an official one. Several community packages exist, including `pmenglund/codex-sdk-go` and
`hishamkaram/codex-agent-sdk-go`, which spawn the app-server and speak JSON-RPC directly. Check their
activity before depending on one.

### What's the difference between a CLI wrapper and an app-server client?

A CLI wrapper spawns `codex` and parses its output, limited to what the CLI exposes. An app-server
client speaks JSON-RPC directly and can reach model listing, thread enumeration, plugin management and
the approval flow.

### Can I write a Codex client in a language with no SDK?

Yes. The app-server is JSON-RPC 2.0 over stdio, so any language that can spawn a process and read
lines works. Generate types for your target version with `codex app-server generate-json-schema`.
