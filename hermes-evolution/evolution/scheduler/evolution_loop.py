#!/usr/bin/env python3
"""
evolution_loop.py — HEF Phase 6 进化闭环运行器（§10.3 DISCOVER→…→LEARN）

把 E1 discover → E2/E3 assess → E4 plan 串成一条命令，
并产出 §17.2 的 Weekly Evolution Report 骨架。
闭环到 PLAN 为止：BUILD/TEST/REVIEW 需人工授权 + 独立评审，不在这里自动做（§18.3）。

用法：
  python3 evolution_loop.py run            # 跑 DISCOVER→ASSESS→PLAN 并出报告
  python3 evolution_loop.py schedule-list  # 显示 §17 自动运行节奏
"""
import json, os, subprocess, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
DISCOVER = os.path.join(BASE, "discovery", "discover.py")
ASSESS = os.path.join(BASE, "assessment", "assess.py")
PLAN = os.path.join(BASE, "planning", "evolve_plan.py")
REPORTS = os.path.join(BASE, "..", "reports")

def run_py(path):
    r = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=120)
    ok = r.returncode == 0
    if not ok:
        print(f"[{os.path.basename(path)}] FAILED rc={r.returncode}\n{r.stderr}")
    return ok, r

def now():
    return datetime.now(timezone.utc).isoformat()

def run():
    steps = {"E1_discover": DISCOVER, "E2E3_assess": ASSESS, "E4_plan": PLAN}
    results = {}
    all_ok = True
    for name, pth in steps.items():
        if not os.path.exists(pth):
            print(f"MISSING {name}: {pth}"); all_ok = False; continue
        ok, r = run_py(pth)
        results[name] = "ok" if ok else "failed"
        if not ok:
            all_ok = False
            break
    # 生成周报骨架
    plan = json.load(open(os.path.join(BASE, "planning", "evolve-plan.json"), encoding="utf-8")) if os.path.exists(os.path.join(BASE, "planning", "evolve-plan.json")) else {"proposals": []}
    assess = json.load(open(os.path.join(BASE, "assessment", "capability-assessment.json"), encoding="utf-8")) if os.path.exists(os.path.join(BASE, "assessment", "capability-assessment.json")) else {"layers": {}}
    report = {
        "generated_at": now(),
        "loop_status": "PASS (到 PLAN 为止，BUILD 待人工授权)" if all_ok else "FAILED",
        "engine_steps": results,
        "seven_layer_maturity": {k: f"P{v['current_maturity']}→目标P{v['target_maturity']}" for k, v in assess.get("layers", {}).items()},
        "pending_proposals": len(plan.get("proposals", [])),
        "note": "闭环到此为止。下一步 BUILD/TEST/独立评审须人工批准（§10.3/§18.3）。",
    }
    rdir = os.path.join(REPORTS, "weekly"); os.makedirs(rdir, exist_ok=True)
    rpt = os.path.join(rdir, f"evolution-{datetime.now().strftime('%Y%m%d')}.json")
    json.dump(report, open(rpt, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    # 人类可读 .md 周报(与 JSON 同目录, 供人直接阅读/归档)
    rpt_md = os.path.join(rdir, f"evolution-{datetime.now().strftime('%Y%m%d')}.md")
    lines = [
        "# Weekly Evolution Report",
        "",
        f"- generated_at: {report['generated_at']}",
        f"- loop_status: {report['loop_status']}",
        f"- pending_proposals: {report['pending_proposals']}",
        "",
        "## 引擎步骤",
        "",
    ]
    for k, st in report["engine_steps"].items():
        lines.append(f"- {k}: {st}")
    lines += ["", "## 七层成熟度(当前→目标)", ""]
    for k, st in report["seven_layer_maturity"].items():
        lines.append(f"- {k}: {st}")
    lines += ["", "## 待办提案", ""]
    for p in plan.get("proposals", []):
        lines.append(f"- [{p.get('target_layer')}] {p.get('improvement_goal')} (status={p.get('status')})")
        if not plan.get("proposals"):
            lines.append("- 无")
    lines += ["", f"> {report['note']}", ""]
    open(rpt_md, "w", encoding="utf-8").write("\n".join(lines))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\n[saved] {rpt}")
    print(f"[saved] {rpt_md}")
    sys.exit(0 if all_ok else 1)

def schedule():
    print("§17 自动运行节奏（定时任务由 cron 调度，本脚本只定义内容）:")
    print("  每日  任务复盘(未完成+失败原因+经验提取)")
    print("  每周  evolution_loop.py run → Weekly Evolution Report")
    print("  每月  七层+六治理成熟度评估")
    print("  每季  架构评估 + 进化路线调整")
    print("约束(§17.4): 每任务有周期/时限/预算/失败处理/可暂停/有日志；自动报告可生成，架构与权限变更仍需审批")

def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "schedule-list":
        schedule()
    else:
        run()

if __name__ == "__main__":
    main()
