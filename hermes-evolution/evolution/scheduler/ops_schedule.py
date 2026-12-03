#!/usr/bin/env python3
"""P7 — 长期运行调度编排器（HEF Phase 7, §17 约束）

把 Phase 7 十项任务映射到 Phase 2-6 已建产物, 一条命令跑通"可自动执行"的部分:
  1 每日任务复盘    → agents/reflection/reflect.py check
  2 每周经验总结    → evolution/consolidator/consolidate.py run
  3 每月能力审计    → evolution/assessment/assess.py (七层重评)
  4 每季度架构评估  → 生成建议(重跑 Phase 1 成熟度), 人工审批
  5 Skill 效果评估  → skills/skill_lifecycle.py check
  6 模型表现评估    → evolution/scheduler/model_eval.py
  7 项目知识更新    → consolidate.py 的 update_projects
  8 技术债务治理    → evolution/governance/tech_debt.py audit
  9 安全检查        → evolution/evaluator/e7_static_guard.py + 配置面扫描
  10 进化路线调整   → evolve_plan.py 提案, 人工审批

约束(§17/§18.3):
- 调度器只执行只读/自产物任务; 改生产配置/装 cron/换模型 一律生成审批单, 不自动做
- 支持暂停/恢复/人工调整: 状态存 ops-schedule-state.json, 人工写文件调整
"""
import json, os, subprocess, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
STATE = os.path.join(BASE, "scheduler", "ops-schedule-state.json")

TASKS = {
    "daily-reflect":   {"desc": "每日任务复盘",        "script": os.path.join(BASE, "..", "agents", "reflection", "reflect.py"),
                        "args": ["check", "{latest_task}"], "risk": "low",
                        "note": "{latest_task} 自动替换为反思目录最新 task_id"},
    "weekly-consolidate": {"desc": "每周经验总结+项目知识更新", "script": os.path.join(BASE, "consolidator", "consolidate.py"),
                        "args": ["run"], "risk": "low"},
    "monthly-assess":  {"desc": "每月能力审计(七层重评)", "script": os.path.join(BASE, "assessment", "assess.py"),
                        "args": [], "risk": "low"},
    "skill-eval":      {"desc": "Skill 效果评估",       "script": os.path.join(BASE, "..", "skills", "skill_lifecycle.py"),
                        "args": ["check", "{registry_all}"], "risk": "low",
                        "note": "{registry_all} 逐个 check registry 里每个 skill; 无 skill 时跳过"},
    "model-eval":      {"desc": "模型表现评估",          "script": os.path.join(HERE, "model_eval.py"),
                        "args": ["run"], "risk": "low"},
    "tech-debt":       {"desc": "技术债务治理",          "script": os.path.join(BASE, "governance", "tech_debt.py"),
                        "args": ["audit"], "risk": "low"},
    "security-check":  {"desc": "安全检查(静态守卫+配置面)", "script": os.path.join(BASE, "evaluator", "e7_static_guard.py"),
                        "args": [], "risk": "low"},
    "council-check":   {"desc": "三省六部制度健康检查(profile/矩阵/路由)", "script": os.path.join(os.path.dirname(BASE), "governance", "sansheng-liubu", "council.py"),
                        "args": ["check"], "risk": "low"},
    "report-gate-selftest": {"desc": "结果汇报门自检(负向测试必须REJECT, 正向必须RELEASE)", "script": os.path.join(os.path.dirname(BASE), "governance", "sansheng-liubu", "report_gate_selftest.py"),
                        "args": [], "risk": "low"},
    "quarterly-arch":  {"desc": "每季度架构评估",        "script": None, "args": [], "risk": "approval",
                        "note": "生成成熟度重评+架构调整提案, 需人工审批后执行(§17)"},
    "route-adjust":    {"desc": "进化路线调整",          "script": os.path.join(BASE, "planning", "evolve_plan.py"),
                        "args": [], "risk": "approval",
                        "note": "产出路线提案(status=planned), 需人工审批后 BUILD(§18.3)"},
    "cron-install":    {"desc": "定时任务安装",          "script": None, "args": [], "risk": "approval",
                        "note": "生成 cron 建议(每日/每周/每月/每季), 人工安装; 支持暂停/恢复/人工调整"},
}

