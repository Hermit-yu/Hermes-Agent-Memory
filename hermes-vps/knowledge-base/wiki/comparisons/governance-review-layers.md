---
title: 治理复核四层对照（路由 / 复核 / 汇报门 / 手账本）
created: 2026-12-21
updated: 2026-12-21
type: comparison
tags: [comparison, governance, sansheng-liubu, report-gate, dual-review, ledger]
sources: [实测 2026-12-21: /root/Hermes-Agent-Memory/hermes-evolution/governance/sansheng-liubu/{council.py,charter.json,report_gate.py}, /root/.hermes/dual-review/judge.py + 50 余份 verdict-*.json, /root/.hermes/mistake-ledger/{LEDGER.md,tally.py}, /root/.hermes/hooks-gates/sansheng_gate.py]
confidence: high
verified: 2026-12-21
---

# 治理复核四层对照（路由 / 复核 / 汇报门 / 手账本）

哥哥的三省六部体系里有四道各自独立的门。它们经常被混着说，但**触发时机、判什么、产物、抓不住的东西**完全不同。本页把它们并排放，解决「什么时候该走哪道门」。

## 比什么、为什么

- 比：四道机制在交付链上的位置与职责边界
- 为什么：混用的代价是真实踩过的——12-15 曾想用双模型复核替代汇报门，结果 judge 只评「做得对不对」，查不出结果是否 `landed`；反过来 report_gate 的机械证据也查不出「结论本身错了」

## 四层对照

| 维度 | ① 路由 council | ② 双模型复核 judge | ③ 汇报门 report_gate | ④ 手账本 ledger |
|---|---|---|---|---|
| 时机 | 动作**前**（定部/风险级/审批链） | 交付**前**（成品已成形） | 汇报**前**（成果已落地） | 事后（周审补记） |
| 判什么 | 该谁做、风险几级、要不要批 | 做得**对不对**（准确性/可追溯/完整） | 能不能**说**（证据+一致性+landed） | 这周该记几分 |
| 谁执行 | `council.py route/check` | 裁判模型 `sensenova-6.8-flash-lite` | 本地机械检查三层 | 周审者，非主模型自评 |
| 产物 | 决策单（`decisions/`） | `verdict-<ts>.json`（已 49 份） | `RELEASE` / `REJECT` | `LEDGER.md` 流水 + `tally.py` 重算分 |
| fail 语义 | charter 悬空引用 rc≠0 | 任一条 FAIL → 整体 FAIL；解析不了 → null | 任一层不过 → REJECT，不降级 | 分数只降不刷量 |
| 抓不住的 | 质量、真实性 | 是否真实落盘/应用 | 结论本身的正确性 | 本周之外的行为 |

## 串联顺序（推荐）

```
目标 → ① 路由（定部+风险级）
     → 执行
     → ② judge（裁判挑错，改完再挑）
     → ③ report_gate（证据实跑 + landed 才放行）
     → 对外汇报
     → ④ ledger（周审记账，主模型不自己打分）
```

①是前置分诊，②③是交付双闸，④是事后记账。缺任何一环的后果各不相同：缺①会越权动生产，缺②会把错的当对的交，缺③会把没做完的说成完成，缺④同样的错会复犯且无人记账。

## 真实失败模式（都发生过）

- **judge 证据过长被截断**：12-15 三轮复核 0.14 → 0.57 → 1.0。原因是单文件证据超 ~1KB 后摘要只留前 600 字，裁判看错。修法：按需求逐条切成小文件再喂。
- **report_gate 嵌套引号被转义破坏**：应 PASS 的证据命令被打成 REJECT。证据命令要避开多层引号。
- **手账本自评越界**：12-14 那次两页错误（假 arXiv 编号、模式描述与实装不符）在账本里明写「待周审者裁定，不自评、不自记分数」——记账权不在犯错者手里。
- **日志写「LINT OK」却没实跑**：12-12 的 log 写 LINT OK，12-13 实跑发现 22 个问题。同理，门禁结论只能写实跑输出。

## 结论

四道门是**串联**不是**替代**：judge 管质量、report_gate 管资格、ledger 管纪律、council 管授权。任何一道的输出都不能当作另一道的通过凭证。骨架见 [[sansheng-liubu]]，汇报门细节见 [[report-gate-deep-dive]]，裁判实装见 [[dual-model-review]]，记账机制见 [[mistake-ledger]]。

## 相关

- [[sansheng-liubu]] — 治理总纲与风险分级
- [[report-gate-deep-dive]] — 三层证据链细节
- [[dual-model-review]] — 逐条 itemize + 3 次采样投票
- [[mistake-ledger]] — 失误 -5 / 做对 +2 记账
- [[hermes-runtime]] — 钩子与模型层承载
