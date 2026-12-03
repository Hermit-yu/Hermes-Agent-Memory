#!/usr/bin/env python3
"""report_gate_selftest.py — 结果汇报门自检(每日 P7 调度器调用)。

双向验证 report_gate.py 机制本身没坏:
  负向: 故意造一条未落地 claim → 必须 REJECT(rc=2)
  正向: 全真实证据(指向已落地产物) → 必须 RELEASE(rc=0)
任一方向不成立 = 门失效 → 本脚本 rc=1 让 P7 调度器报 failed, 触发人工介入。
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(HERE, "report_gate.py")
BASE = os.path.abspath(os.path.join(HERE, "..", ".."))

def review(report):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False)
        path = f.name
    r = subprocess.run([sys.executable, GATE, "review", path], capture_output=True, text=True, timeout=300)
    os.unlink(path)
    verdict = None
    try:
        verdict = json.loads(r.stdout).get("verdict")
    except Exception:
        pass
    return r.returncode, verdict

def main():
    # 负向: 假 claim(不存在的文件) 必须 REJECT
    neg_rc, neg_v = review({
        "title": "selftest-negative", "phase": "最终", "landed": True,
        "claims": [
            {"claim": "charter 存在", "evidence": [
                {"type": "file_exists", "path": os.path.join(HERE, "charter.json")}]},
            {"claim": "假 claim(故意)", "evidence": [
                {"type": "file_exists", "path": os.path.join(BASE, "不存在的产物.json")}]},
        ]})
    neg_ok = neg_rc == 2 and neg_v == "REJECT"

    # 正向: 全真实证据 必须 RELEASE
    pos_rc, pos_v = review({
        "title": "selftest-positive", "phase": "最终", "landed": True,
        "claims": [
            {"claim": "charter.json 落盘", "evidence": [
                {"type": "file_exists", "path": os.path.join(HERE, "charter.json")}]},
            {"claim": "council check PASS", "evidence": [
                {"type": "cmd_rc", "cmd": f"python3 {os.path.join(HERE, 'council.py')} check", "expect_rc": 0}]},
        ]})
    pos_ok = pos_rc == 0 and pos_v == "RELEASE"

    ok = neg_ok and pos_ok
    print(json.dumps({"selftest": "report_gate", "negative_reject": neg_ok,
                      "positive_release": pos_ok, "verdict": "PASS" if ok else "FAIL"},
                     ensure_ascii=False, indent=1))
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
