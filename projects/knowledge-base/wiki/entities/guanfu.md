---
title: 观复 (GuanFu)
created: 2026-12-10
updated: 2026-12-22
type: entity
tags: [guanfu, postgres]
sources: [实测: psql guanfu 库 \dt + 行数统计, /data/GuanFu/backend/docs/]
confidence: high
verified: 2026-12-10
---

# 观复 (GuanFu)

哥哥的 AI 行业实践知识平台——按「行业 × 问题」组织，从一线实践者内容里严筛出可照搬的做法。

## 部署事实（实测 2026-12-10）
- **代码**：`/data/GuanFu/`（backend FastAPI + docs）
- **服务**：`guanfu-backend.service`（systemd，uvicorn，WorkingDirectory=/data/GuanFu/backend，绑 127.0.0.1:8002）
- **数据库**：PostgreSQL 16（宿主 :5433），库 `guanfu`，36 张表
- **域名**：guanfu.taoque.top → nginx(:443) → 宿主 nginx(:8088) → backend(:8002)；preview 走 guanfu-preview-nginx 容器
- **日志**：`/data/GuanFu/data/rounds/`（LOG_DIR 已从旧路径 /opt/GuanFu 修正）

## 数据模型（36 表，核心）
| 表 | 规模 | 作用 |
|---|---|---|
| md_industries | 14 live 行业 | 分类树（AI自媒体/视频/编程/Agent工作流/办公/设计/独立开发/跨境/电商/YouTube/投放/企业AI…） |
| md_questions | 143（行业×stage） | 查询骨架（"选题怎么找""分镜怎么做"…） |
| md_sources | 672（655 RSS） | 采集口 |
| md_items | 25,049 | 原料层（全文） |
| md_candidates | 52,061 | 候选 |
| md_decisions | 9,464 | 质量门（editor/reviewer 双审） |
| md_digests | 91（全 draft） | 结论层（问题级聚合） |
| md_core_memory | 14 role_key，≤1000 字 | 方法论沉淀（每行业"收/不收"判据） |

## 决策分布（实测）
- verdict：drop 7869 / keep 965 / unsure 629 → **keep 率约 11%**（严筛）
- role：editor 8677 / reviewer 786（双角色评审）

## 与智妍知识库的关系
观复本身是一个**成型的知识库**（原料→质量门→结论→方法论→分类五层齐全）。它的 published digest 和 core_memory 是智妍长期知识库（[[agent-memory-architecture]]、本 wiki）的**潜在事实源**之一——但需先解决 91 个 digest 全 draft 的问题。

## 待确认（哥哥未答）
1. 91 个 digest 全 draft：编辑流程未走完，还是已废弃？
2. 观复数据是否纳入智妍知识库作为事实源？

## 编辑流程与三道硬门（2026-12-03 接管侦察，2026-12-22 核对）

**流水线**：`collect → filter → judge → review → publish → wrapup`

**双 cron 分工**：
- 每日 09:00 `scout_pipeline.sh`：找新 RSS/Atom 源 → JSON → `import_scout_sources.py` → `md_sources`
- 每 30 分钟 `quality_fill_loop.sh` → `quality_fill_pipeline.py`：pending 候选 → `md_items` → prog_filter 过滤促销/新闻/榜单 → judge(editor) + review(reviewer) 双审 → 通过进 `md_library`

**judge 输出**：`{verdict: keep|drop|unsure, reason: ≤80字符}`，LLM 调用最多 6 轮 / 120s 超时
**校验项**：title 6-28 字、note 60-160 字、URL 存活、查重、quote 可验证

**三道硬门**（这是 33 条候选只发 1 篇的真正原因）：

1. **来源门**：必须第一手实践 / 原创推理 / 官方文档——只有这三类可收，二手转述一律 drop
2. **引文门**：`quote` 和 `whose_quote` 必须能在原文中逐字验证，对不上就 drop
3. **长度门**：`reason` 超过 80 字符即判不合规

> 来源：honcho documents 中 2026-12-03 的接管侦察记录（`Overall System Understanding (GuanFu Site)`），
> 已按当前事实校正两处过期信息：代码路径 `/opt/GuanFu` → `/data/GuanFu`；目标库存 200 → 1000。

## 相关
- 运行宿主与网关上下文见 [[hermes-runtime]]，项目事实的治理约束见 [[sansheng-liubu]]
- 排查案例：[[2026-12-22-guanfu-runid-silent-empty]]（判断线报「队列空」实为 RUN_ID 查询失败被 `|| VAR=""` 吞掉）