#!/usr/bin/env python3
"""唯一事实源: 从 LEDGER.md 流水表的【分值】列增量, 从基准100重算全部累计值。
手算的累计值一律不算数, 全部由本脚本重算并回写。用法: python3 tally.py
"""
import re
p = "/root/.hermes/mistake-ledger/LEDGER.md"
lines = open(p, encoding="utf-8").read().splitlines()

# 1) 收集流水表数据行(| 2026- ... 开头, 含 -5 或 +2 的分值列)
data_idx = []
for i, l in enumerate(lines):
    m = re.match(r"^\|\s*2026-\d\d-\d\d\s*\|.*\|\s*([+-]?\d+)\s*\|\s*\d+\s*\|\s*$", l)
    if m:
        data_idx.append((i, int(m.group(1))))

running = 100
corrected = []
for i, delta in data_idx:
    running += delta
    cells = lines[i].split("|")
    # 行形如 ['', 时间, 类型, 事件, 分值, 累计, '']
    cells[5] = f" {running} "
    corrected.append("|".join(cells))
    lines[i] = "|".join(cells)

# 2) 回写流水累计列 + 摘要行
for l in lines:
    pass
out = []
for l in lines:
    if l.startswith("- **当前**"):
        out.append(f"- **当前** {running}（唯一事实源 tally.py 重算: 基准100 + 净增{running-100:+d}, 共{len(data_idx)}笔流水）")
    else:
        out.append(l)
open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")

# 3) 打印重算后流水
deltas = [d for _, d in data_idx]
print(f"当前分 = {running}  (基准100, {len(data_idx)}笔流水, 失误{sum(1 for d in deltas if d<0)}笔/做对{sum(1 for d in deltas if d>0)}笔)")
