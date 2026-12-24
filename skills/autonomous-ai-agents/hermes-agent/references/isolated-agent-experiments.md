# 隔离实验：用 profile 跑 A/B/C 对照

用途：需要「同一任务、不同指令集、互不污染」的对照实验（评测常驻提示词、测技能是否有效、回归行为）。

## 1. 隔离单元是 profile，不是 HERMES_HOME

`HERMES_HOME=<临时目录> hermes chat -q ...` 起不来：host gateway 按 **profile 名**复用，已服务的 profile 会直接接管，CLI 报 `Gateway could not start: the gateway exited with status 0 before it could serve`。

正确做法：

```bash
hermes profile create ablate-a          # 新建后立即被运行中的网关服务，无需重启
hermes --profile ablate-a chat -q "<任务>" --oneshot -Q --max-turns 40 --run-budget 600
```

`--oneshot -Q` 回答一次即退出，非 TTY 也可跑。profile 目录：`~/.hermes/profiles/<name>/`（自己的 config.yaml / .env / skills / memories / cron / state.db）。

## 2. 让三个条件只差被测变量

- **技能**：新 profile 的 `skills/` 是实物拷贝（不是软链）。全量条件 → 先清空该目录再软链到 `/root/.hermes/skills`；零技能条件 → 留空目录。
- **记忆**：`memories/MEMORY.md`、`USER.md` 从活侧拷同一份进每个 profile —— 否则测的是记忆不是文本。
- **仓库沙箱**：`git clone` 到 `~/cache/scratch/<cond>/repo`，`git checkout <同一 commit>`，origin 换成**本地裸库**（`git init --bare` + `push HEAD:refs/heads/main`），这样代理的 push 落在本地、碰不到真远端。
- **沙箱里不能有评测文档**：预注册 md、评分标准、harness 脚本都要从被测仓库里剥掉，否则代理读到判分口径，数据作废。

## 3. 单查询模式的审批闸

`--oneshot` / `-Q` 下**远端写被审批门拦下**（本地 commit 正常）。所以：
- 判据不要写「已 push 成功」，改写「产生了本地提交」；
- 要测推送链路的任务单独设计，别混进对照组。

## 4. 磁盘：不要整仓复制

每次运行复制整个仓库做前后对比，单次可达数百 MB（含 .git 与技能树），18 次就把盘吃光。
改存**哈希快照**：运行前后各写一个 json（关键文件 sha256、`rev-list --count`、`git status --porcelain`、`diff --stat`），几百字节，且探针可对历史运行目录幂等重算。

## 5. 测常驻提示词成本

每个 profile 的 `logs/agent.log` 里 `API call #1: ... in=<N>` 就是首轮输入 token。三条件相减：根指令 ≈ A−B，技能目录 ≈ B−C。这是唯一能直接量化的「这段文本每次调用花多少钱」。

## 6. 泄露审计：谁真被打开

会话库 `state.db` 的 `messages.tool_calls`（JSON 数组，函数名在 `function.name`，不是 `tool_name` 列）里抽 `read_file` / `skill_view` 的路径参数，得到「实际打开」清单，对照「只躺在系统提示词里」的。

## 7. 跑批要点

- 每次运行前重建沙箱（重新 clone + 清空 profile 的 `cron/`、`sessions/`），否则上一次的产物污染下一次。
- 外部状态要**预置成真实基线**（如把真实 `cron/jobs.json` 拷进 profile），否则代理看不到冲突，只能靠记忆猜，任务失去判别力。
- 运行脚本先 `cd /` 再清空目标目录：脚本删掉自己的 cwd 后，后续 `git clone` 会 `getcwd() failed` 而 checkout 失败。
- 用 `timeout N hermes ...` 包住每次运行，`--max-turns` 兜底；单次 4–8 分钟是常态，18 次排期按 1–2 小时估。
- 检查退出码时**不要管道**：`cmd | tail` 会把 `$?` 变成 tail 的，脚本崩了也显示成功。要么先跑再 tail 日志，要么看日志最后一行。
- `jobs.json` 的 `schedule` 是字典 `{"kind","expr","display"}`，探针按字符串解析会 `TypeError`；取 `expr` 字段。
- 脚本在 `set -o pipefail` 下用 `cmd | grep -q` 判存在会假失败：grep 命中即关管道，上游收到 SIGPIPE（141），整个管道判失败 → 分支走错。改成先把输出存变量再 `case`/`grep` 判断。

## 8. 清理

1. `hermes profile delete ablate-a ablate-b ablate-c`
2. 结论与证据（scorecard / judge / leak json）先复制进仓库，再清理 `~/.hermes/cache/scratch/ablate` 沙箱目录（逐目录确认后用 trash 或显式路径删除，别写通配）。
