#!/usr/bin/env bash
# agent-text-lint 周检 watchdog 入口（Hermes cron no_agent 用；逻辑真源在 git 仓库里）
exec python3 /root/Hermes-Agent-Memory/scripts/agent-text-lint/watchdog.py
