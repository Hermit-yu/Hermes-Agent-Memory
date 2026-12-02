#!/usr/bin/env python3
"""E7 — Knowledge Consolidator（HEF Phase 6 大纲 E7, 非静态守卫）

整理进化闭环的知识沉淀, 全部落盘到 knowledge/ 库:
- 本次改进经验 (experiences/)
- 新增能力说明 (experiences/ 内 capability-notes)
- 失败原因 (experiences/failures.jsonl, 追加)
- 验收证据 (knowledge/evidence-index.json, 可追溯索引)
- 项目知识更新 (projects/projects.json)

原则: 只增不删; 每条记录带来源文件路径(可追溯); 不脑补(没发生的不记)。
用法:
  python3 consolidate.py run            # 汇总当前 evolution/ 产物 → knowledge/
  python3 consolidate.py selftest       # 验证产物齐全 + 可追溯
"""
import json, os, sys, glob, re
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
KDIR = os.path.abspath(os.path.join(BASE, "..", "knowledge"))

def now():
    return datetime.now(timezone.utc).isoformat()

def collect():
    """从 evolution/ 收集: 构建报告 / 评审 verdict / 提案 / 评估 → 知识条目。
    每条带 source 路径(可追溯), 缺的不脑补。"""
    out = {"consolidated_at": now(), "items": []}
    def add(kind, src, data):
        out["items"].append({"kind": kind, "source": src, "ts": now(), "data": data})

    # 1) 构建报告(E5) → 经验 + 失败原因
    for f in sorted(glob.glob(os.path.join(BASE, "workspaces", "*", "build-report.json"))):
        try:
            b = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        add("build", f, {
            "proposal": b.get("proposal_id"), "status": b.get("status"),
            "build_rc": b.get("build_rc"), "test_rc": b.get("test_rc"),
            "guard": b.get("guard")})
        if b.get("status") == "FAILED":
            add("failure", f, {"proposal": b.get("proposal_id"), "reason": b.get("rollback") or "build/test/guard 未通过",
                                "detail": {"build_rc": b.get("build_rc"), "test_rc": b.get("test_rc"), "guard": b.get("guard")}})

    # 2) 独立评审 verdict(E6) → 经验 + 失败原因(评审 FAIL 项)
    vdir = os.path.join(BASE, "evaluator", "verdicts")
    for f in sorted(glob.glob(os.path.join(vdir, "PHASE*-verdict-*.json"))):
        try:
            v = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        machine = v.get("machine") or {}
        add("review", f, {"verdict": machine.get("verdict"), "PASS_COUNT": machine.get("PASS_COUNT"),
                          "FAIL_COUNT": machine.get("FAIL_COUNT"), "source_judge": machine.get("source")})
        if machine.get("verdict") == "FAIL":
            fails = machine.get("fails")
            add("failure", f, {"kind": "review_fail", "fails": fails, "note": "独立评审判定未全通过, 保留 FAIL 原因供改进"})

    # 3) 进化提案(E4) → 改进记录
    plan = os.path.join(BASE, "planning", "evolve-plan.json")
    if os.path.exists(plan):
        p = json.load(open(plan, encoding="utf-8"))
        for prop in p.get("proposals", []):
            add("proposal", plan, {"layer": prop.get("target_layer"), "goal": prop.get("improvement_goal"),
                                   "status": prop.get("status"), "rollback_plan": prop.get("rollback_plan")})

    # 4) 能力评估(E2/E3) → 能力现状快照
    assess = os.path.join(BASE, "assessment", "capability-assessment.json")
    if os.path.exists(assess):
        a = json.load(open(assess, encoding="utf-8"))
        snap = {k: {"cur": v.get("current_maturity"), "tgt": v.get("target_maturity"), "gap": v.get("gap")}
                for k, v in a.get("layers", {}).items()}
        add("capability_snapshot", assess, snap)
    return out

def write_experience(col):
    """经验 + 失败原因 追加进 experiences/。"""
    edir = os.path.join(KDIR, "experiences")
    os.makedirs(edir, exist_ok=True)
    lib = os.path.join(edir, "experience-library.json")
    entries = json.load(open(lib)) if os.path.exists(lib) else {}
    entries.setdefault("experiences", [])
    entries.setdefault("failures", [])
    for it in col["items"]:
        if it["kind"] == "failure":
            entries["failures"].append({"ts": it["ts"], "source": it["source"], **{k: v for k, v in it["data"].items()}})
        else:
            entries["experiences"].append({"ts": it["ts"], "kind": it["kind"], "source": it["source"], **it["data"]})
    entries.setdefault("consolidated_at", now())
    json.dump(entries, open(lib, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return lib

def write_evidence_index(col):
    """验收证据索引: 每个知识条目 → 来源文件路径(可追溯)。"""
    idx = {"index_generated_at": now(), "count": len(col["items"]),
           "evidence": [{ "kind": i["kind"], "source": i["source"], "exists": os.path.exists(i["source"]) } for i in col["items"]]}
    out = os.path.join(KDIR, "evidence-index.json")
    json.dump(idx, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out, idx

def update_projects(col):
    """项目知识更新: 记录 HEF 项目当前进化状态。"""
    pd = os.path.join(KDIR, "projects")
    os.makedirs(pd, exist_ok=True)
    pj = os.path.join(pd, "projects.json")
    projects = json.load(open(pj)) if os.path.exists(pj) else {"projects": []}
    proj = next((p for p in projects.get("projects", []) if p.get("name") == "HEF-evolution"), None)
    if proj is None:
        proj = {"name": "HEF-evolution", "path": os.path.abspath(os.path.join(KDIR, "..")), "description": "Hermes 自我提升框架"}
        projects["projects"].append(proj)
    proj["last_consolidated_at"] = now()
    proj["open_proposals"] = [i["data"].get("layer") for i in col["items"] if i["kind"] == "proposal" and i["data"].get("status") == "planned"]
    json.dump(projects, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return pj

def run():
    col = collect()
    w1 = write_experience(col)
    w2, idx = write_evidence_index(col)
    w3 = update_projects(col)
    missing = [e["source"] for e in idx["evidence"] if not e["exists"]]
    summary = {
        "consolidated_at": now(),
        "items": len(col["items"]),
        "kinds": sorted(set(i["kind"] for i in col["items"])),
        "failures_recorded": sum(1 for i in col["items"] if i["kind"] == "failure"),
        "wrote": [w1, w2, w3],
        "evidence_missing": missing,
        "status": "PASS" if not missing else "INCOMPLETE",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    sys.exit(0 if summary["status"] == "PASS" else 3)

def selftest():
    """验证: 知识库文件存在 + 证据索引可追溯(每个 source 路径真实存在)。"""
    ok = True
    for rel in ["experiences/experience-library.json", "evidence-index.json", "projects/projects.json", "decisions/decision-records.md"]:
        p = os.path.join(KDIR, rel)
        ex = os.path.exists(p)
        print(f"  {'OK ' if ex else 'MISS'} {rel}")
        ok = ok and ex
    idxp = os.path.join(KDIR, "evidence-index.json")
    if os.path.exists(idxp):
        idx = json.load(open(idxp))
        missing = [e["source"] for e in idx.get("evidence", []) if not os.path.exists(e["source"])]
        print(f"  evidence-index: {idx.get('count')} entries, missing_paths={len(missing)}")
        ok = ok and not missing
    print("SELFTEST:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "selftest":
        selftest()
    else:
        run()
