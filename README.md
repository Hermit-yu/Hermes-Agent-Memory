# Hermes-Agent-Memory

> 智妍 / Hermes 的长期人格、记忆、治理、项目源文件与**换机恢复**仓库。
> 活侧真源是 `/root/.hermes/`；本仓库是它的单向镜像 + 档案 + 工程工作区。

**规模（2026-12-25 实测）**：git 跟踪 5,373 个文件 / 311MB（不含 `.git`）。

## 先看哪里

| 想做什么 | 看这个 |
|---|---|
| 日常导航 | [`REPOSITORY-INDEX.md`](REPOSITORY-INDEX.md) |
| 全量地图 + 搬家/一致性纪律 | [`REPOSITORY-MAP.md`](REPOSITORY-MAP.md) |
| 换机复原 | [`ops/RECOVERY-RUNBOOK.md`](ops/RECOVERY-RUNBOOK.md) |
| 同步口径（哪些镜像、哪些绝不镜像） | [`hermes-vps/SYNC-MANIFEST.md`](hermes-vps/SYNC-MANIFEST.md) |

## 三条自检命令

```bash
bash scripts/hermes-memory-sync.sh --check   # 活侧 vs 仓库：应「无变化」
python3 scripts/sync-verify.py               # 逐类比对：应「全一致 ✅」
python3 scripts/recovery-check.py            # 换机就绪：exit 0 = 可换机
```

## Authority / 权威来源

- [`governance/SOURCE-OF-TRUTH.md`](governance/SOURCE-OF-TRUTH.md) — 权威来源矩阵
- `hermes-vps/SOUL.master.md` — 完整人格母本（同步脚本**不覆盖**）
- `hermes-vps/SOUL.core.md` — 运行时核心人格镜像
- `hermes-vps/memory/` — 灾备记忆镜像（MEMORY.md / USER.md）
- `projects/` — 各项目事实源

## Main directories / 主要目录

| 目录 | 用途 |
|---|---|
| `hermes-vps/` | Hermes 灾备核心：SOUL、memory 镜像、`restore.sh`、`symmetry/verify.py`、`SYNC-MANIFEST.md` |
| `services/` | 恢复材料：`vault/`（加密密钥包）、`state-snapshot/`（加密会话快照） |
| `scripts/` | 同步与护栏：`hermes-memory-sync.sh`、`sync-verify.py`、`state-snapshot.sh`、`vault-build.sh`、`recovery-check.py`、`agent-text-lint/`、`ufw-canary.sh`、`service-delivery-check.sh` |
| `ops/` | 运维手册与现场快照：换机手册、nginx/systemd/ufw/crontab、DNS 记录 |
| `governance/` | 治理规则：权威矩阵、风险分级、双脑协议 |
| `hermes-evolution/` | 自学习引擎 HEF（Phase0-7 + 三省六部 + 汇报门） |
| `skills/` | 可复用 Skill 包（93MB / 2,914 文件） |
| `memory-echoDB/` | 长期记忆归档（文件型真相源） |
| `memory/` | 日志与迁移记录 |
| `projects/` | 活跃项目源文件 |
| `Workspace/` | 操作工作区（含参考仓） |
| `reports/` | 独立报告（含一致性审计、代理文本审计） |
| `deliveries/` `archive/` `automation/` `coding-team/` `agent-team/` | 历史交付与归档材料 |

## 一致性纪律（摘要，详见 `hermes-vps/SYNC-MANIFEST.md`）

- **镜像十类**：memories / SOUL / skills / scripts / cron 定义 / mistake-ledger / hooks-gates / dual-review / config（脱敏）/ 加密会话快照
- **绝不镜像**：`state.db*`、`sessions/`、`logs/`、`cache/`、`tools/`、`auth.json`、`.env`、`gateway*` 等运行时状态与凭据
- **绝不覆盖** `SOUL.master.md`
- 同步后必须双向 diff 到无差异才收口；`hermes-memory-sync.sh` 每日 04:00 由 cron 执行

## 安全

- 本仓库当前是 **PUBLIC**：人格、记忆、报告全网可读。密钥包与会话快照均已加密（AES-256-CBC / PBKDF2 200000），但**密码不在此仓库**。
- 密码唯一副本在活机 `/root/.hermes/vault-passwords/vault-current.txt`，须离线另存。
- 明文密钥永不进 git；提交前 `agent-text-lint` 的 D3 检查会拦。

## Legacy compatibility / 历史兼容

根目录 `SOUL.md` 是活侧镜像；`MEMORY.md` / `USER.md` 自 2026-12-24 起是**弃用存根**，只指向 `hermes-vps/memory/`，不要再当事实源读。

## EchoDB Memory CLI

- 旧入口：`automation/echodb/echodb.cmd`、`automation/echodb/echodb.ps1`
- 用法：`echodb-fusion/ours/memory-engine/mvp-bm25/docs/USAGE.md`
- 中文手册：`echodb-fusion/ours/memory-engine/mvp-bm25/docs/操作手册-中文.md`
- 回归：`node echodb-fusion/ours/memory-engine/mvp-bm25/scripts/regression.js`
