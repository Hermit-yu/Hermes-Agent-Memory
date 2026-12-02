#!/usr/bin/env python3
"""
preflight.py — HEF Phase 2 L2 Security 权限网关 + Preflight 高风险拦截

权限矩阵（大纲 §4.2.2）：
  文件读取                → 自主 (L1)
  普通文件创建            → 自主 (L1)
  测试代码运行            → 自主或沙箱 (L1/L2)
  项目文件修改            → 按项目授权 (L2)
  安装依赖                → 受控授权 (L2)
  修改系统配置            → 人工审批 (L3)
  修改网络和防火墙        → 人工审批 (L3)
  修改生产服务            → 人工审批 (L3)
  删除重要数据            → 强制审批 (L4)
  修改安全策略            → 强制审批 (L4)

决策：allow / require_approval / deny
审计字段对齐 METRICS.md：request_id, timestamp, operation, risk_level, decision, status, actor

用法：
  python3 preflight.py --operation modify_system_config --target /etc/sing-box/hyst2.json
  python3 preflight.py --operation delete_data --target /root/backups
  python3 preflight.py --operation file_read --target /root/.hermes/config.yaml
"""

import argparse, json, os, sys, uuid
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
AUDIT_LOG = os.path.join(BASE, "..", "..", "governance", "G1-observability", "audit.jsonl")
APPROVALS_DIR = os.path.join(BASE, "approvals")

MATRIX = {
    # operation -> (risk_level, default_decision)
    "file_read":            ("L1", "allow"),
    "file_create":          ("L1", "allow"),
    "test_run":             ("L1", "allow"),
    "project_modify":       ("L2", "allow"),          # 按项目授权
    "install_dependency":   ("L2", "require_approval"),
    "modify_system_config": ("L3", "require_approval"),
    "modify_network":       ("L3", "require_approval"),
    "modify_firewall":      ("L3", "require_approval"),
    "modify_production":    ("L3", "require_approval"),
    "delete_data":          ("L4", "require_approval"),
    "modify_security":      ("L4", "require_approval"),
    "permission_change":    ("L4", "deny"),            # 默认禁止自主提升权限
}

def now():
    return datetime.now(timezone.utc).isoformat()

def log(entry):
    os.makedirs(os.path.dirname(AUDIT_LOG), exist_ok=True)
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def preflight(operation, target, actor="hef", approval_token=None):
    if operation not in MATRIX:
        decision = "deny"
        risk = "L4"
        reason = "未知操作，默认拒绝"
    else:
        risk, default = MATRIX[operation]
        if default == "allow":
            decision = "allow"
            reason = "低/中风险，自主执行"
        elif default == "require_approval":
            if approval_token:
                decision = "allow"
                reason = "已提供有效审批 token"
            else:
                decision = "require_approval"
                reason = "高风险操作，必须人工审批（绑定具体操作，不得模糊授权）"
        else:  # deny
            decision = "deny"
            reason = "默认禁止自主执行（权限提升/绕过审批）"

    entry = {
        "request_id": str(uuid.uuid4())[:8],
        "timestamp": now(),
        "operation": operation,
        "target": target,
        "risk_level": risk,
        "decision": decision,
        "status": "logged",
        "actor": actor,
        "reason": reason,
    }
    log(entry)

    if decision == "require_approval":
        os.makedirs(APPROVALS_DIR, exist_ok=True)
        req = {"request_id": entry["request_id"], "operation": operation,
               "target": target, "risk_level": risk, "ts": entry["timestamp"],
               "status": "pending", "actor": actor}
        with open(os.path.join(APPROVALS_DIR, f"REQ-{entry['request_id']}.json"), "w", encoding="utf-8") as f:
            json.dump(req, f, ensure_ascii=False, indent=2)

    return entry

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--operation", required=True)
    p.add_argument("--target", default="")
    p.add_argument("--actor", default="hef")
    p.add_argument("--approval-token", dest="approval_token", default=None)
    a = p.parse_args()
    result = preflight(a.operation, a.target, a.actor, a.approval_token)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    # 退出码：allow=0, require_approval=2, deny=3
    sys.exit({"allow": 0, "require_approval": 2, "deny": 3}[result["decision"]])

if __name__ == "__main__":
    main()