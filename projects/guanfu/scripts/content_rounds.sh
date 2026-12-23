#!/usr/bin/env bash
# 观复 · 内容战役 v2：供给 / 判断双工位并行
#
# 供给线（无模型调用，纯抓取与筛选）：历史归档 → 回源补正文 → 采集预筛，持续补候选
# 判断线（模型瓶颈）：挑最老的 running run 判完 → 复核 → 发布；空壳随手关
# 质量闸门一条不动：同一套编辑/复核提示词、同一套发布门禁，只加并行与预算
# 日志保持 v1 格式（编辑部页战役卡直接可读）：判断线的轮次行照旧打印
set -uo pipefail

ROOT=/data/GuanFu/backend
LOG_DIR=/data/GuanFu/data/rounds
TARGET_ADD=${TARGET_ADD:-200}
# TARGET_LIB：目标绝对库存。设了就按「库存达到这个数」收工，无视 TARGET_ADD。
# 本次要持续跑到库存 1000 篇，不限轮数。
TARGET_LIB=${TARGET_LIB:-1000}
# CONC：judge 并发。原来写 16，远超实例限速（RPM 打满就连环 429，
# 3 次连续失败直接熔断 -> 整轮 failed）。4 跟 agent.concurrency 默认值对齐，
# 单篇思考久但不再雪崩。
CONC=${CONC:-4}
JUDGE_BUDGET=${JUDGE_BUDGET:-6000}
# 供给线参数：可调，默认回到保守值。之前写死 900/12000 导致 harvest 卡在
# 网络 IO 8 小时不出结果、整条供给线停摆（新候选进不来、judge 空转等供给）。
HARVEST_PER=${HARVEST_PER:-400}
HARVEST_TOTAL=${HARVEST_TOTAL:-5000}
BACKFILL_N=${BACKFILL_N:-250}
# ROUNDS：0=不限轮数（原 tmux 常驻模式）；>0=单轮模式，每条线只跑 N 轮后退出。
# Kanban worker 调用时设 ROUNDS=1，一卡一轮，受 Kanban 并发闸门约束（2026-12-21）。
ROUNDS=${ROUNDS:-0}
PY="$ROOT/.venv/bin/python"
export QF_CONCURRENCY="$CONC"
# 采集并行化：一次并发抓 16 个源（原来 210 个源串行排队是采集慢的主因）
export COLLECT_CONCURRENCY="${COLLECT_CONCURRENCY:-6}"

# --- 资源硬管控 (方案D)：给重进程套 systemd-run cgroup 上限，防止单进程吃满服务器 ---
# 失败自动回退直跑（guard_on=false 或 systemd-run 不可用时），不阻塞流水线
GUARD_ON=${GUARD_ON:-true}
GUARD_CPU=${GUARD_CPU:-300%}      # 每进程最多 3 核
GUARD_MEM=${GUARD_MEM:-1500M}     # 每进程内存硬顶 1.5G（judge 并发16 实测~400-500M，留足余量）
# guard 已改为独立脚本 scripts/rguard（函数对 timeout 不可见，会导致秒失败）
mkdir -p "$LOG_DIR"

exec 9>"$LOG_DIR/campaign.lock"
flock -n 9 || { echo "[$(date '+%F %T')] 已有内容任务在跑（campaign 锁被持有），不重复启动"; exit 0; }

# 双工位都吃相对路径，先固定工作目录
cd "$ROOT"

STAMP=$(date +%Y%m%d-%H%M)
CAMPAIGN="$LOG_DIR/campaign-$STAMP.log"
log() { printf '[%s] %s\n' "$(date '+%F %T')" "$*" | tee -a "$CAMPAIGN"; }

# 页面「停止当前轮次」按钮会落这个文件（后端 /desk/stop 写的）。
# 两个工位每圈检查一次，见到就整体收工——不然 judge 进程被协作标志停了之后，
# judge_lane 会接着开下一轮，按钮点下去等于没点。
STOP_FLAG="$LOG_DIR/campaign.stop"
stop_requested() { [ -f "$STOP_FLAG" ]; }
rm -f "$STOP_FLAG"

lib_count() {
  "$PY" - <<'PY'
import sys
sys.path.insert(0, "/data/GuanFu/backend")
from sqlalchemy import text
from app.db import SessionLocal
db = SessionLocal()
print(db.execute(text("SELECT count(*) FROM md_library WHERE removed_at IS NULL")).scalar())
db.close()
PY
}

# retry <次数> <间隔秒> <描述> <命令...>：阶段崩溃立即重拉，间隔递增
retry() {
  local max=$1 gap=$2 desc=$3
  shift 3
  local attempt=1
  local wait_s=$gap
  while :; do
    if "$@"; then
      return 0
    fi
    if [ "$attempt" -ge "$max" ]; then
      log "$desc 连续 $max 次失败，放弃本次"
      return 1
    fi
    log "$desc 第 $attempt 次失败，${wait_s}s 后立即重拉"
    sleep "$wait_s"
    attempt=$((attempt + 1))
    wait_s=$((wait_s * 2))
  done
}

