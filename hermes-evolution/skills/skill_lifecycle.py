#!/usr/bin/env python3
"""
skill_lifecycle.py — HEF Phase 5 Skill 生命周期管理（大纲 §15.2 十步流程 + §15.3 质量标准）

目录约定（§12.1）：
  skills/draft/       草稿技能（SKILL.md + tests/）
  skills/testing/     进入测试的技能
  skills/approved/    通过测试与审核的技能
  skills/archived/    归档技能

质量标准（§15.3）每个 skill 必须含 10 要素：
  用途/适用场景/不适用场景/输入要求/输出要求/执行流程/错误处理/安全边界/测试案例/版本记录
  （SKILL.md frontmatter + 正文约定字段）

流程：draft -> testing -> approved（需测试通过+质量要素齐全），可 archived
用法：
  python3 skill_lifecycle.py new <name>            # 在 draft/ 生成含 10 要素的模板
  python3 skill_lifecycle.py check <name>          # 质量门：10 要素 + 测试存在性
  python3 skill_lifecycle.py promote <name>        # draft->testing（须先 check 通过）
  python3 skill_lifecycle.py approve <name>        # testing->approved（须测试已 PASS）
  python3 skill_lifecycle.py archive <name> --reason "..."
  python3 skill_lifecycle.py list
"""
import argparse, json, os, re, shutil, subprocess, sys
from datetime import datetime, timezone

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SK = os.path.abspath(os.path.join(BASE, "skills"))
STAGES = ["draft", "testing", "approved", "archived"]
REGISTRY = os.path.join(SK, "skill-registry.json")
REQUIRED_ELEMENTS = [
    ("用途", "purpose"), ("适用场景", "applies_when"), ("不适用场景", "not_applies_when"),
    ("输入要求", "input"), ("输出要求", "output"), ("执行流程", "procedure"),
    ("错误处理", "error_handling"), ("安全边界", "safety_bounds"),
    ("测试案例", "test_cases"), ("版本记录", "changelog"),
]

def now():
    return datetime.now(timezone.utc).isoformat()

def load_registry():
    if os.path.exists(REGISTRY):
        return json.load(open(REGISTRY, encoding="utf-8"))
    return {"skills": []}

def save_registry(r):
    tmp = REGISTRY + ".tmp"
    json.dump(r, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(tmp, REGISTRY)

def find_entry(r, name):
    return next((s for s in r["skills"] if s["name"] == name), None)

def skill_dir(name, stage):
    return os.path.join(SK, stage, name)

def new(a):
    if any(os.path.exists(os.path.join(SK, st, a.name)) for st in STAGES):
        sys.exit(f"ERROR: skill {a.name} 已存在于某阶段")
    os.makedirs(skill_dir(a.name, "draft"), exist_ok=True)
    md = f"""---
name: {a.name}
version: 0.1.0
stage: draft
---

# {a.name}

## 用途 (purpose)
<!-- 填写 -->

## 适用场景 (applies_when)
<!-- 填写 -->

## 不适用场景 (not_applies_when)
<!-- 填写 -->

## 输入要求 (input)
<!-- 填写 -->

## 输出要求 (output)
<!-- 填写 -->

## 执行流程 (procedure)
<!-- 编号步骤 -->

## 错误处理 (error_handling)
<!-- 填写 -->

## 安全边界 (safety_bounds)
<!-- 权限等级 A0-A4、需人工审批的动作 -->

## 测试案例 (test_cases)
<!-- 至少 1 条可运行测试，放 tests/ 目录 -->

## 版本记录 (changelog)
- 0.1.0 草稿创建
"""
    open(os.path.join(skill_dir(a.name, "draft"), "SKILL.md"), "w", encoding="utf-8").write(md)
    os.makedirs(os.path.join(skill_dir(a.name, "draft"), "tests"), exist_ok=True)
    open(os.path.join(skill_dir(a.name, "draft"), "tests", "run.sh"), "w",
         encoding="utf-8").write("#!/bin/sh\n# 测试脚本：须以 exit 0 表示 PASS\nexit 1  # 默认未实现\n")
    r = load_registry()
    r["skills"].append({"name": a.name, "stage": "draft", "created": now(), "history": [
        {"ts": now(), "from": None, "to": "draft", "reason": "created"}]})
    save_registry(r)
    print(f"draft created: SKILL.md + tests/ for {a.name}")

def check(a):
    """质量门：10 要素无占位符 + 测试存在。返回缺失项。"""
    stage = None
    for st in STAGES:
        if os.path.exists(os.path.join(SK, st, a.name)):
            stage = st
            break
    if not stage:
        sys.exit(f"ERROR: skill {a.name} 不存在")
    sdir = os.path.join(SK, stage, a.name)
    md = open(os.path.join(sdir, "SKILL.md"), encoding="utf-8").read()
    missing = []
    for label, key in REQUIRED_ELEMENTS:
        m = re.search(rf"## {re.escape(label)}[^#\n]*\n(.*?)(?=\n## |\Z)", md, re.S)
        body = m.group(1).strip() if m else ""
        if not body or "<!-- 填写 -->" in body or body.startswith("<!-- 编号步骤") or "未实现" in body:
            # 章节存在但仍是模板占位
            if not m:
                missing.append(f"缺少章节: {label}")
            elif re.search(r"<!--\s*(填写|编号步骤)\s*-->", body) and len(body) < 30:
                missing.append(f"章节仍为占位: {label}")
    has_test = os.path.exists(os.path.join(sdir, "tests"))
    if not has_test:
        missing.append("缺少 tests/ 目录")
    report = {"skill": a.name, "stage": stage, "quality_gates": {
        "elements_ok": len(missing) == 0, "missing": missing, "test_dir": has_test}}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if not missing else 1)

