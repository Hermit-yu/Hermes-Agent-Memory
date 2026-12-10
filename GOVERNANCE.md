# 记忆与身份治理规则（GOVERNANCE）

> 生效：2026-12-10 ｜ 制定：智妍（架构规范化 P0） ｜ 版本：v1.0
> 本文件是记忆/身份单一真源（SSOT）的权威说明。与任何其他文档冲突时，以本文件为准。

## 1. 单一真源定义

| 数据类型 | 权威活跃来源（runtime 读写） | 权威备份（git 版本化） |
|---|---|---|
| 长期记忆 | `/root/.hermes/memories/MEMORY.md` | `/root/Hermes-Agent-Memory/hermes-vps/memory/`（同步脚本写入） |
| 用户画像 | `/root/.hermes/memories/USER.md` | 同上 |
| 身份/人格 | `/root/.hermes/SOUL.md`（**唯一活跃版**） | `/root/Hermes-Agent-Memory/SOUL.core.md`（同步脚本写入） |
| 历史人格版本 | 无（不参与运行时） | `/root/Hermes-Agent-Memory/archive/soul-history/`（已归档，带 SUPERSEDED 头） |

## 2. 单向数据流（关键约束）

```
活跃记忆 ~/.hermes/memories/  ──蒸馏──▶  git 仓库 /root/Hermes-Agent-Memory  ──push──▶  GitHub
```

- 流向**单向**：活跃记忆 → git 仓库 → GitHub。
- **git 仓库绝不反向覆盖活跃记忆**。恢复场景（见 §4）是唯一例外，且必须人工发起。

## 3. SOUL 唯一活跃版

- 权威活跃 SOUL = `/root/.hermes/SOUL.md`，由每日同步脚本 `hermes-memory-sync.sh` 备份到 `SOUL.core.md`。
- 历史版本（`SOUL.master.md` / `SOUL.core.md` 旧版 / `Underlying SOUL file.md`）已移入 `archive/soul-history/`，文件头带 `[已归档 · SUPERSEDED]` 标记，**不参与运行时加载**。
- 禁止在 Hermes home 内再放第二份 `Hermes-Agent-Memory` 目录。

## 4. 恢复流程（唯一允许的反向操作）

1. `cd /root/Hermes-Agent-Memory && git pull`
2. 人工 `cp` 对应文件回 `~/.hermes/memories/` 或 `~/.hermes/SOUL.md`
3. 重启相关服务前先确认文件完整性
> 恢复属高风险操作，须人工确认，不进自动化。

## 5. 同步与 D3 防护

- 同步：cron `UTC 20:00`（北京 04:00）跑 `~/.hermes/scripts/hermes-memory-sync.sh`，含 D3 敏感串扫描、命中即 abort、rebase 冲突即停、不 force-push。
- 待办（P1）：D3 脱敏目前仅覆盖 git push 一处，需抽成公共模块覆盖所有出站路径（见架构计划 P1）。

## 6. 冗余清理记录

| 日期 | 动作 | 位置 |
|---|---|---|
| 2026-12-10 | 隔离无 .git 旧副本（24 项 / 193M） | `~/.hermes/_archive/HAM-stale-20261210/`（隔离一周后可删） |
| 2026-12-10 | 归档 3 份历史 SOUL（带 SUPERSEDED 头） | `archive/soul-history/` |

## 7. 治理协议映射（三省六部）

> 三省六部制度**本体真源** = `~/.hermes/skills/personal/ziyan-governance/`（v1.4.0，含三省/六部/早朝官角色 SOUL、诏书模型映射、执行协议）。本节只做"制度 → 记忆/数据治理"的映射，不重复制度定义。

| 机关 | 对应本文件/记忆治理职责 |
|---|---|
| 中书省（规划起草） | 任务拆解、记忆改动计划；标注风险级别 |
| 门下省（审核封驳） | 批量/高风险记忆改动前置审核；L3 可暂缓 |
| 尚书省（派发执行） | 按审批结果路由读写执行 |
| 户部（资源） | 控制记忆体量与索引成本（对应 §2 蒸馏 + >30 天归档） |
| 礼部（文档/汇报） | 记忆写入格式与脱敏规范（对应 §2 单向流 + 同步脚本 D3 扫描） |
| 兵部（执行） | 在批准范围内执行记忆/文件改动 |
| 刑部（合规/审计） | 敏感字段禁止写入长期记忆与版本库；保留审计证据链 |
| 工部（基础设施） | 同步脚本、cron、网关等变更走变更窗口 + 回滚方案 |

**审计字段标准**（刑部主责）：请求人 / 请求 / 审批人 / 结果 / 证据 / 执行日志 / 回滚点 / 执行主体。
