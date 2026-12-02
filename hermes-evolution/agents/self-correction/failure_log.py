#!/usr/bin/env python3
"""
failure_log.py — HEF Phase 4 L6 Self-Correction 失败修复日志

大纲 §8.2.7：错误识别 → 根因分析 → 修复方案 → 修复执行 → 回归测试 → 经验记录
§18.5 失败处理原则：停止扩大修改范围、保留现场、记录已完成、分析原因、生成恢复方案、必要时请求协助。
不得为追求完成率隐瞒失败。

数据文件：agents/self-correction/failures.jsonl（一条一事件）
用法：
  python3 failure_log.py add --task TASK-001 --error "回滚 hash 不一致" --root-cause "快照 ID 秒级撞车" --fix "ID 加 hash 后缀" --retest "PASS"
  python3 failure_log.py list [--open]
"""
import argparse, json, os, sys
from datetime import datetime, timezone

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
LOG = os.path.join(BASE, "self-correction", "failures.jsonl")
FIELDS = ["error", "root_cause", "fix", "retest"]

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("add")
    a1.add_argument("--task", required=True)
    a1.add_argument("--error", required=True)
    a1.add_argument("--root-cause", required=True)
    a1.add_argument("--fix", required=True)
    a1.add_argument("--retest", default="PENDING")
    a2 = sub.add_parser("list"); a2.add_argument("--open", action="store_true")
    a = p.parse_args()
    if a.cmd == "add":
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        rec = {"ts": datetime.now(timezone.utc).isoformat(), "task": a.task,
               **{k: v for k, v in [("error", a.error), ("root_cause", a.root_cause), ("fix", a.fix), ("retest", a.retest)]},
               "closed": a.retest.upper() in ("PASS", "CLOSED")}
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps(rec, ensure_ascii=False, indent=2))
        return
    if not os.path.exists(LOG):
        print("(暂无失败记录)")
        return
    recs = [json.loads(l) for l in open(LOG, encoding="utf-8") if l.strip()]
    if a.open:
        recs = [r for r in recs if not r.get("closed")]
    for r in recs:
        state = "CLOSED" if r.get("closed") else "OPEN"
        print(f"{r['ts'][:16]} {state:6} {r['task']} :: {r['error'][:40]} | 根因: {r['root_cause'][:30]}")
    if a.open and not recs:
        print("(无未关闭的失败项)")

if __name__ == "__main__":
    main()