TOTAL_START=$(lib_count)
# 不限轮数：本版按「库存达到 TARGET_LIB」收工，轮数上不封顶
log "===== 内容更新战役启动：不限轮数，目标库存 $TARGET_LIB 篇，起始库存 $TOTAL_START（还需 $((TARGET_LIB - TOTAL_START))）====="

supply_lane() {
  local n=0
  while :; do
    if stop_requested; then
      log "供给线收到停止指令，收工"
      return 0
    fi
    n=$((n + 1))
    # 历史归档：参数走环境变量 HARVEST_PER/HARVEST_TOTAL，默认 400/5000（保守值）
    # 套 timeout 600：单个源卡在网络 IO 时最多等 10 分钟就杀掉重来，
    # 不再让 harvest 拖死整条供给线 8 小时（新候选进不来、judge 空转）。
    retry 3 10 "历史归档" timeout 1800 "$PWD/scripts/rguard" "$PY" scripts/harvest_history.py "$HARVEST_PER" "$HARVEST_TOTAL" \
      >> "$LOG_DIR/supply.log" 2>&1 || log "供给第 $n 轮：历史归档重试仍失败"
    # 回源补正文：参数走 BACKFILL_N，默认 250；更多候选有全文可判，减少「太短」误杀
    retry 3 10 "回源补正文" "$PWD/scripts/rguard" "$PY" scripts/backfill_fulltext.py "$BACKFILL_N" \
      >> "$LOG_DIR/supply.log" 2>&1 || log "供给第 $n 轮：回源重试仍失败"
    retry 3 20 "采集预筛" "$PWD/scripts/rguard" "$PY" scripts/quality_fill_pipeline.py prepare \
      >> "$LOG_DIR/supply.log" 2>&1 || log "供给第 $n 轮：prepare 重试仍失败"
    log "供给第 $n 轮完成"
    if [ "$ROUNDS" -gt 0 ] && [ "$n" -ge "$ROUNDS" ]; then
      log "供给线已完成 $n 轮（ROUNDS=$ROUNDS），退出"
      return 0
    fi
    # 节奏 180s→90s：采集已并行化，供给线转得更快也不压垮上游
    sleep 90
  done
}

