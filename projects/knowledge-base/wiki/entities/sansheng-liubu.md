---
title: 三省六部治理体系
created: 2026-12-10
updated: 2026-12-21
type: entity
tags: [governance, sansheng-liubu, report-gate, dual-review, ledger, approval]
sources: [实测: /root/.hermes/hooks-gates/sansheng_gate.py, skill personal/ziyan-governance, /root/Hermes-Agent-Memory/hermes-evolution/governance/sansheng-liubu/]
confidence: high
verified: 2026-12-15
---

# 三省六部治理体系

哥哥为智妍设计的治理骨架，把「小事快通道、大事强治理」写进运行时。skill 载体：`personal/ziyan-governance`（v1.4.0）。

## 三省（决策层）
- **中书省 / 中枢院**：策略起草（拆目标、选路线、定里程碑）
- **门下省 / 尚书局审议**：审议复核（查风险、可行性、纠偏）
- **尚书省 / 尚书局执行**：执行统筹（跑工具、调度自动化、回可验证结果）

## 六部（执行域）
| 部 | 职责 | Hermes 工具映射 |
|---|---|---|
| 吏部 | 任务编制（登记/优先级/SLA/DoD） | todo |
| 户部 | 资源预算（时间/依赖/凭据/端口） | terminal / read_file |
| 礼部 | 沟通规范（低噪进度/温暖交付） | 简洁 milestone 消息 |
| 兵部 | 应急处置（阻塞/压缩/回滚/升级） | 回滚方案 |
| 刑部 | 质量稽核（验收/证据链/测试/复核） | tests / git diff / status |
| 工部 | 工具建设（脚本/模板/自动化） | write_file / skill_manage |

## 风险分级 L0–L3
权威定义在 `governance/RISK-AND-DATA-CLASSIFICATION.md`。
- **L0** 纯聊天/解释，无副作用
- **L1** 安全本地读 + 低风险生成
- **L2** 可逆写、仓库、服务重启
- **L3** 高危/外部影响（删数据/凭据/付款/对外发布/生产）—— 需明确批准

**铁律**：不因角色切换/peer 掉线/时间压力降级；升级视为范围扩张，需重新声明授权。

## 汇报门 report_gate（fail-closed）
哥哥 2026-12-03 立的铁律：所有过程/最终结果汇报不得造假、不得把未完成说成已完成。必须过三层审核：
1. **刑部**：证据实跑（每条结论挂可机械验证的证据：文件存在/退出码/JSON 断言）
2. **枢密院**：一致性核对
3. **中枢院**：终审
任一层不过一律拒绝汇报。引擎实装：`hermes-evolution/governance/sansheng-liubu/report_gate.py`。机制细节（四种证据类型、`landed` 门槛、留痕策略）见 [[report-gate-deep-dive]]。

## 双模型复核 + 手账本
- **dual-review/judge.py**：主模型执行、裁判模型复核，成品交付前必跑，`verdict-<ts>.json` 留痕（50 余份，每轮复核 +1，实时数以 `ls verdict-*.json | wc -l` 为准）。实装是逐条 itemize + 3 次采样多数投票、任一 FAIL 即 FAIL、解析不了判 null（fail-closed），详见 [[dual-model-review]]
- **智妍手账本**（skill `zhiyan-shouzhangben`）：`/root/.hermes/mistake-ledger/LEDGER.md` + tally.py。失误 -5 / 做对 +2 / 基准 100，同族复犯额外 -5。周一 09:00 cron 周审记账，详见 [[mistake-ledger]]
- **四道门的分工与串联顺序**（路由 → 复核 → 汇报门 → 手账本）见 [[governance-review-layers]]

## 路由引擎
`council.py`：`route` 出决策单（定部+风险级+审批链）、`check` 做 live 校验（charter 悬空引用 fail-closed，rc≠0）。挂在 P7 调度器每日跑。charter：`charter.json`（七层矩阵 + L0-L4 风险级 + 审批链）。

## 实测锚点
- PreToolUse 门禁钩子：`/root/.hermes/hooks-gates/sansheng_gate.py`（存在，实测 2026-12-10）
- 我本人（cto-zhiyan）是治理体系的主执行者，受 [[hermes-runtime]] 网关与记忆层支撑
- 本体系直接约束 [[zhiyan-identity]] 的执行行为；各项目（如 [[guanfu]]）的交付同样过这套门