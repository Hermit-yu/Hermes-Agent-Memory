#!/usr/bin/env bash
# Hermes 版本变化探测（给 cronjob monitor 用，输出纯版本号，无时间戳）
# 有新版可用时输出会变 → 唤醒 agent 提醒哥哥；无变化则跳过 agent 运行。
set -u
LOCAL=$(hermes --version 2>/dev/null | head -1 | sed -E 's/^Hermes Agent ([^ ]+).*/\1/')
LATEST=$(timeout 120 hermes update --check 2>/dev/null | grep -oE 'stable v[0-9]+\.[0-9]+\.[0-9]+' | head -1 | awk '{print $2}')
echo "local=${LOCAL:-unknown}"
echo "latest=${LATEST:-unknown}"
