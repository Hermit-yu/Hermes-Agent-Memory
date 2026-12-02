#!/usr/bin/env python3
"""
config_snapshot.py — HEF Phase 2 G5 Configuration 配置快照与版本管理

功能：
1. 读取 config.yaml 计算 SHA256
2. 生成带时间戳的快照记录（含完整配置内容 + hash）
3. 写入 governance/G5-configuration/config-snapshots/
4. 生成/更新 rollback-manifest.json (governance/G3-reliability/rollback-manifest.json)
"""

import hashlib, json, os, shutil, sys
from datetime import datetime, timezone

CONFIG_YAML = os.environ.get("HEF_CONFIG_PATH", "/root/.hermes/config.yaml")
BASE_EVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SNAPSHOTS_DIR = os.path.join(BASE_EVO, "governance", "G5-configuration", "config-snapshots")
MANIFEST = os.path.join(BASE_EVO, "governance", "G3-reliability", "rollback-manifest.json")

def now():
    return datetime.now(timezone.utc).isoformat()

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def load_manifest():
    if os.path.exists(MANIFEST):
        return json.load(open(MANIFEST, encoding="utf-8"))
    return {"config": {"current_hash": None, "history": []},
            "checkpoints": []}

def save_manifest(m):
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    tmp = MANIFEST + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)
    os.replace(tmp, MANIFEST)

def snapshot(action="auto", note=""):
    if not os.path.exists(CONFIG_YAML):
        sys.exit(f"ERROR: config not found at {CONFIG_YAML}")
    h = sha256_file(CONFIG_YAML)
    ts = now()
    snap_id = f"SNAP-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{h[:8]}"
    snap_path = os.path.join(SNAPSHOTS_DIR, f"{snap_id}.yaml")
    os.makedirs(SNAPSHOTS_DIR, exist_ok=True)
    shutil.copy2(CONFIG_YAML, snap_path)

    # 记录快照
    snap_rec = {"id": snap_id, "timestamp": ts, "hash": h, "file": snap_path, "action": action, "note": note}
    manifest = load_manifest()
    manifest["config"]["current_hash"] = h
    manifest["config"]["history"].append(snap_rec)
    # 限制历史长度
    manifest["config"]["history"] = manifest["config"]["history"][-50:]

    # 更新回滚清单
    manifest["checkpoints"].append({"id": snap_id, "type": "config_snapshot",
                                     "timestamp": ts, "hash": h, "action": action})
    manifest["checkpoints"] = manifest["checkpoints"][-100:]
    save_manifest(manifest)

    print(json.dumps(snap_rec, ensure_ascii=False, indent=2))
    return snap_rec

def list_snapshots():
    manifest = load_manifest()
    for s in manifest["config"]["history"]:
        print(f"{s['id']}  {s['timestamp']}  {s['hash'][:16]}  {s['action']}  {s['note']}")

def rollback(target_hash=None, target_id=None):
    manifest = load_manifest()
    hist = manifest["config"]["history"]
    if not hist:
        sys.exit("ERROR: no snapshots to rollback")
    target = None
    if target_id:
        target = next((s for s in hist if s["id"] == target_id), None)
    elif target_hash:
        target = next((s for s in hist if s["hash"] == target_hash), None)
    else:
        target = hist[-2] if len(hist) >= 2 else hist[-1]  # default: previous
    if not target:
        sys.exit("ERROR: target snapshot not found")
    # 执行回滚
    shutil.copy2(target["file"], CONFIG_YAML)
    new_hash = sha256_file(CONFIG_YAML)
    roll_id = f"ROLL-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    roll_rec = {"id": roll_id, "timestamp": now(), "rolled_to": target["id"],
                "target_hash": target["hash"], "result_hash": new_hash}
    manifest["checkpoints"].append({"id": roll_id, "type": "rollback", **roll_rec})
    manifest["config"]["current_hash"] = new_hash
    manifest["config"]["history"].append({"id": roll_id, "timestamp": roll_rec["timestamp"],
                                          "hash": new_hash, "file": CONFIG_YAML,
                                          "action": "rollback", "note": f"rolled to {target['id']}"})
    save_manifest(manifest)
    print(json.dumps(roll_rec, ensure_ascii=False, indent=2))

def main():
    import argparse
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot"); s.add_argument("--action", default="auto"); s.add_argument("--note", default=""); s.set_defaults(f=lambda a: snapshot(a.action, a.note))
    l = sub.add_parser("list"); l.set_defaults(f=lambda _: list_snapshots())
    r = sub.add_parser("rollback"); r.add_argument("--hash"); r.add_argument("--id"); r.set_defaults(f=lambda a: rollback(a.hash, a.id))
    a = p.parse_args()
    a.f(a)

if __name__ == "__main__":
    main()