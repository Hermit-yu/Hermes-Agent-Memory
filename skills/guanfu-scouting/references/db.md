# 观复 DB 访问与 schema 要点

## 连接（唯一可靠路径）

psql 直连要密码（fe_sendauth 报错），别猜。走 backend 自己的环境：

```bash
cd /data/GuanFu/backend
PYTHONPATH=/data/GuanFu/backend .venv/bin/python
>>> from app.db import engine   # 配 sqlalchemy text() 用
```

连接信息在 backend 的 .env（DATABASE_URL 一条）。非服务上下文跑脚本时若环境里没有 DATABASE_URL，先取这一条键加载进环境再执行；不要把整个 .env 文件转储到日志或磁盘。

## md_sources schema（2026-12-31 实测）

列：`id, name, kind, url, industry_ids, status, first_fetched_at, last_fetched_at, last_error, updated_at, source_type, config`

- **没有 domain 列**：host 从 `url`（feed 地址）+ `config`（JSON，含 site_url）里 urlparse 提取，去掉 `www.` 前缀。
- **status ∈ active / trial / disabled**（当时 327 / 86 / 568，总计 981；wiki 写的「672 live」已过期，以实查为准）。
- **industry_ids 是 text[]，不是 jsonb**：展开用 `unnest(coalesce(industry_ids,'{}'::text[]))`；写 `jsonb_array_elements_text(coalesce(...))` 会报 COALESCE types mismatch。

## 常用查询

```sql
-- live host 黑名单（喂给 scout 任务体）
SELECT url, config FROM md_sources WHERE status IN ('active','trial');

-- 领域分布（找薄弱领域）
SELECT v.val, count(*) FROM md_sources,
       unnest(coalesce(industry_ids,'{}'::text[])) v(val)
WHERE status IN ('active','trial') GROUP BY v.val ORDER BY count(*) DESC;
```

领域 id 全集（任务体 industry_ids 只能从这里选）：ai-coding / ai-media / automation / creator / cross-border / cross-border-infra / design / domestic-ecom / enterprise-ai / growth / indie / office / self-media / ai-video。尾部（最薄弱）常年是 domestic-ecom、self-media、ai-video、creator、office、ai-media——具体以实查分布为准。

## md_library / md_items schema（2026-12-31 实测）

- **md_library 没有 run_id 列**：无法按 run 统计本轮发布数；按时间核验用 `admitted_at >= now() - interval 'N hours'`（入库时间戳列；published_at 是文章原发布时间，别混用）。
- **md_items 没有 status 列**：列只有 id/source_id/platform/url/title/author/published_at/fetched_at/content_hash/text/body——「已发布」状态在 md_library，不在 md_items。
- md_library 总行数 = quality_fill_loop 报的「库存」对账口径（TARGET=3000）；核验汇报数字必须能对上这个 count。
- md_library 其他列：industry_id/question_id/rank/quality/removed_at（下架带 removed_reason）等，行数口径以实查为准。

## 其他表（wiki 快照，用前同样要实查）

md_items（原料全文）· md_candidates（候选，status pending 等 judge）· md_decisions（editor/reviewer 双审）· md_digests（结论）· md_core_memory（方法论）。行数和 wiki 有出入，写 SQL 前先 information_schema.columns 核对列名。

**md_candidates.run_id 有外键指向 md_runs**：给候选指派 run 前，run 必须已存在（`runs.create_run` 先建），否则 UPDATE 报 ForeignKeyViolation 并整事务回滚。