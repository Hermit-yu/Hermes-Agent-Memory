---
title: 双模型复核（Dual Model Review）
created: 2026-12-14
updated: 2026-12-21
type: concept
tags: [dual-review, governance, approval, report-gate]
sources: [/root/.hermes/dual-review/judge.py, /root/.hermes/dual-review/verdict-*.json（50 余份，截至 2026-12-21）, /root/.hermes/skills/software-development/dual-model-review/SKILL.md]
confidence: high
verified: 2026-12-21
---

# 双模型复核（Dual Model Review）

主模型执行、**另一个模型当裁判**验收，用来在交付前抓出主模型自评抓不到的错。核心原则：**构建者不得自证通过**——裁判只依据证据判定，不采信汇报文字。

## 实装（实测 2026-12-15）

- 脚本：`/root/.hermes/dual-review/judge.py`
- 用法：`python3 judge.py <需求清单文件> <证据文件/目录...>`
- 裁判模型：`sensenova-6.8-flash-lite`，端点 `https://token.sensenova.cn/v1/chat/completions`，key 取 `/root/.hermes/.env` 的 `SENSENOVA_API_KEY`
- 产物：`/root/.hermes/dual-review/verdict-<时间戳>.json`，键为 `ts / judge / answer / machine`；目录内 50 余份（46 份为 2026-12-03 及以前批次；每轮复核 +1，实时数字以 `ls verdict-*.json | wc -l` 为准）
- 配套 skill：`software-development/dual-model-review`（SKILL.md 7.6KB，含裁判提示词设计与降级策略）

## 判定机制（逐条 itemize）

① 把需求清单**逐条拆开**，每条单独发一次短请求（需求行 + 精简证据摘要，单条证据截断 4k、整包 40k），要求裁判只答 `PASS` / `FAIL` 加一句理由。
② 每条**采样 3 次多数投票**（self-consistency），三次结果全记进 verdict 便于追溯。
③ 聚合由本地机械统计完成：**任一条 FAIL → 整体 FAIL**；任何一条判定缺失或无法解析 → `verdict=null` + error（fail-closed，绝不脑补 PASS）。

> 为什么要逐条拆：裁判是 reasoning 模型，长 prompt 下推理会吃光预算，判定散在被截断的草稿里拿不全、不可复现。拆条 + 短输出后判定才稳定。

另有 5 个评分维度（0.0–1.0）写在裁判提示词里：accuracy（结论与证据一致）、traceability（可回溯到证据文件）、completeness（要求全覆盖）、evidence_quality（一手实证还是二手转述）、efficiency（有无冗余步骤）。

## 裁判不可用怎么办（降级纪律）

- **限流类**（429）→ 重试。
- **"无正文 / 思考链被截断"**（`judge returned no content`、`machine: null`）→ 最多再打 1 次，仍无正文就降级为**人工逐条对账**，并在交付里明写"裁判未参与"，不许静默跳过。反复重打易再撞 429。

## 与汇报门的分工

| 机制 | 干什么 | 落点 |
|---|---|---|
| 双模型复核 | 裁判模型**挑错**，评交付质量 | `judge.py` → `verdict-*.json` |
| 汇报门 report_gate | 刑部证据实跑→枢密院一致性→中枢院终审，决定**能不能对外汇报** | `report_gate.py` → `RELEASE` / `REJECT` |

两者互补：复核回答"做得对不对"，汇报门回答"能不能说"。都属于 [[sansheng-liubu]] 治理骨架，由 [[hermes-runtime]] 的工具与模型层支撑，详见 [[report-gate-deep-dive]]；四道门的分工对照见 [[governance-review-layers]]。

## 勘误（2026-12-15 更正）

本页 12-14 初版有两处不实，本次按实装更正：
- 曾写"四种模式 full / evidence / consistency / redteam"——**judge.py 没有模式参数**，argv 只有"需求清单 + 证据路径"，实装是逐条 itemize + 3 次采样投票。
- 曾写产物名为 `*-review.json`——实际是 `verdict-<ts>.json`。

## 来源

- 实测：`judge.py` 源码（itemize / 采样 / fail-closed 逻辑）、`ls verdict-*.json | wc -l` = 49（2026-12-15 复核收尾时）、skill 文件存在
- 相关页：[[sansheng-liubu]] · [[report-gate-deep-dive]] · [[hermes-runtime]] · [[zhiyan-identity]]
