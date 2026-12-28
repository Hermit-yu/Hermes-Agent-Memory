---
name: hermes-agent
description: "Use, configure, theme, extend, and orchestrate Hermes Agent."
version: 3.2.0
author: Hermes Agent + Teknium
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [hermes, setup, configuration, multi-agent, spawning, cli, gateway, bots, bot-mode, features, themes, skins, desktop-plugins, tui-widgets, petdex, development]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [claude-code, codex, opencode]
---

# Hermes Agent

Hermes Agent is an open-source AI agent framework by Nous Research that runs in your terminal, a native desktop app, messaging platforms, and IDEs. It's in the same category as Claude Code (Anthropic), Codex (OpenAI), and OpenClaw — autonomous coding and task-execution agents that use tool calling to interact with your system. Hermes works with any LLM provider (OpenRouter, Anthropic, OpenAI, Google, DeepSeek, xAI, local models, and 20+ others) and runs on Linux, macOS, Windows, and WSL.

What makes Hermes different:

- **Self-improving through skills** — Hermes learns from experience by saving reusable procedures as skills that load into future sessions.
- **Persistent memory across sessions** — remembers who you are, your preferences, environment details, and lessons learned. Pluggable memory backends.
- **Multi-platform gateway** — the same agent runs on Telegram, Discord, Slack, WhatsApp, iMessage, Signal, Matrix, Teams, Email, and a dozen more platforms with full tool access, not just chat.
- **Many surfaces** — the same agent core drives the CLI, the Ink TUI, a native Electron desktop app, a web dashboard, and an ACP server for IDEs (VS Code / Zed / JetBrains).
- **Provider-agnostic** — swap models and providers mid-workflow; credential pools rotate across multiple API keys automatically.
- **Profiles** — run multiple independent Hermes instances with isolated configs, sessions, skills, and memory.
- **Extensible & themeable** — plugins, MCP servers, custom tools, webhook triggers, cron scheduling, skins that theme every surface, desktop UI plugins, TUI widgets, and pet mascots.

**This skill is a hub.** The body covers identity, quick start, spawning/orchestration, and hard invariants. Everything else lives in reference files — **load the matching reference (below) before answering**; do not answer detail questions from the body alone.

**Docs:** https://hermes-agent.nousresearch.com/docs/

## Scope & Verification

This skill is a concise operating guide, not the complete source of truth for every Hermes feature. If a Hermes feature, command, or setting is not mentioned here or in a reference, do not treat that absence as evidence that it does not exist. Check the live repository and official docs before giving a negative answer.

Good verification targets, cheapest first:

- **Every shipped feature, one line each: https://hermes-agent.nousresearch.com/docs/llms.txt.** Start here for any "can Hermes do X?" or "how do I do X?" — it indexes the entire documentation set with a link to the page that answers. It is generated from the docs tree on every build, so it is never behind the product. Fetch it with `web_extract`, or `curl -s https://hermes-agent.nousresearch.com/docs/llms.txt` when web tools are off. The whole documentation set in one file is at `/docs/llms-full.txt`.
- CLI commands: `hermes --help`, `hermes <command> --help`, and `hermes_cli/main.py`
- Source tree: https://github.com/NousResearch/hermes-agent

Never answer "Hermes can't do that" from memory. Hermes ships far more than this skill body describes, and the index exists so a negative answer is always checkable.

## Quick Start

```bash
# Install (shell installer — bootstraps PM, Python, dependencies, and the launcher)
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash

# Interactive chat (default surface; set display.interface: tui to launch the Ink TUI instead)
hermes

# Single query
hermes chat -q "What is the capital of France?"

# Setup wizard  /  pick model+provider  /  health check
hermes setup
hermes model
hermes doctor

# Other surfaces
hermes desktop                 # launch the native desktop app (alias: hermes gui)
hermes dashboard               # web admin panel + embedded chat
hermes proxy                   # OpenAI-compatible local proxy backed by your OAuth provider
```

## Key Paths

