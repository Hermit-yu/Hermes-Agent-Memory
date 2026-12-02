#!/usr/bin/env python3
"""
observability_report.py — HEF Phase 2 G1 Observability 可观测性聚合

聚合三个数据源，产出人类可读 + 机器可读的运行报告：
  1. audit.jsonl   （G1 审计日志，对齐 METRICS.md 字段）
  2. tasks/*.json  （L3 任务生命周期状态）
  3. rollback-manifest.json （G5/G3 配置变更与回滚记录）

指标（对齐 METRICS.md §统计口径）：
  auditTotal / highRiskCount / highRiskApprovedCount / highRiskDeniedCount
  严格 preflight 覆盖率（unique op 交集口径）

用法：
  python3 observability_report.py            # 输出到 stdout (markdown)
  python3 observability_report.py --json     # 输出机器可读 JSON
"""
import json, os, argparse, glob
from datetime import datetime, timezone
from collections import Counter

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
AUDIT = os.path.join(BASE, "governance", "G1-observability", "audit.jsonl")
TASKS = glob.glob(os.path.join(BASE, "layers", "L3-runtime", "tasks", "*.json"))
MANIFEST = os.path.join(BASE, "governance", "G3-reliability", "rollback-manifest.json")

def now(): return datetime.now(timezone.utc).isoformat()

def read_audit():
    if not os.path.exists(AUDIT): return []
    out = []
    for line in open(AUDIT, encoding="utf-8"):
        line = line.strip()
        if not line: continue
        try: out.append(json.loads(line))
        except: out.append({"_malformed": True, "raw": line})
    return out

def compute_metrics(recs):
    valid = [r for r in recs if not r.get("_malformed")]
    m = {
        "auditTotal": len(valid),
        "malformed": len(recs) - len(valid),
        "ops": Counter(r.get("operation","?") for r in valid),
    }
    # 严格口径：high-risk op 集合 ∩ preflight 相关 op 集合
    high = set()
    preflight = set()
    approved = denied = 0
    for r in valid:
        op = r.get("operation","")
        risk = str(r.get("risk_level","")).upper()
        dec = str(r.get("decision","")).lower()
        if "preflight" in op or dec in ("allow","deny","require_approval"):
            preflight.add(op)
        if risk == "L3" or risk == "L4":
            high.add(op)
            if dec == "allow": approved += 1
            if dec == "deny": denied += 1
    m["highRiskCount"] = len(high)
    m["highRiskOps"] = sorted(high)
    m["uniquePreflightOps"] = sorted(preflight)
    inter = sorted(high & preflight)
    m["strictPreflightCoverage"] = round(len(inter)/len(high), 4) if high else "N/A"
    m["strictIntersectOps"] = inter
    return m

def task_states():
    out = []
    for f in TASKS:
        t = json.load(open(f, encoding="utf-8"))
        out.append({"task_id": t["task_id"], "status": t["status"],
                    "priority": t.get("priority"), "checkpoints": len(t.get("checkpoints",[])),
                    "goal": t["goal"][:60]})
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    recs = read_audit()
    m = compute_metrics(recs)
    m["ops"] = dict(m["ops"])
    tasks = task_states()
    manifest = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {"config": {"history": []}, "checkpoints": []}
    result = {
        "generated_at": now(),
        "metrics": m,
        "tasks": tasks,
        "config_changes": len(manifest.get("config",{}).get("history",[])),
        "rollback_events": [c for c in manifest.get("checkpoints",[]) if c.get("type")=="rollback"],
    }
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    # markdown
    print(f"# G1 可观测性报告\n生成: {now()}\n")
    print(f"- 审计记录总数 (auditTotal): {m['auditTotal']}，畸形 {m['malformed']}")
    print(f"- 高风险 op 数: {m['highRiskCount']}: {m['highRiskOps']}")
    print(f"- 严格 preflight 覆盖率: {m['strictPreflightCoverage']}")
    print(f"- 操作分布: {m['ops']}")
    print(f"\n## 任务状态 ({len(tasks)})")
    for t in tasks:
        print(f"- {t['task_id']} [{t['status']}] prio={t['priority']} cp={t['checkpoints']} — {t['goal']}")
    print(f"\n## 配置/回滚")
    print(f"- 配置变更次数: {result['config_changes']}")
    for r in result["rollback_events"]:
        print(f"- 回滚 {r.get('id')}: rolled_to={r.get('rolled_to')} result_hash={r.get('result_hash','')[:16]}")

if __name__ == "__main__":
    main()