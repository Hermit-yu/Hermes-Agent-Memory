---
title: Agent 长期记忆架构
created: 2026-12-10
updated: 2026-12-21
type: concept
tags: [memory-architecture, rag, graphrag, temporal, comparison]
sources: [raw/articles/agent-memory-architecture-2026.md]
confidence: high
verified: 2026-12-15
---

# Agent 长期记忆架构

给 AI agent 建长期知识库，2026 年业界的三大范式 + 一个常见误区。

## 三大范式

**Mem0**（事实提取层）— 应用调 `add()` 抽原子事实存向量库，`search()` 后注入 prompt。OSS v3 是 ADD-only（冲突事实累积，读时让 reader 模型消歧）。轻、token 省、快，但多跳关系弱。^[raw/articles/agent-memory-architecture-2026.md]

**Zep / Graphiti**（时序知识图谱）— 每条 fact 是带 4 个时间戳的边（created/valid/invalid/expired），双时序，旧事实**作废不删除**。检索融合语义+BM25+多跳图遍历。强在时序矛盾和多跳关系，历史状态可重建。开源只有 Graphiti 图库，平台仅云/BYOC。^[raw/articles/agent-memory-architecture-2026.md]

**Letta / MemGPT**（agent 自管记忆）— 记忆 = MemFS，git 跟踪的 Markdown 文件仓，agent 用文件工具自己读写，每次编辑都是 git commit。分层：Core/Archival/Recall。自主性最高，token 最贵。^[raw/articles/agent-memory-architecture-2026.md]

## 速查对比

| 维度 | Mem0 | Zep/Graphiti | Letta |
|---|---|---|---|
| 单元 | 抽取事实+实体链接 | 双时序图边 | git 文件 |
| 谁决定留什么 | 抽取 LLM | 抽取 LLM | agent 自己 |
| 矛盾处理 | 读时消歧 | 作废不删 | agent 重写 |
| 自托管 | 是 | 否 | 是 |
| tokens/查询 | 6.8-7K | 4.4-5.8K | 1.2-2.5K |

## GraphRAG 的误区（重要）

系统性评测（Han 等，Llama3.1-70B，[arXiv:2502.11371](https://arxiv.org/abs/2502.11371)）发现：图谱在**多跳/关系/跨文档汇总**明显赢（MultiHop-RAG 71.17 vs 65.77），但**直接事实检索反而常输给普通 RAG**（NQ F1：RAG 68.18 > Local GraphRAG 65.44）。两者合喂最高（NQ 69.75 / MultiHop 77.62）。^[raw/articles/agent-memory-architecture-2026.md]

> 注意 raw 原文把"部分基准 +27 分"当结论——回查原表后，那是对 MultiHop 特定子集（Temporal 类 49.06 vs 25.73）的说法，不是整体 +27；数字逐项见 [[memory-architecture-comparison]]。

→ 实践结论：**别二选一，按查询类型做路由**。"build a router, not a religion"。

## 分阶段搭法（避免过度工程）
1. 现有业务库（Postgres + 全文/pgvector）
2. 加向量检索
3. 证据表明需要再加图谱
4. 加混合路由

## 对本库的启示

本 wiki 走的是 **Letta/MemFS 思路**（git 跟踪 Markdown，agent 自管）——与智妍的 Hermes 运行时天然契合，具体维护闭环（5 个 cron + lint 纪律）见 [[wiki-maintenance-loop]]。同时借鉴 **Zep 的时序思想**：事实页带 verified 时间，过期即降级（见 [[hermes-runtime]] 里主模型曾记错的教训）。相关：[[zhiyan-identity]]；逐项数字与 arXiv 回查在 [[memory-architecture-comparison]]。

## 开放问题
- 嵌入通道用哪家（sensenova/agnes 是否支持 embedding 端点，待实测）
- 是否需要时序字段（本库多为稳定事实，但 ops 类会变）