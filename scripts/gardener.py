#!/usr/bin/env python3
"""gardener — 园丁例程：每周把"重复犯的错"找出来，提议变成 lint / 规则。

土豆姐的做法：同一条 review 评论出现两次 → 就该变成 lint，而不是第三次提醒。
这个脚本读错题本（/root/.hermes/mistake-ledger/LEDGER.md）的流水，按"失误类型"聚合，
把出现 ≥2 次的家族列出来（复犯家族），并附上 agent-text-lint 当前的 WARN 清单，
让人判断该不该固化成 lint / skill 规则。

用法：
  python3 scripts/gardener.py
  python3 scripts/gardener.py --json
  python3 scripts/gardener.py --days 60
退出码：0 总是（只读报告）。
"""
import argparse
import datetime
import json
import os
import re
import sqlite3
import subprocess
import sys

LEDGER = "/root/.hermes/mistake-ledger/LEDGER.md"
LINT = "/root/Hermes-Agent-Memory/scripts/agent-text-lint/lint.py"
CRON_EXEC = "/root/.hermes/cron/executions.db"
CRON_DELIV = "/root/.hermes/cron/deliveries.db"
CRON_JOBS = "/root/.hermes/cron/jobs.json"
ROW = re.compile(r"^\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([^|]+?)\s*\|[^|]*\|\s*([+-]\d+)\s*\|")


def parse_ledger(path):
    rows = []
    if not os.path.isfile(path):
        return rows
    for ln in open(path, encoding="utf-8", errors="replace"):
        m = ROW.match(ln)
        if m:
            rows.append({"date": m.group(1), "type": m.group(2).strip(), "score": int(m.group(3))})
    return rows


def norm_type(t):
    return re.sub(r"[（(].*?[）)]", "", t).strip()


def lint_warns():
    if not os.path.isfile(LINT):
        return []
    try:
        r = subprocess.run([sys.executable, LINT, "--json"], capture_output=True, text=True, timeout=180)
        data = json.loads(r.stdout)
        out = []
        items = data.get("findings") if isinstance(data, dict) else data
        if isinstance(data, dict) and "findings" not in data:
            # lint 的 --json 是 {check_name: [finding, ...]} 的结构
            items = []
            for k, v in data.items():
                if isinstance(v, list):
                    for f in v:
                        if isinstance(f, dict):
                            f = dict(f)
                            f.setdefault("check", k)
                            items.append(f)
        for f in items or []:
            if f.get("sev") == "WARN":
                out.append({"check": f.get("check", ""), "why": f.get("why", "")[:120]})
        return out
    except Exception:
        return []


def cron_failures(days=7):
    """近 N 天定时任务失败：executions.db 的 status=failed + deliveries.db 的 status=failed。"""
    since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    names = {}
    try:
        d = json.load(open(CRON_JOBS, encoding="utf-8"))
        jobs = d if isinstance(d, list) else d.get("jobs", [])
        names = {j.get("id"): j.get("name") for j in jobs}
    except Exception:
        pass
    out = {"since": since, "failed_executions": [], "failed_deliveries": []}
    try:
        con = sqlite3.connect(f"file:{CRON_EXEC}?mode=ro", uri=True)
        for job_id, at, err in con.execute(
                "SELECT job_id, claimed_at, coalesce(error,'') FROM executions "
                "WHERE status='failed' AND claimed_at >= ? ORDER BY claimed_at DESC", (since,)):
            out["failed_executions"].append({"job_id": job_id, "name": names.get(job_id, job_id),
                                             "at": at[:16], "error": err[:80]})
        con.close()
    except Exception:
        pass
    try:
        con = sqlite3.connect(f"file:{CRON_DELIV}?mode=ro", uri=True)
        for ex_id, at, err in con.execute(
                "SELECT execution_id, created_at, coalesce(error,'') FROM deliveries "
                "WHERE status='failed' AND created_at >= ? ORDER BY created_at DESC", (since,)):
            out["failed_deliveries"].append({"execution_id": ex_id, "at": at[:16], "error": err[:80]})
        con.close()
    except Exception:
        pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--days", type=int, default=0, help="只看最近 N 天（0=全部）")
    a = ap.parse_args()

    rows = parse_ledger(LEDGER)
    if a.days:
        cutoff = sorted(r["date"] for r in rows)[-1] if rows else ""
        import datetime
        d0 = (datetime.date.fromisoformat(cutoff) - datetime.timedelta(days=a.days)).isoformat()
        rows = [r for r in rows if r["date"] >= d0]

    neg = [r for r in rows if r["score"] < 0]
    fam = {}
    for r in neg:
        fam.setdefault(norm_type(r["type"]), []).append(r)
    repeat = {k: v for k, v in fam.items() if len(v) >= 2}
    warns = lint_warns()
    cf = cron_failures(7)

    if a.json:
        print(json.dumps({
            "ledger_rows": len(rows), "negative_rows": len(neg),
            "repeat_families": {k: {"count": len(v), "dates": [x["date"] for x in v]} for k, v in repeat.items()},
            "lint_warns": warns,
            "cron_failures": cf,
        }, ensure_ascii=False, indent=1))
        return 0

    print(f"园丁例程：错题本 {len(rows)} 笔流水，失误 {len(neg)} 笔。")
    if repeat:
        print(f"\n复犯家族（同类型 ≥2 次）—— 建议固化成 lint / 规则：")
        for k, v in sorted(repeat.items(), key=lambda x: -len(x[1])):
            print(f"  · {k} × {len(v)}（{v[0]['date']} … {v[-1]['date']}）")
    else:
        print("没有复犯家族。")
    if warns:
        print(f"\nlint 当前 WARN {len(warns)} 条（前 5 条）：")
        for w in warns[:5]:
            print(f"  · [{w['check']}] {w['why']}")
    else:
        print("\nlint 无 WARN。")
    fe, fd = cf["failed_executions"], cf["failed_deliveries"]
    if fe or fd:
        print(f"\n近 7 天定时任务失败（{cf['since']} 起）：执行失败 {len(fe)} 条 / 投递失败 {len(fd)} 条")
        for x in fe[:8]:
            print(f"  · {x['name']} {x['at']} — {x['error']}")
        for x in fd[:5]:
            print(f"  · 投递 {x['at']} — {x['error']}")
    else:
        print("\n近 7 天定时任务无失败。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
