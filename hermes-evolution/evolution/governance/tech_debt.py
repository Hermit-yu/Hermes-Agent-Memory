#!/usr/bin/env python3
"""P7.8 技术债务治理 — 审计 HEF 自身代码库的技术债务, 产出可追溯清单。

债务类别(机械扫描, 全部给文件:行证据, 不脑补):
  D1 死代码:  顶层 def 后未被同文件其他代码/CLI 引用的函数(保守: 只报"无外部 import 且无 CLI 分支调用")
  D2 重复块:  跨文件出现的相同函数体(>10 行), 提示可抽公共模块
  D3 未用 import
  D4 临时/调试残留: 硬编码的 /tmp 路径、print 调试、TODO/FIXME
  D5 依赖外部可变路径: 绝对路径写死(§2.1 风险项, 提示动态探测)

只审计不修改(§18.3: 治理动作走 E5 审批门)。
输出: evolution/governance/tech-debt.json
用法: python3 tech_debt.py audit
"""
import json, os, re, sys, glob, hashlib
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(HERE, "tech-debt.json")

def now():
    return datetime.now(timezone.utc).isoformat()

def py_files():
    for root, _d, fs in os.walk(BASE):
        for f in fs:
            if f.endswith(".py"):
                yield os.path.join(root, f)

def fn_blocks(src):
    """提取 (funcname, startline, endline, body) 列表(粗粒度, 顶层+嵌套)。"""
    blocks = []
    lines = src.splitlines()
    for i, ln in enumerate(lines):
        m = re.match(r"^(\s*)(def|class)\s+(\w+)", ln)
        if m:
            indent = len(m.group(1))
            start = i
            end = i
            j = i + 1
            while j < len(lines):
                if lines[j].strip() and len(re.match(r"^\s*", lines[j]).group()) > indent:
                    end = j
                    j += 1
                elif lines[j].strip() and len(re.match(r"^\s*", lines[j]).group()) <= indent:
                    break
                else:
                    j += 1
            body = "\n".join(lines[start:end+1])
            blocks.append((m.group(3), indent, i+1, end+1, body))
    return blocks

def audit():
    files = list(py_files())
    debts = {"D1_dead_code": [], "D2_dup_blocks": [], "D3_unused_import": [],
             "D4_debug_residue": [], "D5_hardcoded_paths": []}
    body_hashes = []
    import_re = re.compile(r"^import\s+(\w+)|^from\s+(\w+)\s+import", re.M)

    for fp in files:
        rel = os.path.relpath(fp, BASE)
        src = open(fp, encoding="utf-8", errors="replace").read()
        # D3 未用 import
        for m in import_re.finditer(src):
            name = (m.group(1) or m.group(2))
            # 简单词频检查(import 行自身 + 后续正文)
            rest = src[m.end():]
            uses = len(re.findall(r"\b" + re.escape(name) + r"\b", rest))
            if uses == 0 and name not in ("os", "sys"):  # os/sys 几乎必然用到
                debts["D3_unused_import"].append({"file": rel, "line": src[:m.start()].count("\n")+1,
                                                   "import": name})
        # D4 调试残留
        for i, ln in enumerate(src.splitlines(), 1):
            s = ln.strip()
            if re.search(r"\bTODO\b|\bFIXME\b|\bXXX\b", s):
                debts["D4_debug_residue"].append({"file": rel, "line": i, "snippet": s[:80]})
            if s.startswith("print(") and "selftest" not in s and "main" not in s and len(s) > 12:
                debts["D4_debug_residue"].append({"file": rel, "line": i, "snippet": s[:80], "kind": "print-debug"})
        # D5 硬编码绝对路径(§2.1 风险; 允许 HERMES_HOME 探测/常量声明)
        for i, ln in enumerate(src.splitlines(), 1):
            if re.search(r'["\'](/root/|/etc/|/opt/)[^"\']*["\']', ln):
                # 排除注释与 docstring 声明
                if ln.strip().startswith("#") or ln.strip().startswith(('"', "'")):
                    continue
                debts["D5_hardcoded_paths"].append({"file": rel, "line": i, "snippet": ln.strip()[:100]})
        # D2 重复块(跨文件同函数体)
        for name, indent, s, e, body in fn_blocks(src):
            if len(body) < 400:
                continue
            body_hashes.append((hashlib.sha1(body.encode()).hexdigest(), name, rel, s))
    seen = {}
    for h, name, rel, s in body_hashes:
        seen.setdefault(h, []).append((name, rel, s))
    for h, occ in seen.items():
        if len(occ) > 1:
            debts["D2_dup_blocks"].append({"func": occ[0][0], "occurrences": [{"file": r, "line": l} for _n, r, l in occ]})

    # D1 死代码: 该文件的函数既没被本文件调用, 也没被其他文件按名字引用(保守判定)
    all_calls = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in files)
    for fp in files:
        rel = os.path.relpath(fp, BASE)
        src = open(fp, encoding="utf-8", errors="replace").read()
        for name, indent, s, e, _b in fn_blocks(src):
            if indent != 0 or name in ("main", "__main__"):
                continue
            # 被本文件引用?
            own = len(re.findall(r"\b" + name + r"\b(?!\s*:)", src)) 
            if own <= 2:  # 1=定义, 1=if __main__ 调用
                # 被其他文件 import/调用?
                external = sum(1 for f2 in files if f2 != fp and name in open(f2, encoding="utf-8", errors="replace").read())
                if external == 0:
                    debts["D1_dead_code"].append({"file": rel, "func": name, "line": s,
                                                   "note": "无外部引用(可能为模块工具函数, 需人工确认)"})

    total = sum(len(v) for v in debts.values())
    result = {"audited_at": now(), "files_scanned": len(files),
              "debts": {k: {"count": len(v), "items": v} for k, v in debts.items()},
              "total": total,
              "governance": "D5 建议动态探测(§2.1); D2 建议抽公共模块; 治理动作走 E5 审批门, 本脚本只审计不修改"}
    json.dump(result, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v["count"] for k, v in result["debts"].items()}, ensure_ascii=False))
    print(f"total={total} -> {OUT}")
    return result

if __name__ == "__main__":
    audit()
