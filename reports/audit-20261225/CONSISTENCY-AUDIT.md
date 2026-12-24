# 记忆仓库一致性审计 · 2026-12-25

> 对象：`Hermit-yu/Hermes-Agent-Memory`（PUBLIC）↔ 活侧 `/root/.hermes`
> 方法：五路机器检查，全部可复跑；不接受"看起来对"。

## 结论

| 检查 | 结果 |
|---|---|
| git 对齐 | 本地 = 远端 `5dd78c9`，工作树 0 未提交 |
| 结构一致性 `sync-verify.py` | **全一致 ✅**（8 类：memories/skills/scripts/cron/ledger/hooks/plugins/dual-review） |
| 内容新鲜度 `sync --check` | **无变化** |
| 对称性 `symmetry/verify.py` | **全对称 ✓**（换机 clone 一次可复原） |
| 换机就绪 `recovery-check.py` | **可以换机 ✅**（8 项全 PASS） |
| 文本卫生 `agent-text-lint` | **0 FAIL / 55 WARN**（WARN 均为第三方 sn-* 描述长度） |

## 发现并修复的问题

| # | 问题 | 性质 | 修复 |
|---|---|---|---|
| 1 | 记忆条目漂移：活侧多 1 条（沙箱隔离教训），仓库没有 | 真实漂移 | 同步（`7735780`） |
| 2 | 技能参考漂移：活侧多 2 个新参考文件（`isolated-agent-experiments.md`、`agent-text-ablation.md`）+ 3 个 SKILL.md 改动 | 真实漂移（本次会话沉淀） | 同步 |
| 3 | cron 目录里 `ticker_heartbeat`/`ticker_last_success` 被当内容比对，实际是运行时心跳 | 判定噪音 | 加入忽略清单并从仓库删除 |
| 4 | 同步脚本第 9.5 步找 `state-*.db.gz`，而快照已改 `.enc` → `ls` 失败 + `set -e` **静默中断**（日志写到一半就没了） | 逻辑 bug | glob 改 `.enc` + 加 `trap ERR` 失败留痕 |
| 5 | 对称校验器仍按旧布局找件：`hermes-vps/MEMORY.md`（已归档）、`state-20261024.db.gz`（已加密改名）→ 常驻 GAP | 过期 | 改 glob 最新 `.enc` + 归档路径；轮转备份改 DERIVED |
| 6 | 文档过期：`skills/` 写"51MB/1676 文件"（实为 93MB/2914）、顶层 `SOUL.core.md` 已归档仍列为顶层、`restore.sh` 写死"14 项"、运行手册写"12k messages/84 sessions"（实为 40,519/171）、"九类"（实为十类） | 陈旧陈述 | 逐条改为实测值 |

## 剩余风险（需决策，非技术债）

1. **git 历史里有明文旧快照**：`state-20261024.db.gz` 27MB / 12,224 条消息，自 10-23 起在公开仓库可见。彻底清除需重写历史 + force push。
2. **密钥包密码唯一副本在本机**：`/root/.hermes/vault-passwords/vault-current.txt`，本机报废即失效，需离线另存。
3. **仓库 PUBLIC**：人格、记忆、审计报告全网可读；加密包虽加密仍暴露在公网。

## 复跑

```bash
cd /root/Hermes-Agent-Memory
python3 scripts/sync-verify.py          # 双边结构
bash scripts/hermes-memory-sync.sh --check   # 内容新鲜度
python3 hermes-vps/symmetry/verify.py   # 换机可复原性
python3 scripts/recovery-check.py       # 就绪度（exit 0 = 可换机）
python3 scripts/agent-text-lint/lint.py # 文本卫生
```
