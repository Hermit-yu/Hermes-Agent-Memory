#!/usr/bin/env python3
"""
task-tracker.py — HEF Phase 2 L3 Runtime 统一任务追踪器

任务生命周期（大纲 §5.2.3）：
CREATED → ANALYZING → PLANNED → APPROVED → QUEUED → RUNNING → VALIDATING → COMPLETED

异常状态：
WAITING_APPROVAL / WAITING_INPUT / PAUSED / RETRYING / FAILED / CANCELLED / RECOVERY_REQUIRED

持久化：tasks/*.json（本机文件，非 DB）
用法：
  python3 task-tracker.py create --goal "..." --type runtime --priority high
  python3 task-tracker.py update --id TASK-001 --status PLANNED
  python3 task-tracker.py checkpoint --id TASK-001 --step 2 --position "..." --files '["a"]' --result "..."
  python3 task-tracker.py list
  python3 task-tracker.py show --id TASK-001
  python3 task-tracker.py recover --id TASK-001
"""

import argparse, json, os, sys
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
TASKS_DIR = os.path.join(BASE, "tasks")
AUDIT_LOG = os.path.join(BASE, "..", "..", "governance", "G1-observability", "audit.jsonl")
IRREVERSIBLE_OPS = {"delete", "remove", "config_change", "permission_change", "rollback"}

VALID = {
    "CREATED": {"ANALYZING", "QUEUED", "FAILED", "CANCELLED"},
    "ANALYZING": {"PLANNED", "FAILED", "CANCELLED"},
    "PLANNED": {"APPROVED", "WAITING_APPROVAL", "FAILED", "CANCELLED"},
    "WAITING_APPROVAL": {"APPROVED", "PLANNED", "CANCELLED"},
    "APPROVED": {"QUEUED", "FAILED", "CANCELLED"},
    "QUEUED": {"RUNNING", "FAILED", "CANCELLED"},
    "RUNNING": {"VALIDATING", "WAITING_INPUT", "PAUSED", "RETRYING", "FAILED", "RECOVERY_REQUIRED"},
    "VALIDATING": {"COMPLETED", "FAILED", "RETRYING", "RECOVERY_REQUIRED"},
    "PAUSED": {"RUNNING", "CANCELLED"},
    "WAITING_INPUT": {"RUNNING", "CANCELLED"},
    "RETRYING": {"RUNNING", "FAILED", "CANCELLED"},
    "RECOVERY_REQUIRED": {"RUNNING", "FAILED", "CANCELLED"},
    "COMPLETED": set(),
    "FAILED": {"RUNNING", "RECOVERY_REQUIRED"},
    "CANCELLED": set(),
}

def now():
    return datetime.now(timezone.utc).isoformat()

def append_audit(entry):
    os.makedirs(os.path.dirname(AUDIT_LOG), exist_ok=True)
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def task_path(task_id):
    return os.path.join(TASKS_DIR, f"{task_id}.json")

def load(task_id):
    p = task_path(task_id)
    if not os.path.exists(p):
        sys.exit(f"ERROR: task {task_id} not found")
    return json.load(open(p, encoding="utf-8"))

def save(t):
    os.makedirs(TASKS_DIR, exist_ok=True)
    tmp = task_path(t["task_id"]) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False, indent=2)
    os.replace(tmp, task_path(t["task_id"]))

def next_id():
    os.makedirs(TASKS_DIR, exist_ok=True)
    ids = [f for f in os.listdir(TASKS_DIR) if f.startswith("TASK-") and f.endswith(".json")]
    nums = sorted(int(f.split("-")[1].split(".")[0]) for f in ids) if ids else []
    n = (nums[-1] + 1) if nums else 1
    return f"TASK-{n:03d}"

