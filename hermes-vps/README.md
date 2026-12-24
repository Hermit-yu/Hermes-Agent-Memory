# Hermes VPS / Hermes VPS 镜像

**English:** Authoritative Hermes identity and disaster-recovery mirror (live `/root/.hermes` → here, one-way).

**中文：** Hermes 活侧（`/root/.hermes`）的灾备镜像目录。同步口径见 `SYNC-MANIFEST.md`，执行者 `scripts/hermes-memory-sync.sh`。

## 内容

| 路径 | 说明 |
|---|---|
| `SOUL.master.md` | 完整人格母本（权威，同步脚本**不覆盖**） |
| `SOUL.core.md` / `SOUL.md` | 运行时核心人格镜像（= 活侧 SOUL.md） |
| `memory/` | 运行时记忆镜像（MEMORY.md / USER.md） |
| `cron/jobs.json` | 定时任务定义 |
| `mistake-ledger/` | 失误账本 LEDGER.md + tally.py |
| `hooks-gates/` | 治理闸门 sansheng_gate.py |
| `dual-review/` | 双模型裁判代码与 verdict |
| `config.yaml.example` | 配置结构示例（密钥已脱敏为 `${REDACTED}`） |
| `plugins/` `profiles/` `hindsight/` `knowledge-base/` `ops/` `backups/` `pending/` | 历史镜像与档案（按需维护） |
| `archive-legacy/layer1-20261225/` | 2026-10 旧 Layer-1 笔记，已被 `memory/` 取代 |

## 一致性

```bash
bash scripts/hermes-memory-sync.sh --check   # 预演，应「无变化」
```

技能、脚本、账本等其余类别的镜像位置在仓库根（`skills/`、`scripts/`），见 `SYNC-MANIFEST.md` §1。
