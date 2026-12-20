# 限流 / 额度墙下的长线任务稳定运行

适用于运行在免费/低额度通道、需要跨天/跨会话持续推进的长周期任务。把限流当**默认假设**而非异常来设计。配置键以官方 `fallback-providers` 文档为准。

## 错误分类决定动作
| 错误 | 重试 | 动作 |
|---|---|---|
| HTTP 429 / 额度耗尽 | 先主通道退避耗尽 | 才切 fallback |
| 5xx（500/502/503） | 先主通道退避耗尽 | 才切 fallback |
| 401/403/404 | **不重试** | 立即切 fallback（重试无意义） |
| 空响应/畸形响应 | 反复则重试 | HTTP-200 但正文只有路由器超时语、零 completion token 也算 |

## 关键旋钮
- `fallback.min_switch_reset_seconds`（默认 0=总切）：主通道声明的 reset 窗口早于该秒数就**不切**，由内建指数退避（60s→4h）就地等。设 120 可减少短暂限流也切换、反复打碎 prompt cache。
- 切 fallback 会**重置 prompt cache**（cache 按 model/account 键）——这是「少切换」的核心理由。
- **不要自造 sleep 重试循环**：内建退避已够，自造会指数爆炸。退避窗口内做不耗额度的本地工作（读文件/整理/写注释）。

## 并发闸门（请求排队）
`kanban.max_in_progress`（全局在跑上限）、`max_in_progress_per_profile`（被限流的成员受限、其他照常）、`max_spawn`（每 tick 最多 spawn，置 0=急停且穿过保存过程）、`dispatch_interval_seconds`（拉长=降瞬时密度）。这些**随每个 dispatcher tick 重读，改即生效、无需重启网关**（重启会打断所有在跑 worker）。

## 降级阶梯（按额度/限流水位选）
| 级别 | 触发 | 行为 |
|---|---|---|
| D0 正常 | 通道健康、额度足 | 全功能、正常并发 |
| D1 省 | 额度<50% 或偶发 429 | 降并发、高优先级优先、缩短 worker 预算 |
| D2 挤 | 额度<20% 或频繁 429 | `max_spawn:0` 停派发；只保 running 收尾；低优先级 park |
| D3 最小 | 双通道都紧张 | 仅主会话串行做 P0，看板暂停，长线整体 park |
| D4 挂起 | 通道全挂 | 全部 blocked/Scheduled，退避后巡检恢复 |

**铁律：降级不降治理级别**——D2/D3 时高风险动作仍须等审批，不因额度紧张放行。

## 长线任务持续执行（组合官方内建机制）
1. **看板持久化**（`kanban.db`）：状态跨进程/会话/重启存活。
2. **Scheduled park + deadline 唤醒**：`hermes kanban schedule <id>` park，到点 dispatcher 自动唤醒。
3. **cron 定时驱动**：建一个「读看板→按优先级 promote→dispatcher 接管」的巡检 job（每日 1-2 次），`cron.catch_up_missed: true` 错过点补跑。
4. **heartbeat + 进度评论**：worker 长任务中定期 `kanban_heartbeat` + `kanban_comment` 存进度，断点可续。
5. **优先级调度**：额度紧张只派 P0（止损）/P1（用户等待），低优先级用 `kanban schedule` park 到额度充裕窗口。
6. **sticky blocked 保护**：`failure_limit`/`max_retries`/provider 凭据失败落 `blocked`，`recompute_ready` **不**自动恢复——防止无人值守时无限撞墙烧额度，需人工 `kanban_unblock`。

## 长线任务 SOP
```
拆成有序卡 → 首卡 Scheduled(deadline=现在) 其余 todo/park
  → cron 到点唤醒 → dispatcher 派首卡 → complete + 进度评论
  → cron 下周期 promote 下游卡 → 循环
  → 全链 done → 汇报门 → 回执
```
额度紧张时：cron turn 里执行优先级 + 降级判定，**宁 park 不烧干**。

## 铁律
- **扇出并行 = 一次烧多份额度**，扇前必过通道健康预检；D2 以上**不扇并行**，改单主串行 P0/P1。
- 每张卡开始写目标+已定决策、关键进展存进度评论、退出前 `complete`/`block` **不留 running**。
- 巡检看 `blocked` 与长期 `running`（heartbeat 停滞）；持续 blocked + 双通道 429 → 提醒用户。
