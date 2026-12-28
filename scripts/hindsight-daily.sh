#!/usr/bin/env bash
# hindsight-daily.sh — 每日增量入库 + 健康门（cron no_agent 用：绿静默，红播报）
set -uo pipefail
D=/root/.hermes/scripts/hindsight
LOG=/root/.hermes/logs/hindsight-daily.log
STATS="${HINDSIGHT_STATS:-http://localhost:8888/v1/default/banks/zhiyan-mem/stats}"
mkdir -p "$(dirname "$LOG")"

# 自愈：API 探活不通就拉容器（2026-12-28 容器挂 6 小时没人管的教训）
if ! curl -sf -m 5 -o /dev/null "$STATS"; then
  echo "[$(date +'%F %T')] API 探活失败，尝试拉起 hindsight-app" >> "$LOG"
  (cd /data/hindsight && docker compose up -d >>"$LOG" 2>&1) || docker start hindsight-app >>"$LOG" 2>&1 || true
  for _ in $(seq 1 "${HINDSIGHT_HEAL_TRIES:-12}"); do
    sleep 5
    curl -sf -m 5 -o /dev/null "$STATS" && break
  done
fi

out=$(python3 "$D/ingest.py" 2>&1); rc=$?
echo "[$(date +'%F %T')] ingest rc=$rc" >> "$LOG"; echo "$out" >> "$LOG"
if [ $rc -ne 0 ]; then
  echo "⚠️ Hindsight 增量入库失败（rc=$rc）"
  echo "$out" | tail -10
  exit 0
fi

h=$(python3 "$D/health.py" --quiet 2>&1); rc2=$?
echo "[$(date +'%F %T')] health rc=$rc2 $h" >> "$LOG"
if [ $rc2 -ne 0 ]; then
  echo "$h"
fi
exit 0
