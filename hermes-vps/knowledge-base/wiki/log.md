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

## [2026-12-11] ingest | 定时扫描（无新增）
- 扫描 raw/ 今天(2026-12-11)新增/修改素材：0 个
- 唯一 raw（agent-memory-architecture-2026.md，12-10 16:09 落盘）昨天已完整 ingest，本日无重复处理
- lint 复检：LINT OK，5 页无问题（无孤页/断链/出链不足/总数错/tag 越界）
- index.md 未变（无新页）；事实页 verified 时间沿用 2026-12-10

## [2026-12-10] ingest | Hermes-Agent 官方文档全量采集
- 入口：https://hermesagent.com/docs → /docs/llms-full.txt（整站完整文本 6.88MB）
- 采集量：**254 篇**原始文档，共 6,827,204 字符 → 落 `raw/docs/`（7.2MB），每篇带 source_url + source_path + sha256
- 分区：getting-started 8 / user-guide 126 / developer-guide 65 / guides 35 / reference 14 / integrations 5 / user-stories 1
- 新建 wiki 索引页：entities/hermes-docs-overview.md（总入口）+ 8 个 section 索引页
- 每条索引含官方一句话描述（249 篇取自 /docs/llms.txt，5 篇 index 总览页从正文提取）
- user-guide 索引按子域拆：核心 25 / features 58 / messaging 35 / egress 3 / secrets 4 / skills 1
- 完整性：254/254 sha256 校验通过
- **未采集/缺失**：无（llms-full.txt 覆盖整站）；user-stories 原文极短(55字符)属 stub，已标记
- 用途：随时检索调用 Hermes 各项功能，raw 全文可 grep，索引页按子域导航

## [2026-12-12] ingest | 定时扫描（无新增）
- 扫描 raw/ 今天(2026-12-12)新增/修改素材：**0 个**
- 最新 raw 仍为 2026-12-11 07:19 落盘的 Hermes 官方文档采集批次(255 篇 docs + 1 篇 agent-memory 文章)，昨日(12-11)ingest 已处理完毕
- 自 12-11 07:22（上次 ingest 写入 index/log）后 raw/ 无任何改动
- 无新页，index.md 未变；lint 状态沿用 12-11 的 LINT OK（5 页 + 8 索引页），事实页 verified 时间沿用 2026-12-10
