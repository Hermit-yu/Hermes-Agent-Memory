#!/usr/bin/env python3
"""
assess.py — HEF Phase 6 E2 能力评估 + E3 差距分析

读取 E1 产出的 live 能力清单，按七层成熟度打分（M1-M5，§14.1），
并对比目标成熟度输出差距。所有打分基于 live 证据，不凭空给分。

输出：evolution/assessment/capability-assessment.json
  - 每层: {layer, live_evidence, maturity(当前), target, gap, gap_type}
  - gap_type ∈ {missing, partial, config_disabled, weak, ok}
"""
import json, os, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
LIVE = os.path.join(BASE, "discovery", "capability-inventory-live.json")

def now():
    return datetime.now(timezone.utc).isoformat()

# 七层目标成熟度（来自 Phase 1 architecture/PHASE1-maturity.json 的 target）
TARGET = {"L1": 3, "L2": 3, "L3": 3, "L4": 3, "L5": 3, "L6": 4, "L7": 2}

def _exists(*parts):
    p = os.path.join(*parts)
    return os.path.exists(p)

def current_maturity(layer, live):
    """基于 live 证据打分 0-4 (P0-P4)，证据不足=保守低分（§14.1 不虚高）。
    每层的打分依据写进 evidence，可复查。"""
    ev = []
    if layer == "L1":
        n = len(live.get("providers_named", []))
        m = 3 if n >= 2 else (2 if n == 1 else 1)
        ev.append(f"providers_named={n}")
    elif layer == "L2":
        m = 3 if live.get("config_exists") else 1
        ev.append("config.yaml 存在(含 command_allowlist/basic_auth)" if live.get("config_exists") else "config 缺失")
    elif layer == "L3":
        cj = live.get("cron_jobs", 0)
        m = 3 if cj >= 2 else (2 if cj == 1 else 1)
        ev.append(f"cron_jobs={cj}, gateway listening={live.get('services',{}).get('hermes-gateway',{}).get('found')}")
    elif layer == "L4":
        sk = live.get("skills_with_SKILL_md", 0)
        m = 3 if sk >= 50 else (2 if sk >= 10 else 1)
        ev.append(f"skills_with_SKILL_md={sk}")
    elif layer == "L5":
        # 依据 knowledge/ 真实产物, 不硬编码 (knowledge 在 hermes-evolution/knowledge)
        k = os.path.abspath(os.path.join(HERE, "..", "..", "knowledge"))
        n_art = 0
        for f in ["user-profile/user-profile.json", "projects/projects.json",
                 "experiences/experience-library.json", "decisions/decision-records.md",
                 "retrieval.py", "feedback_log.py"]:
            if _exists(k, f):
                n_art += 1
        m = 3 if n_art >= 6 else (2 if n_art >= 4 else (1 if n_art >= 2 else 0))
        ev.append(f"knowledge 产物命中 {n_art}/6 (user-profile/projects/experiences/decisions/retrieval/feedback)")
    elif layer == "L6":
        # 依据 agents/ 真实产物 + 反思/失败/验收记录, 不硬编码
        import glob as _glob
        base6 = os.path.abspath(os.path.join(HERE, "..", "..", "agents"))
        arts = {
            "planner": _glob.glob(base6 + "/planner/*.py"),
            "orchestrator": _glob.glob(base6 + "/orchestrator/*.py"),
            "reflection": _glob.glob(base6 + "/reflection/*"),
            "goals": _glob.glob(base6 + "/goals/*.json"),
            "self-correction": _glob.glob(base6 + "/self-correction/*.jsonl"),
            "qa": _glob.glob(base6 + "/qa/*.py"),
        }
        n_roles = sum(1 for v in arts.values() if v)
        has_reflect = bool(_glob.glob(base6 + "/reflection/TASK-*.json"))
        has_fail = bool(arts["self-correction"])
        has_gate = bool(arts["qa"])
        m = 1 + min(n_roles, 4)
        m = min(m, 4)
        # 有真实反思+失败记录+验收门 才给 P3; 全角色+真实任务量验证后才 P4
        if n_roles >= 5 and has_reflect and has_fail and has_gate:
            m = 3
        else:
            m = min(m, 2)
        ev.append(f"角色工具 {n_roles}/6, reflect实例={has_reflect}, failure_log={has_fail}, 验收门={has_gate} → 需真实任务量验证才升 P4")
    else:  # L7
        ws = os.path.abspath(os.path.join(HERE, "..", "..", "layers", "L7-application", "workspaces.md"))
        m = 2 if _exists(ws) else 1
        ev.append(f"workspaces.md 存在={_exists(ws)}")
    return {"m": m, "evidence": ev}

def main():
    if not os.path.exists(LIVE):
        sys.exit("ERROR: 先运行 discover.py 生成 live 清单")
    live = json.load(open(LIVE, encoding="utf-8"))
    layers = {}
    for L, tgt in TARGET.items():
        r = current_maturity(L, live)
        cur, ev = r["m"], r["evidence"]
        gap = tgt - cur
        gap_type = "ok" if gap <= 0 else ("partial" if cur >= 2 else "weak")
        layers[L] = {
            "layer": L,
            "live_evidence": {
                "providers": len(live.get("providers_named", [])),
                "skills": live.get("skills_with_SKILL_md"),
                "cron": live.get("cron_jobs"),
                "config": live.get("config_exists"),
                "scoring_basis": ev,
            },
            "current_maturity": cur,
            "target_maturity": tgt,
            "gap": gap,
            "gap_type": gap_type,
        }
    out = {"assessed_at": now(), "engine": "E2+E3", "source": LIVE,
           "layers": layers,
           "note": "L6 目标 P4 但当前给 P3：闭环工具已建，需真实任务量积累验证后再升 P4（不自我打分虚高，§14.4）"}
    odir = os.path.join(BASE, "assessment"); os.makedirs(odir, exist_ok=True)
    opath = os.path.join(odir, "capability-assessment.json")
    json.dump(out, open(opath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(layers, ensure_ascii=False, indent=2))
    print(f"\n[saved] {opath}")

if __name__ == "__main__":
    main()
