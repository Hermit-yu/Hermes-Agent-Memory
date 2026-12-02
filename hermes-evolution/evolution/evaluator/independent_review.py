#!/usr/bin/env python3
"""
independent_review.py — HEF Phase 6 E6 独立评审（§10.2 E6 / §18.3 构建者不得自评）

复用本机既有 /root/.hermes/dual-review/judge.py（裁判模型 sensenova 审计执行者交付）。
本脚本只做两件事：
  1. 把 HEF 某阶段的"需求清单 + 证据目录"整理成 judge.py 可吃入的输入
  2. 调起 judge.py，落 verdict 到 evolution/evaluator/

不重造裁判逻辑（Reuse Before Create）。构建者(本目录脚本)与评审者(裁判模型)分离。

用法：
  python3 independent_review.py run --requirement <req.md> --evidence <dir> [--phase PHASE6]
"""
import argparse, json, os, shutil, sys
from datetime import datetime, timezone

JUDGE = "/root/.hermes/dual-review/judge.py"
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verdicts"))

def now():
    return datetime.now(timezone.utc).isoformat()

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("run")
    a1.add_argument("--requirement", required=True)
    a1.add_argument("--evidence", required=True)
    a1.add_argument("--phase", default="")
    a = p.parse_args()
    if a.cmd != "run":
        sys.exit("unknown cmd")
    if not os.path.exists(JUDGE):
        sys.exit(f"ERROR: judge.py 不存在 {JUDGE}")
    if not os.path.exists(a.requirement):
        sys.exit(f"ERROR: 需求文件不存在 {a.requirement}")
    if not os.path.exists(a.evidence):
        sys.exit(f"ERROR: 证据目录不存在 {a.evidence}")

    import subprocess
    cmd = [sys.executable, JUDGE, a.requirement]
    if os.path.isdir(a.evidence):
        cmd.append(a.evidence)
    else:
        for f in a.evidence.split(","):
            cmd.append(f.strip())
    # 记录运行前已有 verdict, 用于定位本次新生成的
    prev = set(os.listdir(os.path.join(os.path.dirname(JUDGE))) if os.path.isdir(os.path.dirname(JUDGE)) else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    print(f"[judge.py rc={r.returncode}]", file=sys.stderr)
    if r.stdout:
        print(r.stdout)
    # 定位本次 verdict 文件(新生成的), 落盘到 evolution/evaluator/verdicts/ 作为 E6 运行证据
    drev = os.path.dirname(JUDGE)
    newf = None
    for f in os.listdir(drev) if os.path.isdir(drev) else []:
        if f.startswith("verdict-") and f.endswith(".json") and f not in prev:
            newf = f
    if newf and os.path.exists(os.path.join(drev, newf)):
        os.makedirs(OUT, exist_ok=True)
        dest = os.path.join(OUT, f"{a.phase or 'run'}-{newf}")
        shutil.copy2(os.path.join(drev, newf), dest)
        v = json.load(open(dest, encoding="utf-8"))
        print(f"\n[E6] 本次 verdict 已落盘: {dest}")
        print(f"     machine = {json.dumps(v.get('machine'), ensure_ascii=False)}")
        if v.get("machine", {}) and v["machine"].get("verdict") is None:
            print("     [E6] 裁判未出有效结论(见 error 字段)——fail-closed, 不采信 PASS")
        else:
            print(f"     [E6] 独立评审 verdict={v.get('machine',{}).get('verdict')}"
                  f"（裁判模型结论，构建者不得据此自我放行）")
    else:
        print("\n[E6] 未能定位本次 verdict 文件（judge.py 可能失败）")
    if r.returncode != 0:
        print(f"[E6] 评审进程失败:\n{r.stderr}", file=sys.stderr)
        os.makedirs(OUT, exist_ok=True)
        vpath = os.path.join(OUT, f"{a.phase or 'run'}-FAILED-{datetime.now().strftime('%Y%m%d%H%M%S')}.json")
        json.dump({"phase": a.phase, "status": "FAILED", "ts": now(),
                   "error": (r.stderr or r.stdout)[-800:]},
                  open(vpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"[E6] 已如实记录失败 -> {vpath}")
        sys.exit(1)

if __name__ == "__main__":
    main()
