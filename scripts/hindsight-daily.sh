#!/usr/bin/env bash
# hindsight-daily.sh — 每日增量入库 + 健康门（cron no_agent 用：绿静默，红播报）
set -uo pipefail
D=/root/.hermes/scripts/hindsight
LOG=/root/.hermes/logs/hindsight-daily.log
mkdir -p "$(dirname "$LOG")"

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
