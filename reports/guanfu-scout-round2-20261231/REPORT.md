# 观复内容源侦察 · 2026-12-31 第二轮（手动加轮）

## 结论

今天观复两轮侦察都收官了：cron 首轮 + 我手动加的第二轮，共新增 **15 个源**、采集 **415 条**新条目、judge 双审后**发布 22 条**。**在架可见库存 1370**（md_library 原始行 1464，其中 94 条已下架 removed_at 非空——站点显示的是去下架后的在架数）。

## 第一轮（cron 09:40，自动）

- 新增源 **8 个**，采集 **304 条**
- judge：editorKept 12 / editorDropped 99 / unsure 14，当轮 published 0（多数太短或软文，被三道硬门拦下）

## 第二轮（手动加轮，t_6177c716，13:28–13:59）

- worker 全网侦察验证出 331 个候选源，去重后入库 **7 个新源**（如 Dave Ebbelaar、观海听涛、LiaoKe的博客、storytellingwithdata、Chandler的博客 等）
- 采集 **111 条**新条目入库
- judge 双审：editorKept 13 / reviewerKept 12 / **published 22** / failed 22（failed 多为 429 限流，重试可捞）

## 定时任务状态（无需激活，本来就活着）

| 任务 | 频率 | 状态 |
|---|---|---|
| scout_pipeline | 每日 09:40 | 存活 |
| quality_fill_loop | 每 30 分钟 | 存活（库存 1339→1370 在架） |
| health_covers | 每日 10:00 | 存活 |
| kanban_round_dispatch | 3 小时一轮 | 存活 |

## 遗留问题

- **7 个源持续抓不到**（Felix 出海营销 403、FullStack AI 404、软山网络失败、王奕杰 404、江狐説 500、TubeBuddy 503、SIMON BLOG 301 非订阅源）——建议下一轮单独排查或下架
- md_library 在架可见库存 **1370**（原始行 1464，其中已下架 94），距 TARGET 3000 还差 **1630**；瓶颈是 keep 率低（~11%）和 judge 的 429 限流

## 新增脚本（观复目录内，可复用）

- `scripts/guanfu_round2.sh` + `guanfu_collect_r2.py`：第二轮采集+判断封装（支持只跑判断段）
- `scripts/guanfu_verify_r2.py`：落地核验
- `data/source-scout/poll_task.sh`：kanban 任务轮询
- `data/source-scout/task-body-20261231-2.md`：第二轮任务体（黑名单已换成动态 399 host）

---
*经三省六部 report_gate 审核：verdict=RELEASE（刑部证据实跑全过 / 枢密院一致性通过 / 中枢院终审 landed=true）*
