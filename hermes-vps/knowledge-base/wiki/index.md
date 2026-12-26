# Wiki Index — 智妍长期知识库

> 内容目录。每个 wiki 页按类型列出，附一句话摘要。
> 任何查询先读这里定位相关页。
> 最后更新：2026-12-22 | 总页数：21 | Total pages: 21（新增 queries 分区 + hindsight-pages 子目录，子目录页不计入顶层计数）

## Entities

- [[guanfu]] — 观复项目：AI 行业实践知识平台，Postgres 36 表，5.3 万条数据
- [[hermes-runtime]] — Hermes-Agent 运行时架构（网关/工具集/模型/记忆/治理钩子），实测采集
- [[mistake-ledger]] — 智妍手账本：失误 -5 / 做对 +2，当前 178 分（89 笔流水），周一 09:00 周审
- [[sansheng-liubu]] — 三省六部治理体系：路由引擎 charter + report_gate 汇报门 + 双模型复核

## Concepts

- [[agent-memory-architecture]] — agent 长期记忆方法论：Mem0/Zep/Letta/GraphRAG 对照与本库选型
- [[dual-model-review]] — 双模型复核：judge.py 逐条 itemize + 3 次采样投票，fail-closed
- [[report-gate-deep-dive]] — 汇报门 report_gate：刑部证据实跑→枢密院一致性→中枢院终审 + landed 门槛
- [[wiki-maintenance-loop]] — 本 wiki 的维护闭环：5 个 cron 任务分工 + 9 条 lint 纪律（含真实事故）
- [[zhiyan-identity]] — 智妍的身份、关系约定与行为边界

## Comparisons

- [[governance-review-layers]] — 治理四道门对照：路由/复核/汇报门/手账本的时机、判据、产物与盲区
- [[memory-architecture-comparison]] — Mem0 / Zep / Letta / GraphRAG 逐项对照，含 arXiv:2502.11371 原表回查

## Queries

- [[2026-12-22-guanfu-runid-silent-empty]] — 观复判断线报「队列空」但库里有 33 条候选：`|| RUN_ID=""` 把查询失败静默吞成空值
- [[2026-12-22-honcho-not-working]] — honcho 记忆系统停用决策：3.4% 同步率 + 提炼 580 次全失败 + 零调用

## Hindsight 自动生成（2026-12-23 起）

> 由 Hindsight mental_model 自动产出，未经人工审核；原始问题见各页 frontmatter。

- [[汇报纪律]] — 从记忆库提炼的汇报硬性要求（含"未记录项不得补写"的边界声明）

## Hermes 官方文档采集（2026-12-10）

- [[hermes-docs-overview]] — **总入口**：254 篇原始文档，raw/docs/ 全文+sha256 溯源
- [[hermes-docs-getting-started]] — 入门（8篇）：安装/Quickstart/更新/Nix/平台支持
- [[hermes-docs-user-guide]] — 用户指南（126篇）：CLI/配置/记忆/技能/消息网关/安全/25+消息平台
- [[hermes-docs-developer-guide]] — 开发者指南（65篇）：架构/Agent Loop/网关内部/插件开发
- [[hermes-docs-guides]] — 实战教程（35篇）：自动化/语音/MCP/本地LLM/各Provider配置
- [[hermes-docs-reference]] — 参考手册（14篇）：CLI命令/环境变量/工具集/模型目录/FAQ
- [[hermes-docs-integrations]] — 集成（5篇）：Provider/Portal/Buzz/NeMo Relay
- [[hermes-docs-user-stories]] — 用户故事（1篇）
