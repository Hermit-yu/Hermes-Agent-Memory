# P5 受控终端与进程操作 — 双模型复核需求清单

主模型执行（智妍），裁判模型（sensenova-6.8-flash-lite）复核。逐条含验收标准。

1. PTY 默认关闭：生产 agent 启动日志 `41 actions registered (pty=false)`，`/api/pty/open` 返回 `terminal capability is disabled`。
2. 启用后真实往返：`pty.open` 返回 `session_id` 且 `state: running`。
3. 输入回显：`echo PTY-REAL-TEST-OK` 后 `chunk` 含 `PTY-REAL-TEST-OK`。
4. 命令执行+退出：`pwd; echo EXIT_CODE=0; exit` 后 `state: exited`、`exit_code: 0`、`chunk` 含 `/` 与 `EXIT_CODE=0`。
5. 增量轮询（断线重连）：offset=0 读后 offset 前进（191），从新 offset 续读返回空增量（无重复）。
6. 审计留痕：auth-audit.jsonl 含 `type=pty, outcome=success` 的 `pty_open_sent`/`pty_input_sent`/`pty_close_sent`。
7. process.kill start_time 校验：`TestKillProcessStartTimeMismatch`（真实 pid+错 start_time → 软拒绝）与 `TestKillProcessStartTimeMatchValidation`（不存在 PID → 软拒绝）全过。
8. 命令白名单：`TestPTYCommandWhitelist`（仅 bash/sh 接受，任意命令拒绝）全过。
9. 并发上限：`TestPTYConcurrencyLimit`（>4 会话拒绝）全过。
10. 输出/输入上限：`TestPTYOutputBounds`/`TestPTYInputBounds` 全过。
11. 探针 27/27：`probePTY` 关闭报 disabled 非失败，启用真实往返，全部通过。
12. 全量 `go test ./...` 绿（agent actions + panel 均 ok）。
13. check.sh 8/8 门禁绿（Go 静态检查/编译/嵌入 JS/前端 9 断言/空白差异）。
14. 前端终端 section：`secTerm` 存在、侧栏入口 `data-target=secTerm`、`btnTermOpen`/`termClose`/`termIn` 渲染、`termState` 显示默认关闭说明。
15. 前端 kill 带 start_time：`.killbtn` 含 `data-st`，kill 请求体含 `start_time`。
16. 提交推送：git HEAD `a430b2c`，`e1c107b..a430b2c`，upstream 已设。
