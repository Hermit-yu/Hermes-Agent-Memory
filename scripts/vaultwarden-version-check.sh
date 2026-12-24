#!/usr/bin/env bash
# Vaultwarden 版本变化探测（给 cronjob monitor 用，输出纯版本号，无时间戳）
# 有新版发布时输出会变 → 唤醒 agent 提醒哥哥；无变化则跳过 agent 运行。
set -u
UPSTREAM=$(curl -s https://api.github.com/repos/dani-garcia/vaultwarden/releases/latest \
  | grep -oE '"tag_name":[[:space:]]*"[^"]+"' | head -1 | sed -E 's/.*"([^"]+)"$/\1/')
LOCAL=$(docker exec vaultwarden /vaultwarden --version 2>/dev/null \
  | grep -oE 'Vaultwarden [0-9.]+' | head -1 | awk '{print $2}')
echo "upstream=${UPSTREAM:-unknown}"
echo "local=${LOCAL:-unknown}"