judge_lane() {
  local n=0
  local zero_rounds=0   # 连续零发布轮数（2026-12-21 熔断用）
  while :; do
    if stop_requested; then
      log "判断线收到停止指令，战役收工"
      exit 0
    fi
    local BEFORE=$(lib_count)
    n=$((n + 1))
    log "--- 第 $n 轮开始，库存 $BEFORE（目标 $TARGET_LIB）---"
    local published=0 tries=0 waits=0
    # 内循环：保底发布 10 篇才收轮；候选耗尽就等供给补，等够 6 次（约 12 分钟）仍无则如实收轮
    while :; do
      if stop_requested; then
        log "  ├ 收到停止指令，本轮提前收工"
        exit 0
      fi
      local RUN_ID
      RUN_ID=$(timeout 180 "$PY" - <<'PY'
import sys
sys.path.insert(0, "/data/GuanFu/backend")
from sqlalchemy import text
from app.db import SessionLocal
db = SessionLocal()
# 选 run 的唯一标准：当日（北京时间）还有 pending 候选。
# 旧逻辑用 status='running' + 30 分钟内启动，会挑到刚由 prepare 造出来、
# 一条候选都没有的空壳 run，判完 0 篇还以为跑过了。现在要求「真有活可干」。
row = db.execute(text(
    "SELECT r.id, r.status FROM md_runs r "
    "WHERE r.day = to_char(now() AT TIME ZONE 'Asia/Shanghai', 'YYYY-MM-DD') "
    "  AND EXISTS (SELECT 1 FROM md_candidates c "
    "              WHERE c.run_id = r.id AND c.status = 'pending') "
    "ORDER BY (r.status = 'running') DESC, r.started_at DESC LIMIT 1"
)).first()
if not row:
    print("")
else:
    rid, status = row[0], row[1]
    # 僵尸 run 重置（保留原逻辑：0 决策 + judge succeeded 时重跑）
    n_dec = db.execute(text(
        "SELECT count(*) FROM md_decisions WHERE run_id=:r"), {"r": rid}).scalar_one()
    judge_done = db.execute(text(
        "SELECT 1 FROM md_run_steps WHERE run_id=:r AND step='judge' AND status='succeeded'"
    ), {"r": rid}).first()
    need_reset = (int(n_dec or 0) == 0 and judge_done is not None)
    if need_reset:
        db.execute(text(
            "UPDATE md_run_steps SET status='running', attempt=0 "
            "WHERE run_id=:r AND step IN ('judge','review','publish','wrapup')"
        ), {"r": rid})
        db.execute(text("UPDATE md_runs SET status='running' WHERE id=:r"), {"r": rid})
        db.commit()
    print(rid)
db.close()
PY
)
      QRC=$?
      if [ $QRC -ne 0 ]; then
        # 查询失败（PG 报错/超时）≠ 没有候选。原来静默吞成 RUN_ID=""，
        # 会把"数据库故障"误判成"内容枯竭"，让判断线白等后 worker 崩掉。
        log "  ⚠ RUN_ID 查询失败 rc=$QRC（数据库错误或超时），30s 后重查"
        sleep 30
        continue
      fi
      if [ -z "$RUN_ID" ]; then
        if [ "$waits" -ge 6 ]; then
          log "  ├ 候选耗尽且供给未补上（等了 $((waits * 2)) 分钟），按现状收轮"
          break
        fi
        waits=$((waits + 1))
        log "  ├ 队列空，等供给补候选（第 $waits 次）"
        sleep 120
        continue
      fi
      tries=$((tries + 1))
      if ! retry 2 30 "判断发布" "$PWD/scripts/rguard" "$PY" scripts/quality_fill_pipeline.py judge "$RUN_ID" "$JUDGE_BUDGET" \
        >> "$LOG_DIR/judge.log" 2>&1; then
        log "  ├ judge 重试仍失败（日志尾：$(tail -1 "$LOG_DIR/judge.log" 2>/dev/null | cut -c1-80)）"
      fi
      local AFTER=$(lib_count)
      published=$((AFTER - BEFORE))
      log "  ├ 第 $tries 次判断（run=$RUN_ID）后累计发布 $published 篇"
      # 收尾：把没有待判候选的空壳 run 关掉，别让它们堆积
      timeout 60 "$PY" - <<'PY'
import sys
sys.path.insert(0, "/data/GuanFu/backend")
from sqlalchemy import text
from app.db import SessionLocal
db = SessionLocal()
rows = db.execute(text(
    "SELECT id FROM md_runs WHERE status = 'running' "
    "AND started_at < now() - interval '10 minutes' "
    "AND NOT EXISTS (SELECT 1 FROM md_candidates c WHERE c.run_id = md_runs.id AND c.status = 'pending')"
)).all()
for (rid,) in rows:
    db.execute(text("UPDATE md_runs SET status = 'succeeded' WHERE id = :i"), {"i": rid})
db.commit()
db.close()
PY
      if [ "$published" -ge 10 ]; then
        log "  ├ 保底 10 篇已达成，收轮"
        break
      fi
      if [ "$tries" -ge 15 ]; then
        log "  ├ 已判断 15 次仍未达保底，按现状收轮"
        break
      fi
    done
    local AFTER=$(lib_count)
    log "第 $n 轮结束：新增 $published 篇（库存 $AFTER，目标 $TARGET_LIB）"
    # 连续零发布熔断（2026-12-21）：避免判断线空转烧模型额度。
    # 连续 MAX_ZERO_ROUNDS 轮（默认 3）一篇没发布 → 整场收工，写收官标记让 watchdog 不再拉起。
    if [ "$published" -eq 0 ]; then
      zero_rounds=$((zero_rounds + 1))
      log "  ├ 本轮 0 发布，连续空转 $zero_rounds/${MAX_ZERO_ROUNDS:-3} 轮"
      if [ "$zero_rounds" -ge "${MAX_ZERO_ROUNDS:-3}" ]; then
        log "===== 战役结束：连续 $zero_rounds 轮零发布，熔断收工（库存 $AFTER / 目标 $TARGET_LIB）====="
        exit 0
      fi
    else
      zero_rounds=0
    fi
    if [ "$AFTER" -ge "$TARGET_LIB" ]; then
      log "===== 战役结束：库存 $TOTAL_START → $AFTER，达成目标 $TARGET_LIB ====="
      exit 0
    fi
    if [ "$ROUNDS" -gt 0 ] && [ "$n" -ge "$ROUNDS" ]; then
      log "===== 单轮模式完成：判断线已跑 $n 轮，库存 $AFTER / 目标 $TARGET_LIB ====="
      exit 0
    fi
  done
}

if [ "$ROUNDS" -gt 0 ]; then
  # 单轮模式（Kanban worker 调用）：串行跑供给 N 轮 → 判断 N 轮，跑完即退，不留后台进程。
  log "===== 单轮模式启动（ROUNDS=$ROUNDS）：起始库存 $TOTAL_START / 目标 $TARGET_LIB ====="
  supply_lane
  judge_lane
  log "===== 单轮模式全部完成：库存 $(lib_count) ====="
  exit 0
fi

supply_lane & SUP=$!
judge_lane & JUD=$!
# 判断线达标收工（exit 0）→ 停供给线，整场结束
wait "$JUD"
kill "$SUP" 2>/dev/null
log "供给线已停，战役收工"
