---
title: 记忆架构对比（Mem0 / Zep / Letta / GraphRAG）
created: 2026-12-14
updated: 2026-12-15
type: comparison
tags: [memory-architecture, comparison, rag, graphrag, temporal]
sources: [raw/articles/agent-memory-architecture-2026.md, https://arxiv.org/abs/2502.11371]
confidence: high
verified: 2026-12-15
---

# 记忆架构对比（Mem0 / Zep / Letta / GraphRAG）

三种 agent 长期记忆范式 + 一个图谱迷信的修正。数字均取自 [[agent-memory-architecture]] 的原始汇编；GraphRAG 评测数据 2026-12-15 已回查 arXiv 原表核对。

## 三家范式对照

| 维度 | Mem0 | Zep / Graphiti | Letta / MemGPT |
|---|---|---|---|
| 记忆单元 | 抽取的原子事实 + 实体链接 | 双时序图边（created/valid/invalid/expired） | git 跟踪的 Markdown 文件（MemFS） |
| 谁决定留什么 | 抽取 LLM | 抽取 LLM | agent 自己 |
| 矛盾处理 | ADD-only，读时消歧 | 作废不删，保留有效窗口 | agent 重写文件，git 存 diff |
| 开源范围 | 全记忆层（Apache-2.0） | 仅 Graphiti 图库 | 全 harness（Apache-2.0） |
| 自托管 | 是 | 否（仅云 / BYOC） | 是 |
| tokens / 查询 | 6.8–7K | 4.4–5.8K | 1.2–2.5K（1200–2500） |
| 基准（厂商自测） | LongMemEval 94.4% / LoCoMo 92.5%（GPT-5） | LongMemEval 90.2% / LoCoMo 94.7%（GPT-5.4） | LoCoMo 74.0%（2025，gpt-4o-mini，纯文件工具） |
| 强项 | 轻、省、快 | 时序矛盾 94.2%、多跳关系 88.5% | 自主性最高、长时自主 agent |
| 弱项 | 多跳关系弱（早期报告 42.3%） | 成本高、仅云 | token 贵、延迟高 |

## GraphRAG 到底输在哪赢在哪（回查原文核对）

来源：[Han et al., *RAG vs. GraphRAG: A Systematic Evaluation*](https://arxiv.org/abs/2502.11371)（Llama 3.1-70B，arXiv v4 / KDD '26）。

- **NQ（单跳）F1**：RAG **68.18** > Community-GraphRAG(Local) **65.44** > HippoRAG2 **64.03** > Community-GraphRAG(Global) **55.05** — 单跳事实检索，普通 RAG 赢。
- **HotpotQA（多跳）F1**：HippoRAG2 64.93 > Local GraphRAG 64.60 > RAG 63.88 — 图谱略胜。
- **MultiHop-RAG 准确率**：Local GraphRAG **71.17** > RAG 65.77 — 多跳明显赢，赢在 Temporal（49.06 vs 25.73）和 Comparison 类问题。
- **两者合喂（Integration）**：NQ 69.75、HotpotQA 66.50、MultiHop-RAG **77.62**，三个基准都超过任一方。
- 反直觉点：Global GraphRAG 在 Null 查询（语料里没答案）上乱答，幻觉风险更高；token 对齐后 RAG 也能到 71.01，说明部分差距不是"图谱结构"本身带来的。

→ 结论不变，且更硬：**别二选一，按查询类型路由**（"build a router, not a religion"）。

## 实践建议

- 直接事实检索 → Mem0 或标准 RAG
- 多跳 / 关系 / 时序矛盾 → GraphRAG(Local) 或 Zep
- 长时状态跟踪、agent 自管 → Letta / MemFS
- 预算够且问题混杂 → RAG + GraphRAG 并联（Integration 成本更高但最稳）

## 勘误（2026-12-15 更正）

本页 12-14 初版有两处不实，本次已改：
- 曾给 GraphRAG 挂参考文献 **arXiv 2612.01781**——该编号不存在，实为 **2502.11371**（2025-02 提交，v4 2026-11-07）。
- 曾写 Letta "token 效率最高"——方向反了，Letta 是三家最贵的（1.2–2.5K），Mem0 才最省。

## 相关

- [[agent-memory-architecture]] — 方法论总页
- [[hermes-runtime]] — 本库实际运行时的记忆层（honcho）
- [[zhiyan-identity]] — 本 wiki 为什么走 MemFS 思路
- [[dual-model-review]] — 双模型复核页（同一批 12-14 新建，今日一并修订）
