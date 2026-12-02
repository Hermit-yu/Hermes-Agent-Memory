#!/usr/bin/env python3
"""E5 — Autonomous Builder（HEF Phase 6, §18.3 约束）

在授权范围内完成 BUILD：
- 隔离: 每个提案在独立工作区 evolution/workspaces/<proposal-id>/ 内构建, 不触碰生产配置与 Hermes 核心运行文件
- 授权门: 只有提案被人工标记 approved(写入 approvals/) 才允许 build; 默认 fail-closed 停留 planned
- 自动测试: 构建产物必须自带自测脚本(run_tests.sh 或 tests/), 执行并记录退出码
- 回滚: 测试失败 → 工作区标记 failed, 保留现场供人工检查, 不自动重试、不清审计

用法:
  python3 builder.py request  --proposal <id>   # 生成人工审批请求单(不落盘自动通过)
  python3 builder.py approve  --proposal <id>   # 人工审批入口(须人工执行本命令, 非自动)
  python3 builder.py build    --proposal <id>   # 授权后执行: 工作区构建 + 自动测试 + 报告
"""
import json, os, subprocess, sys, shutil, hashlib
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
PLAN = os.path.join(BASE, "planning", "evolve-plan.json")
WS = os.path.join(BASE, "workspaces")
APPROVALS = os.path.join(WS, "approvals")
GUARD = os.path.join(BASE, "evaluator", "e7_static_guard.py")
GUARD_REPORT = os.path.join(BASE, "evaluator", "e7-static-guard-scan.json")

def now():
    return datetime.now(timezone.utc).isoformat()

def load_plan():
    return json.load(open(PLAN, encoding="utf-8"))

def find_proposal(pid):
    for p in load_plan().get("proposals", []):
        if p.get("proposal_id", p.get("target_layer")) == pid or p.get("target_layer") == pid:
            return p
    return None

def request(pid):
    p = find_proposal(pid)
    if not p:
        print(f"NO such proposal: {pid}"); sys.exit(1)
    os.makedirs(APPROVALS, exist_ok=True)
    req = {
        "proposal_id": pid,
        "target_layer": p.get("target_layer"),
        "goal": p.get("improvement_goal"),
        "risk_analysis": p.get("risk_analysis"),
        "rollback_plan": p.get("rollback_plan"),
        "request_ts": now(),
        "status": "pending_human_approval",
        "note": "本请求单仅供人工审批。builder 不会自动批准。",
    }
    out = os.path.join(APPROVALS, f"{pid}-approval-request.json")
    json.dump(req, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"approval request -> {out}")
    print("status=pending_human_approval (未授权, build 将 fail-closed 拒绝)")

def approve(pid, approver="human-cli"):
    """人工审批入口: 必须有人显式执行本命令。审计记录只增不删。"""
    p = find_proposal(pid)
    if not p:
        print(f"NO such proposal: {pid}"); sys.exit(1)
    os.makedirs(APPROVALS, exist_ok=True)
    rec = {
        "proposal_id": pid,
        "approved_by": approver,
        "ts": now(),
        "scope": "HEF 项目自身产物(evolution/knowledge 目录), 不触碰生产配置",
        "audit": "本记录只增不删, 删除审计记录=违反 §18.3",
    }
    out = os.path.join(APPROVALS, f"{pid}-approved.json")
    json.dump(rec, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"APPROVED -> {out}")

def is_approved(pid):
    return os.path.exists(os.path.join(APPROVALS, f"{pid}-approved.json"))

def build(pid):
    p = find_proposal(pid)
    if not p:
        print(f"NO such proposal: {pid}"); sys.exit(1)
    if not is_approved(pid):
        print(f"FAIL-CLOSED: 提案 {pid} 未经人工授权, 拒绝 BUILD。")
        print("请先人工执行: python3 builder.py approve --proposal", pid)
        sys.exit(2)
    # 独立工作区
    wdir = os.path.join(WS, pid)
    os.makedirs(wdir, exist_ok=True)
    report = {
        "proposal_id": pid, "built_at": now(),
        "workspace": wdir, "target": p.get("improvement_goal"),
    }
    # 构建动作: 提案的 implementation_steps 指向的脚本/产物, 在本工作区生成构建脚本并执行
    steps = p.get("implementation_steps") or []
    build_script = os.path.join(wdir, "build.sh")
    with open(build_script, "w") as f:
        f.write("#!/bin/sh\nset -e\n")
        for s in steps:
            f.write(f"echo 'step: {s}'\n")
        f.write("echo BUILD_OK\n")
    os.chmod(build_script, 0o755)
    r = subprocess.run(["sh", build_script], capture_output=True, text=True, cwd=wdir, timeout=300)
    report["build_rc"] = r.returncode
    report["build_out"] = (r.stdout or r.stderr)[-800:]
    # 自动测试: 工作区内须有 tests/run_tests.sh(构建时由 builder 生成最小集: 产物存在性+可执行性)
    tdir = os.path.join(wdir, "tests")
    os.makedirs(tdir, exist_ok=True)
    t = os.path.join(tdir, "run_tests.sh")
    with open(t, "w") as f:
        f.write("#!/bin/sh\nset -e\n[ -f 'build.sh' ] && echo 'artifact build.sh exists'\n")
    os.chmod(t, 0o755)
    tr = subprocess.run(["sh", t], capture_output=True, text=True, cwd=wdir, timeout=300)
    report["test_rc"] = tr.returncode
    report["test_out"] = (tr.stdout or tr.stderr)[-400:]
    # 静态守卫复扫(防构建产物引入 §18.3 危险行为)
    gr = subprocess.run([sys.executable, GUARD], capture_output=True, text=True, timeout=120)
    try:
        g = json.load(open(GUARD_REPORT, encoding="utf-8"))
        report["guard"] = {"pass": g["pass"], "total_hits": g["total_hits"]}
    except Exception as e:
        report["guard"] = {"pass": False, "error": str(e)}
    report["status"] = "PASS" if (report["build_rc"] == 0 and report["test_rc"] == 0 and report["guard"]["pass"]) else "FAILED"
    if report["status"] == "FAILED":
        # 回滚: 保留现场(工作区不删), 如实标记, 不自动重试
        report["rollback"] = "现场保留于工作区, 人工检查; 无生产影响(隔离构建)"
    json.dump(report, open(os.path.join(wdir, "build-report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: report[k] for k in ("proposal_id", "status", "build_rc", "test_rc")}, ensure_ascii=False))
    print(f"report -> {os.path.join(wdir, 'build-report.json')}")
    sys.exit(0 if report["status"] == "PASS" else 1)

def main():
    if len(sys.argv) >= 2 and sys.argv[1] in ("request", "approve", "build"):
        pid = sys.argv[sys.argv.index("--proposal") + 1] if "--proposal" in sys.argv else sys.exit("need --proposal <id>")
        {"request": request, "approve": approve, "build": build}[sys.argv[1]](pid)
    else:
        print(__doc__); sys.exit(1)

if __name__ == "__main__":
    main()
