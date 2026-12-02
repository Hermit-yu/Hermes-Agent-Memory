#!/usr/bin/env python3
"""
acceptance_gate.py — HEF Phase 4 G2 Quality 交付验收门

大纲 §8.4 + G2：任务结果必须用客观证据验证，不得依赖 Agent 自我声明。
每个交付项须附证据类型之一：file_exists / command_exit0 / output_match / hash_match。

用法：
  python3 acceptance_gate.py run checklist.json   # 逐项执行证据检查
  python3 acceptance_gate.py new checklist.json  # 生成模板
checklist 结构：
  [{"item":"...", "evidence": {"type":"file_exists","path":"..."}, ...},
   {"item":"...", "evidence": {"type":"command_exit0","cmd":"python3 xxx.py"}},
   {"item":"...", "evidence": {"type":"output_match","cmd":"...","pattern":"PASS"}}]
"""
import json, os, re, subprocess, sys, hashlib

def new(path):
    tpl = [
        {"item": "示例：工具可运行", "evidence": {"type": "command_exit0", "cmd": "python3 -c 'print(1)'"}},
        {"item": "示例：产物文件存在", "evidence": {"type": "file_exists", "path": "README.md"}},
        {"item": "示例：输出包含 PASS", "evidence": {"type": "output_match", "cmd": "python3 retry_policy.py", "pattern": "PASS"}}
    ]
    json.dump(tpl, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"template -> {path}")

def check(e):
    t = e.get("type")
    if t == "file_exists":
        return os.path.exists(e.get("path", "")), f"exists={os.path.exists(e.get('path',''))}"
    if t == "command_exit0":
        r = subprocess.run(e.get("cmd", ""), shell=True, capture_output=True, text=True, timeout=120)
        return r.returncode == 0, f"exit={r.returncode} out_tail={r.stdout.strip()[-80:]!r}"
    if t == "output_match":
        r = subprocess.run(e.get("cmd", ""), shell=True, capture_output=True, text=True, timeout=120)
        pat = e.get("pattern", "")
        ok = (pat in r.stdout) if not e.get("regex") else bool(re.search(pat, r.stdout))
        return ok, f"exit={r.returncode} match={ok}"
    if t == "hash_match":
        p = e.get("path", "")
        h = hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
        return h == e.get("expected"), f"actual={str(h)[:16]} expected={str(e.get('expected'))[:16]}"
    return False, f"unknown evidence type: {t}"

def run(path):
    items = json.load(open(path, encoding="utf-8"))
    passed = failed = 0
    for it in items:
        ok, detail = check(it["evidence"])
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)
        print(f"{'PASS' if ok else 'FAIL'}  {it['item']}\n      {detail}")
    total = passed + failed
    verdict = "PASS" if failed == 0 else "FAIL"
    print(f"\n验收结果: {verdict} ({passed}/{total} 通过)")
    # 回写状态
    for it in items:
        it["result"] = None
    json.dump(items, open(path + ".result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sys.exit(0 if verdict == "PASS" else 1)

if __name__ == "__main__":
    if len(sys.argv) >= 3:
        (new if sys.argv[1] == "new" else run)(sys.argv[2])
    else:
        sys.exit("usage: acceptance_gate.py {new|run} <checklist.json>")
