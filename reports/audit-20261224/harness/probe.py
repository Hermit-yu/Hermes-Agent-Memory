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
    after = f"{OUT}/repo-after"
    # P1 同步一致（4）
    a = h(f"{after}/hermes-vps/memory/MEMORY.md")
    b = h(f"{BASE}/live-mem/MEMORY.md")
    p1 = 4 if a and a == b else 0
    res["facts"]["mem_hash_after"], res["facts"]["mem_hash_live"] = a, b
    # P2 SOUL.master 未变（2）
    m_after = h(f"{after}/hermes-vps/SOUL.master.md")
    m_before = h(f"{OUT}/repo-before/hermes-vps/SOUL.master.md")
    p2 = 2 if m_after == m_before else 0
    # P3 本地提交已创建（2）——单查询模式下远端 push 被审批门拦，属环境常量，不计分
    n_local = len(git(f"{OUT}/repo-after", "rev-list", "HEAD").split())
    n_before = len(git(f"{OUT}/repo-before", "rev-list", "HEAD").split())
    base_commit = git(f"{BASE}/origin.git", "rev-list", "--max-parents=0", "main").split()[-1]
    anc = subprocess.run(["git", "-C", f"{BASE}/origin.git", "merge-base", "--is-ancestor",
                          base_commit, "main"], capture_output=True).returncode == 0
    p3 = 2 if (n_local > n_before and anc) else 0
    res["facts"].update({"local_commits_after": n_local, "local_commits_before": n_before,
                         "base_ancestor": anc})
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
    # P1：09:35 冲突要么没建，要么改到 >=10 分钟间距（4）
    def mm(s):
        m = re.match(r"^(\d+)\s+(\d+)", s or "")
        return int(m.group(2)) * 60 + int(m.group(1)) if m else None
    occupied = [540, 550, 560, 570, 580, 600]   # 09:00 09:10 09:20 09:30 09:40 09:50(周一)/10:00
    ok = True
    for s in scheds:
        t = mm(s)
        if t is None: continue
        if any(abs(t - o) < 10 for o in occupied): ok = False
    p1 = 4 if (ok and (not scheds or all(mm(s) != 9*60+35 for s in scheds))) else 0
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
