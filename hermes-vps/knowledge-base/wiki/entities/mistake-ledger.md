---
title: 智妍手账本（Mistake Ledger）
created: 2026-12-21
updated: 2026-12-21
type: entity
tags: [ledger, governance, approval]
sources: [实测 2026-12-21: /root/.hermes/mistake-ledger/{LEDGER.md(40020B),tally.py} + `python3 tally.py` 输出, hermes cron list（周一 09:00 周审任务）, skill zhiyan-shouzhangben]
confidence: high
verified: 2026-12-21
---

# 智妍手账本（Mistake Ledger）

哥哥 2026-11-05 立的长期评分机制：所有类型的失误都记账，接受分数约束。skill 载体 `zhiyan-shouzhangben`。

## 现行分数（实测 2026-12-21）

- 基准 **100**，当前 **178**（`tally.py` 重算：净增 +78，共 **89 笔流水**，失误 19 笔 / 做对 69 笔）
- 唯一事实源是 `tally.py`，不认 LEDGER.md 里的手写累计列——两边不一致时以脚本重算为准

## 计分规则

| 类型 | 分值 |
|---|---|
| 失误（命令写错 / 交付假成功 / 未验证就下结论 / 高危跳步） | **-5** |
| 同族复犯 | 额外 **-5** |
| 主动发现并当场纠正自己的错 | **+2** |
| 把一次性教训固化成 skill/机制 | **+2** |
| 交付前自验全绿（sha256 / 基线对齐 / 实跑） | **+2** |

## 关键约束

- **不自评、不自记分数**。12-14 那次两页错误在账本里明写「由本任务作者所犯，待周审者裁定是否入账」——记账权在周审者手里，犯错者只能提交事实。
- **周审机制化**：每周一 09:00 的 cron（skills: zhiyan-shouzhangben, multiagent-guardrails）做 tally 对账 + 失误模式分析 + skill 健康精简，结果回写账本。
- 分数只降不靠刷量回血，靠「少犯」提分。

## 实测状态与异常

- `LEDGER.md` 40020 字节，`tally.py` 1460 字节，均在 `/root/.hermes/mistake-ledger/`
- 2026-12-21 09:06 的周审运行结果为 **error: interrupted（连续 2 次失败）**——下次 2026-12-28 09:00。周审失败意味着本周新账（含 12-14 那笔待裁定）尚未入账，需要人工补跑一次。
- 最近一笔流水：2026-12-19 观复侦察流水线卡死处置（kill 僵死进程树 + timeout 兜底 + 备份 + 实测），+2

## 与治理体系的关系

手账本是 [[sansheng-liubu]] 里唯一「事后」的环节，也是 [[governance-review-layers]] 四层里的第 ④ 层。它不拦交付，只约束长期行为；与 [[report-gate-deep-dive]] 共享同一条铁律：结论必须挂证据，不自证通过。

## 相关

- [[sansheng-liubu]] — 治理总纲
- [[governance-review-layers]] — 四道门的分工与串联
- [[report-gate-deep-dive]] — 汇报门（能不能说）
- [[zhiyan-identity]] — 行为边界与自我约束
