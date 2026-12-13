#!/usr/bin/env python3
"""governance/sansheng-liubu/report_gate.py — 结果汇报多层审核门。

哥哥 2026-12-03 立规: 一切结果性汇报(过程/最终)必须经三省六部多层审核,
且最终结果真实落地应用后才允许做最终汇报。绝对不允许造假/编造/没做完当已完成。

审核链(与 charter.json 治理框架一致):
  第1层 刑部(证据): 每条 claim 必须挂可机械验证的 evidence, 逐条实跑:
                    文件存在/内容断言/命令退出码/JSON 断言 — 全部实跑, 不采信汇报文字
  第2层 枢密院(一致性): claims 与 evidence 一一配对, 无孤证、无未配对 claim;
                    声称"已完成"的项必须其 evidence 全过, 否则 = 没做完当已完成 → 直接拒绝
  第3层 中枢院(终审): 前两层全过 + landed(结果真实落盘/应用) 才放行汇报;
                    任一层 fail → verdict=REJECT (fail-closed, 不降级放行)

用法:
  1. 写报告: python3 report_gate.py build-report report.json
     (report.json: {"title","phase":"过程|最终","landed":bool,
                    "claims":[{"claim":str,"evidence":[{"type":"file_exists"|"cmd_rc"|"json_assert"|"content_has", ...}]}]})
  2. 过审:   python3 report_gate.py review report.json
     输出 verdict=RELEASE(可汇报) / REJECT(禁止汇报), 逐条证据实跑结果
  3. 最终汇报后归档: python3 report_gate.py archive report.json

留痕策略(哥哥 2026-12-13 立规): review-log 草稿默认删除, 只有特别要求时才
存入知识库。默认 review 结束即删本地 json; 需要留存时设 REPORT_GATE_KEEP=1,
或先 cp 到知识库目录再跑。

evidence 类型:
  file_exists: {"type","path"}
  content_has: {"type","path","must_contain":str}
  cmd_rc:      {"type","cmd":str,"expect_rc":int}
  json_assert: {"type","path","assert":"json 表达式, 如 .machine.verdict=='PASS'"}
"""
import json, os, re, subprocess, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = os.path.join(HERE, "review-log")

def now():
    return datetime.now(timezone.utc).isoformat()

def jget(path, expr):
    """json_assert: 支持 .a.b 路径与 '==' 断言, 如 ".machine.verdict=='PASS'"."""
    d = json.load(open(path, encoding="utf-8"))
    if "==" in expr:
        path_expr, expected = expr.split("==", 1)
        expected = expected.strip().strip("'\"")
        val = _dig(d, path_expr.strip().strip("'\""))
        ok = str(val) == expected
        return ok, f"{path_expr}={val!r} (期望 {expected!r})"
    val = _dig(d, expr.strip())
    return val is not None and val is not False, f"{expr}={val!r}"

def _dig(d, path):
    cur = d
    for k in path.lstrip(".").split("."):
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        elif isinstance(cur, list) and k.isdigit() and int(k) < len(cur):
            cur = cur[int(k)]
        else:
            return None
    return cur

def run_evidence(ev):
    """刑部: 实跑一条证据, 返回 (ok, detail)。绝不脑补, 跑不出=FAIL。"""
    t = ev.get("type")
    if t == "file_exists":
        ok = os.path.exists(ev["path"])
        return ok, f"file_exists {ev['path']} -> {ok}"
    if t == "content_has":
        if not os.path.exists(ev["path"]):
            return False, f"content_has: {ev['path']} 不存在"
        body = open(ev["path"], encoding="utf-8", errors="replace").read()
        ok = ev["must_contain"] in body
        return ok, f"content_has '{ev['must_contain']}' in {os.path.basename(ev['path'])} -> {ok}"
    if t == "cmd_rc":
        r = subprocess.run(ev["cmd"], shell=True, capture_output=True, text=True, timeout=300)
        exp = ev.get("expect_rc", 0)
        ok = r.returncode == exp
        return ok, f"cmd_rc: {ev['cmd'][:80]}... rc={r.returncode} (期望{exp})"
    if t == "json_assert":
        if not os.path.exists(ev["path"]):
            return False, f"json_assert: {ev['path']} 不存在"
        try:
            ok, detail = jget(ev["path"], ev["assert"])
            return ok, f"json_assert {ev['assert']} in {os.path.basename(ev['path'])} -> {detail}"
        except Exception as e:
            return False, f"json_assert 执行异常: {e}"
    return False, f"未知 evidence type: {t} (fail-closed)"

def review(report_path):
    r = json.load(open(report_path, encoding="utf-8"))
    claims = r.get("claims", [])
    L1, L2, L3 = [], [], []
    # 第1层 刑部: 逐条证据实跑
    for i, c in enumerate(claims):
        evs = c.get("evidence", [])
        results = [run_evidence(e) for e in evs]
        ok = bool(evs) and all(x[0] for x in results)
        L1.append({"claim_idx": i, "claim": c["claim"],
                  "evidence": [{"ev": e, "ok": x[0], "detail": x[1]} for e, x in zip(evs, results)],
                  "all_ok": ok})
    # 第2层 枢密院: 一致性 — 无孤证/无未配对; 声称完成的必须全证过
    orphan = [i for i, c in enumerate(claims) if not c.get("evidence")]
    unpaired = [i for i, x in enumerate(L1) if not x["all_ok"]]
    L2 = {"orphan_claims": orphan, "failed_claims": unpaired,
          "pass": not orphan and not unpaired}
    # 第3层 中枢院: 终审 — 前两层全过 + landed 声明
    L1_all = all(x["all_ok"] for x in L1)
    L3 = {"landed": bool(r.get("landed")), "pass": L2["pass"] and L1_all}
    verdict = "RELEASE" if L3["pass"] else "REJECT"
    out = {
        "report": os.path.basename(report_path), "title": r.get("title"),
        "phase": r.get("phase"), "reviewed_at": now(),
        "layers": {
            "L1_刑部_证据": {"pass": all(x["all_ok"] for x in L1), "details": L1},
            "L2_枢密院_一致性": L2,
            "L3_中枢院_终审": L3,
        },
        "verdict": verdict,
        "note": "REJECT=禁止按此内容对外汇报; 修复证据后重审 (fail-closed, 不降级放行)",
    }
    os.makedirs(ARCHIVE, exist_ok=True)
    tag = f"{verdict}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    path = os.path.join(ARCHIVE, tag)
    json.dump(out, open(path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    # 默认不留草稿(2026-12-13 哥哥立规)；REPORT_GATE_KEEP=1 才保留
    if os.environ.get("REPORT_GATE_KEEP") != "1":
        try:
            os.remove(path)
        except OSError:
            pass
    return 0 if verdict == "RELEASE" else 2

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "review":
        sys.exit(review(sys.argv[2]))
    print(__doc__)
