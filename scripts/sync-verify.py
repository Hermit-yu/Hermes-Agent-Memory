#!/usr/bin/env python3
"""双向一致性验证：活侧 /root/.hermes vs 记忆仓库。

按 hermes-vps/SYNC-MANIFEST.md 的排除清单比对 §1 镜像类，输出每类差异。
退出码：0=全一致，1=有差异。
用法： python3 scripts/sync-verify.py [--verbose]
"""
import os
import sys

LIVE = "/root/.hermes"
REPO = "/root/Hermes-Agent-Memory"

# (标签, 活侧相对路径, 仓库相对路径)
PAIRS = [
    ("memories",       "memories",       "hermes-vps/memory"),
    ("skills",         "skills",         "skills"),
    ("scripts",        "scripts",        "scripts"),
    ("cron",           "cron",           "hermes-vps/cron"),
    ("mistake-ledger", "mistake-ledger", "hermes-vps/mistake-ledger"),
    ("hooks-gates",    "hooks-gates",    "hermes-vps/hooks-gates"),
    ("plugins",        "plugins",        "hermes-vps/plugins"),
    ("dual-review",    "dual-review",    "hermes-vps/dual-review"),
]

# 运行时状态：不同步，也不算差异
IGNORE_DIRS = {".git", "__pycache__", "node_modules", ".locks", "cache", ".hub", "evidence-ai-slice-20261115",
               "evidence-demo-full-20261115", "evidence-slices-b-e-20261115"}
IGNORE_FILES = {".curator_ledger.jsonl", ".curator_state", ".usage.json",
                "ticker_heartbeat", "ticker_last_success"}
IGNORE_SUFFIX = (".lock", ".db", ".db-wal", ".db-shm", ".pyc", ".log", ".bak")

# scripts 与 skills 目录里仓库独有（活侧没有对应物）
REPO_ONLY_PREFIX = {"scripts": ("agent-text-lint/", "README.md")}

VERBOSE = "--verbose" in sys.argv


def walk(root):
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for f in filenames:
            if f in IGNORE_FILES or f.endswith(IGNORE_SUFFIX) or f.startswith(".fire-"):
                continue
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root)
            try:
                st = os.lstat(p)
                out[rel] = ("link", os.readlink(p)) if os.path.islink(p) else ("file", st.st_size)
            except OSError:
                continue
    return out


bad = 0
for label, lrel, rrel in PAIRS:
    lroot, rroot = os.path.join(LIVE, lrel), os.path.join(REPO, rrel)
    if not os.path.isdir(lroot):
        print(f"{label}: 活侧缺 {lroot}")
        bad += 1
        continue
    if not os.path.isdir(rroot):
        print(f"{label}: 仓库缺 {rroot}")
        bad += 1
        continue
    L, R = walk(lroot), walk(rroot)
    skip = REPO_ONLY_PREFIX.get(label, ())
    only_l = sorted(set(L) - set(R))
    # scripts：镜像语义是「只增改」，仓库独有工具不算差异
    only_r = [] if label == "scripts" else sorted(
        r for r in set(R) - set(L) if not any(r.startswith(s) for s in skip))
    diff = [r for r in sorted(set(L) & set(R)) if L[r] != R[r]]
    if only_l or only_r or diff:
        bad += 1
        print(f"{label}: 仅活侧 {len(only_l)} / 仅仓库 {len(only_r)} / 不同 {len(diff)}")
        if VERBOSE:
            for name, items in (("only_live", only_l), ("only_repo", only_r), ("diff", diff)):
                for i in items[:20]:
                    print(f"   {name}: {i}")
    else:
        print(f"{label}: 一致（{len(L)} 个文件）")

print("\n结论：" + ("全一致 ✅" if bad == 0 else f"{bad} 类有差异 ❌"))
sys.exit(0 if bad == 0 else 1)
