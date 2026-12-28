#!/usr/bin/env python3
"""memory-hygiene — 记忆卫生协议（替换不叠加）。

规则：一条事实变了，就改那一条（或删旧条），不另起一条新条目叠上去。
本脚本只读，按"同主题"把 MEMORY.md / USER.md 的条目聚类，指出：
  - 同主题多条 → 哪条是旧版本（含"旧/此前/已改/不再/以前"字样，或位置更靠前）
  - 高相似度对（>=0.5）→ 重复
人工确认后再改（脚本绝不自动删）。

用法：
  python3 scripts/memory-hygiene.py
  python3 scripts/memory-hygiene.py --json
  python3 scripts/memory-hygiene.py --threshold 0.55
退出码：0 总是（只读报告）。
"""
import argparse
import difflib
import json
import os
import re
import sys

MEM_FILES = [
    ("MEMORY.md", "/root/.hermes/memories/MEMORY.md"),
    ("USER.md", "/root/.hermes/memories/USER.md"),
]
SPLIT = re.compile(r"^§\s*$", re.M)
STALE_WORDS = ["旧版", "此前", "以前", "已改为", "已改", "不再", "被替换", "已废弃", "旧路径"]


def entries(text):
    return [e.strip() for e in SPLIT.split(text) if e.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("paths", nargs="*", help="自定义文件（默认 MEMORY.md/USER.md）")
    a = ap.parse_args()

    files = [(os.path.basename(p), p) for p in a.paths] if a.paths else MEM_FILES
    out = []
    for name, path in files:
        if not os.path.isfile(path):
            continue
        es = entries(open(path, encoding="utf-8", errors="replace").read())
        # 并查集聚类：相似度 >= 阈值 或 共享稀有词（长度>=4的中文词/英文词）
        parent = list(range(len(es)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x, y):
            parent[find(x)] = find(y)

        for i in range(len(es)):
            for j in range(i + 1, len(es)):
                r = difflib.SequenceMatcher(None, es[i][:300], es[j][:300]).ratio()
                if r >= a.threshold:
                    union(i, j)
        groups = {}
        for i in range(len(es)):
            groups.setdefault(find(i), []).append(i)
        clusters = [g for g in groups.values() if len(g) > 1]
        for g in clusters:
            g.sort()
            out.append({
                "file": name,
                "entries": [{"i": i, "chars": len(es[i]), "stale": any(w in es[i] for w in STALE_WORDS),
                             "text": es[i][:160]} for i in g],
            })
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    if not out:
        print("✓ 没有发现同主题多条记忆。")
        return 0
    print(f"⚠ {len(out)} 组同主题记忆，建议合并/删旧：")
    for c in out:
        print(f"\n[{c['file']}] {len(c['entries'])} 条：")
        for e in c["entries"]:
            flag = "（疑似旧版）" if e["stale"] else ""
            print(f"  #{e['i']} {flag} {e['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
