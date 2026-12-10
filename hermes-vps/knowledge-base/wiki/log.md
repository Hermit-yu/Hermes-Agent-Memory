# Wiki Log

> 所有 wiki 动作的时间记录。只追加。
> 格式：`## [YYYY-MM-DD] action | subject`
> 动作：ingest, update, query, lint, create, archive, delete
> 超 500 条时轮转：重命名为 log-2026.md，重新开始。

## [2026-12-10] create | Wiki 初始化
- 领域：智妍自我 + Hermes 运行时 + 治理体系 + 运维 + 项目 + agent 记忆方法论
- 结构：SCHEMA.md, index.md, log.md + raw/ entities/ concepts/ comparisons/ queries/
- 路径：/data/Hermes-Agent-KnowledgeBase/wiki（WIKI_PATH 已写入 ~/.hermes/.env）

## [2026-12-10] ingest | Agent 长期记忆架构研究
- 域：agent 长期记忆方法论（Mem0/Zep/Letta/GraphRAG 对照 + 分阶段搭法）
- raw：raw/articles/agent-memory-architecture-2026.md（sha256 已记录）
- 种子页：agent-memory-architecture.md, zhiyan-identity.md, hermes-runtime.md, sansheng-liubu.md, guanfu.md
- 实测事实（sensenova-6.8-flash / honcho / 三省六部 / security-juri=李居丽）

## [2026-12-10] lint | 初始化后自检
- 修：guanfu 孤页（补 [[sansheng-liubu]] 入链）、sansheng/guanfu 出链补足≥2、index 总页数 9→5、删 2 个 taxonomy 外 tag（hermes, fastapi/projects）
- raw sha256 复算一致
