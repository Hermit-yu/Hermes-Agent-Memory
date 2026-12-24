---
name: hindsight-memory-ops
description: Hindsight ingest + dedupe + verify after every load.
version: 1.0.0
author: 智妍
license: MIT
metadata:
  hermes:
    tags: [memory, hindsight, verify, dedupe]
    related_skills: [llm-wiki]
---

# Hindsight 记忆系统运维

## When to Use

- 向 Hindsight 灌入或补灌任何记忆内容
- 排查 Hindsight 召回不准、返回 0 条、retain 报错
- 检查记忆库与事实源是否对齐

部署在 `/data/hindsight`（docker compose：`hindsight-app` + `hindsight-db`），bank = `zhiyan-mem`，API `http://localhost:8888/v1/default`。

## 铁律：入库后必做两件事

每次 retain 内容之后，**必须**依次跑：

```bash
cd /data/hindsight
python3 dedupe_hindsight.py --apply --near   # 去重（完全重复 + 近似重复）
python3 verify_hindsight.py                  # 对齐验证，必须 100% 命中
```

任一不达标就不算入库完成。这与 LLM-Wiki 的 lint/verify 同级纪律。

## 入库要点

- **批量上限 4 条**：一次 retain 超过 4 条约 40% 概率 500。用 `ingest_batch.py`（自适应降级 4→2→1）或 `retry_missing.py`（单条 + 5 次重试 + 退避）。
- **单条内容 ≤ 250 字**：超长先按句号/分号拆分，否则 400 `inference request is invalid`。
- **retain 是提炼改写**：`memory_units.text` 不等于原文，所以「原文精确匹配」判断是否入库会误报全缺失。核对只能用语义召回。

## recall 正确参数

`limit` 参数**不存在**（被静默忽略，返回全部）。正确用法：

```bash
curl -s -X POST "$API/banks/zhiyan-mem/memories/recall" \
  -H 'Content-Type: application/json' \
  -d '{"query":"...","max_tokens":1500}'
```

- `max_tokens` 控制返回量（300 太小会返回 0 条）。
- `rerank: true` 当前配置（rrf）下会导致返回 0 条，别开。
- 分数范围约 0.1–1.1，相关结果通常 ≥1.0。

## embedding 模型

**必须用中文模型** `BAAI/bge-small-zh-v1.5`（512 维）。默认 `all-MiniLM-L6-v2` 是英文模型，中文向量区分度为零（所有分数挤在 0.98–1.10），语义检索等于失效。

换模型必须清空 `memory_units`（维度不兼容），且要重新灌入全部内容。

## 环境变量（docker-compose.yaml）

- `HINDSIGHT_API_EMBEDDINGS_LOCAL_MODEL=BAAI/bge-small-zh-v1.5`
- `HINDSIGHT_API_RERANKER_PROVIDER=rrf`
- LLM 走 sensenova（custom provider），需浏览器 UA 绕过 WAF。

## 常用脚本

| 脚本 | 用途 |
|---|---|
| `ingest_batch.py [start] [end]` | 批量入库，自适应降级 |
| `retry_missing.py` | 补灌缺失，单条重试 |
| `dedupe_hindsight.py [--apply] [--near]` | 去重 |
| `verify_hindsight.py [阈值]` | 对齐验证 |
| `check_missing.py` | 粗查（仅参考，勿作准） |

## 备份与恢复

记忆库只有一份 PostgreSQL 卷，卷丢了全丢。备份链（已固化，crontab `30 4 * * *`）：

```bash
/data/hindsight/backup_hindsight.sh   # 也可跑 skill 内 scripts/backup_hindsight.sh
```

它做三件事：

1. `pg_dump -Fc` → `/data/hindsight/backups/hindsight-YYYYMMDD.dump`（保留 7 天）
2. 可读文本导出 → `memory_units-YYYYMMDD.json`（保留 7 天）
3. 最新文本覆盖到 `/root/Hermes-Agent-Memory/hermes-vps/hindsight/memory_units.json`，由仓库的 git 历史提供长期版本

**提交前必须先扫真实凭据模式**，再 add/commit/push：

```bash
grep -oE 'sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}' \
  hermes-vps/hindsight/memory_units.json
```

记忆文本里正常会出现“密钥/凭据/token”这类**词**（它们是规则描述），不算命中；只有上面这些真实值形态才算。

恢复：

```bash
docker exec -i hindsight-db pg_restore -U hindsight_user -d hindsight_db --clean --if-exists \
  < /data/hindsight/backups/hindsight-YYYYMMDD.dump
```

恢复后必须重跑 dedupe + verify 才算完成。

**边界要如实告知用户**：Hindsight 是主动灌入型，不自动记录聊天；所有备份终点是同一个 GitHub 仓库，账号层面仍是单点。

## 常见故障

- **retain 500**：批量太大或单条太长，降级到 1 条并缩短内容。
- **recall 返回 0 条**：`max_tokens` 太小，或开了 `rerank: true`。
- **recall 排序乱**：embedding 模型是英文的，换 bge-small-zh。
- **容器 OOM**：模型加载占约 700MB，机器需 ≥2GB 空闲。
