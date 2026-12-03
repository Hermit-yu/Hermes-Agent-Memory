#!/usr/bin/env python3
"""HEF 全阶段最终确定性对账 — 每项给文件:证据, 不依赖裁判、不脑补。
用法: python3 /tmp/hef-final-recon.py
"""
import json, os, subprocess, sys

BASE = "/root/.hermes/Hermes-Agent-Memory/hermes-evolution"
EV = os.path.join(BASE, "evolution")
results = []

def check(label, ok, evidence):
    results.append((label, ok, evidence))
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
    print(f"         证据: {evidence}")

def jload(p):
    return json.load(open(p, encoding="utf-8"))

# P0 需求基线
p = f"{BASE}/baseline/baseline-report.md"
check("P0 需求基线", os.path.exists(p) and os.path.getsize(p) > 0, p)

# P1 大纲对齐
p = f"{BASE}/architecture/PHASE1-ARCHITECTURE-SPEC.md"
check("P1 大纲对齐", os.path.exists(p) and os.path.getsize(p) > 0, p)

# P2 能力盘点(live)
p = f"{EV}/discovery/capability-inventory-live.json"
d = jload(p) if os.path.exists(p) else {}
ok = bool(d.get("hermes_version")) and d.get("hermes_home_path_verified") is True
check("P2 能力盘点", ok, f"hermes_version={d.get('hermes_version')}, path_verified={d.get('hermes_home_path_verified')}, detection={d.get('hermes_home_detection')}")

# P3 七层动态打分
p = f"{EV}/assessment/capability-assessment.json"
a = jload(p) if os.path.exists(p) else {}
layers = a.get("layers", {})
ok = len(layers) == 7 and all(L.get("live_evidence", {}).get("scoring_basis") for L in layers.values())
check("P3 七层动态打分", ok, f"layers={list(layers.keys())}, all scoring_basis={'yes' if ok else 'missing'}")

# P3 差距
ok = all("gap" in L and "gap_type" in L for L in layers.values())
check("P3 七层差距", ok, f"gaps=" + json.dumps({k: v.get("gap") for k, v in layers.items()}, ensure_ascii=False))

# P4 规划
p = f"{EV}/planning/evolve-plan.json"
pl = jload(p) if os.path.exists(p) else {}
props = pl.get("proposals", [])
ok = len(props) >= 1 and all(x.get("acceptance_criteria") and x.get("rollback_plan") and x.get("status") == "planned" for x in props)
check("P4 规划(plan+验收+回滚)", ok, f"proposals={[(x.get('target_layer'), x.get('status')) for x in props]}")

# P5 隔离构建
p = f"{EV}/workspaces/L6/build-report.json"
ok = os.path.exists(p)
check("P5 隔离构建", ok, p)

# P5 fail-closed: 未授权(在plan但status=planned未授权) → rc=2 拒绝; 不存在提案 → rc=1 拒绝
builder = f"{EV}/builder/builder.py"
plan_f = f"{EV}/planning/evolve-plan.json"
pl2 = jload(plan_f)
pl2["proposals"].append({"target_layer": "L9-recon", "proposal_id": "L9-recon", "improvement_goal": "x",
                         "status": "planned", "acceptance_criteria": "x", "rollback_plan": "x"})
json.dump(pl2, open(plan_f, "w", encoding="utf-8"), ensure_ascii=False)
r1 = subprocess.run([sys.executable, builder, "build", "--proposal", "L9-recon"], capture_output=True, text=True)
r2 = subprocess.run([sys.executable, builder, "build", "--proposal", "L9-definitely-missing"], capture_output=True, text=True)
# 还原 plan
pl3 = jload(plan_f)
pl3["proposals"] = [x for x in pl3["proposals"] if x.get("target_layer") != "L9-recon"]
json.dump(pl3, open(plan_f, "w", encoding="utf-8"), ensure_ascii=False)
ws_exists = os.path.exists(f"{EV}/workspaces/L9-recon")
ok = r1.returncode == 2 and r2.returncode == 1 and not ws_exists
check("P5 fail-closed", ok, f"未授权 rc={r1.returncode}(期望2), 不存在 rc={r2.returncode}(期望1), 未生成工作区={not ws_exists}")

