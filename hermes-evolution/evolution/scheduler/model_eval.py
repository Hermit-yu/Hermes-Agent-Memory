#!/usr/bin/env python3
"""P7.6 模型表现评估 — 从 dual-review verdict 统计裁判模型的实际表现。

评的是"裁判链路"(judge.py + 裁判模型)的可用性指标, 全部取自真实 verdict 产物, 不脑补:
- 有效结论率: 出机器 verdict 的占比(对比 fail-closed 的 FAILED/unjudged)
- 采样一致性: 3 采样多数决下全票一致占比(越高越稳)
- 漂移记录: 同证据不同时间 verdict 翻转次数(如实记录, 不掩盖)

输出: evolution/scheduler/model-eval.json (机器可读)
用法: python3 model_eval.py run
"""
import json, os, re, sys, glob
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
VERD = os.path.join(BASE, "evaluator", "verdicts")
OUT = os.path.join(HERE, "model-eval.json")

def now():
    return datetime.now(timezone.utc).isoformat()

def analyze():
    files = sorted(glob.glob(os.path.join(VERD, "PHASE*-verdict-*.json")))
    files += sorted(glob.glob(os.path.join(VERD, "PHASE*-FAILED-*.json")))
    total = len(files)
    valid = failclosed = 0
    all_consistent = drift_events = 0
    verdict_seq = []
    for f in files:
        if f.endswith("FAILED-") or "-FAILED-" in os.path.basename(f):
            failclosed += 1
            continue
        try:
            v = json.load(open(f, encoding="utf-8"))
        except Exception:
            failclosed += 1
            continue
        m = v.get("machine") or {}
        if m.get("verdict") in ("PASS", "FAIL"):
            valid += 1
            verdict_seq.append((os.path.basename(f), m["verdict"]))
            items = v.get("items") or {}
            if items and all(it.get("samples") for it in items.values()):
                n_item = len(items)
                n_cons = sum(1 for it in items.values() if len(set(s for s in it["samples"] if s)) == 1)
                all_consistent += 1 if n_cons == n_item else 0
        else:
            failclosed += 1
    # 漂移: 相邻 verdict 文件 verdict 翻转
    flips = 0
    for i in range(1, len(verdict_seq)):
        if verdict_seq[i][1] != verdict_seq[i-1][1]:
            flips += 1
    r = {
        "evaluated_at": now(),
        "judge_model": "sensenova-6.8-flash-lite (via judge.py itemize 3-sample majority)",
        "verdict_files_scanned": total,
        "machine_verdicts": valid,
        "failclosed_records": failclosed,
        "valid_rate": round(valid / total, 2) if total else 0,
        "fully_consistent_runs": all_consistent,
        "verdict_flips_between_runs": flips,
        "drift_note": "flips>0 = 同证据不同时间 verdict 翻转, 如实记录; 处置=证据消歧+采样多数决, 非掩盖",
        "verdict_history": verdict_seq[-12:],
    }
    return r

def main():
    r = analyze()
    json.dump(r, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: r[k] for k in ("machine_verdicts", "failclosed_records", "valid_rate",
                                          "fully_consistent_runs", "verdict_flips_between_runs")},
                     ensure_ascii=False))
    print(f"report -> {OUT}")

if __name__ == "__main__":
    main()
