---
title: 观复判断线报「队列空」但库里明明有候选
created: 2026-12-22
updated: 2026-12-22
type: query
tags: [guanfu, pitfall, postgres]
sources: ["实测：md_candidates 查询 + campaign 日志 + content_rounds.sh:143-190", "修复后实跑验证 12:19-12:51"]
confidence: high
---

# 观复判断线报「队列空」但库里明明有候选

## 结论

**不是内容枯竭，是 `RUN_ID` 查询失败被 `|| RUN_ID=""` 静默吞成了空值。** 判断线拿到空 RUN_ID 就当「没候选」处理，白等 5 轮后 worker 崩掉。

## 问题

2026-12-22 上午，观复单轮战役判断线日志连续 5 次报「队列空，等供给补候选」，最后 worker crashed。但直接查库：

```sql
SELECT status, count(*) FROM md_candidates WHERE run_id='daily-20261222' GROUP BY status;
```

输出：

```
decided   | 76
excluded  | 42
pending   | 33      ← 33 条明明在
```

而且 pending 候选对应 item 的 `fetched_at` 是 11:07–11:21，**判断线 11:27 开始查询时它们已经存在**。

## 根因

`scripts/content_rounds.sh` 第 143 行选 RUN_ID 的写法：

```bash
RUN_ID=$(timeout 60 "$PY" - <<'PY'
  ... SELECT r.id FROM md_runs r WHERE r.day = ... AND EXISTS (pending 候选)
PY
) || RUN_ID=""
```

三个问题叠加：

1. `timeout 60` 太紧——harvest 刚抓完 400 条，PostgreSQL 有大量未提交事务/锁，查询被顶掉
2. python 因超时被 SIGTERM，非 0 退出
3. `|| RUN_ID=""` 把「查询失败」和「真的没候选」**归成同一种结果**

判断线收到空值 → 打印「队列空」→ 等 6 次（12 分钟）→ 收轮 → worker 超时崩溃。

**关键误判**：如果当时不往下查，结论会是「内容源枯竭了」——那是假的。

## 修复

```bash
# 1. timeout 60 → 180
RUN_ID=$(timeout 180 "$PY" - <<'PY'
...
PY
)
# 2. 错误不再吞，单独上报 + 重查
QRC=$?
if [ $QRC -ne 0 ]; then
  log "  ⚠ RUN_ID 查询失败 rc=$QRC（数据库错误或超时），30s 后重查"
  sleep 30
  continue
fi
```

## 验证

修复后 12:19 起跑单轮，判断线正常执行 15 次（不再刷「队列空」）：

```
[12:35:55] --- 第 1 轮开始，库存 990（目标 1000）---
[12:50:08]   ├ 第 9 次判断（run=daily-20261222）后累计发布 1 篇
[12:51:24]   ├ 已判断 15 次仍未达保底，按现状收轮
[12:51:25] 第 1 轮结束：新增 1 篇（库存 991，目标 1000）
```

库存 990 → 991，rc=0。

## 通用教训

**「查询失败」和「结果为空」必须分开处理。** `|| VAR=""` 这种写法在运维脚本里是陷阱——它把基础设施故障伪装成业务状态。凡是「空结果」会驱动后续决策的地方，都要区分 `rc != 0`（故障）和 `结果真的空`（业务）。

## 关联

- [[guanfu]] — 项目总览
- [[wiki-maintenance-loop]] — 同类静默失败模式
