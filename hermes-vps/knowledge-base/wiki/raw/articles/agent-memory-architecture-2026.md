---
source_url: (web_search 汇总，多来源，见正文来源行)
ingested: 2026-12-10
sha256: 8f1f04f81d34d60f434d7852d56a29bdbdaf7f1605f3d3c4d5ede5eb4d68e3ca
---

# Agent 长期记忆架构研究（2026-09~12 资料汇编）

来源：web_search 汇总（dawnloop / threadlessai / mnemoverse / particula / coworker / aiagentskit / sekin / flamehaven / soumilchugh）

## 三大主流范式

### Mem0（事实提取层 / application-governed）
- 应用调 add() 抽原子事实存向量库，search() 后注入 prompt
- OSS v3 算法（2026-04）extraction 为 ADD-only：add() 只返回 ADD 事件，无独立 UPDATE/DELETE，冲突事实累积，靠检索排序在读取时让 reader 模型消歧
- 平台版有后台 Dream 进程，把过时记忆标 superseded 而非删除；latest_only 选项只返回当前版
- Apache-2.0，可自托管；平台版 LongMemEval 94.4% / LoCoMo 92.5%（厂商自测，GPT-5 reader+judge）
- P50 延迟 ~0.88-1.09s 端到端；每查询 ~6.8-7K tokens
- 强：轻、token 省、快；弱：多跳关系（早期报告 42.3%）

### Zep / Graphiti（时序知识图谱 / service-governed）
- 每条 fact 是带 4 个时间戳的边：created_at / valid_at / invalid_at / expired_at
- 双时序（bi-temporal）：事实为真时间 vs 系统记录时间
- 旧事实作废（invalidated）不删除，保留审计轨迹
- 检索融合：语义 embedding + BM25 全文 + 多跳图遍历 → reciprocal rank fused + rerank
- 开源组件只有 Graphiti 图库；Zep 平台是 cloud/BYOC（SOC2 Type II / HIPAA BAA），2025-04 停止维护自托管 Community Edition
- 平台版 LongMemEval 90.2% / LoCoMo 94.7%（厂商自测，GPT-5.4）；检索 P50 104ms/87ms；每查询 ~4.4-5.8K tokens
- 强：时序矛盾(94.2%)、多跳关系(88.5%)；历史状态可重建

### Letta / MemGPT（agent 自管记忆 / agent-governed）
- 记忆 = MemFS，git 跟踪的 Markdown 文件仓；root 文件每轮进 system prompt，深层目录按需读
- agent 用普通文件工具自己读写整理记忆；每个编辑都是一次 git commit
- 后台 dreaming 子 agent 反思最近对话，把教训写回记忆
- 分层：Core Memory(system prompt 内 scratchpad) / Archival Memory(外部向量库) / Recall Memory(原始对话)
- 基准：LoCoMo 74.0%（2025，纯文件工具 gpt-4o-mini）；2026-03 Letta Code 成旗舰，退役部分服务端功能
- 强：长时自主 agent、自主性最高；弱：token 贵、延迟高(每查询 1200-2500 tokens)

## 对照速查
| 维度 | Mem0 | Zep/Graphiti | Letta |
|---|---|---|---|
| 单元 | 抽取事实+实体链接 | 双时序图边 | git 文件(MemFS) |
| 谁决定留什么 | 抽取 LLM | 抽取 LLM | agent 自己 |
| 矛盾处理 | 读时消歧(ADD-only) | 作废不删(有效窗口) | agent 重写文件,git存diff |
| 开源 | 全记忆层 | 仅 Graphiti 库 | 全 harness |
| 自托管 | 是(Apache-2.0) | 否(仅云/BYOC) | 是(Apache-2.0) |

## GraphRAG 的事实修正（别上图谱迷信）
Han 等《RAG vs GraphRAG: A Systematic Evaluation》(Llama3.1-70B):
- Natural Questions F1: 标准 RAG 68.18 > Local GraphRAG 65.44 > HippoRAG2 64.03 > Global GraphRAG 55.05
- HotpotQA F1: Local GraphRAG 64.60 / HippoRAG2 64.93 略胜 标准 RAG 63.88
- MultiHop-RAG: 标准 RAG 65.77 < Local GraphRAG 71.17
结论：图谱在多跳/关系/跨文档汇总明显赢（部分基准 +27 分），但直接事实检索反而常输给普通 RAG。
→ 实践：别二选一，按查询类型做路由(fuse evidence from both)，"build a router not a religion"。

## 分阶段搭法（业界共识，避免过度工程）
Stage 1: 用现有业务库(Postgres + 全文/pgvector)
Stage 2: 加向量检索(语义记忆)
Stage 3: 证据表明需要再加结构化关系(图谱)
Stage 4: 加混合路由(词法+向量+图谱+重排+源感知)

## 对本库(Hermes-Agent-KnowledgeBase/wiki)的启示
1. 本 wiki 走的是 Letta/MemFS 思路(git 跟踪 Markdown,agent 自管) — 与智妍的 Hermes 运行时天然契合
2. 事实会过期(如主模型切换) — 借鉴 Zep,事实页带 verified 时间,过期降级
3. 每条带 provenance — 审计/溯源
4. 不急着上 GraphRAG — 当前知识形态(强分类+固定问题骨架)关系已被结构表达
