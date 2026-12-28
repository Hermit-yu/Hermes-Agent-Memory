#!/usr/bin/env python3
"""verify-ledger — 验证账本：按 commit SHA 记 verdict，新 SHA 作废旧行。

抄土豆姐的 verification ledger：
  - verdict 记在 (repo, sha) 上；HEAD 一变，旧行自动作废（必须重验）
  - 作者 ≠ 验证者：verifier 记模型家族或人，不是作者自己
  - CI 绿只是输入，不是 verdict

账本放在 /root/.hermes/verify-ledger.tsv（不进 git，避免"记一笔就改 HEAD"的
鸡生蛋问题；由每月全量备份覆盖）。

用法：
  verify-ledger.py add --repo <path> --sha <sha|HEAD> --verifier <名字> \
                       --verdict PASS|PASS+NOTES|FAIL --evidence <path> [--note "..."]
  verify-ledger.py check --repo <path>          # HEAD 有没有 verdict
  verify-ledger.py list [--repo <path>] [--last 20]

退出码：check 0=HEAD 已验且 PASS；1=未验或 FAIL。
"""
import argparse
import os
import subprocess
import sys
import time

LEDGER = "/root/.hermes/verify-ledger.tsv"
HEADER = "time\trepo\tsha\tverifier\tverdict\tevidence\tnote\n"
VERDICTS = ("PASS", "PASS+NOTES", "FAIL")


def read_rows():
    if not os.path.exists(LEDGER):
        return []
    rows = []
    with open(LEDGER, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("time\t"):
                continue
            parts = line.split("\t")
            while len(parts) < 7:
                parts.append("")
            rows.append(dict(zip(["time", "repo", "sha", "verifier", "verdict", "evidence", "note"], parts)))
    return rows


def head_sha(repo):
    p = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(f"读不到 HEAD：{p.stderr.strip()}")
    return p.stdout.strip()


def cmd_add(a):
    sha = head_sha(a.repo) if a.sha == "HEAD" else a.sha
    if sha != "HEAD" and len(sha) < 40:
        # 短 sha 归一化成完整 sha（check 按完整 sha 比对）
        p = subprocess.run(["git", "-C", a.repo, "rev-parse", "--verify", sha],
                           capture_output=True, text=True)
        if p.returncode == 0:
            sha = p.stdout.strip()
    if a.verdict not in VERDICTS:
        raise SystemExit(f"verdict 只能是 {'/'.join(VERDICTS)}")
    if not os.path.exists(a.evidence):
        raise SystemExit(f"证据文件不存在：{a.evidence}")
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    if not os.path.exists(LEDGER):
        open(LEDGER, "w", encoding="utf-8").write(HEADER)
    row = [time.strftime("%Y-%m-%d %H:%M:%S"), os.path.abspath(a.repo), sha,
           a.verifier, a.verdict, os.path.abspath(a.evidence), a.note.replace("\t", " ")]
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join(row) + "\n")
    print(f"已记：{sha[:12]} {a.verifier} {a.verdict}")


def cmd_check(a):
    repo = os.path.abspath(a.repo)
    sha = head_sha(repo)
    rows = [r for r in read_rows() if r["repo"] == repo and r["sha"] == sha]
    if not rows:
        print(f"HEAD {sha[:12]} 没有 verdict 行（新 SHA 作废旧行 → 需要重验）")
        return 1
    last = rows[-1]
    ok = last["verdict"] in ("PASS", "PASS+NOTES")
    print(f"HEAD {sha[:12]} → {last['verdict']}（{last['verifier']}，{last['time']}）")
    return 0 if ok else 1


def cmd_list(a):
    rows = read_rows()
    if a.repo:
        rows = [r for r in rows if r["repo"] == os.path.abspath(a.repo)]
    rows = rows[-a.last:]
    print(f"{'时间':20} {'sha':12} {'verifier':22} {'verdict':10} 证据")
    for r in rows:
        print(f"{r['time']:20} {r['sha'][:12]:12} {r['verifier'][:22]:22} {r['verdict']:10} {os.path.basename(r['evidence'])}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("add"); p.set_defaults(fn=cmd_add)
    p.add_argument("--repo", required=True); p.add_argument("--sha", default="HEAD")
    p.add_argument("--verifier", required=True); p.add_argument("--verdict", required=True)
    p.add_argument("--evidence", required=True); p.add_argument("--note", default="")

    p = sub.add_parser("check"); p.set_defaults(fn=cmd_check)
    p.add_argument("--repo", required=True)

    p = sub.add_parser("list"); p.set_defaults(fn=cmd_list)
    p.add_argument("--repo"); p.add_argument("--last", type=int, default=20)

    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
