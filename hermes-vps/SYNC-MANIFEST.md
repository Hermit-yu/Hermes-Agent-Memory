# 同步清单 / SYNC MANIFEST

> 定义活侧 `/root/.hermes` 与本仓库之间**哪些同步、哪些绝不同步、怎么验证**。
> 执行者：`scripts/hermes-memory-sync.sh`（cron 每日 04:00；手动 `--check` 预演）。
> 2026-12-25 立：此前的同步只覆盖 memories + SOUL，其余类别长期无人管 → 双边漂移（skills 21 个文件、cron jobs.json、账本、hooks 全部没镜像）。

## 1. 镜像类（活侧 → 仓库，单向，rsync --delete）

| 类别 | 活侧 | 仓库 | 说明 |
|---|---|---|---|
| 记忆 | `memories/` | `hermes-vps/memory/` | MEMORY.md / USER.md，排除锁与数据库 |
| 人格 | `SOUL.md` | `hermes-vps/SOUL.md`、`hermes-vps/SOUL.core.md`、`SOUL.md` | `SOUL.master.md` **不在写入列表**（母本只增不删） |
| 技能 | `skills/` | `skills/` | 排除 `.hub/`、`.locks/`、`cache/`、`.curator_*`、`.usage.json` |
| 脚本 | `scripts/*.sh` | `scripts/` | 只增改，**不删**仓库独有工具（agent-text-lint 等） |
| cron 定义 | `cron/jobs.json` | `hermes-vps/cron/jobs.json` | 只镜像任务定义；执行历史/锁不同步 |
| 失误账本 | `mistake-ledger/` | `hermes-vps/mistake-ledger/` | LEDGER.md + tally.py |
| 治理钩子 | `hooks-gates/` | `hermes-vps/hooks-gates/` | sansheng_gate.py（pre_tool_call 闸门） |
| 双模型裁判 | `dual-review/` | `hermes-vps/dual-review/` | 代码 + verdict；排除 `evidence-*/`、`__pycache__`、日志 |
| 配置 | `config.yaml` | `hermes-vps/config.yaml.example` | **脱敏**：密钥值 → `${REDACTED}` |
| 会话快照 | `state.db` + `sessions/` | `services/state-snapshot/*.enc` | 超 30 天自动刷新；VACUUM+gzip+**AES**（仓库 PUBLIC，聊天记录不能裸奔），只留最新 |

## 2. 绝不镜像（运行时状态 / 二进制 / 凭据）

`state.db*`、`sessions/`、`logs/`、`cache/`、`tools/`、`installs/`、`hermes-agent/`、`lsp/`、
`profiles/*/state.db`、`_archive/`、`state-snapshots/`、`runtime/`、`kanban.db*`、
`auth.json`、`.env`、`gateway*`、`models_dev_cache.json`、`audio_cache/`、`image_cache/`、`images/`。

理由：要么是每台机器重新生成的运行时状态（同步只会互相污染），要么是凭据（进 git = 事故）。

## 3. 仓库独有（不同步回活侧）

`reports/`、`ops/`、`services/`、`Workspace/`、`hermes-evolution/`、`governance/`、`archive/`、
`projects/`、`deliveries/`、`scripts/agent-text-lint/`。这些是档案与工具，活侧没有对应物。

## 4. 验证（每次同步后必须做）

```bash
bash scripts/hermes-memory-sync.sh --check     # 应输出「无变化」
python3 scripts/sync-verify.py                 # 应输出「全一致 ✅」（exit 0）
python3 scripts/agent-text-lint/lint.py        # 应 0 FAIL
git status -sb                                 # 应 main...origin/main（无领先/落后）
```

双向 diff 口径：对 §1 每一类跑 `diff -r`（排除 §2 清单），结果必须为空。

## 5. 已知例外

- `hermes-vps/archive-legacy/layer1-20261225/`：2026-10 的旧 Layer-1 笔记，被 `memory/` 取代后归档，不再同步。
- `archive/soul-history/SOUL.core.legacy-20261225.md`：旧根目录 SOUL.core.md（14KB，与活侧 5.7KB 分叉），归档留证。
- 顶层 `MEMORY.md` / `USER.md`：弃用存根（指向 `hermes-vps/memory/`），不同步。
