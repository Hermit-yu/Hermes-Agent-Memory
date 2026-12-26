# Wiki Schema — 智妍长期知识库

## Domain
本知识库服务**智妍（朴智妍）本人**的长期记忆与知识复用。覆盖五个领域：

1. **self** — 智妍的身份、人格、与哥哥（Hermit yu）的关系约定、行为边界
2. **hermes-runtime** — Hermes-Agent 运行时的架构事实（网关/工具集/模型/记忆 provider/治理钩子）
3. **governance** — 三省六部治理体系、report_gate 汇报门、双模型复核、手账本机制
4. **ops** — VPS 运维事实（服务/端口/域名/部署/证书/网络优化），以实测为准
5. **projects** — 具体项目事实（观复、Hermes 本体、horizon 等）
6. **method** — agent 长期知识库/记忆方法论（Mem0/Zep/Letta/GraphRAG 等研究结论）

> 哥哥是唯一用户与决策者。哥哥的直接指令 > 本 schema；schema 未覆盖时先问再写。

## Conventions
- 文件名：小写、连字符、无空格（如 `三省六部.md` 可用中文，但避免空格）
- 每个 wiki 页以 YAML frontmatter 开头
- 用 `[[wikilinks]]` 互链，每页至少 2 个外链
- 更新页面必 bump `updated` 日期
- 每个新页必须加入 `index.md` 对应分区
- 每个动作必须追加到 `log.md`
- **溯源标记**：综合 3+ 来源的页，对关键论断段尾加 `^[raw/articles/source-file.md]`
- **事实优先**：本库的 ops/hermes-runtime 条目一律以「实测输出」为准，禁止凭印象写；不实测就在 frontmatter 标 `confidence: low`
- **index 头必须同时写英文 `Total pages: N`**：lint 脚本只认这个字面量，只写「总页数：N」会让页数校验静默跳过

## Query Pages（queries/）—— 沉淀「查明白的事」

**触发**：排查完一个 bug / 搞清一个机制 / 定下一个方案——只要「下次可能再问」，就写一页。
**不写**：一次性的、随手查的、5 秒能重新得到的。

**命名**：`queries/YYYY-MM-DD-<slug>.md`（slug 用英文小写连字符）

**必含四段**：

1. **问题** — 当时想知道什么（原文或转述）
2. **结论** — 一句话答案，放最前面，先给答案再给过程
3. **证据** — 实际跑的命令 + 关键输出行；没跑过命令的结论 `confidence` 不得标 high
4. **关联** — `[[wikilinks]]` 到相关页

**价值**：下次同类问题先 `grep -ri '关键词' queries/`，命中就不用重排查一遍。

**反例**：把会话原话整段粘进来 → 不算沉淀，只算备份。要写成「结论 + 证据」。

## Frontmatter
```yaml
---
title: 页面标题
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: entity | concept | comparison | query | summary
tags: [下方 taxonomy 里的标签]
sources: [raw/articles/xxx.md 或 实测命令/路径]
confidence: high | medium | low
contested: true            # 有未解决的矛盾时设
contradictions: [其他页slug]
---
```

## raw/ Frontmatter
```yaml
---
source_url: https://...   # 原始 URL（若有）
ingested: YYYY-MM-DD
sha256: <body 哈希>
---
```

## Tag Taxonomy（新增标签先在此登记）
- **self**: identity, relationship, boundary, persona
- **hermes-runtime**: gateway, toolset, model, memory-provider, context, sandbox, profile, docs
- **governance**: governance, sansheng-liubu, report-gate, dual-review, ledger, approval
- **ops**: service, port, domain, deploy, cert, network, systemd, docker, postgres
- **projects**: guanfu, hermes, horizon, knowledge-base
- **method**: memory-architecture, rag, graphrag, embedding, temporal
- **meta**: comparison, timeline, lesson, pitfall, decision

规则：页面上的 tag 必须出现在本表。要用新 tag 先加到这里。

## Page Thresholds
- 实体/概念出现在 2+ 来源，或是某来源的核心 → 建页
- 来源提到已覆盖的内容 → 加进已有页
- 一笔带过、细节、域外内容 → 不建页
- 单页超 ~200 行 → 拆子页并互链
- 内容被完全取代 → 移入 `_archive/`，从 index 移除

## Entity Pages
每个值得记的实体一页（服务、组件、人物、项目）。含：概述 / 关键事实与时间 / 与其他实体的关系([[wikilinks]]) / 来源。

## Concept Pages
每个概念/主题一页。含：定义 / 当前认知 / 开放问题或争议 / 相关概念([[wikilinks]])。

## Comparison Pages
对比分析。含：比什么为什么 / 对比维度（表格优先） / 结论或综合 / 来源。

## Update Policy
新信息与已有内容冲突时：
1. 看日期——新来源一般取代旧来源
2. 真矛盾则两说并存，带日期与来源
3. frontmatter 标 `contradictions: [page-name]`
4. lint 报告里标记待哥哥复核

## 事实纪律（本库特别强调）
- ops / hermes-runtime 类事实**必须实测**（命令输出/文件路径/端口探测），写进 `sources`
- 哥哥纠正过我「凭印象写」——本库任何事实页若未实测，`confidence` 不得标 high
- 记忆快照会过期（如主模型从 agnes 切到 sensenova 我曾记错）——事实页必须带 `verified` 时间，过期即降级或复核