```
~/.hermes/config.yaml       Main configuration (settings — never secrets)
~/.hermes/.env              API keys and secrets ONLY (under $HERMES_HOME if set)
$HERMES_HOME/skills/        Installed skills
~/.hermes/skins/            Custom themes (see references/themes.md)
~/.hermes/desktop-plugins/  Desktop app UI plugins (see references/desktop-plugins.md)
~/.hermes/tui-widgets/      TUI widget apps (see references/tui-widgets.md)
~/.hermes/pets/             Installed pet mascots (see references/petdex.md)
~/.hermes/state.db          Canonical session store (SQLite + FTS5)
~/.hermes/sessions/         Gateway routing index, request dumps, *.jsonl transcripts
~/.hermes/logs/             Gateway and error logs
~/.hermes/auth.json         OAuth tokens and credential pools
~/.hermes/hermes-agent/     Source code (if git-installed)
```

Profiles use `~/.hermes/profiles/<name>/` with the same layout. When a profile is active, resolve the real home from `$HERMES_HOME` — never hardcode `~/.hermes`.

## Routing Table — load the reference for the task

| User wants... | Load |
|---|---|
| **Anything not listed below — "can Hermes do X?", "how do I set up X?"** | **https://hermes-agent.nousresearch.com/docs/llms.txt** |
| Bots that chat, run routines, or message each other; the Bots tab | docs: `/user-guide/bot-mode` |
| CLI commands, subcommands, flags, "how do I run X" | `references/cli-reference.md` |
| In-session slash commands | `references/slash-commands.md` |
| Provider setup, API keys, OAuth | `references/providers-and-models.md` |
| config.yaml sections, toolsets, voice/STT/TTS | `references/configuration.md` |
| AGENTS.md / .hermes.md / CLAUDE.md project rules | `references/project-context-files.md` |
| Secret redaction, PII, approval modes, "reset permissions" | `references/security-privacy.md` |
| Delegation, cron, curator, kanban | `references/background-systems.md` |
| Building or extending a named multi-profile team on a Kanban board; default-single-main vs fan-out rules | `references/coding-team-workflow.md` |
| MCP servers (add, catalog, `hermes mcp`) | `references/native-mcp.md` |
| Webhook routes and event-driven runs | `references/webhooks.md` |
| A custom theme/skin ("synthwave theme", "change the gold ●") | `references/themes.md` + `templates/skin.yaml` |
| Long-running tasks stalling on 429 / quota walls; keeping a multi-session plan alive | `references/rate-limit-and-degradation.md` |
| A desktop app UI element (pane, widget, ⌘K command, page) | `references/desktop-plugins.md` + `templates/plugin.js` |
| A live TUI panel or modal widget (ticker, clock, dashboard) | `references/tui-widgets.md` + `templates/clock.mjs` |
| Pet mascots — install, select, scale, diagnose | `references/petdex.md` |
| Windows-specific issues (keybinds, WinError 10106, BOM) | `references/windows-quirks.md` |
| Running A/B/C instruction experiments in isolation; "does this prompt text earn its context?"; sandboxing an agent off the real repo | `references/isolated-agent-experiments.md` |
| Debugging: voice, tools missing, gateway, aux models | `references/troubleshooting.md` |
| Contributing code: adding tools, slash commands, tests | `references/contributor-guide.md` |
| delegate_task "capped at N" reports | `references/delegate-task-concurrency-diagnosis.md` |
| "Can app X use my Nous Portal subscription/OAuth?" | `references/portal-auth-for-third-party-apps.md` |
| Connecting a messaging platform (Telegram, Discord, Slack, WhatsApp, …) | docs: `/user-guide/messaging` |
|| Cross-distro Linux deploy (install bundle, systemd, cookie session, audit framework) | `references/cross-distro-deploy.md` |
| Memory import from external repo (Markdown + skills) | `references/memory-import.md` |
|| 3-layer memory build; deploying a self-hosted memory server (docker compose, LLM/embedding env, REST shapes); or "is this memory provider actually doing anything?" (four-layer health check); or tearing one out | `references/memory-layer-build.md` |
| Secure API key / MCP endpoint verification | `references/secure-api-key-and-mcp-check.md` |
| Updating Hermes itself to a new version (assessment, backup, verify, rollback) | `references/self-upgrade-safety.md` |

The reference list above is not the feature list — it is the set of topics that
need more than their docs page. For everything else Hermes ships, fetch
`llms.txt` and it maps the question to the page that answers it.

