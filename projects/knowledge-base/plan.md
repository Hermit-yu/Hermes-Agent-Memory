# 【Hermes-Agent 长期知识库】构建计划（给智妍自己用的）

> 创建：2026-12-10 · 负责：智妍（朴智妍）｜ 决策锚点：2026-02-11
> 用途：为本人（智妍）的长时记忆 + 知识复用提供结构化、可检索、可增量、有审计的长期知识库。

---

## 0. 目标与非目标（明确边界）

### 目标
- 存：我的 SOUL、长期偏好、关键决策、方法论/规则、项目事实（观复、Hermes 架构等）
- 检索：对话/问题时能调出相关知识（语义+关键词+结构）
- 可增量：新事实/新决定可追加，不重建
- 有审计：每条知识可溯源（来源 URL + 时间 + 谁写）
- 给 agent 用：作为外部记忆源，与"我自己改的 ~/.hermes 记忆"协同，而不是取代

### 非目标（不在本期做）
- 不上图谱/GraphRAG（当前业务形态不需要，见方法论结论）
- 不重建所有历史记忆（MEMORY.md/SOUL.md 已有，本期是扩展）
- 不做多用户/团队隔离（个人 agent 的知识库）

---

## 1. 现状盘点（实测，不凭记忆）

### 1.1 已有事实源（直接复用，不重复建）
- 静态记忆文件：`/root/.hermes/memories/{MEMORY,USER}.md`（合计 ~24KB）
- 人格 SOUL：`/root/.hermes/SOUL.md`（64 行）
- Git 长期仓库：`/root/Hermes-Agent-Memory`（git, push 到 GitHub）
- 智妍手账本：`/root/.hermes/mistake-ledger/`（误/对 + tally.py）
- 技能库：`/root/.hermes/skills/`（65 个 SKILL.md / 80 目录）
- honcho 语义记忆（Docker 栈，provider=honcho 已启用）：能检索过去对话摘要
- 观复库（PostgreSQL `guanfu` 数据库）：36 张表、~5.3 万条数据（行业/问题/来源/条目/决策/摘要/方法论）—— 这是**现成的知识资产**，本期应该接入而不是从零导入

### 1.2 缺口
- 没有把已有事实源**统一索引**成可向量检索的知识库
- 没有把新事实现 "可溯源" 的结构化记录（来源 URL + 时间 + 操作者）
- 没有一个 "给 agent 调用" 的检索接口（agent 不知道该调哪个 endpoint）

---

## 2. 架构设计（分期，4 期，每期独立可验收）

总原则：**先用 pgvector 做向量检索（性价比最高），关系化图谱延后到有证据需要**（业界共识，见检索对比研究）。

```
数据层（复用已有，不新建）         检索层（新增，用 pgvector）          消费层（agent 接入）
Postgres 16 (宿主, :5433)         + pgvector 扩展                Hermes 工具/skill
 ├── 已有表: md_*（观复）          - pgvector 0.6.0(已装可用)        - web / search skill
 └── 新建 kb_* 表              - tsvector + pg_trgm (全文 BM25)   - honcho recall
 已用: honcho-local-db (docker)    → 混合检索接口 SQL/function    - 未来 Letta/MemFS 化
```
- 不引入新组件、新容器；embedding 走已有的 token 服务（agnes/sensenova 等）
- 所有结构化事实带 provenance（source_url, created_at, operator）

### 分期一：检索骨架（先做，约 1-2 个会话）
1. 在宿主 Postgres 上 `CREATE EXTENSION vector; CREATE EXTENSION pg_trgm;`（实测 pgvector 0.6.0 已可用）
2. 建一个知识 schema `kb_`，建表：
   - `kb_entities`（知识实体：如"智妍"、"三省六部"、"观复"）
   - `kb_facts`（事实条目：content, entity_id, question_id, industry_id, source_url, created_at, operator）
   - `kb_methods`（方法论/规则，来自 md_core_memory 的 role_key 映射）
3. 把现有知识**入仓**：
   - 从 `MEMORY.md`/`USER.md`/`SOUL.md` → 转成 kb_facts
   - 从 Git 仓库文件（obs，项目事实）→ 转成 kb_facts
   - 从观复 `md_digests`(published)/`md_core_memory`(editor role) → 转成 kb_facts
4. 实现混合检索 SQL（vector + tsvector union + rank + rerank），暴露 `kb_retrieve(query)` 函数
5. 验证：3 个已知问题（如"选题怎么找""三省六部是什么"）应能召回相关条目，且每条带 provenance

### 分期二：时序化（1 个会话）
- 给 kb_facts 加 `valid_from/valid_to`（来自 published_at + 是否有 supersede 记录）
- 实现 "现在"  vs "历史" 双查询

### 分期三：路由与图谱（仅在实测需要时开，条件：）
- 如果检索发现大量"跨行业/跨问题组合"查询做不动，再评估 Graphiti/Cognee

### 分期四：agent 自管化（可选，最后）
- 把知识库暴露为文件/工具给 agent 自己读写编辑

---

## 3. 执行顺序与验收

| 步 | 动作 | 验收（必须实跑） |
|---|---|---|
| 0 | 确认 embedding 通道可用（token 服务连通、能 embed 短文本） | 实测 embed 一次返回 1536 维向量 |
| 1 | 装 pgvector/pg_trgm 扩展 | `SELECT extversion FROM pg_available_extensions` 显示可用 |
| 2 | 建 kb_ schema 和表 | `\dt kb_*` 可见 |
| 3 | 导入现有知识（MEMORY/SOUL/Git/观复） | 入库条数 = 预期数量（如 MEMORY.md 拆出 N 条） |
| 4 | 实现混合检索函数 | 调 kb_retrieve("选题怎么找") → 返回相关条目+来源 |
| 5 | 写验证脚本 | 回归脚本，CI 可用，失败即 red |

---

## 4. 交付物与位置

- 任务目录：`/opt/Hermes-Agent-KnowledgeBase/`
  - `plan.md`（本文件）
  - `scripts/`（建库、导入、检索的脚本，路径用 SCRIPT_DIR 推导）
  - `seed/`（待入库的原始文件）
- 同步：知识库定义文档 → Git 仓库 `/root/Hermes-Agent-Memory`（按总纲同步规则）

---

## 5. 方法论底线（写进知识库的规则）

1. 每条知识必须有 provenance（来源 + 时间 + 操作者）
2. 冲突/变化 → 不删旧，加 new 版本（时序化）
3. 质量门：观复的数据只收 keep 的（已在观复那边）
4. 验证优于描述：每个端点/检索函数都要有可跑的回归验证
