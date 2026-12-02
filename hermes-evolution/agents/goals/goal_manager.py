#!/usr/bin/env python3
"""
goal_manager.py — HEF Phase 4 L6 Goal Manager 长期目标追踪

大纲 §8.2.8 长期跟踪：用户长期目标 / 项目目标 / 任务目标 / 阶段目标 / 未完成事项 / 目标优先级

数据文件：agents/goals/goals.json
用法：
  python3 goal_manager.py add --level project --title "HEF Phase 6 Evolution Engine" --owner main
  python3 goal_manager.py update --id G-001 --status in_progress
  python3 goal_manager.py list [--status open]
  python3 goal_manager.py open   # 只列未完成（open+in_progress）
"""
import argparse, json, os, sys
from datetime import datetime, timezone

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
GF = os.path.join(BASE, "goals", "goals.json")
LEVELS = ["user", "project", "task", "phase"]
STATUSES = ["open", "in_progress", "blocked", "done", "dropped"]

def load():
    if os.path.exists(GF):
        return json.load(open(GF, encoding="utf-8"))
    return {"goals": []}

def save(d):
    os.makedirs(os.path.dirname(GF), exist_ok=True)
    tmp = GF + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(tmp, GF)

def next_id(d):
    ids = [g.get("id", "").split("-")[-1] for g in d["goals"] if g.get("id", "").startswith("G-")]
    n = max([int(x) for x in ids if x.isdigit()], default=0) + 1
    return f"G-{n:03d}"

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("add")
    a1.add_argument("--level", required=True, choices=LEVELS)
    a1.add_argument("--title", required=True)
    a1.add_argument("--owner", default="main")
    a1.add_argument("--priority", default="normal")
    a2 = sub.add_parser("update"); a2.add_argument("--id", required=True); a2.add_argument("--status", required=True, choices=STATUSES)
    a3 = sub.add_parser("list"); a3.add_argument("--status", default=None)
    a4 = sub.add_parser("open")
    a = p.parse_args()
    d = load()
    if a.cmd == "add":
        g = {"id": next_id(d), "level": a.level, "title": a.title, "owner": a.owner,
             "priority": a.priority, "status": "open",
             "created": datetime.now(timezone.utc).isoformat(), "updated": ""}
        d["goals"].append(g); save(d)
        print(json.dumps(g, ensure_ascii=False, indent=2))
    elif a.cmd == "update":
        hit = next((g for g in d["goals"] if g["id"] == a.id), None)
        if not hit: sys.exit(f"ERROR: {a.id} not found")
        hit["status"] = a.status; hit["updated"] = datetime.now(timezone.utc).isoformat()
        save(d); print(json.dumps(hit, ensure_ascii=False, indent=2))
    elif a.cmd == "list":
        items = [g for g in d["goals"] if not a.status or g["status"] == a.status]
        for g in items:
            print(f"{g['id']} [{g['status']:11}] {g['level']:7} prio={g['priority']} — {g['title']}")
    elif a.cmd == "open":
        items = [g for g in d["goals"] if g["status"] in ("open", "in_progress", "blocked")]
        print(f"未完结目标 {len(items)} 条:")
        for g in items:
            print(f"  {g['id']} [{g['status']:11}] {g['level']:7} — {g['title']}")

if __name__ == "__main__":
    main()
