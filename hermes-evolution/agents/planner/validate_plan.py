#!/usr/bin/env python3
"""
validate_plan.py — HEF Phase 4 L6 Planner 规划完整性校验器

大纲 §8.2.2 要求每个复杂任务开始前必须形成 8 项：
  1 目标说明 2 任务拆分 3 技术方案 4 执行步骤 5 依赖关系 6 风险分析 7 资源需求 8 验收标准

用法：
  python3 validate_plan.py check plan.json      # 校验完整性
  python3 validate_plan.py new plan.json         # 生成空白模板（含 8 项 + TASK ID 头）
"""
import json, sys, os
from datetime import datetime, timezone

REQUIRED = ["goal_statement", "task_breakdown", "technical_approach",
            "execution_steps", "dependencies", "risk_analysis",
            "resource_requirements", "acceptance_criteria"]

def new_plan(path):
    tpl = {
        "task_id": "TASK-???（由 task-tracker.py create 生成后回填）",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "layer": "L?",
        "governance": "G?",
        "goal_statement": "",
        "task_breakdown": [],
        "technical_approach": "",
        "execution_steps": [],
        "dependencies": [],
        "risk_analysis": [],
        "resource_requirements": "",
        "acceptance_criteria": "",
        "rollback_plan": ""
    }
    json.dump(tpl, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"template written to {path}")

def check(path):
    if not os.path.exists(path):
        print(json.dumps({"file": path, "status": "ERROR", "errors": ["计划文件不存在"]},
                         ensure_ascii=False, indent=2))
        sys.exit(2)
    p = json.load(open(path, encoding="utf-8"))
    errors, warnings = [], []
    for k in REQUIRED:
        v = p.get(k)
        if v is None:
            errors.append(f"缺少必填项: {k}")
        elif k in ("dependencies",):
            # 无依赖是合法状态，只查格式
            if not isinstance(v, list):
                errors.append(f"dependencies 必须为列表: {v!r}")
        elif isinstance(v, str) and not v.strip():
            errors.append(f"必填项为空: {k}")
        elif isinstance(v, list) and not v:
            errors.append(f"必填项为空列表: {k}")
    if not p.get("rollback_plan"):
        warnings.append("缺少回滚方案（重要变更必填，大纲铁律 4）")
    # 依赖检查：依赖必须是 task_id 字符串
    for d in p.get("dependencies", []):
        if not isinstance(d, str):
            errors.append(f"依赖项必须为字符串: {d!r}")
    status = "PASS" if not errors else "FAIL"
    report = {"file": path, "status": status, "errors": errors, "warnings": warnings}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if status == "PASS" else 1)

def main():
    if len(sys.argv) >= 3:
        if sys.argv[1] == "new":
            new_plan(sys.argv[2])
        elif sys.argv[1] == "check":
            check(sys.argv[2])
        else:
            sys.exit("usage: validate_plan.py {new|check} <path>")
    else:
        sys.exit("usage: validate_plan.py {new|check} <path>")

if __name__ == "__main__":
    main()