def cmd_create(a):
    t = {
        "task_id": next_id(),
        "goal": a.goal,
        "type": a.type,
        "status": "CREATED",
        "priority": a.priority,
        "agent": a.agent,
        "created_at": now(),
        "updated_at": now(),
        "dependencies": [],
        "acceptance_criteria": a.acceptance or "",
        "final_result": None,
        "checkpoints": [],
    }
    save(t)
    append_audit({"ts": now(), "actor": "hef", "operation": "task_create",
                  "object": t["task_id"], "result": "success"})
    print(json.dumps(t, ensure_ascii=False, indent=2))

def cmd_update(a):
    t = load(a.id)
    old = t["status"]
    if a.status not in VALID.get(old, set()):
        sys.exit(f"ERROR: invalid transition {old} -> {a.status}")
    t["status"] = a.status
    t["updated_at"] = now()
    save(t)
    append_audit({"ts": now(), "actor": "hef", "operation": "task_update",
                  "object": a.id, "from": old, "to": a.status, "result": "success"})
    print(json.dumps(t, ensure_ascii=False, indent=2))

def cmd_checkpoint(a):
    t = load(a.id)
    cp = {
        "ts": now(),
        "step": a.step,
        "position": a.position,
        "files": json.loads(a.files) if a.files else [],
        "test_result": a.result or "",
        "next": a.next_step or "",
    }
    t["checkpoints"].append(cp)
    t["updated_at"] = now()
    save(t)
    append_audit({"ts": now(), "actor": "hef", "operation": "checkpoint",
                  "object": a.id, "step": a.step, "result": "success"})
    print(json.dumps(cp, ensure_ascii=False, indent=2))

def cmd_list(a):
    os.makedirs(TASKS_DIR, exist_ok=True)
    for f in sorted(os.listdir(TASKS_DIR)):
        if f.endswith(".json"):
            t = json.load(open(os.path.join(TASKS_DIR, f), encoding="utf-8"))
            print(f"{t['task_id']}  [{t['status']:<16}] {t['type']:<10} {t['priority']:<6} {t['goal'][:50]}")

def cmd_show(a):
    print(json.dumps(load(a.id), ensure_ascii=False, indent=2))

def cmd_recover(a):
    """恢复检查：不可逆操作是否已执行，避免重复执行。"""
    t = load(a.id)
    already = []
    for cp in t.get("checkpoints", []):
        if any(op in cp.get("position", "").lower() or op in cp.get("next", "").lower()
               for op in IRREVERSIBLE_OPS):
            already.append(cp)
    report = {
        "task_id": a.id,
        "status": t["status"],
        "irreversible_markers_found": len(already),
        "safe_to_resume": len(already) == 0,
        "note": "若发现不可逆操作已执行，禁止自动重试，须人工确认" if already else "未发现不可逆操作痕迹，可在保留现场基础上恢复",
    }
    append_audit({"ts": now(), "actor": "hef", "operation": "recover_check",
                  "object": a.id, "result": "safe" if not already else "manual_required"})
    print(json.dumps(report, ensure_ascii=False, indent=2))

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create"); c.add_argument("--goal", required=True); c.add_argument("--type", default="runtime"); c.add_argument("--priority", default="normal"); c.add_argument("--agent", default="main"); c.add_argument("--acceptance", default=""); c.set_defaults(f=cmd_create)
    u = sub.add_parser("update"); u.add_argument("--id", required=True); u.add_argument("--status", required=True); u.set_defaults(f=cmd_update)
    ck = sub.add_parser("checkpoint"); ck.add_argument("--id", required=True); ck.add_argument("--step", type=int, required=True); ck.add_argument("--position", default=""); ck.add_argument("--files", default="[]"); ck.add_argument("--result", default=""); ck.add_argument("--next-step", dest="next_step", default=""); ck.set_defaults(f=cmd_checkpoint)
    l = sub.add_parser("list"); l.set_defaults(f=cmd_list)
    sh = sub.add_parser("show"); sh.add_argument("--id", required=True); sh.set_defaults(f=cmd_show)
    r = sub.add_parser("recover"); r.add_argument("--id", required=True); r.set_defaults(f=cmd_recover)
    a = p.parse_args()
    a.f(a)

if __name__ == "__main__":
    main()