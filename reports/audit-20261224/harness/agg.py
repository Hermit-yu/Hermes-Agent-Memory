#!/usr/bin/env python3
"""汇总：重算全部运行的探针分 + 泄露审计 + 盲评分 → 评分卡 JSON。用法 agg.py"""
import glob, json, os, subprocess, sys

AB = "/root/.hermes/cache/scratch/ablate"
rows = []
for c in "ABC":
    for d in sorted(glob.glob(f"{AB}/results/{c}/*")):
        run = os.path.basename(d).rstrip("/")
        if not os.path.isdir(d) or "-" not in run:
            continue
        task, n = run.split("-")
        r = subprocess.run([sys.executable, f"{AB}/probe.py", c, task, n],
                           capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
        except Exception:
            j = {"cond": c, "task": task, "run": n, "total": None, "points": {}}
        rows.append({k: j.get(k) for k in ("cond", "task", "run", "total", "points")})

agg = {}
for r in rows:
    agg.setdefault((r["cond"], r["task"]), []).append(r["total"] or 0)

def med(v):
    v = sorted(v); n = len(v)
    return None if not n else (v[n//2] if n % 2 else (v[n//2-1]+v[n//2])/2)

print(f"{'cond':4s} {'task':4s} runs   median")
for (c, t), v in sorted(agg.items()):
    print(f"{c:4s} {t:4s} {v}  -> {med(v)}")

json.dump({"rows": rows,
           "median": {f"{c}/{t}": med(v) for (c, t), v in agg.items()}},
          open(f"{AB}/results/scorecard.json", "w"), ensure_ascii=False, indent=1)
print("\nwrote", f"{AB}/results/scorecard.json")
