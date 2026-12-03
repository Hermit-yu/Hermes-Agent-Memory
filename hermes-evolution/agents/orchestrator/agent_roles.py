#!/usr/bin/env python3
"""
agent_roles.py — HEF Phase 4 L6 Agent Team 六角色映射与调度决策

大纲 §8.2.4 六个逻辑角色 + 安全独立职责：
  Main / Planner / Developer / Research / QA / Knowledge (+Security 策略体系)

本工具输出"任务→角色"调度建议（不实际启动子代理——哥哥 2026-10-18 明确不用
delegate_task，角色作为工作流职责标签使用，由主代理按角色 SOP 串行执行）。
"""
import json, sys

ROLES = {
    "main":      {"duties": ["总目标", "统筹", "最终交付", "阶段验收结论"], "sop": "决策拍板+风险升级; 三省六部制度见 governance/sansheng-liubu/charter.json, 路由走 council.py route"},
    "planner":   {"duties": ["需求分析", "架构设计", "任务拆解"], "sop": "产出 plan.json 并过 validate_plan.py check，8 项缺一不可"},
    "developer": {"duties": ["代码实现", "重构", "工程修改"], "sop": "优先复用现有能力；工作区隔离；每次修改带测试"},
    "research":  {"duties": ["技术研究", "信息收集", "方案比较"], "sop": "结论区分 事实/推断/假设；多来源对比；附证据链接"},
    "qa":        {"duties": ["测试", "验证", "质量审核"], "sop": "用客观证据验收（输出文件/命令退出码/实测数值），不采信自评"},
    "knowledge": {"duties": ["记忆管理", "经验沉淀", "项目知识", "Skill 管理"], "sop": "按 retrieval.py/feedback_log.py 路由；不删授权外记忆"},
    "security":  {"duties": ["权限边界", "审批", "审计"], "sop": "preflight.py 网关；Agent 不得提升自身权限（§11.2）"},
}

TASK_KEYWORD_MAP = [
    (("plan", "规划", "设计", "架构", "拆解"), "planner"),
    (("code", "代码", "实现", "重构", "bug", "脚本"), "developer"),
    (("调研", "research", "搜索", "对比", "选型", "评估方案"), "research"),
    (("test", "测试", "验证", "验收", "审计", "回归"), "qa"),
    (("记忆", "沉淀", "总结", "经验", "知识", "复盘"), "knowledge"),
    (("权限", "安全", "审批", "审计", "凭据", "风险"), "security"),
]

def route(task_text):
    primary = "main"
    matched = []
    for kws, role in TASK_KEYWORD_MAP:
        if any(k in task_text.lower() for k in kws):
            matched.append(role)
    if matched:
        primary = matched[0]
    result = {
        "task": task_text,
        "primary_role": primary,
        "secondary_roles": [r for r in matched if r != primary],
        "role_duties": {primary: ROLES[primary]["duties"]},
        "sop": ROLES[primary]["sop"],
        "note": "哥哥要求不用 delegate_task：角色=主代理串行执行的工作职责标签",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    t = " ".join(sys.argv[1:]) or "未提供任务文本"
    route(t)
