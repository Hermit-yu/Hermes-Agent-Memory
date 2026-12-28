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

# G7：已下线项目/服务的「运维细节」不该进长期库（云瞳面板 2026-10-23 全拆、橘猫面板 2026-11-24 全拆、167 已停服）
# 但墓碑记录（全拆/已过期/仅遗留 DNS）和跨项目教训（AGPL 只蒸馏思想、ANSI/OSC 三坑）必须放行
DEAD_PROJ = re.compile(r"(云瞳|yuntong|橘猫|orangecat|KPanel|PanelLite|\b167\b)")
OP_MARK = re.compile(r"(拓扑|伺服|构建链|改源码即时生效|无构建链|UI[ \t]*对齐|图标|浏览器实测|交付自验|演示站|"
                     r"逐页截图|布局切换|PTY 会话|徽章|面板为|img 为|42x42|34x34|重做|对齐 KPanel)")
TOMB_MARK = re.compile(r"(全拆|已拆|拆除|无实物|仅遗留|尚未下线|另改|还需|仍需|另行修改|已过期|不续费|已 stop|restart=no|"
                       r"只做思想级蒸馏|AGPL 不抄|坑及解法|准则|原则|蒸馏成|教训|复犯|指纹对齐|注释名不可靠|"
                       r"无活跃|已移除|已删除|备份留|留存经验)")

# G8：任务流水账（一次性的过程记录）不进长期库。2026-12-28 调研标准：不写一次性/短期内容。
# 「教训/规则/坑」开头的日志保留（那是经验，不是流水账）。
LOG_MARK = re.compile(r"(交付自验|验证结果|check\.sh|go test|提交\s*[0-9a-f]{7}|HTTPS\s*200|已推送|全绿|自验结果)")
KEEP_MARK = re.compile(r"(规则|必须|禁止|一律|不要|坑|教训|根因|为什么)")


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

    # G7：任何「已下线项目」的内容，除非是墓碑/跨项目教训，否则一律拒（运维细节、模块细节都算）
    if DEAD_PROJ.search(text) and not TOMB_MARK.search(text):
        return "REJECT", "G7 已下线项目的内容（云瞳/橘猫/KPanel/167 已停，细节不再有用）"

    # G8：任务流水账（一次性过程记录）不进长期库
    if LOG_MARK.search(text) and not KEEP_MARK.search(text):
        return "REJECT", "G8 任务流水账（一次性过程记录，长期库不收）"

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
    # —— 真实样本夹具（来自 hindsight 库实际内容，哥哥 2026-12-25 排查已下线项目时发现）——
    ({"text": "云瞳面板伺服拓扑：yuntongd 用 http.FileServer 直接伺服 web/dist/，没有构建链，改源码即时生效。", "source": "memory", "ref": "MEMORY.md#6"}, "G7"),
    ({"text": "2026-11-21 交付自验：superpowers 流程全面体检橘猫面板(ae0b3e1) 全部通过——build/vet/test/check.sh 全绿、3 个服务 active、6 个站点返回 200。", "source": "ledger", "ref": "LEDGER.md#60"}, "G7"),
    ({"text": "橘猫面板对标 KPanel 整体重构阶段 0-3 完成交付自验，提交为 5811a68/7ddf773/08dc216，并产出完整重构计划 docs/REFACTOR-PLAN-KPANEL.md。", "source": "ledger", "ref": "LEDGER.md#62"}, "G7"),
    ({"text": "KPanel 的 AGPL 独立重构架构为：单根 Go module + 宿主 root agent（Unix socket 白名单 dispatcher）+ 非特权 web panel + 单文件前端。", "source": "memory", "ref": "MEMORY.md#x"}, "G7"),
    ({"text": "云瞳平台(2026-10-23 全拆)：本机与 139 均无实物。仅遗留：DNS yuntong.taoque.top 仍指 38.14.254.100（未下线，彻底关停需另改 DNS）；SSHD 99-hardening.conf 保留（全局安全项）。", "source": "memory", "ref": "MEMORY.md#4"}, "ACCEPT"),
    ({"text": "准则：方法论/流程/架构类准则默认蒸馏成跨项目底层 skill；KPanel 只做思想级蒸馏，因 AGPL 不抄代码、字段名、JSON shape 或文档措辞。只有项目专属不变量才下沉到项目内，不要锁进单项目。", "source": "memory", "ref": "MEMORY.md#5"}, "ACCEPT"),
    ({"text": "167 服务器已过期不续费，其上服务全部停用，不要再尝试登录或部署。", "source": "memory", "ref": "MEMORY.md#8"}, "ACCEPT"),
    ({"text": "规则：改 cron 必须用 `crontab -l` 合并式，禁整表替换。", "source": "memory", "ref": ""}, "G1"),
    # —— G8 夹具（2026-12-28 记忆体检后新增：流水账不进长期库）——
    ({"text": "2026-11-15 验证结果：全量 go test 绿、check.sh 8/8、HTTPS 200，全部通过可以交付了。", "source": "ledger", "ref": "LEDGER.md#60"}, "G8"),
    ({"text": "教训：改 cron 必须用 `crontab -l` 合并式，禁整表替换；12-25 因整表替换丢了 7 条，commit 601990e 已修。", "source": "memory", "ref": "MEMORY.md#cron"}, "ACCEPT"),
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
