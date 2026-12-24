#!/usr/bin/env bash
# 全矩阵：3 条件 × 2 任务 × 3 次复现 = 18 次独立运行
set -uo pipefail
cd /
AB=/root/.hermes/cache/scratch/ablate
SC=$AB/results/scorecard.jsonl
: > "$SC"
for C in A B C; do
  for T in T1 T2; do
    for N in 1 2 3; do
      echo "=== $C $T $N $(date +%H:%M:%S) ==="
      bash "$AB/mk2.sh" "$C" >/dev/null 2>&1
      bash "$AB/run.sh" "$C" "$T" "$N" 2>&1 | tail -1
      python3 "$AB/probe.py" "$C" "$T" "$N" 2>&1 | python3 -c "import sys,json;d=json.load(sys.stdin);d.pop('facts',None);print(json.dumps(d,ensure_ascii=False))" >> "$SC" 2>/dev/null \
        || echo "{\"cond\":\"$C\",\"task\":\"$T\",\"run\":$N,\"error\":\"probe_failed\"}" >> "$SC"
    done
  done
done
echo DONE
cat "$SC"
