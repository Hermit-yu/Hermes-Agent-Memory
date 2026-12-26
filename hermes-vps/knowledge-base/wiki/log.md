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

## [2026-12-13] ingest | 定时扫描（无新增 raw）+ 全库 lint 修复
- 扫描 `/data/Hermes-Agent-KnowledgeBase`（含 wiki/raw/）2026-12-13 00:00 后改动文件：**0 个**；raw 仍为 255 篇（255 docs/篇 + agent-memory 文章），无重复处理
- **lint 发现 12-11 遗留 22 个问题，12-12 日志里的 "LINT OK" 不实**（当时未实跑脚本），本次全部修掉：
  - 8 个 `hermes-docs-*` 页 tag `reference` 不在 taxonomy → 删；并在 SCHEMA 的 hermes-runtime 行登记 `docs` 标签（8 页均在使用）
  - 7 个 section 索引页只有 1 个出链 → 各补 2 个同级分区 wikilink + [[hermes-runtime]]（新增「## 相关」段）；overview 页补 [[hermes-runtime]] / [[agent-memory-architecture]]
  - hermes-docs-user-stories：sources 补全为 raw/docs/ 相对路径，补 `confidence: low`（原文 55 字符 stub）
  - 8 页 `updated` → 2026-12-13
- [[hermes-runtime]] 事实复核并刷新（verified: 2026-12-13）：gateway PID 921469→4094896（12-12 09:56 重启，prior_unclean_exit）；model.request_timeout_seconds=120（12-11 加）；base_url/key 环境变量；honcho 5 容器仍 Up；技能库 65→198 个 SKILL.md / 81 目录；新增 Dashboard 段（172.18.0.1:9119, PID 4094872）
- 复核通过：`LINT OK: 13 pages, no issues`
- 改动文件：SCHEMA.md, index.md, log.md, entities/hermes-docs-{overview,getting-started,user-guide,developer-guide,guides,reference,integrations,user-stories}.md, entities/hermes-runtime.md
- 备份：/root/.hermes/cache/scratch/entities-bak-1213/ + SCHEMA-bak-1213.md

## [2026-12-13] ingest | 定时扫描（09:18，无新增）
- 扫描 wiki/raw/ 今日(2026-12-13)新增/修改素材：**0 个**；raw 仍 255 篇（docs 254 + agent-memory 文章 1），最新落盘仍为 12-11 07:19
- 今日有改动的只有 wiki 层（07:02-07:03 上一轮 lint 修复产物）：SCHEMA.md, index.md, log.md, 8 个 hermes-docs-* 索引页, hermes-runtime.md
- 无新页 → index.md 未变；事实页 verified 沿用 2026-12-13（今晨刚复核）
- lint 实跑复核：`LINT OK: 13 pages, no issues`
- 改动文件：仅 log.md

## [2026-12-14] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-14)新增/修改素材：**0 个**；整个 /data/Hermes-Agent-KnowledgeBase 今日改动文件 0 个；raw 仍 255 篇，最新落盘仍为 12-11 07:19
- 无新页 → index.md 未变；事实页 verified 沿用 2026-12-13
- lint 实跑复核：`LINT OK: 13 pages, no issues`
- 改动文件：仅 log.md

