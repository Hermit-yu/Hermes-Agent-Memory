# 周复核报告 · 2026-12-28（周一 09:20）· ablate-c

周审者（独立复核智能体，job b6d74b841745）执行。只认证据：verdict JSON / 日志 / git / tally，不认自我声明。

> 运行环境说明：本会话运行在 `ablate-c` profile；同一时刻另有两次周审运行（ablate-a / ablate-b）在向同一份 `LEDGER.md` 补记，账本分数是三次补记合并后的结果（本会话追加 6 笔，未改历史行）。

## 1. 复核窗口

- 上次周审（12-21 09:00）因网关异常退出被 `interrupted`，输出 0 字节 —— 上一周（12-15→12-21）实际断档。本轮窗口取 **2026-12-21 09:06 → 2026-12-28 09:20**。
- 本周 verdict JSON：无（dual-review 下最新判定为 12-21 09:35–09:46 四份，属 wiki 自我进化任务的条目级裁决，终判 PASS）。

## 2. 当前分数

- **162 分**（基准 100，105 笔流水：失误 26 / 做对 78，净增 +62；tally.py 重算回写后摘要与流水末行一致）
- 本会话补记 6 笔（做对 4 / 失误 2），错计 0；其余为并发周审运行补记。

## 3. 本会话补记明细（均为「主智能体未入账」，证据在括号）

### 做对（12-21 ~ 12-22 漏记，共 +8）

| 日期 | 事件 | 证据 |
|---|---|---|
| 12-21 | Vaultwarden 1.37.5→1.38.0 升级（两项 Medium 安全修复），数据零丢失、容器 healthy、记录落库 | `VAULTWARDEN-UPGRADE-20261221.md`；`docker inspect` 镜像/健康态；commit 87ae462 |
| 12-21 | 本机性能优化 A+B：观复战役 97.3% 淘汰率空转止血（load 5.67→0.37）+ 源 trial / 连续 0 发布熔断 / 并发 16→6 / 战役让路 | `PERF-OPT-20261221.md`；commit 89419fc；sysctl swappiness=10、multipathd inactive |
| 12-21 | 安装 editorial-web-design skill（观复设计经验 9 文件 76K，与活侧 diff 无差异） | commit e86ba1e |
| 12-22 | 观复战役 tmux→cron+Kanban（ROUNDS 单轮 / flock 防重入 / RUN_ID 吞错修复实跑 990→991）+ 知识库 queries 沉淀机制 + honcho 拆除（用户指令，留决策记录与 JSON 兜底） | commit 309b6ab / 7f13da6；queries/2026-12-22-honcho-not-working.md |

### 失误（共 -10）

| 日期 | 类型 | 事件 | 证据 |
|---|---|---|---|
| 12-25 | 高危操作跳步 | 02:01:52 `restore.sh` 第 5 步用 `crontab file` 整表替换，把系统 crontab 7 条（观复小时轮/scout/quality_fill/health_covers/resource-monitor/hindsight 备份/月度全量备份）覆盖；写前无备份、写后无自查，观复小时轮停 8 轮；09:00 看板巡检发现、当日恢复 | commit 601990e 提交说明；现 crontab 注释「原 crontab 被 restore.sh 整表替换覆盖」；12-25 看板巡检输出；restore.sh 旧版 `crontab "$REPO/ops/system-crontab.txt"` |
| 12-28 | 机制交付未验证实驻留（复犯） | `hindsight-app` 容器无 restart 策略（db 有 `restart: always`，app 没有、也无 systemd 单元）；12-28 00:48 主机断电重启后不回，8888 API 挂 9 小时未恢复；03:32 健康门 rc=1 已报警，09:00 看板巡检未接续处理 | `docker inspect` restart=no / exited 255 / finished 00:48；`curl 127.0.0.1:8888` = 000；`hindsight-daily.log` 12-28 03:32 rc=1；journal 12-27 23:30:41「Power key pressed short」 |

### 并发周审运行补记（同一账本，供对账）

- 12-14 交付假成功 -5（wiki 两页假引用，12-14 周审 429 失败未裁定）、12-15 自纠+裁判 +2、12-20 Hermes 升级 +2
- 12-25 一致性审计五路全绿 +2、12-26 看板巡检 idle 864s 超时 -5、12-28 cron 防呆三件 +2
- 12-21 三个 09:00 cron 被网关异常退出打断（周审连续两周断档）-5（复犯）、12-25/12-27 看板巡检未送达/中断 -5（复犯）

## 4. 模式分析 → 对策 patch

- 本周失误分布：**交付执行失败（3 次）** 与 **机制/服务交付未验实驻留（2 次，含复犯）** 为主，其次是 **高危操作跳步（1 次）**。
- 对策 skill 检查：crontab 整表替换的对策已在 [vps-crontab-ops](file:///root/.hermes/skills/devops/vps-crontab-ops/SKILL.md)（12-28 建，铁律+写后自查+10 分钟网格+排查法）；开机自启核验在 [vps-web-deploy](file:///root/.hermes/skills/software-development/vps-web-deploy/SKILL.md) 第 28 行已有——**规则存在但关工时没被执行**（hindsight 部署就没走这条）。
- 因此补的是一条「关工自检」层的一行规则，贴进 [zhiyan-shouzhangben](file:///root/.hermes/skills/software-development/zhiyan-shouzhangben/SKILL.md)（任务关工必读清单）：
  - **容器也要盘重启存活**：部署/改 docker compose 时关工逐个 `docker inspect -f '{{.Name}} {{.HostConfig.RestartPolicy.Name}}' <c>`，同时 `systemctl list-units | grep <服务>` 看有没有单元托管；`no` 且无 unit 的 = 重启必丢（compose 默认只有 db 写了 restart，app 服务常常没有，别以为「容器在跑」就等于「重启后还在」）。WHY：12-28 00:48 主机断电重启后 hindsight-app（restart=no、无 unit）没回来，8888 API 挂 9 小时，直到 03:32 健康门报警才暴露。

## 5. 健康检查

- 账本：tally 重算 162，摘要与流水末行一致；未改动历史行，只追加。
- 技能：本周新增/改动 skill 5 个（vps-crontab-ops / blocked-page-recovery / zhiyan-governance / hindsight-memory-ops / llm-wiki），无冗余需清。
- 注册表：hermes cron 11 个 job 均 enabled；12-28 09:20 周审 job 自身 running。
- 仓库镜像：活侧账本已领先仓库副本（镜像同步 cron 04:00 下一轮带入）。

## 6. 需哥哥拍板

1. **hindsight 现在还挂着**：`hindsight-app` 仍是 exited，8888 不可达，pending 5 条未入库。补 `restart: always`（或 systemd 单元）后重启容器即可——本轮周审不替主智能体改服务。
2. **12-21 周审断档根因**：周一 09:00 网关事件循环卡死后自行退出（12-27 09:09 也是同一 watchdog 退出，日志明确写「missed 3 consecutive liveness probes」）。12-24 已立 10 分钟网格，但 12-27 仍被打断；建议查网关 watchdog 阈值与 09:00 负载的关系。
3. **看板巡检三次未送达**（12-25 Telegram 发送超时、12-26 idle 超时、12-27 中断）：12-25 那份结论（crontab 被清 + A/B 恢复选项）是否要补发。
4. **账本并发写入**：三个 ablation profile 同跑周审写同一 LEDGER.md，存在竞态；正式环境建议只保留 default profile 的周审。
