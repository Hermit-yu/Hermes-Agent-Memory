---
title: 知识库维护闭环（5 个定时任务 + lint 纪律）
created: 2026-12-21
updated: 2026-12-21
type: concept
tags: [knowledge-base, lesson, pitfall]
sources: [实测 2026-12-21: hermes cron list, /root/.hermes/skills/research/llm-wiki/scripts/lint_wiki.py, wiki/log.md 2026-12-13~12-20 全部条目, wiki/SCHEMA.md]
confidence: high
verified: 2026-12-21
---

# 知识库维护闭环（5 个定时任务 + lint 纪律）

本 wiki 不靠临时记忆维护，而是 5 个 cron 任务分工把「采集 → 编译 → 审计 → 进化 → 归档 → 备份」跑成闭环。本页记录任务表，以及维护过程中真实踩出来的纪律。

## 5 个定时任务（实测 `hermes cron list`，2026-12-21）

| 任务 | 时间 | 职责 | 备注 |
|---|---|---|---|
| wiki-每日编译 | 每天 07:00 | 扫描 `raw/` 新增，ingest 进 wiki 层 | 近 9 天每天 0 新增 |
| wiki-每周Lint审计 | 周一 09:00 | 跑 `lint_wiki.py` + 事实页复核 | 只审不建页 |
| wiki-每周自我进化 | 周一 09:30 | 把反复出现的主题升级成独立页（本页就是产物） | 本任务 |
| wiki-每周归档 | 周日 02:00 | `find raw -mtime +30` 归档陈旧素材 | 先 grep 覆盖再 mv |
| wiki-每周备份同步 | 周日 02:30 | 同步到 Hermes-Agent-Memory 仓库 | 2026-12-20 02:34 ok |

## lint 检查什么

`scripts/lint_wiki.py`：孤页（0 入链）、坏 wikilink、出链 <2、index 完整性 + `Total pages` 头不一致、frontmatter 必填项、taxonomy 外 tag、超 200 行、raw sha256 漂移。exit 1 即有问题。

## 纪律（每条都由真实事故换来的）

1. **「LINT OK」只能写实跑输出**。12-12 的 log 写了 LINT OK 但当时没跑脚本，12-13 实跑发现 22 个遗留问题。日志里的结论必须能对得上一次真实执行。
2. **新页必须同批进 index + log**。12-14 落的两页从未入 index、无日志记录，且内容有实质错误（假 arXiv 编号、把 judge 描述成四种模式），12-15 才发现。孤页不会被 lint 之外的任何人看见。
3. **index 头必须写英文 `Total pages: N`**。lint 只认这个字面量，只写中文会让页数校验静默跳过。
4. **tag 先登记再用**。8 个 docs 索引页曾用 `reference` 标签，taxonomy 里没有；规则是先改 SCHEMA 再上页。
5. **raw/ 不可变**。纠错写进 wiki 页，不改 raw；raw 靠 sha256 检测漂移。
6. **事实页带 `verified` 日期**。ops / runtime 类事实会过期（主模型从 agnes 切 sensenova 就记错过），过期即降级复核。
7. **编辑前先备份**。12-15 批量改 9 个文件前备份到 `/root/.hermes/cache/scratch/wiki-bak-1215/`。
8. **给 judge 的证据按需求逐条切小文件**（单文件 ≤ ~1KB）。12-15 第一轮 ACC=0.14 就是长证据被截断到 600 字导致的。补充实测（12-21）：judge 的证据摘要对 `.txt` 只取前 **300 字**、`.md` 前 600 字，超长即静默截断——所以证据文件按条切、每条只留关键行。
9. **会随复核增长的数字别写死在页里**。verdict 份数每跑一次复核 +1，写死必然立刻过期；改成写口径 + 实时命令（`ls verdict-*.json | wc -l`），2026-12-21 三轮复核踩到。

## 当前状态（2026-12-21）

- raw：255 篇（docs 254 + articles 1），最新落盘 2026-12-11 07:19，连续 9 天无新增
- wiki 层：本任务新增 3 页 → 16 → 19 页
- 归档阈值：最早 2027-01-09 / 01-10 前后到期，`_archive/` 仍为空
- lint：见本批 log 条目里的实跑输出

## 相关

- [[agent-memory-architecture]] — 本 wiki 的方法论定位（Letta/MemFS + 时序思想）
- [[hermes-runtime]] — cron 与工具层承载
- [[sansheng-liubu]] — 同一套「结论必须挂证据」的治理哲学
- [[hermes-docs-overview]] — raw/docs 的采集入口与分区
