#!/usr/bin/env python3
"""cron-prune — 每周 prune：每个定时任务跑了啥、产出啥、该不该杀。

抄土豆姐的 weekly prune：问每个 routine「跑了多少次、产出什么、跳过什么、
你从没回过的有什么」→ 杀掉你不会想念的。

本脚本只读，不改任何任务。输出一张表 + 关注列表，由周审 agent 读后向哥哥提议。

用法：
  python3 scripts/cron-prune.py [--json] [--days 14]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

JOBS = "/root/.hermes/cron/jobs.json"
OUTPUT = "/root/.hermes/cron/output"
LOG_DIR = "/root/.hermes/logs"


def age_days(ts):
    return (time.time() - ts) / 86400 if ts else None


def parse_ts(s):
    if not s:
        return None
    try:
        return time.mktime(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S"))
    except Exception:
        try:
            return time.mktime(time.strptime(s[:19], "%Y-%m-%d %H:%M:%S"))
        except Exception:
            return None


def hermes_jobs():
    d = json.load(open(JOBS, encoding="utf-8"))
    jobs = d if isinstance(d, list) else d.get("jobs", [])
    rows = []
    for j in jobs:
        sched = j.get("schedule")
        if isinstance(sched, dict):
            sched = sched.get("expr") or sched.get("display") or ""
        outdir = os.path.join(OUTPUT, j.get("id", ""))
        newest, size = None, 0
        if os.path.isdir(outdir):
            files = [os.path.join(outdir, f) for f in os.listdir(outdir)]
            files = [f for f in files if os.path.isfile(f)]
            if files:
                newest = max(files, key=os.path.getmtime)
                size = os.path.getsize(newest)
        last = parse_ts(j.get("last_run_at"))
        rows.append({
            "id": j.get("id", "")[:12],
            "name": j.get("name", ""),
            "schedule": sched or "",
            "last_run": j.get("last_run_at") or "",
            "status": j.get("last_status") or "",
            "last_error": (j.get("last_error") or "")[:80],
            "output_age_d": round(age_days(os.path.getmtime(newest)), 1) if newest else None,
            "output_size": size,
            "script": (lambda s: s if not s or os.path.isabs(s) else os.path.join(j.get("workdir") or "/root/.hermes/scripts", s))(j.get("script") or ""),
            "no_agent": bool(j.get("no_agent")),
            "enabled": j.get("enabled", True),
            "last_age_d": round(age_days(last), 1) if last else None,
        })
    return rows


def system_jobs():
    p = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    if p.returncode != 0:
        return []
    rows = []
    for line in p.stdout.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        f = s.split(None, 5)
        if len(f) < 6:
            continue
        sched, cmd = " ".join(f[:5]), f[5]
        # 找命令里的日志文件
        logs = re.findall(r"/[\w./\-]+\.log", cmd)
        log_path = logs[0] if logs else ""
        age = None
        if log_path and os.path.exists(log_path):
            age = round(age_days(os.path.getmtime(log_path)), 1)
        # 找脚本：绝对路径，或 cd <dir> 下的相对路径
        base = ""
        m = re.search(r"cd\s+(/\S+)\s*&&", cmd)
        if m:
            base = m.group(1)
        script = ""
        for tok in re.findall(r"/[\w./\-]+", cmd):
            if tok.endswith((".sh", ".py")):
                script = tok if os.path.exists(tok) else ""
                break
        if not script and base:
            for tok in re.findall(r"[\w./\-]+\.(?:sh|py)", cmd):
                cand = os.path.join(base, tok)
                if os.path.exists(cand):
                    script = cand
                    break
        rows.append({"schedule": sched, "cmd": cmd[:160], "log": log_path,
                     "log_age_d": age, "script": script,
                     "log_exists": bool(log_path and os.path.exists(log_path))})
    return rows


def flags_for_hermes(r, days):
    fl = []
    if not r["enabled"]:
        fl.append("已停用")
    if not r["last_run"]:
        fl.append("从未运行")
    if r["status"] in ("error", "interrupted", "failed"):
        fl.append("上次失败")
    if r["output_age_d"] is not None and r["output_age_d"] > days:
        fl.append(f"{days} 天无产出")
    if r["output_age_d"] is None and r["last_run"]:
        fl.append("无输出目录")
    if r["output_size"] == 0 and r["last_run"]:
        fl.append("上次产出为空")
    elif 0 < r["output_size"] < 300:
        fl.append("产出很小（可能没事可做）")
    if r["script"] and not os.path.exists(r["script"]):
        fl.append("脚本不存在")
    return fl


def flags_for_sys(r, days):
    fl = []
    if r["log"] and not r["log_exists"]:
        fl.append("日志文件不存在")
    if r["log_age_d"] is not None and r["log_age_d"] > days:
        fl.append(f"{days} 天无日志")
    if r["script"] == "" and ("/" in r["cmd"] and (".sh" in r["cmd"] or ".py" in r["cmd"])):
        fl.append("找不到脚本路径")
    return fl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--days", type=int, default=14)
    a = ap.parse_args()

    hj = hermes_jobs()
    sj = system_jobs()
    for r in hj:
        r["flags"] = flags_for_hermes(r, a.days)
    for r in sj:
        r["flags"] = flags_for_sys(r, a.days)

    flagged = [r for r in hj if r["flags"]] + [r for r in sj if r["flags"]]

    if a.json:
        print(json.dumps({"hermes": hj, "system": sj, "flagged": len(flagged)},
                         ensure_ascii=False, indent=1))
        return 0

    print(f"== 定时任务 prune（{time.strftime('%Y-%m-%d')}）==")
    print(f"\n### Hermes cron（{len(hj)} 个）")
    print(f"{'名称':26} {'排程':14} {'上次':16} {'状态':10} 产出")
    for r in hj:
        last = (r["last_run"] or "从未")[:16]
        out = f"{r['output_age_d']}天前/{r['output_size']}B" if r["output_age_d"] is not None else "无"
        print(f"{r['name'][:26]:26} {r['schedule']:14} {last:16} {r['status']:10} {out}")
    print(f"\n### 系统 crontab（{len(sj)} 条）")
    print(f"{'排程':14} {'日志':24} 命令")
    for r in sj:
        log = os.path.basename(r["log"]) if r["log"] else "(无)"
        print(f"{r['schedule']:14} {log[:24]:24} {r['cmd'][:70]}")
    print(f"\n### 关注（{len(flagged)} 个）")
    for r in flagged:
        name = r.get("name") or r.get("cmd", "")[:50]
        print(f"  - {name}：{'、'.join(r['flags'])}")
    print("\n（只读，未改动任何任务；要杀哪个请哥哥点头）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