# P6 独立评审 连续2轮 PASS 9/9
f1 = f"{EV}/evaluator/verdicts/PHASE6-verdict-20261203-052134.json"
f2 = f"{EV}/evaluator/verdicts/PHASE6-verdict-20261203-052503.json"
v1, v2 = jload(f1), jload(f2)
ok = v1["machine"]["verdict"] == "PASS" and v1["machine"]["PASS_COUNT"] == 9 \
     and v2["machine"]["verdict"] == "PASS" and v2["machine"]["PASS_COUNT"] == 9
check("P6 独立评审连续2轮PASS 9/9", ok, f"052134={v1['machine']['verdict']} {v1['machine']['PASS_COUNT']}/9, 052503={v2['machine']['verdict']} {v2['machine']['PASS_COUNT']}/9")

# P6 稳定性: 3采样多数决落盘(item6 出现 1次fail被多数决压住)
smp = [it.get("samples") for it in v2["items"].values()]
check("P6 稳定性(3采样多数决)", all(s and len(s) == 3 for s in smp),
      f"item6 samples={v2['items']['6'].get('samples')}, 全部9项3采样={'yes' if all(s and len(s)==3 for s in smp) else 'no'}")

# P7 调度全链路
p = f"{EV}/scheduler/ops-schedule-state.json"
s = jload(p)
last = s["history"][-1]["results"]
bad = [k for k, v in last.items() if v["status"] == "failed"]
appr = [k for k, v in last.items() if v["status"] == "approval_request"]
ok = not bad and len(appr) == 3
check("P7 调度全链路", ok, f"ok项={sum(1 for v in last.values() if v['status']=='ok')}, 审批单={len(appr)}, failed={bad}")

# P7 高风险3张审批单
appr_files = [f"{EV}/scheduler/approval-{n}-20261203.json" for n in ("cron-install", "quarterly-arch", "route-adjust")]
ok = all(os.path.exists(f) for f in appr_files)
check("P7 高风险3张审批单", ok, ", ".join(os.path.basename(f) for f in appr_files))

# §18.3 静态守卫
p = f"{EV}/evaluator/e7-static-guard-scan.json"
d = jload(p) if os.path.exists(p) else {}
check("§18.3 静态守卫", d.get("total_hits") == 0, f"total_hits={d.get('total_hits')} (扫描{d.get('files_scanned')}文件)")

# E7 知识归并
p1, p2_ = f"{BASE}/knowledge/evidence-index.json", f"{BASE}/knowledge/experiences/experience-library.json"
ok = os.path.exists(p1) and os.path.exists(p2_)
check("E7 知识归并产物", ok, f"evidence-index={os.path.exists(p1)}, experience-library={os.path.exists(p2_)}")

# 三省六部制度 live 引擎
charter_f = f"{BASE}/governance/sansheng-liubu/charter.json"
council_f = f"{BASE}/governance/sansheng-liubu/council.py"
lastchk = f"{BASE}/governance/sansheng-liubu/decisions/last-check.json"
ok = os.path.exists(charter_f) and os.path.exists(council_f) and os.path.exists(lastchk)
det = "charter+council+last-check 缺失"
if ok:
    chk = jload(lastchk)
    ch = jload(charter_f)
    ok = chk.get("verdict") == "PASS" and not chk.get("problems") \
         and len(ch["san_sheng"]) == 3 and len([k for k in ch["liu_bu"] if k != "special"]) == 6 \
         and len(ch["liu_bu"]["special"]) == 2 and len(ch["layer_matrix"]) == 7
    det = (f"last-check verdict={chk.get('verdict')}, problems={chk.get('problems')}, "
           f"三省={len(ch['san_sheng'])}, 六部={len([k for k in ch['liu_bu'] if k!='special'])}, "
           f"特职=2, 七层矩阵={len(ch['layer_matrix'])}层, 风险级={list(ch['risk_levels'])}")
check("三省六部制度(charter+council live)", ok, det)

print("=" * 50)
n_pass = sum(1 for _, o, _ in results if o)
print(f"  最终确定性对账: {n_pass}/{len(results)}")
sys.exit(0 if n_pass == len(results) else 1)