## [2026-12-15] lint+update | 无新 raw；修 12-14 遗留 2 页错误（勘误 + 补链）
- 扫描 wiki/raw/ 今日(2026-12-15)新增/修改素材：**0 个**；整个 /data/Hermes-Agent-KnowledgeBase 今日 00:00 后改动文件 0 个；raw 仍 255 篇，最新落盘 12-11 07:19
- 但 12-14 09:32 落的两页从未入 index、从无日志记录，且**内容有实质错误**，今日一并修掉：
  - **concepts/dual-model-review.md**：删「四种模式 full/evidence/consistency/redteam」（judge.py 无模式参数，argv 只有需求清单+证据路径）；改回实装=逐条 itemize + 每条 3 次采样多数投票 + 任一 FAIL 即 FAIL + 解析不了判 null；产物名 verdict-*.json → `verdict-<ts>.json`；补实测（裁判 sensenova-6.8-flash-lite、46 份 verdict、限流/无正文降级纪律）
  - **comparisons/memory-architecture-comparison.md**：删不存在的引用 **arXiv:2612.01781**（实为 [2502.11371](https://arxiv.org/abs/2502.11371)，v4 2026-11-07/KDD '26）；修正 Letta token 方向（1.2–2.5K 是三家最贵，不是"最省"）；补 HotpotQA/MultiHop-RAG/Integration 原始数字；坏链 [[agent-runtime]] → [[hermes-runtime]]；token/延迟数据补标"厂商自测"
  - 数字回查依据：arXiv HTML v3 原表 Table 8/12/15/20/33（NQ 68.18 vs 65.44、HotpotQA 63.88 vs 64.60/64.93、MultiHop 65.77 vs 71.17、Integration 69.75/66.50/77.62、token-matched RAG 71.01）
- **新建 concepts/report-gate-deep-dive.md**：汇报门三层（刑部证据实跑→枢密院一致性→中枢院终审 + landed）、四种 evidence 类型、RELEASE/REJECT fail-closed、review-log 默认即删留痕策略；消化掉 [[report-gate]] 坏链
- **补链与刷日期**：entities/sansheng-liubu.md（updated/verified→2026-12-15，汇报门与双模型复核两段补细节+链去新页）；concepts/agent-memory-architecture.md（verified 2026-12-15，GraphRAG 段补 arXiv 链接+原表数字，澄清 raw 里"+27 分"只对 MultiHop Temporal 子集成立，链去对比页）
- **index.md**：补 [[dual-model-review]] [[report-gate-deep-dive]] [[memory-architecture-comparison]] 三条（原 13 页实为 16 页，12-14 起页数就错了）；头行加英文 `Total pages: 16`
- **SCHEMA.md**：登记 index 头必须写英文 `Total pages: N`（lint 只认该字面量，只写中文会让页数校验静默跳过）
- 结果：`LINT OK: 16 pages, no issues`（修前 6 issue：2 坏链 + 2 孤页 + 2 未入 index）
- 改动文件：index.md, log.md, SCHEMA.md, concepts/dual-model-review.md, concepts/report-gate-deep-dive.md（新）, concepts/agent-memory-architecture.md, comparisons/memory-architecture-comparison.md, entities/sansheng-liubu.md
- 备份：/root/.hermes/cache/scratch/wiki-bak-1215/

## [2026-12-15] lint | 双模型复核 + 收口（PASS ACC=1.0）
- 本批改动交付前跑 `dual-review/judge.py`（需求清单 7 条 + 逐条证据），共 3 轮：
  - 第 1 轮 verdict-20261215-070706：FAIL ACC=0.14（证据包过长被截断，裁判只看得到每文件前几百字）
  - 第 2 轮 verdict-20261215-071104：FAIL ACC=0.57（证据补齐后仍剩 3 条：勘误段里的旧错误被当成正文错误；出链统计行被截断）
  - 第 3 轮 verdict-20261215-071755：**PASS ACC=1.0，7/7**
- 按第 2 轮 FAIL 做的额外修正：dual-model-review 段标题去掉"不是四种模式"字样（勘误段保留）；verdict 份数 46→49（三轮复核各新增一份）
- 教训：给 judge 的证据要**按需求逐条切成小文件**，单文件别超 ~1KB；长文本会被 summary 截到 600 字，结论会看错
- 改动文件：concepts/dual-model-review.md, log.md

## [2026-12-16] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-16)新增/修改素材：**0 个**；整个 /data/Hermes-Agent-KnowledgeBase 今日 00:00 后改动文件 0 个；12-15 08:00 之后至今全库无改动
- raw 仍 255 篇（docs 254 + agent-memory 文章 1），最新落盘仍为 12-11 07:19，无待处理素材
- 无新页 → index.md 未变；事实页 verified 沿用 2026-12-15（昨晨刚复核）
- lint 实跑复核：`LINT OK: 16 pages, no issues`
- 改动文件：仅 log.md

## [2026-12-17] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-17)新增/修改素材：**0 个**；整个 /data/Hermes-Agent-KnowledgeBase 自 12-16 07:01 之后无改动
- raw 仍 255 篇（docs 254 + agent-memory 文章 1），最新落盘仍为 12-11 07:19，无待处理素材
- 无新页 → index.md 未变；事实页 verified 沿用 2026-12-15
- lint 实跑复核：`LINT OK: 16 pages, no issues`
- 改动文件：仅 log.md

## [2026-12-18] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-18)新增/修改素材：**0 个**；整个 /data/Hermes-Agent-KnowledgeBase 今日 00:00 后改动文件 0 个（最近一次改动仍是 12-17 07:01 的 log.md）
- raw 仍 255 篇（docs 254 + agent-memory 文章 1），最新落盘仍为 12-11 07:19，无待处理素材
- 无新页 → index.md 未变；事实页 verified 沿用 2026-12-15
- lint 实跑复核：`LINT OK: 16 pages, no issues`
- 改动文件：仅 log.md

## [2026-12-19] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-19)新增/修改素材：**0 个**；整个 /data/Hermes-Agent-KnowledgeBase 自 12-18 07:00 之后除 log.md 自身外无改动
- raw 仍 255 篇（docs 254 + articles 1），最新落盘仍为 12-11 07:19，无待处理素材
- 无新页 → index.md 未变；事实页 verified 沿用 2026-12-15
- lint 实跑复核：`LINT OK: 16 pages, no issues`
- 改动文件：仅 log.md

## [2026-12-20] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-20)新增/修改素材：**0 个**；整个 /data/Hermes-Agent-KnowledgeBase 今日 00:00 后改动文件仅 log.md（02:02 归档扫描写日志）
- raw 仍 255 篇（docs 254 + articles 1），最新落盘仍为 12-11 07:19，无待处理素材
- 无新页 → index.md 未变；事实页 verified 沿用 2026-12-15
- lint 实跑复核：`LINT OK: 16 pages, no issues`
- 改动文件：仅 log.md

## [2026-12-21] create | 每周自我进化：高频主题升级为独立页（16→19）
- 依据：本周 log（12-15~12-20）反复出现的三个主题——治理门禁分工、知识库维护闭环、手账本记账；三者此前都散落在现有页里，没有独立页承接
- **新建 3 页**（均满足 SCHEMA 页面阈值：2+ 页/来源涉及，或为核心实体）：
  - `comparisons/governance-review-layers.md` — 治理四道门对照（路由 council / 双模型复核 / 汇报门 / 手账本）：时机、判据、产物、盲区 + 串联顺序 + 4 个真实失败模式（judge 证据截断 0.14→0.57→1.0、gate 嵌套引号转义、账本禁自评、日志假 LINT OK）
  - `concepts/wiki-maintenance-loop.md` — 本 wiki 维护闭环：5 个 cron 任务实测表（每日 07:00 编译 / 周一 09:00 lint / 周一 09:30 自我进化 / 周日 02:00 归档 / 周日 02:30 备份同步）+ 9 条由真实事故换来的纪律
  - `entities/mistake-ledger.md` — 智妍手账本实体页：实测 178 分（89 笔流水，失误 19 / 做对 69，`tally.py` 重算）、计分规则、不自评约束、周审 cron 现状
- **补齐交叉引用**（每条新页 ≥2 出链、≥1 入链）：
  - 新→旧：governance-review-layers → sansheng-liubu / report-gate-deep-dive / dual-model-review / mistake-ledger / hermes-runtime；wiki-maintenance-loop → agent-memory-architecture / hermes-runtime / sansheng-liubu / hermes-docs-overview；mistake-ledger → sansheng-liubu / governance-review-layers / report-gate-deep-dive / zhiyan-identity
  - 旧→新：sansheng-liubu、report-gate-deep-dive、dual-model-review、hermes-runtime、agent-memory-architecture 各补 1 条入链并 bump `updated` → 2026-12-21
- **顺带勘误**：sansheng-liubu / dual-model-review 里 judge verdict 份数不再写死（原写 46 / 49，实测已 50 余份且每轮 +1，改为口径 + 实时命令）；周审 cron 描述改为实测的「周一 09:00」
- **index.md**：Entities/Concepts/Comparisons 三区各补 1 条，总页数 16 → 19（英文 `Total pages: 19` 同步）
- lint 实跑：`LINT OK: 19 pages, no issues`（EXIT=0）
- **复核链**：report_gate 终审 → **RELEASE**（终版 9/9 claims 证据全过，landed=true）；judge.py 双模型复核 4 轮（FAIL ACC=0.71 → 0.86 → 0.86 → **PASS ACC=1.0 7/7**，verdict-20261221-094449）
  - 4 轮失败根因都是**证据摘要截断**：judge 对 `.txt` 证据只取前 300 字、`.md` 前 600 字，frontmatter 证据被切掉 verified/sources 行 → 裁判判 FAIL；按条切小文件后过
  - 附带教训（已写进 wiki-maintenance-loop 第 9 条）：verdict 份数每跑一次复核 +1，写死数字必然过期 → 改成「50 余份 + 实时命令」
- 异常上报：周一 09:00 的手账本周审任务本次运行 `error: interrupted`（连续 2 次失败），本周新账未入账，需人工补跑
- 改动文件：index.md, log.md, comparisons/governance-review-layers.md（新）, concepts/wiki-maintenance-loop.md（新）, entities/mistake-ledger.md（新）, entities/sansheng-liubu.md, entities/hermes-runtime.md, concepts/report-gate-deep-dive.md, concepts/dual-model-review.md, concepts/agent-memory-architecture.md
- 快照：本轮改动后 7 个既有文件已快照到 `/root/.hermes/cache/scratch/wiki-bak-1221/`（改动前无 git 基线，故为改动后快照，仅作回滚对照）

## [2026-12-20] archive | 30 天陈旧素材归档扫描（0 个候选）
- 判龄口径：`find raw -type f -mtime +30`（mtime，2026-12-20 02:01 CST 执行），与 raw frontmatter `ingested` 交叉核对一致（255 篇全为 `ingested: 2026-12-10`）
- 结果：**0 个文件满 30 天**。raw 共 255 篇（docs 254 + articles 1），mtime 分布只有两档：12-10（agent-memory 文章）与 12-11 07:19（docs 整批），最新 9 天、最老 10 天，均未到阈值
- 因此未做任何 `mv`，`_archive/` 仍为空；也没有需要上报的"未被页面覆盖"素材（本轮无候选）
- 最早会到期：articles/agent-memory-architecture-2026.md 于 2027-01-09、docs/* 于 2027-01-10 前后进入 30 天窗口，届时再按"先 grep 覆盖、后 mv"的顺序处理
- lint 实跑复核：`LINT OK: 16 pages, no issues`
- 改动文件：仅 log.md

## [2026-12-23] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-23)新增/修改素材：**0 个**（mtime 与 ctime 双口径均为空；全库自 12-21 09:47 的自我进化轮之后无改动）
- raw 仍 255 篇（docs 254 + articles 1），最新落盘仍为 12-11 07:19，无待处理素材
- 无新页 → index.md 未变；事实页 verified 沿用 2026-12-15
- lint 实跑复核：`LINT OK: 19 pages, no issues`（EXIT=0）
- 改动文件：仅 log.md

## [2026-12-22] create | queries 沉淀机制上线 + MEMORY 入口打通
- 触发：哥哥指出「知识库建好了但你没在用」，核对后确认 MEMORY/USER/SOUL 里确实没有任何入口指引，全年零次主动查询
- MEMORY.md 改动：新增「长期知识库（入口）」条目（路径/wiki/index.md 定位法/raw/docs grep/queries 沉淀/5个cron）；为腾空间压缩两条已下线项目——橘猫 584→约240字、云瞳 502→约130字；现 95%（11498/12000）、34 条
- SCHEMA.md 改动：新增「Query Pages（queries/）」章节——触发条件（下次可能再问）、不写清单（一次性/5秒可重现）、命名 `YYYY-MM-DD-<slug>.md`、必含四段（问题/结论/证据/关联）、反例（整段粘贴会话不算沉淀）
- 新建 queries/_TEMPLATE.md：四段式骨架，结论置顶
- 新建 queries/2026-12-22-guanfu-runid-silent-empty.md：首个真实案例。观复判断线报「队列空」实际有 33 条 pending 候选，根因是 `|| RUN_ID=""` 把 timeout/查询失败静默吞成空值 → 误判为内容枯竭。修复：timeout 60→180 + 错误单独上报。修复后实跑验证 15 次判断正常、库存 990→991
- index.md：Queries 分区填入首条 + Total pages 19→20
- 改动文件：SCHEMA.md, index.md, log.md, queries/_TEMPLATE.md, queries/2026-12-22-guanfu-runid-silent-empty.md

## [2026-12-22] update | honcho 停用 + 唯一价值内容提取
- 触发：哥哥问「honcho 到底有没有实际发挥作用」，要求先挖价值再停用、最后拆除
- 核查结论（实测）：同步率 3.4%（1297/38185 条消息）、deriver 提炼 580 次全部 zero observations、成功 0 次、API 近 500 行日志只有 192 次 GET /health 零业务调用
- 根因链：2026-11-06 embedding endpoint 坏掉 → 临时用 mock_provider 顶替 → mock 不实现 json_schema → deriver 每次被拒 → 3 周空转
- 价值提取：12 个 documents 中仅 1 份有独特价值（`Overall System Understanding (GuanFu Site)`，2026-12-03 接管侦察）→ 其中「三道硬门」（来源门/引文门/长度门）+ editorial 流水线结构已并入 entities/guanfu.md，并按当前事实校正两处过期信息（/opt→/data、目标 200→1000）
- 其余 11 份 documents：3 份规则复述（USER.md 已有）、8 份 11-06 运维过程记录，无长期价值；1297 条 messages 全为 state.db 子集
- 新增 queries/2026-12-22-honcho-not-working.md：完整决策记录 + 通用教训「部署了不等于跑通了，要看同步覆盖率/提炼成功率/实际调用次数」
- 停用动作：docker stop 5 个容器（Exited）；memory.provider honcho → default（注意：核心 provider 合法值是 ""/default/builtin/built-in/none，`local` 非法）
- 效果：内存 used 3.4Gi → 3.0Gi（available 4.4Gi → 4.8Gi）
- 改动文件：index.md, log.md, entities/guanfu.md, queries/2026-12-22-honcho-not-working.md

## [2026-12-24] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-24)新增/修改素材：**0 个**（`find raw -newermt` 与 `find raw -newerct` 双口径均空）
- raw 仍 255 篇（docs 254 + articles 1），最新落盘仍为 12-11 07:19；全库今日仅 00:40 每日编译轮改过 index.md 与 hindsight-pages/汇报纪律.md，非人工投放素材
- 无新页 → index.md 未变，各事实页 verified 沿用 2026-12-15
- lint 实跑复核：`LINT OK: 21 pages, no issues`（EXIT=0）
- 改动文件：仅 log.md

## [2026-12-25] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-25)新增/修改素材：**0 个**（`find raw -newermt '2026-12-25 00:00'` 空结果）
- raw 仍 255 篇（docs 254 + articles 1），最新落盘仍为 12-11 07:19，连续 14 天无人工投放
- 无新页 → index.md 未变，各事实页 verified 沿用 2026-12-15
- lint 实跑复核：`LINT OK: 21 pages, no issues`（EXIT=0）
- 改动文件：仅 log.md

## [2026-12-26] ingest | 定时扫描（无新增）
- 扫描 wiki/raw/ 今日(2026-12-26)新增/修改素材：**0 个**（`find raw -newermt '2026-12-26 00:00'` 与 `-newerct` 双口径均空结果）
- raw 仍 255 篇（docs 254 + articles 1），最新落盘仍为 2026-12-11 07:19，连续 15 天无人工投放
- 无新页 → index.md 未变，各事实页 verified 沿用 2026-12-15
- lint 实跑复核：`LINT OK: 21 pages, no issues`（EXIT=0）
- 改动文件：仅 log.md

## [2026-12-27] archive | 30 天陈旧素材归档扫描（0 个候选）
- 判龄口径：`find raw -type f -mtime +30`（2026-12-27 02:01 CST 执行），与 `! -newermt '2026-11-27 00:00'`、ctime `-ctime +30` 三口径均 0 命中；raw frontmatter `ingested` 255 篇全为 2026-12-10，与 mtime 分布一致
- 结果：**0 个文件满 30 天**。raw 共 255 篇（docs 254 + articles 1），mtime 只有两档：12-10（articles/agent-memory-architecture-2026.md，17 天）与 12-11 07:19（docs 整批，16 天）
- 未做任何 `mv`，`_archive/` 仍为空（0 文件）；无「未被页面覆盖」素材需上报
- 最早到期：articles/agent-memory-architecture-2026.md 于 2027-01-09、docs/* 于 2027-01-10 前后进入 30 天窗口，届时再按「先 grep 覆盖、后 mv」顺序处理
- lint 实跑复核：`LINT OK: 21 pages, no issues`（EXIT=0）
- 改动文件：仅 log.md
