# Kanban 协作流程 · 单主/并行判定 + 看板状态机

> 依据：Hermes 官方 Kanban 文档（`hermes-docs-user-guide` → features → kanban）+
> `/root/.hermes/profiles/cto-zhiyan/SOUL.md` 现有编排约定。
> 看板持久化在 `~/.hermes/kanban.db`，所有成员共享同一块板，每个 worker 是独立 OS 进程。

---

## 一、两套操作面（同一个 DB）

| 操作面 | 谁用 | 通道 |
|---|---|---|
| **工具面** | Agent（模型） | `kanban_*` 工具集：`kanban_show` `kanban_list` `kanban_create` `kanban_link` `kanban_complete` `kanban_request_review` `kanban_request_changes` `kanban_block` `kanban_unblock` `kanban_heartbeat` `kanban_comment` `kanban_attach` `kanban_schedule` |
| **命令面** | 人 / 脚本 / cron | `hermes kanban …`（CLI）、`/kanban …`（斜杠命令）、dashboard |

两边路由同一个 `kanban_db`，读写视图一致，不会漂移。

---

## 二、看板状态机

```
                    ┌──────────────┐
        schedule →  │  Scheduled   │ (park 在截止时间/外部事件唤醒)
                    └──────┬───────┘
                           ▼
  create ──→  todo  ──(依赖清空/auto_promote)──→  ready
                                                   │ dispatcher claim
                                                   ▼
                                              in_progress
                                            /             \
                              request_review                失败/熔断
                                  ▼                              ▼
                               review  ──request_changes──→  changes_requested
                                  │                              │
                              kanban_complete              (回 in_progress 重做)
                                  ▼
                                done
   任意非终态 ──block──→ blocked  (sticky，需 kanban_unblock)
```

---

## 三、单主 vs 并行 · 判定流程（智妍执行）

```
接到任务
  │
  ├─ 风险分级 L0-L4（照 README §七）
  │
  ├─ 是否满足「扇出条件」（README §四，任一即扇）？
  │   1. 跨 ≥2 执行域
  │   2. 子任务 ≥3 且可独立交付
  │   3. 长周期计划任务（跨天/跨会话）
  │   4. 需完整质量门（QA+安全+部署）
  │   5. 用户显式要求并行 / 大型工程
  │
  ├─ 否 → 【单主】智妍串行完成，留痕，结束
  │
  └─ 是 → 过「扇出硬门槛」（缺一不扇）：
          ① 共享决策已一次性拍定并写进每张卡正文
          ② 每张卡有可测验收标准
          ③ 受让人 profile 真实存在
          ④ 限流状态允许并行（查 rate-limit/限流应对方案.md §十一）
          │
          ▼
        【扇出】kanban_create 建卡 → kanban_link 建依赖 → dispatcher 自动派发
```

---

## 四、典型扇出流水线（大型交付）

```
[card-0] 架构与契约（architect-eunjung）
   │  产出 docs/契约.md + decisions/决策.md，写清接口/命名/schema
   ▼  (--parent 链接，子卡继承)
[card-1] 后端实现（fullstack-sunyeon）  ┐
[card-2] 前端实现（fullstack-sunyeon）  ┤ 均依赖 card-0，可并行
        (worktree 隔离，互不阻塞)        ┘
   │  交付带 metadata={changed_files, verification}
   ▼
[card-3] 质量门（qa-hyomin，依赖 card-1,2）
   │  不达标 → kanban_request_changes 退回 card-1/2
   ▼
[card-4] 安全门（security-juri，依赖 card-3）
   │  高危 → 一票否决 block
   ▼
[card-5] 部署（devops-boran，依赖 card-4）
   │  失败 → 回滚，P0/P1 先止损
   ▼
[card-6] 终审合并（cto-zhiyan）→ done → 汇报门
```

**关键纪律**：
- 并行卡依赖同一决策时，智妍**先一次性拍定写进每张卡**（worker 看不到兄弟卡）
- 同一文件 ≥2 条 hotspot 评论 → 单开重构卡
- 跨分支冲突 → 建中立调解卡，双方 `--parent` 链入，不偏袒

---

## 五、Dispatcher 自动化行为（官方机制，我们靠它省心）

| 机制 | 默认 | 说明 |
|---|---|---|
| 调度周期 | 60s | 每 tick：回收 stale claim、回收崩溃 worker、收割超时 worker、提升 ready、原子 claim、spawn |
| `failure_limit` | 2 | 同一任务连续 spawn 失败 2 次 → 自动 `blocked`（last_error 作原因），防抖 |
| `max_retries`（per-task 属性，非 config 键） | 建卡时指定 | 卡级重试上限，覆盖 `failure_limit`。耗尽 → `blocked`（sticky，`recompute_ready` 不自动恢复），需人工 `unblock`。config 层只有 `failure_limit` |
| 迭代预算 | 配置 | worker 到达 ~90% 预算收到 checkpoint 提醒（`agent.budget_warning_ratio` 可调）；耗尽仍受有界重试 |
| Provider 凭据失败 | 立即 | 记 `crashed` + `terminal_provider`，卡 `blocked`（sticky），不撞墙重试 |

> 熔断是**报告机会而非保证**：一个 commit/diff 永不自动完成任务，必须 `kanban_complete` 收尾。

---

## 六、并发与预算（限流的第一道闸）

并行度上限是**限流的硬闸**（详见 `rate-limit/限流应对方案.md`）：
- `kanban.max_in_progress`：全局同时在跑卡数上限
- `kanban.max_in_progress_per_profile`：单成员并发上限（某成员被限流时限制它、放行他人）
- 两者在**每个 dispatcher tick 重读**，改了即生效，**无需重启网关**（重启会打断所有在跑 worker）

推荐配置见 `config-kanban.yaml`。

**单任务运行时上限（2026-12-13 立）**：创建任务时按任务类型设 `--max-runtime`：
- 观复内容源侦察 / 全网核验类（大量搜索+逐站核验）：**30m**（原 20m 经常不够，两次踩线超时 1203s>1200s）
- 普通任务：默认（不设则不强制）
- 超限后 dispatcher 先 SIGTERM 再 SIGKILL 终止 worker 并重试；creation 时务必按类型给足时间，避免无效重试烧额度。

---

## 七、收尾纪律

- 任务完成靠 `kanban_complete` / `kanban_block` 收尾，**不留 running 状态退出**
- `kanban_complete` 前必须验证任务契约（验收标准逐条过）
- 密钥、凭据、敏感日志**不进**任务正文与 metadata，只放指针
- 派卡前确认受让人 profile 真实存在（避免调度器静默失败）