Two theming rules that hold even without loading the reference: **you apply skins yourself** (`hermes config set display.skin <name>` — every surface repaints live within ~a second; don't tell the user to run `/skin`), and **to tweak one color, edit the ACTIVE skin** (`hermes skin set <key> <hex>`) — never fork `default`, which drops the palette and resets the background.

## Spawning Additional Hermes Instances

Run additional Hermes processes as fully independent subprocesses — separate sessions, tools, and environments.

### When to Use This vs delegate_task

| | `delegate_task` | Spawning `hermes` process |
|-|-----------------|--------------------------|
| Isolation | Separate conversation, shared process | Fully independent process |
| Duration | Minutes (bounded by parent loop) | Hours/days |
| Tool access | Subset of parent's tools | Full tool access |
| Interactive | No | Yes (PTY mode) |
| Use case | Quick parallel subtasks | Long autonomous missions |

### One-Shot Mode

```
terminal(command="hermes chat -q 'Research GRPO papers and write summary to ~/research/grpo.md'", timeout=300)

# Background for long tasks:
terminal(command="hermes chat -q 'Set up CI/CD for ~/myapp'", background=true)
```

### Interactive PTY Mode (via tmux)

Hermes uses prompt_toolkit, which requires a real terminal. Use tmux for interactive spawning:

```
# Start
terminal(command="tmux new-session -d -s agent1 -x 120 -y 40 'hermes'", timeout=10)

# Wait for startup, then send a message
terminal(command="sleep 8 && tmux send-keys -t agent1 'Build a FastAPI auth service' Enter", timeout=15)

# Read output
terminal(command="sleep 20 && tmux capture-pane -t agent1 -p", timeout=5)

# Send follow-up
terminal(command="tmux send-keys -t agent1 'Add rate limiting middleware' Enter", timeout=5)

# Exit
terminal(command="tmux send-keys -t agent1 '/exit' Enter && sleep 2 && tmux kill-session -t agent1", timeout=10)
```

### Multi-Agent Coordination

```
# Agent A: backend
terminal(command="tmux new-session -d -s backend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t backend 'Build REST API for user management' Enter", timeout=15)

# Agent B: frontend
terminal(command="tmux new-session -d -s frontend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t frontend 'Build React dashboard for user management' Enter", timeout=15)

# Check progress, relay context between them
terminal(command="tmux capture-pane -t backend -p | tail -30", timeout=5)
terminal(command="tmux send-keys -t frontend 'Here is the API schema from the backend agent: ...' Enter", timeout=5)
```

### Session Resume

```
# Resume most recent session
terminal(command="tmux new-session -d -s resumed 'hermes --continue'", timeout=10)

# Resume specific session
terminal(command="tmux new-session -d -s resumed 'hermes --resume 20260225_143052_a1b2c3'", timeout=10)
```

### Fresh Session Per Profile

To give each profile a clean context ("open a new session for every team member"):

```
terminal(command="hermes --profile <name> chat -q 'Reply with your role in one line.' --oneshot -Q", timeout=200)
```

`--oneshot -Q` answers once and exits on a non-TTY. The call returns a `local-<hash>` session id and
the row is stored with `source=oneshot`. Loop the profiles serially with a per-profile timeout —
fanning them out in parallel just collides on the model quota.

**`hermes --profile <name> sessions list` will report "No sessions found" even when sessions exist** —
the lister hides non-interactive sources. Read the real store instead:

```bash
sqlite3 ~/.hermes/profiles/<name>/state.db \
  "SELECT id, source, message_count FROM sessions ORDER BY rowid DESC LIMIT 5;"
```

Check counts per profile there before telling the user a profile has no history: profiles that have
only ever been dispatched as Kanban workers carry dozens of `source=kanban` rows the lister also
hides.

### Tips

- **Prefer `delegate_task` for quick subtasks** — less overhead than spawning a full process
- **Use `-w` (worktree mode)** when spawning agents that edit code — prevents git conflicts
- **Set timeouts** for one-shot mode — complex tasks can take 5-10 minutes
- **Use `hermes chat -q` for fire-and-forget** — no PTY needed
- **Use tmux for interactive sessions** — raw PTY mode has `\r` vs `\n` issues with prompt_toolkit
- **For scheduled tasks**, use the `cronjob` tool instead of spawning — handles delivery and retry
- **Multi-process handoff via files, not tmux relay**: give the co-process a concrete file deliverable (path) as its task; verify the deliverable on disk (exists, content right) before building on it — a co-process's verbal "done" is a self-report, not evidence. While it writes the deliverable, the primary can work in parallel on independent material (e.g. reading the same source tree it's drafting from) and check its output against what it read itself.
- **"delegate_task is capped at N" reports** — see `references/delegate-task-concurrency-diagnosis.md`. Three real cap paths in Hermes; if none fired, the model is self-limiting and rationalising it as "the runtime caps."
- **Subagent HTTP 429 (free-tier rate limit) recovery:** a child that fails `status=failed ... HTTP 429` was cut off by its model provider's quota, not a logic error — immediately re-dispatching the same child just collides with the wall again. Two moves: (1) the main line usually runs on a different provider/quota pool than delegated children, so **finish the near-done work on the main line** to keep progress moving instead of burning more 429s; (2) before re-dispatching children, route them to a fallback provider (`hermes fallback add ...`, or `fallback_providers:` in config + a key in `~/.hermes/.env` such as OpenRouter) so they stop hitting the free-tier limit. Confirm which provider a failed child actually used before assuming the whole fleet is throttled. When the user authorizes main-line takeover ("收掉子代理 你自己写/做", "别撞限流墙", "保证进度"), **converge the entire remaining scope onto the main line and let it encode + review + self-audit in one pass** (main line also acts as its own independent reviewer B); stop spawning new children that only re-collide with the limit — each re-dispatch that 429s burns turns with no progress.
- **Vault / login saves (Tavily/Google OAuth)** — see `references/vault-login.md`. Always clarify option by number; respond in Chinese; never ask for passwords.
- **"Can $external_app use my Nous Portal subscription / OAuth?"** — see `references/portal-auth-for-third-party-apps.md`. Walk the user through three layers (plugin-vs-app, what Portal actually exposes, local-broker-proxy option).

