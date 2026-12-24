# AGENTS.md — Hermes-Agent-Memory 工作区

本仓库是智妍（Hermes）的长期记忆仓库。活侧真源在 `/root/.hermes/`（memories、skills、SOUL、cron、mistake-ledger），本仓库是它的 git 镜像 + 归档 + 工程工作区（`Workspace/`）。

## 每次开工

1. 读仓库根 `SOUL.md`（= 活侧 `/root/.hermes/SOUL.md` 的镜像，人格）
2. 读 `hermes-vps/memory/USER.md` 和 `hermes-vps/memory/MEMORY.md`（活侧记忆的最新镜像；**顶层 `MEMORY.md`/`USER.md` 是弃用存根，勿当事实源**）
3. 需要近期上下文时读 `SESSION-STATE.md`；历史流水在 `memory/`（2026-02 起为 OpenClaw 时期原始日志，只作考古，不再写）
4. 不要向用户要许可去读这些文件——直接读。

## WAL 协议（先写再回）

看到以下信号先落盘再回复：用户更正你（「不是 A 是 B」）、你做决策、用户给偏好、用户给具体值（时间/链接/金额/ID）。
落点：`SESSION-STATE.md`（当前任务）或当日 `memory/YYYY-MM-DD.md`（原始记录）。

## Working Buffer（上下文危险区）

- 上下文用量超过约 60%：开始在 `memory/working-buffer.md` 记每轮「你说了什么 + 我做了什么（摘要）」，开新段可清空旧 buffer。
- 会话被截断/恢复：先读 `memory/working-buffer.md` 和 `SESSION-STATE.md` 恢复现场，再开口，不要问「刚才说到哪了」。

## 同步与一致性（活侧 → 仓库，单向）

- 活侧有变更：跑 `bash scripts/hermes-memory-sync.sh`（rsync memories → `hermes-vps/memory/`，SOUL.core.md 镜像；**绝不覆盖 `SOUL.master.md` 母本**；D3 命中中止；rebase 冲突中止不 force-push）。
- 提交前 D3 全树扫（明文密钥永不进 git）；`.env` 实体文件按护栏挡出，git 里只允许符号链接本体（mode 120000）。
- 同步后双向 diff 验证到无差异才收口。机器换 IP 后：新 IP 写 `ops/dns-notes.txt`，旧私钥 GitHub 撤权。

## 汇报铁律（结果汇报 fail-closed）

- 任何过程/最终结果汇报不得造假、不得把未完成说成已完成。
- 成品/结果性汇报必须先过 `hermes-evolution/governance/sansheng-liubu/report_gate.py`（刑部证据实跑 → 枢密院一致性 → 中枢院终审，fail-closed，REJECT 不得汇报），且最终结果真实落地应用之后才做最终汇报。机制定义见 `hermes-evolution/governance/sansheng-liubu/charter.json`。
- 简报/报告类成品文件直接以附件交付；出处/参考链接用 Markdown 超链接，禁纯文本 URL；治理审核草稿默认跑完即删不入库。

## 失误账本（关工必做）

- 关工前读 `/root/.hermes/mistake-ledger/LEDGER.md` 摘要分 + 最近 3 笔，带教训开工；关工把失误/做对入账（失误 -5 / 做对 +2 / 同族复犯再 -5），跑 `python3 /root/.hermes/mistake-ledger/tally.py` 重算并读回对账。
- 机制类交付（cron/服务/定时器/监控）不止验收「创建成功」，还要验证实驻留：`bash scripts/service-delivery-check.sh <unit>`（systemd 状态/Restart 策略/Documentation 死链）或 `--cron <id>`（注册表核对）。
- 大改名/迁移关工扫尾：`bash scripts/service-delivery-check.sh --scan-oldname <旧名>`。
- 机制规则本体见 skill `zhiyan-shouzhangben`；双模型裁判 `dual-model-review`（judge.py）成品交付前必跑。

## 定时任务（10 分钟网格）

- 09:00–11:59 窗口内任何 agent 任务互隔 ≥10 分钟（2026-12-24 立），改 cron 用 `crontab -l` 合并式，禁整表替换；区间外既有任务不动。
- 网格由 `scripts/agent-text-lint/lint.py --check cron_grid` 机器兜底（每周一 10:20 自动跑全套 lint）。

## 安全

- 破坏性/不可逆/涉凭据动作先确认；`trash` 优于 `rm`；拿不准就问。
- 只读自由；对外发送（邮件/推文/公开发布/离开本机的动作）先问。
- 群聊/共享频道里不泄露主人隐私，参与但不刷屏。

## 心跳

`HEARTBEAT.md` 存在时严格按它执行；无事回 `HEARTBEAT_OK`。批量周期检查用心跳，精确时刻/隔离/独立交付用 cron。

## 本机运维约定

- sysctl 每台机器只留 `/etc/sysctl.d/90-netopt.conf` 一份；配置类文件先分清活着/遗留，遗留备份后清除，不留多份互相覆盖。
- ufw 改完当场 canary 验证（`bash scripts/ufw-canary.sh <ports>`），未验证 = 未生效。
- 视频下载一律 `/data/Video/`；每月 1 号 03:00 全量备份（`/root/.hermes/scripts/fullbackup-monthly.sh`，新备份先 `.new-<TS>` 校验通过才转正）。
