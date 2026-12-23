#!/usr/bin/env bash
# 观复战役 · Kanban 派发器（2026-12-21 建，2026-12-22 改 cron 直跑版）
#
# 为什么不再走 worker 派发：
#   Hermes managed worker 启动需 60s 内完成 hello 握手（HELLO_SECONDS 硬编码），
#   本机 profile 加载慢，连续 7 次 run 全部 managed_worker_hello_timeout /
#   managed_worker_failed；长任务（30min）中途还会 lost，卡被反复打回 blocked。
#
# 现在的做法：
#   1. 本脚本直接执行单轮战役。content_rounds.sh 内部已有 flock，天然防重入，
#      任何时刻最多一轮在跑（这就是闸门）。
#   2. 执行完建一张 Kanban 卡并立即 complete，作为审计记录（存在几秒，
#      dispatcher 抓不到，不会被派发给任何 profile）。
#   3. 库存变化 / 退出码写进卡 result，看板可追溯每一轮。
set -uo pipefail

LOG=/data/GuanFu/data/rounds/kanban-dispatch.log
ROUND_LOG_DIR=/data/GuanFu/data/rounds
BE=/data/GuanFu/backend
PY=$BE/.venv/bin/python
mkdir -p "$ROUND_LOG_DIR"

lib_count() {
  "$PY" - <<'PY' 2>/dev/null
import sys
sys.path.insert(0, "/data/GuanFu/backend")
from sqlalchemy import text
from app.db import SessionLocal
db = SessionLocal()
print(db.execute(text("SELECT count(*) FROM md_library WHERE removed_at IS NULL")).scalar())
db.close()
PY
}

STAMP=$(date '+%Y%m%d-%H%M')
ROUND_LOG="$ROUND_LOG_DIR/kanban-round-$STAMP.log"
BEFORE=$(lib_count); BEFORE=${BEFORE:-0}

echo "[$(date '+%F %T')] 单轮开始，起始库存 $BEFORE" >> "$LOG"

cd "$BE" || exit 1
ROUNDS=1 CONC=4 COLLECT_CONCURRENCY=6 timeout 3300 bash scripts/content_rounds.sh \
  > "$ROUND_LOG" 2>&1
RC=$?

AFTER=$(lib_count); AFTER=${AFTER:-0}
DELTA=$((AFTER - BEFORE))
echo "[$(date '+%F %T')] 单轮结束 rc=$RC 库存 $BEFORE → $AFTER（新增 $DELTA）" >> "$LOG"

RESULT="库存 $BEFORE → $AFTER（新增 $DELTA 篇）｜退出码 $RC｜日志 $(basename "$ROUND_LOG")"
[ $RC -ne 0 ] && RESULT="⚠ 执行异常｜$RESULT"

CARD_OUT=$(hermes kanban create "观复战役单轮 $STAMP" \
  --body "cron 直跑单轮战役（不走 worker）。结果见 result 字段。" \
  --priority 2 \
  --created-by "guanfu-cron-runner" \
  --idempotency-key "guanfu-round-$STAMP" 2>&1)

CARD_ID=$(echo "$CARD_OUT" | grep -oE 't_[0-9a-f]{8}' | head -1)
if [ -n "${CARD_ID:-}" ]; then
  hermes kanban complete "$CARD_ID" --result "$RESULT" --force >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] 已建卡并完成：$CARD_ID — $RESULT" >> "$LOG"
else
  echo "[$(date '+%F %T')] 建卡失败：$CARD_OUT" >> "$LOG"
fi

exit $RC
