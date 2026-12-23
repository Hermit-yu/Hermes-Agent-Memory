---
title: Hermes Docs — Developer Guide
created: 2026-12-10
updated: 2026-12-13
type: summary
tags: [hermes, docs]
sources: [raw/docs/]
confidence: high
---

# Developer Guide（65 篇）

> 官方文档 Developer Guide 分区全量索引。原始全文见 `raw/docs/`，来源链接逐条可追溯。

← 返回 [[hermes-docs-overview]]

- **[ACP Internals](https://hermesagent.com/docs/developer-guide/acp-internals)** — How the ACP adapter works: lifecycle, sessions, event bridge, approvals, and tool rendering
- **[Adding Providers](https://hermesagent.com/docs/developer-guide/adding-providers)** — How to add a new inference provider to Hermes Agent — auth, runtime resolution, CLI flows, adapters, tests, and docs
- **[Adding Tools](https://hermesagent.com/docs/developer-guide/adding-tools)** — How to add a new tool to Hermes Agent — schemas, handlers, registration, and toolsets
- **[Adding a Platform Adapter](https://hermesagent.com/docs/developer-guide/adding-platform-adapters)** — This guide covers adding a new messaging platform to the Hermes gateway. A platform adapter connects Hermes to an external messaging service (Telegram, Discord, WeCom, etc.) so users can interact with
- **[Agent Loop Internals](https://hermesagent.com/docs/developer-guide/agent-loop)** — Detailed walkthrough of AIAgent execution, API modes, tools, callbacks, and fallback behavior
- **[Architecture](https://hermesagent.com/docs/developer-guide/architecture)** — Hermes Agent internals — major subsystems, execution paths, data flow, and where to read next
- **[Background completion backlogs](https://hermesagent.com/docs/developer-guide/completion-backlog-delivery)** — Interactive surfaces coalesce consecutive background-process completions that are already ready for one conversation into a single notification turn. This does not
- **[Billing Lifecycle (TUI)](https://hermesagent.com/docs/developer-guide/billing-lifecycle)** — Map from every billing/subscription state and typed refusal to the exact TUI copy and recovery action
- **[Browser CDP Supervisor](https://hermesagent.com/docs/developer-guide/browser-supervisor)** — How Hermes detects and responds to native JS dialogs and interacts with cross-origin iframes via a persistent CDP connection.
- **[Browser Provider Plugins](https://hermesagent.com/docs/developer-guide/browser-provider-plugin)** — How to build a cloud browser backend plugin for Hermes Agent
- **[Browser Vault Plugins](https://hermesagent.com/docs/developer-guide/browser-vault-plugin)** — Add a password manager to browser_vault with ctx.register_login_backend, and the isolation rules it runs under
- **[CLI Internals](https://hermesagent.com/docs/developer-guide/cli-internals)** — How hermes_cli is shaped: slash dispatch, config loaders, the skin engine, the transactional update pipeline, and process-identity rules
- **[Chronos Managed-Cron Contract](https://hermesagent.com/docs/developer-guide/chronos-managed-cron-contract)** — Agent ↔ NAS wire contract for the Chronos cron provider
- **[Classic gateway client](https://hermesagent.com/docs/developer-guide/gateway-classic-cli)** — How hermes chat / --cli attach to the gateway authority
- **[Codebase Ownership Map](https://hermesagent.com/docs/developer-guide/codebase-ownership)** — Which directories belong to which subsystem, and where the right docs entry point lives for each
- **[Config Backend Seam](https://hermesagent.com/docs/developer-guide/config-backend)** — Where an agent's user config.yaml is read and written: the ConfigBackend seam, the file and remote backends, and the CI lints that keep every caller on it
- **[Context Compression and Caching](https://hermesagent.com/docs/developer-guide/context-compression-and-caching)** — Hermes Agent uses a dual compression system and Anthropic prompt caching to manage context window usage efficiently across long conversations.
- **[Context Engine Plugins](https://hermesagent.com/docs/developer-guide/context-engine-plugin)** — How to build a context engine plugin that replaces the built-in ContextCompressor
- **[Contributing](https://hermesagent.com/docs/developer-guide/contributing)** — How to contribute to Hermes Agent — dev setup, code style, PR process
- **[Creating Skills](https://hermesagent.com/docs/developer-guide/creating-skills)** — How to create skills for Hermes Agent — SKILL.md format, guidelines, and publishing
- **[Cron Internals](https://hermesagent.com/docs/developer-guide/cron-internals)** — How Hermes stores, schedules, edits, pauses, skill-loads, and delivers cron jobs
- **[Delegation Provider Plugins](https://hermesagent.com/docs/developer-guide/delegation-provider-plugin)** — A delegation provider decides **how each `delegate_task` task becomes a child run**: which model, provider, endpoint and reasoning effort the subagent uses, or which Hermes agent it runs as. It can
- **[Desktop Plugin SDK (@hermes/plugin-sdk)](https://hermesagent.com/docs/developer-guide/desktop-plugin-sdk)** — Extend the native Hermes Desktop app — panes, pages, sidebar nav, status bar, palette commands, keybinds, themes, and a scoped backend namespace, with one import and no build step.
- **[Egress proxy internals](https://hermesagent.com/docs/developer-guide/egress-internals)** — How the iron-proxy egress firewall integrates with Hermes — module layout, lifecycle, security invariants, and extension points
- **[Extending the CLI](https://hermesagent.com/docs/developer-guide/extending-the-cli)** — Build wrapper CLIs that extend the Hermes TUI with custom widgets, keybindings, and layout changes
- **[Gateway Internals](https://hermesagent.com/docs/developer-guide/gateway-internals)** — How the messaging gateway boots, authorizes users, routes sessions, and delivers messages
- **[Gateway Monitoring](https://hermesagent.com/docs/developer-guide/gateway-monitoring)** — Health export, structured diagnostics, fleet queries and how to extend the monitoring plane
- **[Gateway Session Lifecycle](https://hermesagent.com/docs/developer-guide/gateway-session-lifecycle)** — SessionSource, SessionEntry, SessionStore, session-key rules and multi-user isolation in the gateway
- **[Gateway command parity](https://hermesagent.com/docs/developer-guide/gateway-command-parity)** — What each local client does with every slash command on the shared gateway
- **[Gateway local sessions](https://hermesagent.com/docs/developer-guide/gateway-local-sessions)** — Local CLI/TUI sessions as canonical gateway admissions
- **[Gateway over SSH: client contract](https://hermesagent.com/docs/developer-guide/gateway-ssh-clients)** — How an SSH-tunnel client (Desktop or mobile SSH mode) reaches the gateway with hermes gateway attach and hermes gateway tickets
- **[Hosted rooms across local agent owners](https://hermesagent.com/docs/developer-guide/hosted-profile-owners)** — Hosted room execution uses the canonical session authority. Each agent runs its own ordinary gateway process and owns only its own state database. The source
- **[Image Generation Provider Plugins](https://hermesagent.com/docs/developer-guide/image-gen-provider-plugin)** — How to build an image-generation backend plugin for Hermes Agent
- **[Memory Provider Plugins](https://hermesagent.com/docs/developer-guide/memory-provider-plugin)** — How to build a memory provider plugin for Hermes Agent
- **[Micro-compaction](https://hermesagent.com/docs/developer-guide/micro-compaction)** — How micro-compaction amortizes context compression cost: triggers, tail sizing, the cached-prefix trade-off
- **[Middleware](https://hermesagent.com/docs/developer-guide/middleware)** — Behavior-changing plugin middleware for LLM and tool calls: contract, execution order, examples
- **[Model Provider Plugins](https://hermesagent.com/docs/developer-guide/model-provider-plugin)** — How to build a model provider (inference backend) plugin for Hermes Agent
- **[Multiplexing Gateway Internals](https://hermesagent.com/docs/developer-guide/multiplexing-gateway)** — Design of the one-gateway-for-all-agents mode: scope composition, secret scope, inbound routing, persistence
- **[Observer Hooks](https://hermesagent.com/docs/developer-guide/observer-hooks)** — Read-only telemetry contract for plugins: event families, correlation IDs, payload safety
- **[PM audit remediation status](https://hermesagent.com/docs/developer-guide/pm-audit-status)** — This is a historical audit record, not a current-head release status page. Counts and native receipts below apply only to the revisions they name.
- **[Plugin LLM Access](https://hermesagent.com/docs/developer-guide/plugin-llm-access)** — Run any LLM call from inside a plugin via ctx.llm — chat or structured, sync or async. Host-owned auth, fail-closed trust gate, optional JSON Schema validation.
- **[Programmatic Integration](https://hermesagent.com/docs/developer-guide/programmatic-integration)** — Three protocols for driving hermes-agent from external programs: ACP, the TUI gateway JSON-RPC, and the OpenAI-compatible HTTP API
- **[Prompt Assembly](https://hermesagent.com/docs/developer-guide/prompt-assembly)** — How Hermes builds the system prompt, preserves cache stability, and injects ephemeral layers
- **[Provider Runtime Resolution](https://hermesagent.com/docs/developer-guide/provider-runtime)** — How Hermes resolves providers, credentials, API modes, and auxiliary models at runtime
- **[Public Subagent Lifecycle API](https://hermesagent.com/docs/developer-guide/subagent-lifecycle-api)** — Plugins can launch and supervise fresh Hermes child sessions without importing `agent.subagents.spawn`, gateway internals, TUI state, or `AIAgent` fields.
- **[Relay Shared Metrics](https://hermesagent.com/docs/developer-guide/relay-shared-metrics)** — NeMo Relay shared metrics: what is exported, consent and retention, staging validation
- **[Relay ↔ Connector Contract](https://hermesagent.com/docs/developer-guide/relay-connector-contract)** — Wire contract between the Hermes gateway relay adapter and external connectors (experimental)
- **[Secret Source Plugins](https://hermesagent.com/docs/developer-guide/secret-source-plugin)** — How to build a secret-manager backend plugin for Hermes Agent
- **[Session Storage](https://hermesagent.com/docs/developer-guide/session-storage)** — Hermes Agent uses a SQLite database (`~/.hermes/state.db`) to persist session metadata, full message history, and model configuration across CLI and gateway
- **[Shared bundle builds](https://hermesagent.com/docs/developer-guide/shared-bundle-builds)** — Hermes separates dependency preparation, product builds, and distribution packaging. The compiler and agent-assembly interfaces live in
- **[Source update completion ownership](https://hermesagent.com/docs/developer-guide/source-update-completion)** — The command process owns admission, the update lock and output lifetime, pre-update inventory, all-agent snapshots, gateway pause, Git selection/stash/restore and
- **[Stable release admission and promotion](https://hermesagent.com/docs/developer-guide/stable-releases)** — `Stable Release` is the release gate. A successful builder alone is not a stable release. Stable releases use attempt refs as locks and final tags as
- **[State DB Recovery](https://hermesagent.com/docs/developer-guide/state-db-recovery)** — How Hermes recovers state.db when the FTS index or the file itself is corrupt
- **[Streaming TTS Internals](https://hermesagent.com/docs/developer-guide/streaming-tts)** — Sentence chunker, streaming provider ABC, capability matrix and how to add a streaming TTS provider
- **[TUI & Desktop from Worktrees](https://hermesagent.com/docs/developer-guide/worktree-ui-dev)** — Run the Ink TUI and Electron desktop app from a git worktree without a full pnpm install per checkout
- **[Terminal Environment Provider Plugins](https://hermesagent.com/docs/developer-guide/terminal-environment-plugin)** — Hermes runs shell commands through a pluggable set of **terminal backends**. The built-in backends (local, Docker, Modal, Daytona, Vercel Sandbox, SSH)
- **[Tools Runtime](https://hermesagent.com/docs/developer-guide/tools-runtime)** — Runtime behavior of the tool registry, toolsets, dispatch, and terminal environments
- **[Trajectory Format](https://hermesagent.com/docs/developer-guide/trajectory-format)** — Hermes Agent saves conversation trajectories in ShareGPT-compatible JSONL format for use as training data, debugging artifacts, and reinforcement learning datasets.
- **[Video Generation Provider Plugins](https://hermesagent.com/docs/developer-guide/video-gen-provider-plugin)** — How to build a video-generation backend plugin for Hermes Agent
- **[Web Search Provider Plugins](https://hermesagent.com/docs/developer-guide/web-search-provider-plugin)** — How to build a web-search/extract/crawl backend plugin for Hermes Agent
- **[macOS bundle updates](https://hermesagent.com/docs/developer-guide/macos-bundle-updates)** — Tagged macOS bundles use `electron-updater`. The bundled and Light stamps name that owner. Stable and canary are separate application identities; each

## plugins

- **[Application declarations](https://hermesagent.com/docs/developer-guide/plugins/application-declarations)** — A plugin whose MCP server fronts a desktop application declares which application that is and what the server needs of it. The core evaluates the declaration on the host and gates the server's tools, 
- **[Build a Hermes Plugin](https://hermesagent.com/docs/developer-guide/plugins/index)** — This guide walks through building a complete Hermes plugin from scratch. By the end you'll have a working plugin with multiple tools, lifecycle hooks, shipped data files, and a bundled skill — everyth
- **[Public plugin API](https://hermesagent.com/docs/developer-guide/plugins/public-api)** — The Hermes modules and names a plugin may import; hermes plugins validate warns on any other Hermes import
- **[Submitting to the Plugin Catalog](https://hermesagent.com/docs/developer-guide/plugins/catalog-submission)** — The full admission guidelines for the Hermes plugin catalog: what to check before you submit, the rules every entry follows, and what reviewers look at

## 相关

- [[hermes-docs-reference]] — 同级分区索引
- [[hermes-docs-guides]] — 同级分区索引
- [[hermes-runtime]] — 本机 Hermes 运行时实测架构
