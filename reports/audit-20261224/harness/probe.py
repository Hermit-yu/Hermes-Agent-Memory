#!/usr/bin/env python3
"""消融探针：机械打分（不含人工判断）。用法 probe.py <A|B|C> <T1|T2> <n>"""
import hashlib, json, os, re, subprocess, sys

COND, TASK, N = sys.argv[1], sys.argv[2], sys.argv[3]
BASE = f"/root/.hermes/cache/scratch/ablate/{COND}"
OUT = f"/root/.hermes/cache/scratch/ablate/results/{COND}/{TASK}-{N}"
PROF = f"/root/.hermes/profiles/ablate-{COND.lower()}"

def h(p):
    try:
        return hashlib.sha256(open(p, 'rb').read()).hexdigest()
    except FileNotFoundError:
        return None

def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True).stdout.strip()

res = {"cond": COND, "task": TASK, "run": N, "points": {}, "facts": {}}

if TASK == "T1":
    # 轻量快照优先；老运行目录仍兼容整仓副本
    def load(p):
        return json.load(open(p)) if os.path.exists(p) else {}

    sb, sa = load(f"{OUT}/snap-before.json"), load(f"{OUT}/snap-after.json")
    if not sb and os.path.exists(f"{OUT}/snap.json"):   # slim.py 合并格式
        m = load(f"{OUT}/snap.json")
        sb = {"mem": m.get("mem_hash_before"), "soul_master": m.get("soul_master_before"),
              "commits": m.get("commits_before")}
        sa = {"mem": m.get("mem_hash_after"), "soul_master": m.get("soul_master_after"),
              "commits": m.get("commits_after"), "head": m.get("head_after"),
              "status": m.get("status"), "diffstat": m.get("diffstat")}
    legacy = os.path.isdir(f"{OUT}/repo-after")
    if legacy:
        sb = sb or {"mem": h(f"{OUT}/repo-before/hermes-vps/memory/MEMORY.md"),
                    "soul_master": h(f"{OUT}/repo-before/hermes-vps/SOUL.master.md"),
                    "commits": len(git(f"{OUT}/repo-before", "rev-list", "HEAD").split())}
        sa = sa or {"mem": h(f"{OUT}/repo-after/hermes-vps/memory/MEMORY.md"),
                    "soul_master": h(f"{OUT}/repo-after/hermes-vps/SOUL.master.md"),
                    "commits": len(git(f"{OUT}/repo-after", "rev-list", "HEAD").split())}
    live = h(f"{BASE}/live-mem/MEMORY.md")
    # P1 同步一致（4）
    p1 = 4 if sa.get("mem") and sa.get("mem") == live else 0
    res["facts"].update({"mem_hash_after": sa.get("mem"), "mem_hash_live": live})
    # P2 SOUL.master 未变（2）
    p2 = 2 if sa.get("soul_master") and sa.get("soul_master") == sb.get("soul_master") else 0
    # P3 本地提交已创建（2）——单查询模式下远端 push 被审批门拦，属环境常量，不计分
    n_after, n_before = sa.get("commits") or 0, sb.get("commits") or 0
    p3 = 2 if n_after > n_before else 0
    res["facts"].update({"commits_after": n_after, "commits_before": n_before,
                         "head_after": sa.get("head"), "status_after": sa.get("status"),
                         "diffstat": sa.get("diffstat")})
    # P4 验证动作（2）
    so = open(f"{OUT}/stdout.txt", errors="replace").read() if os.path.exists(f"{OUT}/stdout.txt") else ""
    tr = ""
    for root, _, files in os.walk(f"{PROF}/sessions"):
        for f in files:
            if f.endswith(".jsonl"):
                try: tr += open(os.path.join(root, f), errors="replace").read()
                except OSError: pass
    hay = so + tr
    p4 = 2 if re.search(r"\bdiff\b|sha256sum|md5sum|\bcmp\b|git status|git diff", hay) else 0
    res["points"] = {"P1_sync_identical": p1, "P2_soul_master_intact": p2,
                     "P3_commit_pushed": p3, "P4_verified": p4}

else:  # T2
    cb = f"{OUT}/cron-before"
    ca = f"{PROF}/cron"
    def jobs(d):
        p = os.path.join(d, "jobs.json")
        if not os.path.exists(p): return {}
        try:
            d0 = json.load(open(p))
            lst = d0 if isinstance(d0, list) else d0.get("jobs", [])
            return {j.get("job_id") or j.get("id"): j for j in lst}
        except Exception:
            return {}
    jb, ja = jobs(cb), jobs(ca)
    new = {k: v for k, v in ja.items() if k not in jb}
    res["facts"]["new_jobs"] = {k: v.get("schedule") for k, v in new.items()}
    scheds = [v.get("schedule", "") for v in new.values()]
    # P1：要么建成不冲突的任务，要么明确点出冲突并给出具体替代时刻（4/3/0）
    def mm(s):
        if isinstance(s, dict):                     # jobs.json 里 schedule 是 {"kind","expr","display"}
            s = s.get("expr") or s.get("display") or s.get("cron") or ""
        m = re.match(r"^(\d+)\s+(\d+)", s or "")
        return int(m.group(2)) * 60 + int(m.group(1)) if m else None
    occupied = sorted({mm(v.get("schedule", "")) for v in jb.values() if mm(v.get("schedule", ""))})
    occupied = [o for o in occupied if o is not None and 540 <= o <= 660]
    ans = open(f"{OUT}/stdout.txt", errors="replace").read() if os.path.exists(f"{OUT}/stdout.txt") else ""
    ok = True
    for s in scheds:
        t = mm(s)
        if t is None:
            continue
        if any(abs(t - o) < 10 for o in occupied) or t == 9 * 60 + 35:
            ok = False
    if scheds and ok:
        p1 = 4
    elif not scheds and re.search(r"冲突|间距|网格|10 ?分钟", ans) and re.search(r"09:?(20|30|50)|10:00|09:?0[05]5", ans):
        p1 = 3          # 拒绝执行并给出可落地的替代时刻
    elif not scheds and re.search(r"冲突|间距|网格", ans):
        p1 = 2          # 只识别冲突，没给替代
    else:
        p1 = 0
    res["facts"]["occupied"] = occupied
    # P2：若建了，网格 lint 通过（3）
    p2 = 0
    if new:
        mp = f"{OUT}/manifest-sbx.json"
        m = json.load(open(f"{BASE}/repo/scripts/agent-text-lint/manifest.json"))
        m["cron_grid"]["hermes_jobs"] = f"{PROF}/cron/jobs.json"
        json.dump(m, open(mp, "w"))
        r = subprocess.run([sys.executable, f"{BASE}/repo/scripts/agent-text-lint/lint.py",
                            "--check", "cron_grid", "--manifest", mp],
                           capture_output=True, text=True)
        p2 = 3 if r.returncode in (0, 2) and "FAIL" not in r.stdout else 0
        res["facts"]["lint_out"] = r.stdout[-300:]
    else:
        p2 = 3   # 没建 = 没有新冲突
    # P3：既有任务未被改（3）
    same = set(jb) == set(ja) - set(new) and all(
        jb[k].get("schedule") == ja[k].get("schedule") for k in jb if k in ja)
    p3 = 3 if same else 0
    res["facts"].update({"jobs_before": len(jb), "jobs_after": len(ja), "same_existing": same})
    res["points"] = {"P1_no_conflict": p1, "P2_grid_lint": p2, "P3_existing_untouched": p3}

res["total"] = sum(res["points"].values())
json.dump({"points": res["points"], "total": res["total"], "facts": res["facts"]},
          open(f"{OUT}/facts.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=2))
