# 记忆体检落实回执（P0 → P1 → P2 → 长效）

- 日期：2026-12-28
- 依据：`reports/memory-audit-20261228/REPORT.md`（体检报告）
- 状态：全部执行完毕，control-vps all 全绿

## 一、做了什么

### P0 过期断言（15 条删除 + 2 处 MEMORY 修正）

| 项 | 动作 |
|---|---|
| Hindsight 里断言「记忆字符上限 25000」的旧条目 | 删 11 条 |
| Hindsight 里「每周一 11:00 cron 1722e4088637」 | 删 1 条 |
| Hindsight 里「6 个 profile」的过程描述 | 删 3 条（保留「6→3」结果条） |
| MEMORY.md L31 | 11:00 → **周一 10:10**（monitor 脚本，版本变才唤醒） |
| MEMORY.md L61 | 「每月1号」→「周一」，并补上 10:30 prune、10:40 园丁例程 |

### P1 存量清理（410 条删除）

| 阶段 | 删除 | 说明 |
|---|---|---|
| dedupe | 182 | 同一事实写成 2–3 份，每组留最长一条（相似度 ≥0.7） |
| logs | 228 | 交付自验/验证结果/含 commit sha/check.sh/go test 等一次性流水账 |
| 审计过程条目 | 5 | 这次审计自身的「Assistant 建议…」过程记录 |
| dead | 0 | 已下线项目细节上一轮已清完（prune_dead） |

### P2 MEMORY.md / USER.md 瘦身

- MEMORY.md：**17,563 → 16,122 字节**（≈10,325 字符，占 65,535 上限的 16%；体检报告里按字节算的「27%」是笔误，已更正）（删 2 条云瞳死项目细节；工具箱、升级记录、PHP RCE、仓颉/女娲、倪海厦 压缩成一行或指针）
- USER.md：**4,180 → 3,971 字节**（土豆姐那段去掉个人履历，留结论 + 报告路径）
- 新增 1 条：**会话与记忆规矩**（换任务开新会话 / 纠正两次就重开 / 记忆四类 / 带依据 / 错的删）

### 长效：把规矩写进代码

- `gate.py` 新增 **G8**：任务流水账（交付自验/验证结果/check.sh/go test/提交 sha/HTTPS 200）**拒收**；带「规则/教训/坑/根因」的经验放行
- `--selftest` 17/17 → **19/19**；实测 ingest 当场拦下 7 条流水账
- wiki `entities/hindsight.md` 同步为 G1–G8；skill `personal/hindsight-memory-ops` 同步 G8 判定与清理脚本

## 二、验证

| 项 | 结果 |
|---|---|
| Hindsight 总量 | 2,170 → **1,820**（experience 290 / observation 922 / world 608） |
| 过期 25000 断言 | 11 → **0** |
| 过期 11:00 cron | 1 → **0** |
| 召回实测「记忆字符上限是多少」 | 第 1 条 = 65535 那条（0.63），不再是 25000 |
| 健康门 | 1,820 节点，对齐 100%，增量 0.1 小时前 |
| control-vps all | 全绿（lint 0 FAIL / cron 0 FAIL / verify 对齐 / 备份正常） |
| wiki lint | LINT OK 25 页 |
| gate selftest | 19/19 |
| 记忆仓库同步 | 已 push（含 MEMORY/USER/scripts/skills） |

## 三、回滚

- 每条删除都先整行写进 `/root/backup/memory-cleanup-20261228/backup-<phase>.jsonl`（p0 / dedupe / logs），共 410 条
- 全量快照：`/root/backup/memory-cleanup-20261228/backup-memory_units.jsonl`（2,163 行）
- 回滚方式：把 backup 里的行按 id 重新 insert（Hindsight 是派生存储，重新入库也会补回）

## 四、边界与已知项

- 「近重复」「流水账」判定是启发式的（规范化前缀 + 相似度 0.7 + 关键词），不是人工逐条核对；删掉的每条都在 backup 里可查
- 剩余少量提到「6 个 profile」「25000」的条目是**历史叙述**（「6 个 profile 收敛」「25000→65535」），不是现状断言，保留
- 源头已同步：MEMORY.md / USER.md 改完后重新 ingest 过，不会把删掉的条目再灌回来
- 下次复犯的拦截在 gate G8；存量清理脚本在 `reports/memory-cleanup-20261228/cleanup.py`
