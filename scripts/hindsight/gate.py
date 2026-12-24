#!/usr/bin/env python3
"""Hindsight 入库质量门（铁律的代码化）。

铁律：hindsight / LLM-Wiki 里只允许进「重要且有实际作用」的内容。
本门对每条候选做机械判定，ACCEPT 才允许 retain；REJECT 连同理由写日志。

用法：
  python3 gate.py --selftest                 # 自测：每条规则都要能在坏样本上开火
  python3 gate.py < item.json               # stdin: [{"text","source","ref"}]
  from gate import judge                     # 作为模块被 ingest.py 调用

ACCEPT 必须同时满足：
  G1 有出处（source + ref 非空，且 source 在白名单）
  G2 够具体（≥60 字；或含命令/路径的 ≥30 字）
  G3 不是临时状态（排除「刚刚/今天/进行中/进度/时间戳」类）
  G4 不是纯数据（数字占比 <35%）
  G5 不含密钥（sk-/ghp_/PRIVATE KEY/password=）
  G6 有实际作用（含命令、路径、规则词、坑/教训/步骤/为什么 之一）
"""
import json
import re
import sys

SOURCES = {"memory", "user", "ledger", "skill", "wiki-query", "doc-verified"}

# 临时状态：会过期的内容。注意不能把「每日 03:30 / 周一 09:10」这类常驻排程当临时（那是长期规则）
TRANSIENT = re.compile(r"(刚刚|今天|今晚|现在|临时|进行中|待办|TODO|稍后|马上|进度\s*\d+%|"
                       r"(正在|现在)\s*\d{1,2}[:：]\d{2})")
SECRET = re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|BEGIN [A-Z ]*PRIVATE KEY|password\s*=\s*\S+|AKIA[0-9A-Z]{16})")
ACTIONABLE = re.compile(
    r"(```|`[^`]+`|/[\w.-]+/|\.(sh|py|json|md|yaml|yml|conf)\b|必须|禁止|不要|规则|坑|教训|步骤|为什么|根因|"
    r"应当|一律|永远|only|never|must|because|reason|fix|workaround|"
    r"IP|端口|域名|路径|版本|配置|证书|服务|目录|已拆|已停|已删|已迁移|已下线|现状|默认|禁用|启用)", re.I)
DATAISH = re.compile(r"^[\d\s.,:%|/-]+$")


def judge(item: dict) -> tuple[str, str]:
    """返回 (ACCEPT|REJECT, 理由)。"""
    text = (item.get("text") or "").strip()
    source = (item.get("source") or "").strip()
    ref = (item.get("ref") or "").strip()

    if not text:
        return "REJECT", "G1 空内容"
    if source not in SOURCES:
        return "REJECT", f"G1 来源不在白名单: {source or '(空)'}"
    if not ref:
        return "REJECT", "G1 缺出处（ref 为空）"

    has_action = bool(ACTIONABLE.search(text))
    n = len(text)
    if n < 60 and not (has_action and n >= 30):
        return "REJECT", f"G2 太短（{n} 字，且无可执行线索）"

    if TRANSIENT.search(text) and not ACTIONABLE.search(text.split("。")[0]):
        return "REJECT", "G3 临时状态（会过期，不该进长期库）"

    digits = sum(c.isdigit() for c in text)
    if DATAISH.match(text) or digits / max(n, 1) > 0.35:
        return "REJECT", "G4 纯数据/数字占比过高（无可复用结论）"

    if SECRET.search(text):
        return "REJECT", "G5 疑似凭据"

    if not has_action:
        return "REJECT", "G6 没有实际作用（无命令/路径/规则/坑/步骤）"

    return "ACCEPT", "ok"


FIXTURES = [
    ({"text": "刚刚把备份跑完了，今天进度差不多八成，剩下的部分稍后再继续处理，明天再看结果怎么样吧，反正也不着急这一时半会儿的，等有空了再说。", "source": "memory", "ref": "MEMORY.md#1"}, "G3"),
    ({"text": "坑：`hermes chat -q` 在 HERMES_HOME 覆盖时起不来，必须用 --profile，否则网关按 profile 名复用直接接管。", "source": "memory", "ref": "MEMORY.md#2"}, "ACCEPT"),
    ({"text": "123 456 789 012 345 678 901 234 567 890 123 456 789 012 345 678 901 234 567 890 123 456 789 012 345", "source": "ledger", "ref": "LEDGER.md#1"}, "G4"),
    ({"text": "sk-abcdefghijklmnopqrstuvwxyz123456 这个是 key，记得用在 api 上，别外传也别提交到仓库里去。", "source": "memory", "ref": "MEMORY.md#3"}, "G5"),
    ({"text": "还行吧", "source": "memory", "ref": "MEMORY.md#4"}, "G2"),
    ({"text": "聊了聊最近的一些想法和感受，总体感觉挺顺畅的，也没有遇到什么特别麻烦的事情，继续保持就好啦，反正日子还长着呢，慢慢来不着急，顺其自然吧。", "source": "memory", "ref": "MEMORY.md#5"}, "G6"),
    ({"text": "规则：改 cron 必须用 `crontab -l` 合并式，禁整表替换。", "source": "doc-verified", "ref": "AGENTS.md#L43"}, "ACCEPT"),
    ({"text": "规则：9-11 点定时任务按 10 分钟网格排（09:00 看板巡检、09:10 wiki-Lint、09:20 独立审计），改 cron 必须用 `crontab -l` 合并式。", "source": "memory", "ref": "MEMORY.md#cron-grid"}, "ACCEPT"),
    ({"text": "规则：改 cron 必须用 `crontab -l` 合并式，禁整表替换。", "source": "chat", "ref": "x"}, "G1"),
    ({"text": "规则：改 cron 必须用 `crontab -l` 合并式，禁整表替换。", "source": "memory", "ref": ""}, "G1"),
]


def selftest() -> int:
    bad = 0
    for item, want in FIXTURES:
        got, why = judge(item)
        ok = (got == "ACCEPT") if want == "ACCEPT" else (got == "REJECT" and why.startswith(want))
        print(f"  {'PASS' if ok else 'FAIL'}  want={want:<6} got={got:<6} {why}")
        bad += 0 if ok else 1
    print(f"selftest: {len(FIXTURES)-bad}/{len(FIXTURES)} 通过")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    data = json.load(sys.stdin)
    out = []
    for it in data if isinstance(data, list) else [data]:
        v, why = judge(it)
        out.append({**it, "verdict": v, "reason": why})
    print(json.dumps(out, ensure_ascii=False, indent=1))
