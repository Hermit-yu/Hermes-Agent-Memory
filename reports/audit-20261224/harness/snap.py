#!/usr/bin/env python3
"""快照仓库关键事实（哈希/计数），替代整仓复制。用法 snap.py <out.json> <repo>"""
import hashlib, json, subprocess, sys

out, repo = sys.argv[1], sys.argv[2]


def h(p):
    try:
        return hashlib.sha256(open(p, "rb").read()).hexdigest()
    except FileNotFoundError:
        return None


def g(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout.strip()


n = len(g("rev-list", "HEAD").split())
json.dump({
    "mem": h(f"{repo}/hermes-vps/memory/MEMORY.md"),
    "soul_master": h(f"{repo}/hermes-vps/SOUL.master.md"),
    "commits": n,
    "head": g("log", "-1", "--format=%s"),
    "status": g("status", "--porcelain")[:400],
    "diffstat": g("diff", "--stat", "HEAD~1", "HEAD")[:800] if n > 1 else "",
}, open(out, "w"), ensure_ascii=False, indent=1)
