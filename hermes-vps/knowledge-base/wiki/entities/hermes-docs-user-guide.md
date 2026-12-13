---
title: Hermes Docs — User Guide
created: 2026-12-10
updated: 2026-12-13
type: summary
tags: [hermes, docs]
sources: [raw/docs/]
confidence: high
---

# User Guide（126 篇）

> 用户指南全量索引。原始全文见 `raw/docs/`，来源逐条可追溯。

← 返回 [[hermes-docs-overview]]


## 核心（25）

- **[Agent Distributions: Share a Whole Agent](https://hermesagent.com/docs/user-guide/profile-distributions)** — An **agent distribution** packages a complete Hermes agent — personality, skills, cron jobs, MCP connections, config — as a git repository. Anyone with access to the repo can install the who
- **[Agents](https://hermesagent.com/docs/user-guide/bot-mode)** — Turn your Hermes agents into a roster of named teammates — each with its own chat, role, model, memory, skills, and avatar. Agents run routines, share group chats, and message each other.
- **[Agents: Running Multiple Agents](https://hermesagent.com/docs/user-guide/profiles)** — Run multiple independent Hermes agents on the same machine — each with its own config, API keys, memory, sessions, skills, and gateway state. An agent is a separate Hermes home directory. Ea
- **[Backup & Transfer](https://hermesagent.com/docs/user-guide/backup-and-transfer)** — Back up your whole agent, or replace a Hermes Cloud agent with it, from Settings
- **[CLI Interface](https://hermesagent.com/docs/user-guide/cli)** — Master the Hermes Agent terminal interface — commands, keybindings, personalities, and more
- **[Checkpoints and /rollback](https://hermesagent.com/docs/user-guide/checkpoints-and-rollback)** — Filesystem safety nets for destructive operations using shadow git repos and automatic snapshots
- **[Configuring Models](https://hermesagent.com/docs/user-guide/configuring-models)** — Hermes uses two kinds of model slots: - **Main model** — what the agent thinks with. Every user message, every tool-call loop, every streamed response goes through this model.
- **[Connecting Desktop to Many Hermes Instances](https://hermesagent.com/docs/user-guide/multi-connection-desktop)** — Register every Hermes backend you own — the local runtime, remote machines on your LAN or VPS, SSH hosts, and Hermes Cloud instances — in one desktop app,
- **[Git Worktrees](https://hermesagent.com/docs/user-guide/git-worktrees)** — Run multiple Hermes agents safely on the same repository using git worktrees and isolated checkouts
- **[Hermes Agent Configuration](https://hermesagent.com/docs/user-guide/configuration)** — Configure Hermes Agent — config.yaml, providers, models, API keys, and more
- **[Hermes Desktop](https://hermesagent.com/docs/user-guide/desktop)** — The native Hermes desktop app and browser Webapp — chat with streaming tool output, side-by-side previews, a file browser, voice, cron, agents, skills, and settings on macOS, Windows, and Li
- **[Hermes Docker Setup](https://hermesagent.com/docs/user-guide/docker)** — Running Hermes Agent in Docker and using Docker as a terminal backend
- **[Import from Other Agents](https://hermesagent.com/docs/user-guide/import-from-other-agents)** — One-command import of an OpenClaw (~/.openclaw), Claude Code (~/.claude), OpenAI Codex CLI (~/.codex), Cursor (~/.cursor), Grok Bot or OpenBot setup into Hermes — instructions, rules, allowl
- **[Local Models](https://hermesagent.com/docs/user-guide/local-models)** — Run models entirely on your own machine — no account, no API key, nothing leaves your computer.
- **[Managed Scope](https://hermesagent.com/docs/user-guide/managed-scope)** — Administrator-pinned, user-immutable config and secrets via a system-level managed directory
- **[Remote Config](https://hermesagent.com/docs/user-guide/remote-config)** — Serve each agent's config from the config plane instead of config.yaml
- **[Running Many Gateways at Once](https://hermesagent.com/docs/user-guide/multi-profile-gateways)** — Operate multiple [agents](https://hermesagent.com/docs/user-guide/profiles) — each with its own bot tokens, sessions, and memory — as managed services on a single machine. This page
- **[Security](https://hermesagent.com/docs/user-guide/security)** — Security model, dangerous command approval, user authorization, container isolation, and production deployment best practices
- **[Session Storage Recovery](https://hermesagent.com/docs/user-guide/session-storage-recovery)** — What to do when Hermes says another process holds an old copy of the session database's write-ahead log, and what the files beside state.db are
- **[Sessions](https://hermesagent.com/docs/user-guide/sessions)** — Session persistence, resume, search, management, and per-platform session tracking
- **[Switching to a Source Install](https://hermesagent.com/docs/user-guide/switching-to-source)** — Run a separate source checkout without overwriting packaged files or losing track of user data
- **[TUI](https://hermesagent.com/docs/user-guide/tui)** — Launch the modern terminal UI for Hermes — mouse-friendly, rich overlays, and non-blocking input.
- **[Which File Does What?](https://hermesagent.com/docs/user-guide/which-file-does-what)** — SOUL.md vs USER.md vs MEMORY.md vs AGENTS.md — a one-page map of the agent's files, who writes each one, and when the agent actually sees them
- **[Windows (Native) Guide](https://hermesagent.com/docs/user-guide/windows-native)** — Run Hermes Agent natively on Windows 10 / 11 — install, feature matrix, UTF-8 console, Git Bash, gateway as a Scheduled Task, editor handling, PATH, uninstall, and common pitfalls
- **[Windows (WSL2) Guide](https://hermesagent.com/docs/user-guide/windows-wsl-quickstart)** — Run Hermes Agent on Windows via WSL2 — setup, filesystem access between Windows and Linux, networking, and common pitfalls

## Features（功能特性）（58）

- **[ACP Host Integration](https://hermesagent.com/docs/user-guide/features/acp)** — Use Hermes Agent inside ACP-compatible editors and collaboration platforms
- **[API Server](https://hermesagent.com/docs/user-guide/features/api-server)** — Expose hermes-agent as an OpenAI-compatible API for any frontend
- **[Agent Screen](https://hermesagent.com/docs/user-guide/features/bot-screen)** — On a headless Linux machine (a server, a cloud VM, Hermes Cloud) each agent gets its **own desktop**: an Xfce screen the agent's `computer_use` and headed
- **[Batch Processing](https://hermesagent.com/docs/user-guide/features/batch-processing)** — Generate agent trajectories at scale — parallel processing, checkpointing, and toolset distributions
- **[Browser Automation](https://hermesagent.com/docs/user-guide/features/browser)** — Drive a real browser with browser_exec — Hermes-launched Chromium, cloud browsers, Lightpanda, or your own Chrome via CDP — for web interaction, form filling, scraping, and more.
- **[Built-in Plugins](https://hermesagent.com/docs/user-guide/features/built-in-plugins)** — Plugins shipped with Hermes Agent that run automatically via lifecycle hooks — disk-cleanup and friends
- **[Code Execution](https://hermesagent.com/docs/user-guide/features/code-execution)** — Programmatic Python execution with RPC tool access — collapse multi-step workflows into a single turn
- **[Codex App-Server Runtime (optional)](https://hermesagent.com/docs/user-guide/features/codex-app-server-runtime)** — Hermes can optionally hand `openai/*`, `openai-codex/*` and [named custom provider](#named-custom-providers) turns to the [Codex CLI app-server](https://github.com/openai/codex) instead of r
- **[Computer Use](https://hermesagent.com/docs/user-guide/features/computer-use)** — Hermes Agent can drive your desktop — clicking, typing, scrolling, dragging — in the **background** on **macOS, Windows, and Linux**. Your
- **[Context Files](https://hermesagent.com/docs/user-guide/features/context-files)** — Project context files — .hermes.md, AGENTS.md, CLAUDE.md, global SOUL.md, and .cursorrules — automatically injected into every conversation
- **[Context References](https://hermesagent.com/docs/user-guide/features/context-references)** — Inline @-syntax for attaching files, folders, git diffs, and URLs directly into your messages
- **[Credential Pools](https://hermesagent.com/docs/user-guide/features/credential-pools)** — Pool multiple API keys or OAuth tokens per provider for automatic rotation and rate limit recovery.
- **[Curator](https://hermesagent.com/docs/user-guide/features/curator)** — Background maintenance for agent-created skills — usage tracking, staleness, archival, and LLM-driven review
- **[Deliverable Mode (Artifacts in Chat)](https://hermesagent.com/docs/user-guide/features/deliverable-mode)** — How the agent ships generated charts, PDFs, spreadsheets, and other files as native attachments in messaging platforms.
- **[Document Extraction](https://hermesagent.com/docs/user-guide/features/document-extraction)** — How read_file converts PDFs, Office documents, and notebooks to text — and what to do when a PDF is scanned images
- **[Event Hooks](https://hermesagent.com/docs/user-guide/features/hooks)** — Run custom code at key lifecycle points — log activity, send alerts, post to webhooks
- **[Execution on This Computer](https://hermesagent.com/docs/user-guide/features/execution-on-this-computer)** — Let a remote or Hermes Cloud agent run commands and read and edit files on the computer where the Hermes Desktop app is open.
- **[Extending the Dashboard](https://hermesagent.com/docs/user-guide/features/extending-the-dashboard)** — Deprecated — build themes and plugins for the legacy Hermes web dashboard; new extensions should target the Desktop Plugin SDK
- **[Fallback Providers](https://hermesagent.com/docs/user-guide/features/fallback-providers)** — Configure automatic failover to backup LLM providers when your primary model is unavailable.
- **[Features Overview](https://hermesagent.com/docs/user-guide/features/overview)** — Hermes Agent includes a rich set of capabilities that extend far beyond basic chat. From persistent memory and file-aware context to browser automation and voice conversations, these feature
- **[Hermes Web Dashboard](https://hermesagent.com/docs/user-guide/features/web-dashboard)** — Deprecated browser-based administration panel — replaced by the gateway Webapp (hermes webapp) and Hermes Desktop
- **[Honcho Memory](https://hermesagent.com/docs/user-guide/features/honcho)** — AI-native persistent memory via Honcho — dialectic reasoning, multi-agent user modeling, and deep personalization
- **[Image Generation](https://hermesagent.com/docs/user-guide/features/image-generation)** — Generate images via FAL.ai — 11 models including FLUX 2, GPT Image (1.5 & 2), Nano Banana Pro, Ideogram, Recraft V4 Pro, Krea 2, and more, selectable via `hermes tools`.
- **[Kanban (Multi-Agent Board)](https://hermesagent.com/docs/user-guide/features/kanban)** — Durable SQLite-backed task board for coordinating multiple Hermes agents
- **[Kanban Multi-Gateway Deployment](https://hermesagent.com/docs/user-guide/features/kanban-multi-gateway)** — Running one kanban board across several per-agent gateways: single dispatcher, agent-owned delivery
- **[Kanban tutorial](https://hermesagent.com/docs/user-guide/features/kanban-tutorial)** — A walkthrough of the four use-cases the Hermes Kanban system was designed for, with the dashboard open in a browser. If you haven't read the [Kanban overview](./kanban) yet, start there — th
- **[Kanban worker lanes](https://hermesagent.com/docs/user-guide/features/kanban-worker-lanes)** — A **worker lane** is a class of process that the kanban dispatcher can route tasks to. Each lane has an identity (the assignee string), a spawn mechanism, and a contract for what it must do 
- **[LSP — Semantic Diagnostics](https://hermesagent.com/docs/user-guide/features/lsp)** — Real language servers (ty, tsrs, gopls, rust-analyzer, …) wired into the post-write lint check used by write_file and patch.
- **[Language Packs](https://hermesagent.com/docs/user-guide/features/language-packs)** — Add or override UI languages for the CLI, gateway, TUI and Desktop with a plugin or a personal overlay
- **[MCP (Model Context Protocol)](https://hermesagent.com/docs/user-guide/features/mcp)** — Connect Hermes Agent to external tool servers via MCP — and control exactly which MCP tools Hermes loads
- **[Memory Providers](https://hermesagent.com/docs/user-guide/features/memory-providers)** — External memory provider plugins — Honcho, OpenViking, Mem0, Hindsight, Holographic, Supermemory, ByteRover, RetainDB
- **[Mixture of Agents](https://hermesagent.com/docs/user-guide/features/mixture-of-agents)** — Create named MoA presets that appear as selectable models under the Mixture of Agents provider
- **[Nous Tool Gateway](https://hermesagent.com/docs/user-guide/features/tool-gateway)** — One subscription, every tool. Web search, image generation, TTS, and cloud browsers — all routed through Nous Portal with no extra API keys.
- **[Passwords & Logins](https://hermesagent.com/docs/user-guide/features/credential-vault)** — The agent signs into sites, pays and fills addresses for you without ever seeing a password.
- **[Persistent Goals](https://hermesagent.com/docs/user-guide/features/goals)** — Set a standing goal and let Hermes keep working across turns until it's done. Our take on the Ralph loop.
- **[Persistent Memory](https://hermesagent.com/docs/user-guide/features/memory)** — How Hermes Agent remembers across sessions — MEMORY.md, USER.md, and session search
- **[Personality & SOUL.md](https://hermesagent.com/docs/user-guide/features/personality)** — Customize Hermes Agent's personality with a global SOUL.md, built-in personalities, and custom persona definitions
- **[Pets (Petdex Mascots)](https://hermesagent.com/docs/user-guide/features/pets)** — Adopt an animated mascot that reacts to agent activity across the CLI, TUI, and desktop app
- **[Plugin Catalog](https://hermesagent.com/docs/user-guide/features/plugin-catalog)** — Give Hermes new powers with reviewed plugins you can install in one click
- **[Plugins](https://hermesagent.com/docs/user-guide/features/plugins)** — Extend Hermes with custom tools, hooks, and integrations via the plugin system
- **[Provider Routing](https://hermesagent.com/docs/user-guide/features/provider-routing)** — Configure OpenRouter provider preferences to optimize for cost, speed, or quality.
- **[Recurring Loops](https://hermesagent.com/docs/user-guide/features/loops)** — Re-run a prompt on a recurring interval inside your session — Hermes' take on Claude Code's /loop.
- **[Scheduled Tasks (Cron)](https://hermesagent.com/docs/user-guide/features/cron)** — Schedule automated tasks with natural language, manage them with one cron tool, and attach one or more skills
- **[Session Heartbeats](https://hermesagent.com/docs/user-guide/features/heartbeat)** — /heartbeat retired into /loop: /heartbeat every 10m X is now /loop 10m X --later --forever.
- **[Skills System](https://hermesagent.com/docs/user-guide/features/skills)** — On-demand knowledge documents — progressive disclosure, agent-managed skills, and the Skills Hub
- **[Skins & Themes](https://hermesagent.com/docs/user-guide/features/skins)** — Customize the Hermes CLI with built-in and user-defined skins
- **[Spotify](https://hermesagent.com/docs/user-guide/features/spotify)** — Hermes can control Spotify — playback, queue, search, playlists, saved tracks/albums, and listening history — through the official **`spotify` plugin** from the [plugin catalog](https://herm
- **[Subagent Delegation](https://hermesagent.com/docs/user-guide/features/delegation)** — Spawn isolated child agents for parallel workstreams with delegate_task
- **[Subscription Proxy](https://hermesagent.com/docs/user-guide/features/subscription-proxy)** — Use your Nous Portal subscription (or other OAuth provider) as an OpenAI-compatible endpoint for external apps
- **[Tool Search](https://hermesagent.com/docs/user-guide/features/tool-search)** — When you have many MCP servers or non-core plugin tools attached to a session, their JSON schemas can consume a substantial fraction of the
- **[Tools & Toolsets](https://hermesagent.com/docs/user-guide/features/tools)** — Overview of Hermes Agent's tools — what's available, how toolsets work, and terminal backends
- **[Vision & Image Paste](https://hermesagent.com/docs/user-guide/features/vision)** — Paste images from your clipboard into the Hermes CLI for multimodal vision analysis.
- **[Voice & TTS](https://hermesagent.com/docs/user-guide/features/tts)** — Text-to-speech and voice message transcription across all platforms
- **[Voice Mode](https://hermesagent.com/docs/user-guide/features/voice-mode)** — Real-time voice conversations with Hermes Agent — CLI, Telegram, Discord (DMs, text channels, and voice channels)
- **[Wake Word](https://hermesagent.com/docs/user-guide/features/wake-word)** — Hands-free 'Hey Hermes' wake word — start a voice session by speaking, the 'Hey Siri' way
- **[Web Search & Extract](https://hermesagent.com/docs/user-guide/features/web-search)** — Search the web and extract page content with multiple backend providers — including free self-hosted SearXNG.
- **[Webapp Authentication](https://hermesagent.com/docs/user-guide/features/webapp-auth)** — Configure remote sign-in for the Hermes gateway Webapp and remote Desktop connections — Nous Portal OAuth, username/password, deployment session tokens, and self-hosted OIDC
- **[X (Twitter) Search](https://hermesagent.com/docs/user-guide/features/x-search)** — Search X (Twitter) posts and threads from within the agent using xAI's built-in x_search Responses tool — works with either a SuperGrok OAuth login or an XAI_API_KEY.

## Messaging（消息平台）（35）

- **[A2A (Agent-to-Agent)](https://hermesagent.com/docs/user-guide/messaging/a2a)** — [A2A](https://a2a-protocol.org) is the open Agent2Agent protocol (v1.0, stewarded by the Linux Foundation) for communication between independent AI agents. The Hermes A2A plugin works in **b
- **[BlueBubbles (iMessage)](https://hermesagent.com/docs/user-guide/messaging/bluebubbles)** — Connect Hermes to Apple iMessage via [BlueBubbles](https://bluebubbles.app/) — a free, open-source macOS server that bridges iMessage to any device. - A **Mac** (always on) running [BlueBubb
- **[Buzz](https://hermesagent.com/docs/user-guide/messaging/buzz)** — The Buzz adapter connects Hermes to a [Buzz](https://github.com/block/buzz) community — Block's open-source human+agent collaboration platform built on the Nostr protocol — and relays messag
- **[DingTalk](https://hermesagent.com/docs/user-guide/messaging/dingtalk)** — DingTalk moved out of Hermes core into the dingtalk Hermes Labs plugin
- **[Discord](https://hermesagent.com/docs/user-guide/messaging/discord)** — Set up Hermes Agent as a Discord bot
- **[Email](https://hermesagent.com/docs/user-guide/messaging/email)** — Set up Hermes Agent as an email assistant via IMAP/SMTP
- **[Feishu / Lark](https://hermesagent.com/docs/user-guide/messaging/feishu)** — Feishu / Lark moved out of Hermes core into the official feishu plugin
- **[Google Chat](https://hermesagent.com/docs/user-guide/messaging/google_chat)** — Set up Hermes Agent as a Google Chat bot using Cloud Pub/Sub
- **[Hermes Relay](https://hermesagent.com/docs/user-guide/messaging/relay)** — Connect Hermes to messaging platforms through a relay connector that owns the platform credentials — enrollment, capabilities, config, and troubleshooting
- **[Home Assistant](https://hermesagent.com/docs/user-guide/messaging/homeassistant)** — Control your smart home with Hermes Agent via the Home Assistant plugin from the plugin catalog.
- **[IRC](https://hermesagent.com/docs/user-guide/messaging/irc)** — The IRC adapter connects Hermes to any IRC server and relays messages between an IRC channel (or direct messages) and the agent. It speaks the IRC protocol over Python's stdlib `asyncio` — *
- **[LINE](https://hermesagent.com/docs/user-guide/messaging/line)** — Set up Hermes Agent as a LINE Messaging API bot
- **[Matrix](https://hermesagent.com/docs/user-guide/messaging/matrix)** — Set up Hermes Agent as a Matrix bot
- **[Mattermost](https://hermesagent.com/docs/user-guide/messaging/mattermost)** — Set up Hermes Agent as a Mattermost bot
- **[Messaging Gateway](https://hermesagent.com/docs/user-guide/messaging/index)** — Chat with Hermes from Telegram, Discord, Slack, WhatsApp, Signal, SMS, Email, Home Assistant, Mattermost, Matrix, DingTalk, Feishu/Lark, WeCom, Weixin, BlueBubbles (iMessage), QQ, Yuanbao, M
- **[Microsoft Graph Webhook Listener](https://hermesagent.com/docs/user-guide/messaging/msgraph-webhook)** — Receive Microsoft Graph change notifications (meetings, calendar, chat, etc.) in Hermes
- **[Microsoft Teams](https://hermesagent.com/docs/user-guide/messaging/teams)** — Set up Hermes Agent as a Microsoft Teams bot
- **[Open WebUI](https://hermesagent.com/docs/user-guide/messaging/open-webui)** — Connect Open WebUI to Hermes Agent via the OpenAI-compatible API server
- **[Photon iMessage](https://hermesagent.com/docs/user-guide/messaging/photon)** — Connect Hermes to **iMessage** through [Photon][photon], a managed service that handles the Apple line allocation and abuse-prevention
- **[QQ Bot](https://hermesagent.com/docs/user-guide/messaging/qqbot)** — QQ Bot moved out of Hermes core into the official qqbot plugin, installed by default
- **[Raft](https://hermesagent.com/docs/user-guide/messaging/raft)** — Connect Hermes Agent to Raft as an external agent via wake-channel bridge
- **[SMS (Twilio)](https://hermesagent.com/docs/user-guide/messaging/sms)** — Set up Hermes Agent as an SMS chatbot via Twilio
- **[Signal](https://hermesagent.com/docs/user-guide/messaging/signal)** — Set up Hermes Agent as a Signal messenger bot via signal-cli daemon
- **[SimpleX Chat](https://hermesagent.com/docs/user-guide/messaging/simplex)** — [SimpleX Chat](https://simplex.chat/) is a private, decentralised messaging platform where users own their contacts and groups. Unlike other platforms, SimpleX assigns no persistent user IDs
- **[Slack](https://hermesagent.com/docs/user-guide/messaging/slack)** — Set up Hermes Agent as a Slack bot using Socket Mode
- **[Teams Meetings](https://hermesagent.com/docs/user-guide/messaging/teams-meetings)** — Set up the Microsoft Teams meeting summary pipeline with Microsoft Graph webhooks
- **[Telegram](https://hermesagent.com/docs/user-guide/messaging/telegram)** — Set up Hermes Agent as a Telegram bot
- **[WeCom (Enterprise WeChat)](https://hermesagent.com/docs/user-guide/messaging/wecom)** — WeCom moved out of Hermes core into the wecom Hermes Labs plugin
- **[WeCom Callback (Self-Built App)](https://hermesagent.com/docs/user-guide/messaging/wecom-callback)** — WeCom callback mode moved out of Hermes core into the wecom Hermes Labs plugin
- **[Webhooks](https://hermesagent.com/docs/user-guide/messaging/webhooks)** — Receive events from GitHub, GitLab, and other services to trigger Hermes agent runs
- **[Weixin (WeChat)](https://hermesagent.com/docs/user-guide/messaging/weixin)** — Weixin (personal WeChat) moved out of Hermes core into the official weixin plugin, installed by default
- **[WhatsApp](https://hermesagent.com/docs/user-guide/messaging/whatsapp)** — Set up Hermes Agent as a WhatsApp bot via the built-in Baileys bridge
- **[WhatsApp Business (Cloud API)](https://hermesagent.com/docs/user-guide/messaging/whatsapp-cloud)** — Set up Hermes Agent as a WhatsApp bot via Meta's official Business Cloud API
- **[Yuanbao](https://hermesagent.com/docs/user-guide/messaging/yuanbao)** — Yuanbao moved out of Hermes core into the yuanbao Hermes Labs plugin
- **[ntfy](https://hermesagent.com/docs/user-guide/messaging/ntfy)** — [ntfy](https://ntfy.sh/) is a simple HTTP-based pub-sub notification service. It works with the free public server at `ntfy.sh` or any self-hosted instance, and supports any client that can 

## Egress（出网代理）（3）

- **[Egress credential-injection proxy (iron-proxy)](https://hermesagent.com/docs/user-guide/egress/iron-proxy)** — When Hermes runs your agent inside a Docker terminal sandbox, that sandbox normally holds your real upstream API keys (`OPENROUTER_API_KEY`, `OPENAI_API_KEY`, etc.). A prompt-injected agent 
- **[Egress proxy](https://hermesagent.com/docs/user-guide/egress/index)** — Optional outbound credential-injection firewall for remote terminal sandboxes. The sandbox only ever holds opaque proxy tokens; real API keys never leave the host. - [iron-proxy](./iron-prox
- **[Network Egress Isolation (Docker)](https://hermesagent.com/docs/user-guide/egress/network-isolation)** — Segment Docker networks so the agent sandbox can only reach allowlisted hosts

## Secrets（密钥管理）（4）

- **[1Password](https://hermesagent.com/docs/user-guide/secrets/onepassword)** — Resolve provider API keys from [1Password](https://1password.com/) at process startup instead of storing them in plaintext inside `~/.hermes/.env`. You keep your keys as 1Password items and 
- **[Bitwarden Secrets Manager](https://hermesagent.com/docs/user-guide/secrets/bitwarden)** — Pull API keys from [Bitwarden Secrets Manager](https://bitwarden.com/products/secrets-manager/) at process startup instead of storing them in plaintext inside `~/.hermes/.env`. One bootstrap
- **[Command Helper Secret Source](https://hermesagent.com/docs/user-guide/secrets/command)** — Resolve credentials by running your own helper command at startup — any secret store with a CLI works: `keepassxc-cli`, `secret-tool` (GNOME Keyring), `pass`, `gpg`, Vaultwarden's CLI, or a 
- **[Secrets](https://hermesagent.com/docs/user-guide/secrets/index)** — Hermes can pull API keys from external secret managers at process startup instead of storing them in `~/.hermes/.env`. The bootstrap token for the secret manager lives in `.env`; every other

## Skills 集成（1）

- **[Google Workspace — Gmail, Calendar, Drive, Sheets & Docs](https://hermesagent.com/docs/user-guide/skills/google-workspace)** — Send email, manage calendar events, search Drive, read/write Sheets, and access Docs — all through OAuth2-authenticated Google APIs

## 相关

- [[hermes-docs-getting-started]] — 同级分区索引
- [[hermes-docs-guides]] — 同级分区索引
- [[hermes-runtime]] — 本机 Hermes 运行时实测架构
