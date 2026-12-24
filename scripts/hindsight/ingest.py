#!/usr/bin/env python3
"""Hindsight 增量入库（自动 retain）+ 质量门 + 去重 + 对齐校验。

铁律：只收「重要且有实际作用」的内容 —— 每条候选先过 gate.py，REJECT 写日志不入库。

来源（白名单）：
  memory      → /root/.hermes/memories/MEMORY.md 的条目（§ 分隔）
  user        → /root/.hermes/memories/USER.md 的条目
  ledger      → /root/.hermes/mistake-ledger/LEDGER.md 的表格行
  wiki-query  → /data/Hermes-Agent-KnowledgeBase/wiki/queries/*.md（带 sources/confidence 的）

用法：
  python3 ingest.py --dry-run        # 只看会进什么、拒什么，不写库
  python3 ingest.py                  # 真入库（自动去重 + 校验）
  python3 ingest.py --limit 20
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate import judge  # noqa: E402

API = "http://localhost:8888/v1/default/banks/zhiyan-mem/memories"
MEM = "/root/.hermes/memories"
LEDGER = "/root/.hermes/mistake-ledger/LEDGER.md"
WIKI_Q = "/data/Hermes-Agent-KnowledgeBase/wiki/queries"
STATE = "/root/.hermes/hindsight/ingest-state.json"
REJECT_LOG = "/root/.hermes/hindsight/rejects.jsonl"
HS = "/data/hindsight"


def h(text):
    return hashlib.sha1(re.sub(r"\s+", " ", text).strip().encode()).hexdigest()


def load_state():
    if os.path.exists(STATE):
        try:
            return json.load(open(STATE))
        except Exception:
            pass
    return {"ingested": {}, "last_run": None}


def candidates():
    out = []
    # 1. 记忆条目
    for fn, src in (("MEMORY.md", "memory"), ("USER.md", "user")):
        p = os.path.join(MEM, fn)
        if not os.path.exists(p):
            continue
        entries = [e.strip() for e in re.split(r"^§\s*$", open(p).read(), flags=re.M) if e.strip()]
        for i, e in enumerate(entries, 1):
            out.append({"text": e, "source": src, "ref": f"{fn}#{i}"})
    # 2. 账本行
    if os.path.exists(LEDGER):
        for i, line in enumerate(open(LEDGER), 1):
            if not line.startswith("| 2026"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 3:
                continue
            text = "｜".join(cells[:3])   # 日期｜类型｜描述，保留完整上下文
            out.append({"text": text, "source": "ledger", "ref": f"LEDGER.md#{i}"})
    # 3. wiki queries（带 sources + confidence 才算合格来源）
    if os.path.isdir(WIKI_Q):
        for fn in sorted(os.listdir(WIKI_Q)):
            if not fn.endswith(".md"):
                continue
            p = os.path.join(WIKI_Q, fn)
            txt = open(p, encoding="utf-8", errors="replace").read()
            fm = re.match(r"^---\n(.*?)\n---", txt, re.S)
            if not fm:
                continue
            head = fm.group(1)
            if "sources:" not in head or "confidence:" not in head:
                continue
            if re.search(r"confidence:\s*low", head):
                continue
            body = txt[fm.end():].strip()
            out.append({"text": body[:1500], "source": "wiki-query", "ref": f"wiki/queries/{fn}"})
    return out


def retain(items):
    body = json.dumps({"items": [{"content": it["text"]} for it in items]}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    r = urllib.request.urlopen(req, timeout=300)
    return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    state = load_state()
    accepted, rejected, skipped = [], [], 0
    for c in candidates():
        v, why = judge(c)
        if v == "REJECT":
            rejected.append({**c, "reason": why})
            continue
        if h(c["text"]) in state["ingested"]:
            skipped += 1
            continue
        accepted.append(c)
    if args.limit:
        accepted = accepted[: args.limit]

    print(f"候选 {len(accepted)+len(rejected)+skipped}：接受 {len(accepted)} / 拒绝 {len(rejected)} / 已入库跳过 {skipped}")
    from collections import Counter
    for reason, n in Counter(r["reason"].split("（")[0] for r in rejected).most_common():
        print(f"  拒绝 {n:3d}  {reason}")
    for a in accepted[:5]:
        print(f"  + {a['ref']}: {a['text'][:60]}...")

    os.makedirs(os.path.dirname(REJECT_LOG), exist_ok=True)
    with open(REJECT_LOG, "a") as f:
        for r in rejected:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    if args.dry_run or not accepted:
        state["last_run"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        json.dump(state, open(STATE, "w"), ensure_ascii=False, indent=1)
        return 0

    ok = 0
    i = 0
    while i < len(accepted):
        chunk = accepted[i:]
        for bs in (4, 2, 1):
            part = chunk[:bs]
            try:
                retain(part)
                ok += len(part)
                for it in part:
                    state["ingested"][h(it["text"])] = it["ref"]
                print(f"  入库 {len(part)} 条（{part[0]['ref']}…）", flush=True)
                i += len(part)          # 指针前进：批量降级也不会丢条目
                break
            except Exception as e:
                print(f"  {bs} 条失败 {type(e).__name__}: {str(e)[:60]}，降级重试", flush=True)
                time.sleep(5)
        else:
            i += 1                        # bs=1 也失败：跳过这条继续，绝不死循环
        time.sleep(3)

    state["last_run"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    json.dump(state, open(STATE, "w"), ensure_ascii=False, indent=1)

    print("去重 + 校验 …")
    d = subprocess.run([sys.executable, f"{HS}/dedupe_hindsight.py", "--apply", "--near"], cwd=HS, capture_output=True, text=True)
    print("  " + (d.stdout or d.stderr).strip().splitlines()[-1] if (d.stdout or d.stderr) else "")
    v = subprocess.run([sys.executable, f"{HS}/verify_hindsight.py"], cwd=HS, capture_output=True, text=True)
    print("  " + (v.stdout or v.stderr).strip().splitlines()[-1] if (v.stdout or v.stderr) else "")
    print(f"完成：入库 {ok} 条，拒绝 {len(rejected)} 条")
    return 0 if v.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