def now():
    return datetime.now(timezone.utc).isoformat()

def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"paused": [], "history": []}

def save_state(st):
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def pause(name):
    st = load_state()
    if name not in st["paused"]:
        st["paused"].append(name)
        save_state(st)
    print(f"PAUSED: {name} (写回 {os.path.basename(STATE)}, 调度器跳过该项)")

def resume(name):
    st = load_state()
    if name in st["paused"]:
        st["paused"].remove(name)
        save_state(st)
    print(f"RESUMED: {name}")

def list_sched():
    st = load_state()
    print(json.dumps({"tasks": {k: {"desc": v["desc"], "risk": v["risk"], "paused": k in st["paused"]}
                                 for k, v in TASKS.items()},
                      "history": st["history"][-10:]}, ensure_ascii=False, indent=1))

def _resolve_args(task_dir, args):
    """{latest_task} → 反思目录最新 task_id; {registry_all} → registry 里每个 skill(逐个跑)。"""
    import glob, json as _json
    out = []
    for a in args:
        if a == "{latest_task}":
            files = glob.glob(os.path.join(BASE, "..", "agents", "reflection", "*.json"))
            out.append(sorted(files)[-1].rsplit("/", 1)[-1][:-5] if files else "NONE")
        elif a == "{registry_all}":
            reg = os.path.join(BASE, "..", "skills", "skill-registry.json")
            names = [s["name"] for s in _json.load(open(reg))["skills"]] if os.path.exists(reg) else []
            if not names:
                out.append("__SKIP__")
            else:
                out.append(" ".join(names))
        else:
            out.append(a)
    return out

def run_all():
    st = load_state()
    results = {}
    for name, t in TASKS.items():
        if name in st["paused"]:
            results[name] = {"status": "skipped(paused)"}
            continue
        if t.get("risk") == "approval" or t["script"] is None:
            # 高风险: 不自动执行, 生成审批单
            appr = os.path.join(BASE, "scheduler", f"approval-{name}-{datetime.now().strftime('%Y%m%d')}.json")
            json.dump({"task": name, "desc": t["desc"], "note": t.get("note", ""),
                       "ts": now(), "status": "pending_human_approval"},
                      open(appr, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            results[name] = {"status": "approval_request", "file": appr}
            continue
        args = _resolve_args(os.path.dirname(t["script"]), t["args"])
        if "__SKIP__" in args:
            # skill 评估: 逐个跑 registry 里的 skill
            reg = os.path.join(BASE, "..", "skills", "skill-registry.json")
            names = [s["name"] for s in json.load(open(reg))["skills"]] if os.path.exists(reg) else []
            if not names:
                results[name] = {"status": "ok", "note": "registry 无 skill, 跳过"}
                continue
            sub_results = []
            for nm in names:
                r = subprocess.run([sys.executable, t["script"], "check", nm],
                                   capture_output=True, text=True, timeout=300)
                sub_results.append({"skill": nm, "rc": r.returncode,
                                    "out": (r.stdout or r.stderr)[:200]})
            results[name] = {"status": "ok" if all(s["rc"] == 0 for s in sub_results) else "failed",
                             "details": sub_results}
            continue
        r = subprocess.run([sys.executable, t["script"]] + args,
                           capture_output=True, text=True, timeout=600)
        results[name] = {"status": "ok" if r.returncode == 0 else "failed",
                         "rc": r.returncode, "args_used": args,
                         "out": (r.stdout or r.stderr)[-300:]}
    st["history"].append({"ts": now(), "results": results})
    save_state(st)
    bad = [k for k, v in results.items() if v["status"] == "failed"]
    print(json.dumps({"run_at": st["history"][-1]["ts"], "results": results,
                      "failed": bad, "overall": "PASS" if not bad else "HAS_FAILURES"},
                     ensure_ascii=False, indent=1))
    sys.exit(0 if not bad else 1)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        run_all()
    elif cmd == "pause":
        pause(sys.argv[2])
    elif cmd == "resume":
        resume(sys.argv[2])
    elif cmd == "list":
        list_sched()
    else:
        print(__doc__); sys.exit(1)
