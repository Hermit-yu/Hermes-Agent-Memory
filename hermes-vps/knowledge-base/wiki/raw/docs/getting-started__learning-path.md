---
source_url: https://hermesagent.com/docs/getting-started/learning-path
source_path: apps/docs/content/en/getting-started/learning-path.md
section: getting-started
ingested: 2026-12-10
sha256: 0827b6f1305a78373e84e25c2d29fca4cecb222a2e6c63ac44147a6da8af7092
---

# Learning Path

# Learning Path

Hermes Agent can do a lot — CLI assistant, Telegram/Discord bot, task automation, RL training, and more. This page helps you figure out where to start and what to read based on your experience level and what you're trying to accomplish.

**Tip — Start Here**
If you haven't installed Hermes Agent yet, begin with the [Installation guide](https://hermesagent.com/docs/getting-started/installation) and then run through the [Quickstart](https://hermesagent.com/docs/getting-started/quickstart). Everything below assumes you have a working installation.

**Tip — First-time provider setup**
First-time users almost always want `hermes setup --portal` — one OAuth covers a model plus the four Tool Gateway tools (search/image/TTS/browser). See [Nous Portal](https://hermesagent.com/docs/integrations/nous-portal).

## How to Use This Page

- **Know your level?** Jump to the [experience-level table](#by-experience-level) and follow the reading order for your tier.
- **Have a specific goal?** Skip to [By Use Case](#by-use-case) and find the scenario that matches.
- **Just browsing?** Check the [Key Features](#key-features-at-a-glance) table for a quick overview of everything Hermes Agent can do.

## By Experience Level

| Level | Goal | Recommended Reading | Time Estimate |
|---|---|---|---|
| **Beginner** | Get up and running, have basic conversations, use built-in tools | [Installation](https://hermesagent.com/docs/getting-started/installation) → [Quickstart](https://hermesagent.com/docs/getting-started/quickstart) → [CLI Usage](https://hermesagent.com/docs/user-guide/cli) → [Configuration](https://hermesagent.com/docs/user-guide/configuration) | ~1 hour |
| **Intermediate** | Set up messaging bots, use advanced features like memory, cron jobs, and skills | [Sessions](https://hermesagent.com/docs/user-guide/sessions) → [Messaging](https://hermesagent.com/docs/user-guide/messaging) → [Tools](https://hermesagent.com/docs/user-guide/features/tools) → [Skills](https://hermesagent.com/docs/user-guide/features/skills) → [Memory](https://hermesagent.com/docs/user-guide/features/memory) → [Cron](https://hermesagent.com/docs/user-guide/features/cron) | ~2–3 hours |
| **Advanced** | Build custom tools, create skills, train models with RL, contribute to the project | [Architecture](https://hermesagent.com/docs/developer-guide/architecture) → [Adding Tools](https://hermesagent.com/docs/developer-guide/adding-tools) → [Creating Skills](https://hermesagent.com/docs/developer-guide/creating-skills) → [Contributing](https://hermesagent.com/docs/developer-guide/contributing) | ~4–6 hours |

## By Use Case

Pick the scenario that matches what you want to do. Each one links you to the relevant docs in the order you should read them.

### "I want a CLI coding assistant"

Use Hermes Agent as an interactive terminal assistant for writing, reviewing, and running code.

1. [Installation](https://hermesagent.com/docs/getting-started/installation)
2. [Quickstart](https://hermesagent.com/docs/getting-started/quickstart)
3. [CLI Usage](https://hermesagent.com/docs/user-guide/cli)
4. [Code Execution](https://hermesagent.com/docs/user-guide/features/code-execution)
5. [Context Files](https://hermesagent.com/docs/user-guide/features/context-files)
6. [Tips & Tricks](https://hermesagent.com/docs/guides/tips)

**Tip**
Pass files directly into your conversation with context files. Hermes Agent can read, edit, and run code in your projects.

### "I want a Telegram/Discord bot"

Deploy Hermes Agent as a bot on your favorite messaging platform.

1. [Installation](https://hermesagent.com/docs/getting-started/installation)
2. [Configuration](https://hermesagent.com/docs/user-guide/configuration)
3. [Messaging Overview](https://hermesagent.com/docs/user-guide/messaging)
4. [Telegram Setup](https://hermesagent.com/docs/user-guide/messaging/telegram)
5. [Discord Setup](https://hermesagent.com/docs/user-guide/messaging/discord)
6. [Voice Mode](https://hermesagent.com/docs/user-guide/features/voice-mode)
7. [Use Voice Mode with Hermes](https://hermesagent.com/docs/guides/use-voice-mode-with-hermes)
8. [Security](https://hermesagent.com/docs/user-guide/security)

For full project examples, see:
- [Daily Briefing Bot](https://hermesagent.com/docs/guides/daily-briefing-bot)
- [Team Telegram Assistant](https://hermesagent.com/docs/guides/team-telegram-assistant)

### "I want to automate tasks"

Schedule recurring tasks, run batch jobs, or chain agent actions together.

1. [Quickstart](https://hermesagent.com/docs/getting-started/quickstart)
2. [Cron Scheduling](https://hermesagent.com/docs/user-guide/features/cron)
3. [Batch Processing](https://hermesagent.com/docs/user-guide/features/batch-processing)
4. [Delegation](https://hermesagent.com/docs/user-guide/features/delegation)
5. [Hooks](https://hermesagent.com/docs/user-guide/features/hooks)

**Tip**
Cron jobs let Hermes Agent run tasks on a schedule — daily summaries, periodic checks, automated reports — without you being present.

### "I want a team of specialist agents"

Create named agents with their own model, memory, skills, routines, and chats, then bring them together in group chats or through `@mentions`.

1. [Desktop](https://hermesagent.com/docs/user-guide/desktop)
2. [Agents](https://hermesagent.com/docs/user-guide/profiles)
3. [Agents view](https://hermesagent.com/docs/user-guide/bot-mode)
4. [Cron Scheduling](https://hermesagent.com/docs/user-guide/features/cron)
5. [Multi-connection Desktop](https://hermesagent.com/docs/user-guide/multi-connection-desktop)

### "I want to build custom tools/skills"

Extend Hermes Agent with your own tools and reusable skill packages.

1. [Plugins](https://hermesagent.com/docs/user-guide/features/plugins)
2. [Build a Hermes Plugin](https://hermesagent.com/docs/developer-guide/plugins)
3. [Tools Overview](https://hermesagent.com/docs/user-guide/features/tools)
4. [Skills Overview](https://hermesagent.com/docs/user-guide/features/skills)
5. [MCP (Model Context Protocol)](https://hermesagent.com/docs/user-guide/features/mcp)
6. [Architecture](https://hermesagent.com/docs/developer-guide/architecture)
7. [Adding Tools](https://hermesagent.com/docs/developer-guide/adding-tools)
8. [Creating Skills](https://hermesagent.com/docs/developer-guide/creating-skills)

**Tip**
For most custom tool creation, start with plugins. The [Adding Tools](https://hermesagent.com/docs/developer-guide/adding-tools)
page is for built-in Hermes core development, not the usual user/custom-tool path.

### "I want to train models"

Use reinforcement learning to fine-tune model behavior with Hermes Agent's RL training pipeline (powered by [Atropos](https://github.com/NousResearch/atropos)).

1. [Quickstart](https://hermesagent.com/docs/getting-started/quickstart)
2. [Configuration](https://hermesagent.com/docs/user-guide/configuration)
3. [Atropos RL Environments](https://github.com/NousResearch/atropos) (external)
4. [Provider Routing](https://hermesagent.com/docs/user-guide/features/provider-routing)
5. [Architecture](https://hermesagent.com/docs/developer-guide/architecture)

**Tip**
RL training works best when you already understand the basics of how Hermes Agent handles conversations and tool calls. Run through the Beginner path first if you're new.

### "I want to use it as a Python library"

Integrate Hermes Agent into your own Python applications programmatically.

1. [Installation](https://hermesagent.com/docs/getting-started/installation)
2. [Quickstart](https://hermesagent.com/docs/getting-started/quickstart)
3. [Python Library Guide](https://hermesagent.com/docs/guides/python-library)
4. [Architecture](https://hermesagent.com/docs/developer-guide/architecture)
5. [Tools](https://hermesagent.com/docs/user-guide/features/tools)
6. [Sessions](https://hermesagent.com/docs/user-guide/sessions)

## Key Features at a Glance

Not sure what's available? Here's a quick directory of major features:

| Feature | What It Does | Link |
|---|---|---|
| **Tools** | Built-in tools the agent can call (file I/O, search, shell, etc.) | [Tools](https://hermesagent.com/docs/user-guide/features/tools) |
| **Skills** | Installable plugin packages that add new capabilities | [Skills](https://hermesagent.com/docs/user-guide/features/skills) |
| **Memory** | Persistent memory across sessions | [Memory](https://hermesagent.com/docs/user-guide/features/memory) |
| **Agents** | Named specialist agents with persistent chats, routines, group chats, and `@mentions` | [Agents view](https://hermesagent.com/docs/user-guide/bot-mode) |
| **Context Files** | Feed files and directories into conversations | [Context Files](https://hermesagent.com/docs/user-guide/features/context-files) |
| **MCP** | Connect to external tool servers via Model Context Protocol | [MCP](https://hermesagent.com/docs/user-guide/features/mcp) |
| **Cron** | Schedule recurring agent tasks | [Cron](https://hermesagent.com/docs/user-guide/features/cron) |
| **Delegation** | Spawn sub-agents for parallel work | [Delegation](https://hermesagent.com/docs/user-guide/features/delegation) |
| **Code Execution** | Run Python scripts that call Hermes tools programmatically | [Code Execution](https://hermesagent.com/docs/user-guide/features/code-execution) |
| **Browser** | Web browsing and scraping | [Browser](https://hermesagent.com/docs/user-guide/features/browser) |
| **Hooks** | Event-driven callbacks and middleware | [Hooks](https://hermesagent.com/docs/user-guide/features/hooks) |
| **Batch Processing** | Process multiple inputs in bulk | [Batch Processing](https://hermesagent.com/docs/user-guide/features/batch-processing) |
| **Provider Routing** | Route requests across multiple LLM providers | [Provider Routing](https://hermesagent.com/docs/user-guide/features/provider-routing) |

## What to Read Next

Based on where you are right now:

- **Just finished installing?** → Head to the [Quickstart](https://hermesagent.com/docs/getting-started/quickstart) to run your first conversation.
- **Completed the Quickstart?** → Read [CLI Usage](https://hermesagent.com/docs/user-guide/cli) and [Configuration](https://hermesagent.com/docs/user-guide/configuration) to customize your setup.
- **Comfortable with the basics?** → Explore [Tools](https://hermesagent.com/docs/user-guide/features/tools), [Skills](https://hermesagent.com/docs/user-guide/features/skills), and [Memory](https://hermesagent.com/docs/user-guide/features/memory) to unlock the full power of the agent.
- **Setting up for a team?** → Read [Security](https://hermesagent.com/docs/user-guide/security) and [Sessions](https://hermesagent.com/docs/user-guide/sessions) to understand access control and conversation management.
- **Ready to build?** → Jump into the [Developer Guide](https://hermesagent.com/docs/developer-guide/architecture) to understand the internals and start contributing.
- **Want practical examples?** → Check out the [Guides](https://hermesagent.com/docs/guides/tips) section for real-world projects and tips.

**Tip**
You don't need to read everything. Pick the path that matches your goal, follow the links in order, and you'll be productive quickly. You can always come back to this page to find your next step.

---