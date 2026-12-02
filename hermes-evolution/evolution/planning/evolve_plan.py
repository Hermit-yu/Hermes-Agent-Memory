#!/usr/bin/env python3
"""
evolve_plan.py — HEF Phase 6 E4 进化规划器（改进提案生成）

读取 E2/E3 差距，对每个有 gap 的层生成改进提案（§10.2 E4 十要素：
改进目标/当前问题/预期效果/技术方案/依赖/实施步骤/风险分析/成本估计/验收标准/回滚方案）。
提案只到 planning 状态，**不得自动执行**（§10.3 APPROVAL GATE 在 BUILD 之前）。
构建与验证由人工授权 + 独立评审（§18.3 防止自我修改失控）。
"""
import json, os, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
ASSESS = os.path.join(BASE, "assessment", "capability-assessment.json")
OUT = os.path.join(BASE, "planning", "evolve-plan.json")

# 每层 gap → 改进动作模板（技术方案指向已建工具，不凭空造）
ACTIONS = {
    "L4": {
        "action": "技能分批接入 + 生命周期管理常态化",
        "technique": "用 skills/skill_lifecycle.py 管理重复任务产生的技能；每季清一次 draft 积压",
        "verify": "acceptance_gate.py 对已批准技能跑测试",
    },
    "L5": {
        "action": "上下文组装策略常态化 + 语义检索按需评估",
        "technique": "knowledge/retrieval.py assemble 在关键任务前调用；语义检索待有 embedding 服务再评估（§18.2 防膨胀）",
        "verify": "assemble 输出 token_estimate 稳定；maintain 扫描 0 未处理矛盾",
    },
    "L6": {
        "action": "用真实任务量验证六角色闭环，达 P4",
        "technique": "复杂任务走 planner→execute→reflect→failure_log→acceptance_gate 全链路；累计 ≥5 个真实任务后重评",
        "verify": "reflect.py check 全 PASS；acceptance_gate ≥ 通过率可量化",
    },
    "L7": {
        "action": "工作区按需扩充（非机械齐平）",
        "technique": "只在真实重复工作出现时新增工作区；复用现有 skill，不另造",
        "verify": "每个工作区七要素齐全且指向真实资产",
    },
}

def main():
    if not os.path.exists(ASSESS):
        sys.exit("ERROR: 先运行 assess.py")
    a = json.load(open(ASSESS, encoding="utf-8"))
    plans = []
    for L, d in a["layers"].items():
        if d["gap"] <= 0:
            continue
        act = ACTIONS.get(L, {"action": "需人工分析", "technique": "—", "verify": "人工定义验收"})
        plans.append({
            "target_layer": L,
            "improvement_goal": f"{L} 从 P{d['current_maturity']} 提到 P{d['target_maturity']}",
            "current_problem": f"gap_type={d['gap_type']}，live 证据: {d['live_evidence']}",
            "expected_effect": act["action"],
            "technical_approach": act["technique"],
            "dependencies": [],
            "implementation_steps": [f"1. {act['action']}"],
            "risk_analysis": "仅改进化项目自身产物，不触碰生产配置；低风险",
            "cost_estimate": "低（复用已建工具，无新增基础设施）",
            "acceptance_criteria": act["verify"],
            "rollback_plan": "删 hermes-evolution 下对应产物即可，无生产影响",
            "status": "planned",          # 停在 planned，等 APPROVAL GATE
        })
    out = {"planned_at": datetime.now(timezone.utc).isoformat(),
           "engine": "E4 Evolution Planner",
           "proposals": plans,
           "gate": "所有提案停留 planned 状态；BUILD 前须人工批准（§10.3）"}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"\n[saved] {OUT}")
    print(f"\n待批准提案 {len(plans)} 项，均未自动执行")

if __name__ == "__main__":
    main()
