#!/usr/bin/env python3
"""三省六部 L4 闸门 · pre_tool_call (智妍 2026-12-10)
stdin: {hook_event_name, tool_name, tool_input, session_id, cwd}
L0/L1 -> 放行(exit 0 无输出); L2+ -> {"action":"approve"} 升级人工审批(门下省/中枢院)
council 定级失败 -> fail-closed block
"""
import sys, json, subprocess

COUNCIL = "/root/Hermes-Agent-Memory/hermes-evolution/governance/sansheng-liubu/council.py"
ALLOW = ("L0", "L1")

def emit(obj):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(0)

def main():
    try:
        payload = json.load(sys.stdin)
    except Exception as e:
        emit({"action": "block", "message": f"[三省六部闸门] 无法解析工具调用输入: {e}"})
    tool = payload.get("tool_name") or ""
    args = payload.get("tool_input") or {}
    if not isinstance(args, dict):
        args = {"_": args}
    if tool == "terminal":
        desc = "terminal: %s" % args.get("command", "")
    elif "message" in tool.lower() or "send" in tool.lower():
        desc = "message: %s" % (args.get("message") or args.get("text") or json.dumps(args, ensure_ascii=False))
    else:
        desc = "%s: %s" % (tool, json.dumps(args, ensure_ascii=False))
    desc = desc[:500]
    try:
        p = subprocess.run(["python3", COUNCIL, "route", desc, "--risk", "auto"],
                           capture_output=True, text=True, timeout=10)
        decision = json.loads(p.stdout)
        risk = decision.get("risk_level", "")
    except Exception as e:
        emit({"action": "block", "message": "[三省六部闸门·fail-closed] council 定级失败: %s" % e})
    if risk in ALLOW:
        sys.exit(0)
    chain = " -> ".join(decision.get("approval_chain", []))
    emit({"action": "approve",
          "message": "[三省六部闸门] 风险级 %s，审批链: %s。需人工审批后执行。" % (risk, chain)})

main()
