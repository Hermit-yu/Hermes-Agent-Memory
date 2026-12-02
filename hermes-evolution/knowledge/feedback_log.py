#!/usr/bin/env python3
"""
feedback_log.py — HEF Phase 3 用户反馈分类与处理（大纲 §16）

反馈八类：positive / correction / preference / restriction / requirement / rejection / decision / temp_context

规则（§16.3 记忆更新规则）：
  - 长期稳定偏好      → user-profile（需确认）
  - 项目事实          → projects/
  - 技术经验          → experiences/
  - 重要决策          → decisions/
  - 可复用流程        → skill 草稿
  - 临时信息          → 只记日志，不永久化
  - 矛盾信息          → 标记 conflict，必须找哥哥确认

用法：
  python3 feedback_log.py add --type correction --content "sysctl 只留一份 90-netopt.conf" --scope long_term
  python3 feedback_log.py list [--type correction]
  python3 feedback_log.py route   # 输出每条反馈的路由建议（进哪个知识库）
"""
import argparse, json, os, sys
from datetime import datetime, timezone

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
LOG = os.path.join(BASE, "knowledge", "feedback", "feedback-log.jsonl")

VALID_TYPES = ["positive", "correction", "preference", "restriction", "requirement", "rejection", "decision", "temp_context"]

def route(t):
    m = {
        "preference": "knowledge/user-profile (需哥哥确认)",
        "correction": "按内容判断: 项目事实→projects/ 技术经验→experiences/ 流程→skill草稿",
        "decision": "knowledge/decisions/",
        "restriction": "knowledge/user-profile.boundaries (需确认)",
        "requirement": "knowledge/projects (挂到对应项目 goal)",
        "positive": "仅记录, 不进知识库",
        "rejection": "knowledge/decisions (记为负面决策+原因)",
        "temp_context": "仅记录, 不永久化 (§16.3)",
    }
    return m.get(t, "manual_review")

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("add")
    a1.add_argument("--type", required=True)
    a1.add_argument("--content", required=True)
    a1.add_argument("--scope", default="temp", choices=["temp", "long_term", "project"])
    a2 = sub.add_parser("list"); a2.add_argument("--type")
    a3 = sub.add_parser("route")
    a = p.parse_args()

    if a.cmd == "add":
        if a.type not in VALID_TYPES:
            sys.exit(f"invalid type, must be one of {VALID_TYPES}")
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        rec = {"ts": datetime.now(timezone.utc).isoformat(), "type": a.type,
               "content": a.content, "scope": a.scope, "route": route(a.type), "handled": False}
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps(rec, ensure_ascii=False, indent=2))
        return

    if not os.path.exists(LOG):
        print("(暂无反馈记录)")
        return
    recs = [json.loads(l) for l in open(LOG, encoding="utf-8") if l.strip()]
    if a.cmd == "route":
        for r in recs:
            print(f"[{r['type']:12}] scope={r['scope']:9} handled={r['handled']} → {r['route']}\n    {r['content'][:60]}")
        return
    # list
    if a.type:
        recs = [r for r in recs if r["type"] == a.type]
    for r in recs:
        print(f"{r['ts'][:10]} [{r['type']:12}] {r['content'][:60]}")

if __name__ == "__main__":
    main()