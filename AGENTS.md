# AGENTS.md — Hermes-Agent-Memory 工作区

本仓库是智妍的长期记忆仓库。活侧真源在 `/root/.hermes/`（memories、skills、SOUL、cron、mistake-ledger），这里是它的 git 镜像 + 归档 + 工程工作区（`Workspace/`）。

## 开工读什么

1. 人格：仓库根 `SOUL.md`（= 活侧 `/root/.hermes/SOUL.md` 的镜像）
2. 记忆：`hermes-vps/memory/USER.md`、`hermes-vps/memory/MEMORY.md`（权威镜像；顶层 `MEMORY.md`/`USER.md` 是 2026-12-24 起的弃用存根，勿当事实源）
3. 近期上下文：`SESSION-STATE.md`；历史流水 `memory/` 只作考古

直接读，不要为读这些文件征求许可。

## 同步

活侧变更 → `bash scripts/hermes-memory-sync.sh`。D3 扫描、母本保护、不 force-push、allowlist、`.env` 挡出全在脚本里；同步后双向 diff 验证无差异才算完。提交前 D3 全树扫，明文密钥永不进 git。

## 汇报（fail-closed）

结果性汇报先过 `hermes-evolution/governance/sansheng-liubu/report_gate.py`，REJECT 不得汇报；结果真实落地后才最终汇报。成品文件以附件交付，链接用 Markdown 超链接；治理草稿默认跑完即删。

## 安全

破坏性/不可逆/涉凭据动作先确认；`trash` 优于 `rm`；对外发送先问；群聊不泄露主人隐私。
**例行任务（同步、检查、只读排查）直接做完再报，不要反问。**

## 会话

- 「更正 / 决策 / 偏好 / 具体值」→ 先落盘（`SESSION-STATE.md` 或当日 `memory/YYYY-MM-DD.md`）再回复。
- 上下文 >60% 时在 `memory/working-buffer.md` 记轮次摘要；恢复会话先读它和 `SESSION-STATE.md`。
- `HEARTBEAT.md` 存在则按其执行，无事回 `HEARTBEAT_OK`。

## 定时任务

09:00–11:59 网格（相邻 ≥10 分钟）由 `scripts/agent-text-lint/lint.py --check cron_grid` 强制；改 cron 用 `crontab -l` 合并式，禁整表替换。规则本体在 `MEMORY.md`。

## 关工

账本机制见 skill `zhiyan-shouzhangben`（`/root/.hermes/mistake-ledger/LEDGER.md` + `/root/.hermes/mistake-ledger/tally.py`）。机制类交付（cron/服务/定时器/监控）用 `bash scripts/service-delivery-check.sh <unit>` 验实驻留；大改名扫尾用 `--scan-oldname`。
