---
title: Hermes Docs — Guides
created: 2026-12-10
updated: 2026-12-13
type: summary
tags: [hermes, docs]
sources: [raw/docs/]
confidence: high
---

# Guides（35 篇）

> 官方文档 Guides 分区全量索引。原始全文见 `raw/docs/`，来源链接逐条可追溯。

← 返回 [[hermes-docs-overview]]

- **[AWS Bedrock](https://hermesagent.com/docs/guides/aws-bedrock)** — Use Hermes Agent with Amazon Bedrock — native Converse API, Anthropic SDK routing, OpenAI models via Bedrock Mantle, IAM authentication, Guardrails, and cross-region inference
- **[Automate Anything with Cron](https://hermesagent.com/docs/guides/automate-with-cron)** — Real-world automation patterns using Hermes cron — monitoring, reports, pipelines, and multi-skill workflows
- **[Automated GitHub PR Comments with Webhooks](https://hermesagent.com/docs/guides/webhook-github-pr-review)** — Connect Hermes to GitHub so it automatically fetches PR diffs, reviews code changes, and posts comments — triggered by webhooks with no manual prompting
- **[Automation Blueprints](https://hermesagent.com/docs/guides/automation-blueprints)** — Ready-to-use automation blueprints — scheduled tasks, GitHub event triggers, API webhooks, and multi-skill workflows
- **[Cron Troubleshooting](https://hermesagent.com/docs/guides/cron-troubleshooting)** — Diagnose and fix common Hermes cron issues — jobs not firing, delivery failures, skill loading errors, and performance problems
- **[Delegation & Parallel Work](https://hermesagent.com/docs/guides/delegation-patterns)** — When and how to use subagent delegation — patterns for parallel research, code review, and multi-file work
- **[Desktop Native Sign-In (RFC 8252)](https://hermesagent.com/docs/guides/desktop-native-signin)** — How the Hermes Desktop app signs in to a gated machine using your system browser and PKCE, and how Hermes Cloud accounts and machines are signed in
- **[Give Your Agent Its Own Email Address](https://hermesagent.com/docs/guides/agent-email-address)** — Set up a dedicated mailbox your agent can read and send from using the bundled Himalaya skill, with a cron polling pattern and safety notes
- **[Google Vertex AI](https://hermesagent.com/docs/guides/google-vertex)** — Use Hermes Agent with Gemini on Google Cloud Vertex AI — OAuth2 service account or ADC, GCP billing and quotas, no static API key
- **[Hermes Agent with Gemini](https://hermesagent.com/docs/guides/google-gemini)** — Run Gemini models from Google in Hermes Agent using your Google AI Ultra plan or a Gemini API key — setup, models, thinking levels, monthly allowance, remote SSH sign-in, and data terms
- **[Manage Hermes Cloud with MCP](https://hermesagent.com/docs/guides/manage-hermes-cloud-with-mcp)** — Connect Hermes Agent to the Nous Portal MCP server so your local agent can list, start, stop, and manage your Hermes Cloud instances conversationally
- **[Microsoft Foundry](https://hermesagent.com/docs/guides/azure-foundry)** — Use Hermes Agent with Microsoft Foundry — OpenAI-style and Anthropic-style endpoints, auto-detection of transport and deployed models
- **[Migrate from OpenClaw](https://hermesagent.com/docs/guides/migrate-from-openclaw)** — Complete guide to migrating your OpenClaw / Clawdbot setup to Hermes Agent — what gets migrated, how config maps, and what to check after.
- **[MiniMax OAuth](https://hermesagent.com/docs/guides/minimax-oauth)** — Log into MiniMax via browser OAuth and use MiniMax-M2.7 models in Hermes Agent — no API key required
- **[OAuth over SSH / Remote Hosts](https://hermesagent.com/docs/guides/oauth-over-ssh)** — How to complete browser-based OAuth (Spotify, MCP servers) when Hermes runs on a remote machine, container, or behind a jump box
- **[Operate the Teams Meeting Pipeline](https://hermesagent.com/docs/guides/operate-teams-meeting-pipeline)** — Runbook, go-live checklist, and operator worksheet for the Microsoft Teams meeting pipeline
- **[Pipe Script Output to Messaging Platforms](https://hermesagent.com/docs/guides/pipe-script-output)** — Send text from any shell script, cron job, CI hook, or monitoring daemon to Telegram, Discord, Slack, Signal, and other platforms using `hermes send`.
- **[Register a Microsoft Graph Application](https://hermesagent.com/docs/guides/microsoft-graph-app-registration)** — Azure portal walkthrough for creating the app registration that powers the Teams meeting pipeline
- **[Run Hermes Agent with Nous Portal](https://hermesagent.com/docs/guides/run-hermes-with-nous-portal)** — Start-to-finish walkthrough: subscribe, set up, switch models, enable gateway tools, and verify routing
- **[Run Hermes Locally with Ollama — Zero API Cost](https://hermesagent.com/docs/guides/local-ollama-setup)** — Step-by-step guide to running Hermes Agent entirely on your own machine with Ollama and open-weight models like Gemma 4, no cloud API keys or paid subscriptions needed
- **[Run Local LLMs on Mac](https://hermesagent.com/docs/guides/local-llm-on-mac)** — Set up a local OpenAI-compatible LLM server on macOS with llama.cpp or MLX, including model selection, memory optimization, and real benchmarks on Apple Silicon
- **[Run Nemotron 3 Ultra free in Hermes Agent](https://hermesagent.com/docs/guides/run-nemotron-3-ultra-free)** — Try NVIDIA Nemotron 3 Ultra on Nous Portal — free June 4–18 — with day 0 support in Hermes Agent
- **[Running Hermes on a Personal or Work Machine](https://hermesagent.com/docs/guides/secure-hermes-on-a-work-machine)** — A security-posture walkthrough for running Hermes Agent on the machine you live on — what the defaults protect, how to tighten further, and how to undo mistakes
- **[Script-Only Cron Jobs (No LLM)](https://hermesagent.com/docs/guides/cron-script-only)** — Classic watchdog cron jobs that skip the LLM entirely — a script runs on schedule and its stdout gets delivered to your messaging platform. Memory alerts, disk alerts, CI pings, periodic health checks
- **[Tips & Best Practices](https://hermesagent.com/docs/guides/tips)** — Practical advice to get the most out of Hermes Agent — prompt tips, CLI shortcuts, context files, memory, cost optimization, and security
- **[Troubleshooting: \"My Agent Feels Dumber\"](https://hermesagent.com/docs/guides/troubleshooting-agent-quality)** — A diagnostic checklist for when Hermes seems less capable than before or forgets things mid-session — model switches, context pressure, wrong context detection, and the frozen memory snapshot
- **[Tutorial: Daily Briefing Bot](https://hermesagent.com/docs/guides/daily-briefing-bot)** — Build an automated daily briefing bot that researches topics, summarizes findings, and delivers them to Telegram or Discord every morning
- **[Tutorial: GitHub PR Review Agent](https://hermesagent.com/docs/guides/github-pr-review-agent)** — Build an automated AI code reviewer that monitors your repos, reviews pull requests, and delivers feedback — hands-free
- **[Tutorial: Team Telegram Assistant](https://hermesagent.com/docs/guides/team-telegram-assistant)** — Step-by-step guide to setting up a Telegram bot that your whole team can use for code help, research, system admin, and more
- **[Use MCP with Hermes](https://hermesagent.com/docs/guides/use-mcp-with-hermes)** — A practical guide to connecting MCP servers to Hermes Agent, filtering their tools, and using them safely in real workflows
- **[Use SOUL.md with Hermes](https://hermesagent.com/docs/guides/use-soul-with-hermes)** — How to use SOUL.md to shape Hermes Agent's default voice, what belongs there, and how it differs from AGENTS.md and /personality
- **[Use Voice Mode with Hermes](https://hermesagent.com/docs/guides/use-voice-mode-with-hermes)** — A practical guide to setting up and using Hermes voice mode across CLI, Telegram, Discord, and Discord voice channels
- **[Using Hermes as a Python Library](https://hermesagent.com/docs/guides/python-library)** — Embed AIAgent in your own Python scripts, web apps, or automation pipelines — no CLI required
- **[Working with Skills](https://hermesagent.com/docs/guides/work-with-skills)** — Find, install, use, and create skills — on-demand knowledge that teaches Hermes new workflows
- **[xAI Grok OAuth (SuperGrok / X Premium+)](https://hermesagent.com/docs/guides/xai-grok-oauth)** — Sign in with your SuperGrok or X Premium+ subscription to use Grok models in Hermes Agent — no API key required

## 相关

- [[hermes-docs-developer-guide]] — 同级分区索引
- [[hermes-docs-user-guide]] — 同级分区索引
- [[hermes-runtime]] — 本机 Hermes 运行时实测架构
