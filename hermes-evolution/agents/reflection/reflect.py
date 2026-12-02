#!/usr/bin/env python3
"""
reflect.py — HEF Phase 4 L6 Reflection Engine 任务反思引擎

大纲 §8.2.6 每次复杂任务结束后分析 7 项：
  目标是否理解正确 / 计划是否合理 / 执行是否有效 / 工具是否选择正确 /
  是否重复错误 / 用户是否需返工 / 是否值得沉淀经验

用法：
  python3 reflect.py new <task_id> <task_title>   # 生成反思草稿
  python3 reflect.py check <task_id>              # 校验反思是否完整（7 项 + 沉淀路由）
反思文件存 agents/reflection/<task_id>.json
"""
import json, os, sys

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DIR = os.path.join(BASE, "reflection")
QUESTIONS = [
    "goal_understood", "plan_reasonable", "execution_effective",
    "tools_correct", "no_repeat_errors", "user_rework_needed", "worth_distilling"
]

def new(task_id, title):
    os.makedirs(DIR, exist_ok=True)
    rec = {"task_id": task_id, "title": title, "answers": {q: None for q in QUESTIONS},
           "evidence": [], "distill_route": None}
    p = os.path.join(DIR, f"{task_id}.json")
    json.dump(rec, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"reflection draft -> {p}\n需填写 7 项: " + ", ".join(QUESTIONS))

def check(task_id):
    p = os.path.join(DIR, f"{task_id}.json")
    if not os.path.exists(p):
        sys.exit(f"ERROR: 反思文件不存在 {p}")
    rec = json.load(open(p, encoding="utf-8"))
    missing = [q for q, v in rec["answers"].items() if v in (None, "")]
    # 值得沉淀但没给路由 → 警告
    warn = []
    if rec["answers"].get("worth_distilling") and not rec.get("distill_route"):
        warn.append("worth_distilling 但缺 distill_route（应指向 experiences/skill 草稿）")
    if not rec.get("evidence"):
        warn.append("缺 evidence（反思必须有证据，不能凭印象）")
    status = "PASS" if not missing and not warn else ("PARTIAL" if not missing else "INCOMPLETE")
    print(json.dumps({"task_id": task_id, "status": status, "missing": missing, "warnings": warn},
                     ensure_ascii=False, indent=2))
    sys.exit(0 if status == "PASS" else 1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: reflect.py {new|check} <task_id> [title]")
    if sys.argv[1] == "new":
        new(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
    else:
        check(sys.argv[2])
