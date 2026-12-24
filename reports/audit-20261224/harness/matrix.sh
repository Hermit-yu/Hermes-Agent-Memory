#!/usr/bin/env bash
# 全矩阵 v3：3 条件 × 2 任务 × 3 次复现 = 18 次独立运行（探针事后由 agg.py 统一重算）
set -uo pipefail
cd /
AB=/root/.hermes/cache/scratch/ablate
for C in A B C; do
  for T in T1 T2; do
    for N in 1 2 3; do
      FREE=$(df -BG --output=avail / | tail -1 | tr -dc '0-9')
      if [ "$FREE" -lt 3 ]; then echo "ABORT: 磁盘不足 ${FREE}G"; exit 9; fi
      echo "=== $C $T $N $(date +%H:%M:%S) free=${FREE}G ==="
      bash "$AB/mk2.sh" "$C" >/dev/null 2>&1
      bash "$AB/run.sh" "$C" "$T" "$N" 2>&1 | tail -1
    done
  done
done
python3 "$AB/agg.py"
echo DONE
