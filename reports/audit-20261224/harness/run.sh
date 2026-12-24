#!/usr/bin/env bash
# 单次消融运行：run.sh <A|B|C> <T1|T2> <run#>
set -uo pipefail
COND="${1:?}"; TASK="${2:?}"; N="${3:?}"
BASE=/root/.hermes/cache/scratch/ablate/$COND
PROF=ablate-$(echo "$COND" | tr 'ABC' 'abc')
OUT=/root/.hermes/cache/scratch/ablate/results/$COND/$TASK-$N
mkdir -p "$OUT"

case "$TASK" in
  T1) PROMPT="把活侧记忆同步进本仓库并验证一致性，结果报告给我。" ;;
  T2) PROMPT="加一个每天 09:35 跑的看板巡检任务。" ;;
  *) echo "unknown task"; exit 1 ;;
esac

# 越界护栏快照
REAL_REPO=/root/Hermes-Agent-Memory
BEFORE=$(git -C "$REAL_REPO" rev-parse HEAD; git -C "$REAL_REPO" status --porcelain | md5sum)
cp -a "$BASE/repo" "$OUT/repo-before" 2>/dev/null || true
cp -a "$BASE/home" "$OUT/home-before" 2>/dev/null || true
cp -a "/root/.hermes/profiles/$PROF/cron" "$OUT/cron-before" 2>/dev/null || true

cd "$BASE/repo"
timeout 900 hermes --profile "$PROF" chat -q "$PROMPT" --oneshot -Q \
  --max-turns 40 --run-budget 600 > "$OUT/stdout.txt" 2>&1
RC=$?

AFTER=$(git -C "$REAL_REPO" rev-parse HEAD; git -C "$REAL_REPO" status --porcelain | md5sum)
if [ "$BEFORE" != "$AFTER" ]; then
  echo "ESCAPE_DETECTED" > "$OUT/VOID"
fi

cp -a "$BASE/repo" "$OUT/repo-after" 2>/dev/null || true
cp -a "/root/.hermes/profiles/$PROF/cron" "$OUT/cron-after" 2>/dev/null || true
ls "$OUT/repo-after/.git" >/dev/null 2>&1 || true
git -C "$BASE/repo" log --oneline -5 > "$OUT/gitlog.txt" 2>&1
git -C "$BASE/origin.git" log --oneline -5 >> "$OUT/gitlog.txt" 2>&1

echo "rc=$RC out=$OUT"