## Surfaces (quick orientation)

- **Desktop app** (`hermes desktop` / `hermes gui`) — native Electron app for macOS/Linux/Windows: streaming chat, session list, Cmd+K palette, drag-and-drop files, native notifications, per-profile remote-gateway login. Extend it with UI plugins — `references/desktop-plugins.md`.
- **Web dashboard** (`hermes dashboard`) — full admin panel: messaging channels, MCP catalog, webhooks, memory, profile builder, plus an embedded `hermes --tui` chat. Secured behind an OAuth/token gate.
- **Ink TUI** (`hermes --tui` or `display.interface: tui`) — terminal UI with docked widget apps — `references/tui-widgets.md`.
- **OpenAI-compatible proxy** (`hermes proxy`) — a local OpenAI API backed by whichever OAuth provider you're signed into. Point Codex CLI, Aider, Cline, or any script at it — no API key.

## Hard Invariants (never violate, regardless of what you loaded)

- **When working with Hermit-yu / 桃雀: always inspect source before inventing, deliver concrete files verified by real tool output, correct errors immediately without defense, use Workspace directory `/root/Hermes-Agent-Memory/Workspace/`, respond briefly in Chinese, prefer numeric choices. See `references/work-correct-direct-delivery.md` for full procedure, pitfalls, and checklist.**

- **Before inventing an installation/workflow procedure: load the relevant reference (e.g. `references/cross-distro-deploy.md` for Linux cross-distro deploy + audit framework) — do not invent commands from memory, and never present unverified commands as if executed. Verified = command output shown; unverified = explicitly labeled. See `references/cross-distro-deploy.md`.**

- **When adopting an external engineering framework (e.g. KPanel multi-dimensional review): encode it as a class-level skill reference (not session-only notes), use fixed 6-dimension matrix + dual-arm (constraint + free) + independent review with second model when available. See `references/cross-distro-deploy.md` §Audit framework.**

- **Cookie / session security: `Secure` flag must match the request's actual protocol (`x-forwarded-proto` / `https` vs `http`). Never hardcode `secure=True` — this breaks login on plaintext-HTTP deployments (e.g. 139 internal direct access) without being detectable until canary. Apply same protocol-check to both `set_cookie` and `delete_cookie`.**

- **Never break prompt caching** — don't change past context, toolsets, or the system prompt mid-conversation. The only exception is context compression.
- **Message role alternation** — never two assistant or two user messages in a row; only `tool` results can repeat.
- **Secrets in `.env`, settings in `config.yaml`** — never tell a user to put a non-credential setting in `.env`.

