#!/usr/bin/env python3
"""Hindsight 增量入库（自动 retain）+ 质量门 + 拆分 + 退避 + 去重 + 对齐校验。

铁律：只收「重要且有实际作用」的内容 —— 每条候选先过 gate.py，REJECT 写日志不入库。

来源（白名单）：
  memory      → /root/.hermes/memories/MEMORY.md 的条目（§ 分隔）
  user        → /root/.hermes/memories/USER.md 的条目
  ledger      → /root/.hermes/mistake-ledger/LEDGER.md 的表格行
  wiki-query  → /data/Hermes-Agent-KnowledgeBase/wiki/queries/*.md（带 sources/confidence 的）

用法：
  python3 ingest.py --dry-run        # 只看会进什么、拒什么，不写库
  python3 ingest.py                  # 真入库（拆分 + 退避 + 去重 + 校验）
  python3 ingest.py --limit 20

三个历史坑（都踩过，别再犯）：
  1. 单条 >250 字 → 400 `inference request is invalid`  → 入库前按句号拆成 ≤250 字的块
  2. sensenova RPM 配额耗尽 → 429                        → 429 退避 25s 再试，别只退 5s
  3. 外层切片 + 内层降级会丢条目；失败条目被静默跳过       → 指针 while 循环 + 失败落 pending.jsonl
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate import judge  # noqa: E402

API = "http://localhost:8888/v1/default/banks/zhiyan-mem/memories"
MEM = "/root/.hermes/memories"
LEDGER = "/root/.hermes/mistake-ledger/LEDGER.md"
WIKI_Q = "/data/Hermes-Agent-KnowledgeBase/wiki/queries"
STATE = "/root/.hermes/hindsight/ingest-state.json"
REJECT_LOG = "/root/.hermes/hindsight/rejects.jsonl"
PENDING = "/root/.hermes/hindsight/pending.jsonl"
HS = "/data/hindsight"
SPLIT_MAX = 250     # 单条硬上限，超过会被后端判为 invalid request


def h(text):
    return hashlib.sha1(re.sub(r"\s+", " ", text).strip().encode()).hexdigest()


def split_long(text, max_len=SPLIT_MAX):
    """按句号类标点贪心打包到 ≤max_len；单段仍超长才硬切。"""
    text = text.strip()
    if len(text) <= max_len:
        return [text]
    segs = re.split(r"(?<=[。；;！!？?\n])", text)
    parts, cur = [], ""
    for s in segs:
        if len(s) > max_len:                       # 单段本身超长 → 先硬切
            for j in range(0, len(s), max_len):
                parts.append(s[j:j + max_len])
            continue
        if len(cur) + len(s) > max_len and cur:
            parts.append(cur)
            cur = s
        else:
            cur += s
    if cur:
        parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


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
            out.append({"text": txt[fm.end():].strip(), "source": "wiki-query", "ref": f"wiki/queries/{fn}"})
    return out


def retain(items, timeout=300):
    body = json.dumps({"items": [{"content": it["text"]} for it in items]}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def is_429(e):
    return isinstance(e, urllib.error.HTTPError) and e.code == 429


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    state = load_state()
    accepted, rejected = [], []
    for c in candidates():
        v, why = judge(c)
        if v == "REJECT":
            rejected.append({**c, "reason": why})
            continue
        accepted.append(c)          # 保留整条；超长在入库时再拆

    todo = [a for a in accepted if h(a["text"]) not in state["ingested"]]
    skipped = len(accepted) - len(todo)
    if args.limit:
        todo = todo[:args.limit]

    print(f"候选 {len(accepted)}：待入库 {len(todo)} / 已入库 {skipped} / 拒绝 {len(rejected)}")
    from collections import Counter
    for reason, n in Counter(r["reason"].split("（")[0] for r in rejected).most_common():
        print(f"  拒绝 {n:3d}  {reason}")
    for a in todo[:5]:
        print(f"  + {a['ref']}: {a['text'][:60]}…")

    os.makedirs(os.path.dirname(REJECT_LOG), exist_ok=True)
    with open(REJECT_LOG, "a") as f:
        for r in rejected:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    if args.dry_run or not todo:
        state["last_run"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        json.dump(state, open(STATE, "w"), ensure_ascii=False, indent=1)
        return 0

    def retain_one(it):
        """单条带退避重试：429 → 25s（RPM 配额，哥哥令 2026-12-25 从 60s 降），其他 → 5s；3 次失败返回 False。"""
        for attempt in (1, 2, 3):
            try:
                retain([it])
                return True
            except Exception as e:
                wait = 25 if is_429(e) else 5
                if attempt < 3:
                    print(f"  {it['ref']} {type(e).__name__}，{wait}s 后重试 {attempt+1}/3", flush=True)
                    time.sleep(wait)
                    continue
                print(f"  {it['ref']} 放弃 {type(e).__name__}: {str(e)[:70]}", flush=True)
                return False
        return False

    ok, failed = 0, []
    for c in todo:
        parts = split_long(c["text"])       # 坑 #1：>250 字必须拆，否则 400
        allok = True
        for k, ptext in enumerate(parts, 1):
            pit = {"text": ptext, "source": c["source"], "ref": c["ref"] if k == 1 else f"{c['ref']}#p{k}"}
            if not retain_one(pit):
                allok = False
                failed.append(pit)
        if allok:
            state["ingested"][h(c["text"])] = c["ref"]
            ok += len(parts)
            print(f"  入库整条 {c['ref']}（{len(parts)} 块）", flush=True)
        time.sleep(2)

    state["last_run"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    json.dump(state, open(STATE, "w"), ensure_ascii=False, indent=1)
    with open(PENDING, "w") as f:
        for it in failed:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")

    print("去重 + 校验 …")
    d = subprocess.run([sys.executable, f"{HS}/dedupe_hindsight.py", "--apply", "--near"], cwd=HS, capture_output=True, text=True)
    print("  " + ((d.stdout or d.stderr).strip().splitlines()[-1]) if (d.stdout or d.stderr) else "")
    v = subprocess.run([sys.executable, f"{HS}/verify_hindsight.py"], cwd=HS, capture_output=True, text=True)
    print("  " + ((v.stdout or v.stderr).strip().splitlines()[-1]) if (v.stdout or v.stderr) else "")
    print(f"完成：入库 {ok} 条，拒绝 {len(rejected)} 条，失败留存 {len(failed)} 条")
    return 0 if v.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
