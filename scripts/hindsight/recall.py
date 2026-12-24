#!/usr/bin/env python3
"""Hindsight 召回：把库里相关的几条记忆打出来（供代理在回答前调用）。

用法：
  python3 recall.py "沙箱 profile 隔离"            # 默认 5 条，文本模式
  python3 recall.py "ufw 端口" --limit 8 --json
  python3 recall.py --self-test

设计：默认只输出前 5 条、每条截断 220 字 —— 召回结果要能塞进上下文而不喧宾夺主。
"""
import argparse
import json
import sys
import urllib.request

URL = "http://localhost:8888/v1/default/banks/zhiyan-mem/memories/recall"


def recall(query, limit=5, timeout=30):
    # limit 参数被服务端静默忽略；用 max_tokens 控制返回量（见 skill）
    body = json.dumps({"query": query, "max_tokens": 1500}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        rs = json.loads(r.read()).get("results", [])
        return rs[:limit]          # 服务端不认 limit，客户端截断


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()

    if a.self_test:
        rs = recall("沙箱 profile 隔离", 2)
        ok = bool(rs)
        print(("PASS" if ok else "FAIL") + f"  recall 返回 {len(rs)} 条")
        return 0 if ok else 1

    if not a.query:
        print(__doc__)
        return 2

    try:
        rs = recall(a.query, a.limit)
    except Exception as e:
        print(f"⚠️ hindsight 召回失败（{type(e).__name__}）：可继续用 session_search / 记忆文件兜底")
        return 1

    if not rs:
        print("（库里没有相关条目）")
        return 0

    if a.json:
        print(json.dumps(rs, ensure_ascii=False, indent=1))
        return 0

    # 相关性过滤：语义分 < 0.45 视为不相关，宁缺毋滥（铁律：只给有实际作用的内容）
    rs = [r for r in rs if ((r.get("scores") or {}).get("semantic") or 0) >= 0.45]
    rs.sort(key=lambda r: ((r.get("scores") or {}).get("semantic") or 0), reverse=True)
    for i, r in enumerate(rs, 1):
        text = (r.get("text") or "").replace("\n", " ").strip()[:220]
        sc = (r.get("scores") or {}).get("semantic")
        s = f"{sc:.2f} " if isinstance(sc, (int, float)) else ""
        print(f"{i}. {s}{text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