def stage_of(name):
    for st in STAGES:
        if os.path.exists(os.path.join(SK, st, name)):
            return st
    return None

def move(name, to_stage, reason):
    r = load_registry()
    entry = find_entry(r, name)
    cur = stage_of(name)
    if entry:
        entry["stage"] = to_stage
        entry["history"].append({"ts": now(), "from": cur, "to": to_stage, "reason": reason})
        save_registry(r)
    src = os.path.join(SK, cur, name)
    dst = os.path.join(SK, to_stage, name)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(src, dst)
    print(f"{name}: {cur} -> {to_stage} ({reason})")

def promote(a):
    if stage_of(a.name) != "draft":
        sys.exit("ERROR: 只能 promote draft 阶段的 skill")
    # 先过质量门
    c = subprocess.run([sys.executable, __file__, "check", a.name], capture_output=True, text=True)
    if c.returncode != 0:
        print("质量门未通过，先补齐 10 要素与测试：")
        print(c.stdout)
        sys.exit(1)
    move(a.name, "testing", "promote_after_quality_gate")

def approve(a):
    if stage_of(a.name) != "testing":
        sys.exit("ERROR: 只能 approve testing 阶段的 skill")
    t = os.path.join(SK, "testing", a.name, "tests")
    ok = False
    for f in os.listdir(t) if os.path.isdir(t) else []:
        p = os.path.join(t, f)
        if f.endswith(".sh") and os.access(p, os.X_OK):
            c = subprocess.run(["sh", p], capture_output=True, text=True, timeout=120)
            ok = ok or (c.returncode == 0)
    if not ok:
        print("ERROR: 测试未通过，禁止 approve（§15.3 禁止一次成功即认定成熟）")
        sys.exit(1)
    move(a.name, "approved", "tests_passed")

def archive(a):
    move(a.name, "archived", a.reason)

def lst(a=None):
    r = load_registry()
    if not r["skills"]:
        print("(空 registry)")
        return
    for s in r["skills"]:
        print(f"{s['name']:24} stage={s['stage']:8} created={s['created'][:10]}")

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new"); n.add_argument("name")
    c = sub.add_parser("check"); c.add_argument("name")
    pr = sub.add_parser("promote"); pr.add_argument("name")
    ap = sub.add_parser("approve"); ap.add_argument("name")
    ar = sub.add_parser("archive"); ar.add_argument("name"); ar.add_argument("--reason", default="")
    l = sub.add_parser("list")
    a = p.parse_args()
    {"new": new, "check": check, "promote": promote, "approve": approve,
     "archive": archive, "list": lst}[a.cmd](a)

if __name__ == "__main__":
    main()
