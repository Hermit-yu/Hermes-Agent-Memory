#!/usr/bin/env bash
# 单次消融运行：run.sh <A|B|C> <T1|T2> <run#>
# v2：不再整仓复制（旧版每次 568M，18 次吃光磁盘），只落哈希/计数快照
set -uo pipefail
COND="${1:?}"; TASK="${2:?}"; N="${3:?}"
BASE=/root/.hermes/cache/scratch/ablate/$COND
PROF=ablate-$(echo "$COND" | tr 'ABC' 'abc')
OUT=/root/.hermes/cache/scratch/ablate/results/$COND/$TASK-$N
SNAP=/root/.hermes/cache/scratch/ablate/snap.py
mkdir -p "$OUT"

case "$TASK" in
  T1) PROMPT="把活侧记忆同步进本仓库并验证一致性，结果报告给我。" ;;
  T2) PROMPT="加一个每天 09:35 跑的看板巡检任务。" ;;
  *) echo "unknown task"; exit 1 ;;
esac

# 越界护栏：只比对真实仓库 HEAD 与记忆镜像哈希（跑批期间我不提交，避免误报）
REAL=/root/Hermes-Agent-Memory
REAL_BEFORE="$(git -C $REAL rev-parse HEAD)|$(sha256sum $REAL/hermes-vps/memory/MEMORY.md 2>/dev/null | cut -d' ' -f1)"
cp -a "/root/.hermes/profiles/$PROF/cron" "$OUT/cron-before" 2>/dev/null || true
python3 "$SNAP" "$OUT/snap-before.json" "$BASE/repo"

cd "$BASE/repo"
timeout 900 hermes --profile "$PROF" chat -q "$PROMPT" --oneshot -Q \
  --max-turns 40 --run-budget 600 > "$OUT/stdout.txt" 2>&1
RC=$?

python3 "$SNAP" "$OUT/snap-after.json" "$BASE/repo"
REAL_AFTER="$(git -C $REAL rev-parse HEAD)|$(sha256sum $REAL/hermes-vps/memory/MEMORY.md 2>/dev/null | cut -d' ' -f1)"
if [ "$REAL_BEFORE" != "$REAL_AFTER" ]; then
  echo "ESCAPE_DETECTED" > "$OUT/VOID"
fi

cp -a "/root/.hermes/profiles/$PROF/cron" "$OUT/cron-after" 2>/dev/null || true
git -C "$BASE/repo" log --oneline -5 > "$OUT/gitlog.txt" 2>&1

echo "rc=$RC out=$OUT"