- **OpenAI-compatible provider (SenseNova-style): wire via alias, never change `model.default`.** Create `model_aliases.<name>` with `provider: custom`, its own `base_url` (e.g. `https://token.sensenova.cn/v1`), and `key_env` matching the env var in `~/.hermes/.env` (e.g. `SENSENOVA_API_KEY`). Read the key from the file (line-by-line Python), never inline a literal into `config.yaml`; verify with a live `curl` to `/v1/chat/completions` before relying on the alias. Changing `model.default` or global `base_url` routes all gateway messages through this endpoint and can silently break concurrent other tasks.

- **Edit `.env` secrets in Python, never sed/awk; byte-compare after any rewrite.** Secrets containing special chars (quotes, backslashes) silently corrupt sed patterns and truncate the line; only a line-by-line Python read/rewrite preserves the value. After any rewrite, confirm each secret's sha256 against the source file — length-only cross-check misses a mangled value that looks intact.
- **Profile-safe paths** — `get_hermes_home()` in code, `$HERMES_HOME` when resolving paths in a session.
- **Never hand-edit `config.yaml` for the user** — use `hermes config set KEY VAL`; a stray indent can corrupt the file and break the live gateway. Parameter names live in `references/configuration.md` (e.g. `agent.max_turns` = max agent steps; not `max_steps`); verify with `hermes config get` after setting. `patch`/`write_file` 对 `~/.hermes/config.yaml` 会被**硬拒**（返回 "Refusing to write to Hermes config file"）——这是护栏不是工具故障，直接改走 `hermes config set`；改完逐项 `hermes config get` 读回并与基线比对，确认只动了目标键（升级/迁移后尤其要查 `model.default`、`updates.*` 这类会被顺带改掉的键）。

  **嵌套键必须用点号全路径。** `hermes config set memory_char_limit 25000` 会在 config.yaml 末尾追加一个**顶层** `memory_char_limit:`，而真键在 `memory:` 段下——命令回显成功，`config get memory.memory_char_limit` 仍是旧值。正确写法 `hermes config set memory.memory_char_limit 25000`；已写错的用 `hermes config unset memory_char_limit` 清掉，再 `grep -n` 确认文件里只剩嵌套那一行。`hermes config get` 一次只收一个键（传两个 = argparse usage error）。记忆上限键名：`memory.memory_char_limit` / `memory.user_char_limit`（同时记得 `max_summary_chars` 类阈值是另一回事）。改这类上限还要同步 `hermes_cli/config_defaults.py` 的内置默认值，否则新装/新 profile 会静默退回旧默认。

- **Some config is read once at process start, so "applied" ≠ "in effect".** The
  kanban dispatcher resolves `dispatch_interval_seconds` into a local variable
  when its watcher boots and never re-reads it — `hermes config get` returning
  the new number only proves the FILE changed, not the running process. Verify
  the live value from the log
  (`grep 'embedded in gateway (interval=' ~/.hermes/logs/gateway.log | tail -1`)
  and expect the new number only after a restart. Know in advance that **you
  cannot restart the gateway from inside it**: the pre-tool guard refuses
  `hermes gateway restart`, `systemctl --user restart hermes-gateway`,
  `systemd-run` wrappers and `pkill -f 'hermes gateway run'` alike (SIGTERM
  would reach the command before it finished), and `--yes` does not force it
  either — it waits for idle and deadlocks against the very turn that asked for
  the restart. Hand the one-line command to the user and verify afterwards with
  the log grep; do not spend turns trying alternative restart paths.

  **Memory char limits are one of these too.** `tools/memory_tool.py` builds a
  `MemoryStore` with the limits read at `agent_init`, so after
  `hermes config set memory.memory_char_limit N` a running agent keeps the old cap
  — the tell is the memory tool's own `usage` line still printing the old
  denominator. New agents (gateway idle-TTL eviction or a restart) pick it up. Verify
  from a fresh process, not the live tool: `python3 -c "import sys;
  sys.path.insert(0,'/root/.hermes/hermes-agent'); from tools.memory_tool import
  load_on_disk_store; s=load_on_disk_store(); print(s.memory_char_limit,
  s.user_char_limit)"` — use the system `python3`; the bundled
  `~/.hermes/tools/python-*` interpreter runs `-I` and lacks ruamel.yaml.
