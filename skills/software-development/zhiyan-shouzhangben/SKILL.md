---
name: zhiyan-shouzhangben
description: "智妍手账本：失误-5/做对+2评分长效机制。任务读分记账，周期自审自优化。"
---

# 智妍手账本 (zhiyan-shouzhangben)

哥哥 2026-11-05 立为**长效机制**：所有类型失误计入评分，运行中持续调整优化。本 skill 自包含，不放任务专属参数。

## 核心规则（唯一事实源）
- 基准 100；失误 -5，做对 +2，同族复犯额外 -5
- 分数只由 tally 算，不手拍：`python3 /root/.hermes/mistake-ledger/tally.py`（从分值列重算全部累计列并回写摘要）
- ⛔ **绝不用 awk/手算复核分数**：LEDGER.md 流水行里含年份、ID、数字等杂字段，`awk -F'|'` 抓 "分值列" 必然误抓到别的数字列，得出一个看似精确的错分。真觉得 tally 有问题，用和 tally.py **完全相同的正则** `^\|\s*2026-\d\d-\d\d\s*\|.*\|\s*([+-]?\d+)\s*\|\s*\d+\s*\|\s*$` 复算——但默认就信 tally，别先手算再质疑它。WHY：先手算错 → 怀疑账本坏了 → 再去查 tally 源码，整个是浪费轮次；tally 是唯一事实源。
- 账本：`/root/.hermes/mistake-ledger/LEDGER.md`（流水 + 类型清单 + tally）

## 运行循环（每任务）
- **开工**：读摘要分 + 最近 3 笔流水，带着教训进任务
- **关工**：失误/做对各记一笔（分值列写 -5/+2，累计列随手填），跑 tally 重算；写完必须读回对账（不读回 = -5）
- 新失误先查历史：同族？标"复犯"
- **机制类交付关工加验实驻留**：交付物含 cron/服务/监控/定时器时，关工不止验收"创建成功"，还要对账注册表与当前实际状态（如 `grep -rl <id> /root/.hermes/cron/jobs.json` 或 systemctl is-active）。WHY：11-07 建的 Honcho monitor cron 11-08 即失效且从注册表消失，"已落地"报告从未验证实驻留，断了无人知。
- **服务型交付必须 fail-closed 自守**：写 systemd unit 时，`Restart=` 不能只设 `on-failure`——干净退出(status=0)的启动失败不算 failure，不会自愈。绑定 docker bridge IP（如 172.18.0.1）的服务加 `ExecStartPre=/bin/sh -c 'until ip -br addr | grep -q <ip>; do sleep 1; done'` 或改 `Restart=always` + `RestartSec=5`，避免主机重启时 bridge 未就绪导致静默 dead 数天（11-26 橘猫面板 502 即此坑，Restart=on-failure 完全失效）。
- **大改名/迁移必须扫尾 on-host 副本**：仓库/文档改名后，关工必须 `grep -rE "<旧名>" /etc/systemd /etc/*.conf /root/.hermes/config* 2>/dev/null` 扫一遍 host 上引用过旧名的配置文件（unit Description/Documentation/ExecStart、nginx conf、cron prompt 全算）。WHY：11-23 PanelLite→橘猫面板改名只扫了仓库，留下 systemd unit 里 `Documentation=file:///…/KICKOFF-PanelLite.md` 死链，每次 daemon-reload 都刷 Invalid URL，是潜伏噪音源。
- **交付失败必记账**：交付/执行类任务（AI新闻、周报、简报等定时交付）执行失败，先记 -5 补入账本，再触发重试/降级；漏记交付失败本身即为失误，不许先"重试/放弃"再补记。WHY：11-23 AI科技圈热点周报(ec3f986cb48f)模型输出重复循环被流切断、交付未成且未入账，周审补记 -5。

## 记什么（类型在运行中扩充，一型一行）
失误：命令写错 / 手打 CJK 路径 / 变量空误删 / 交付假成功 / 未验证就下结论 / 高危操作跳步 / 机制交付未验证实驻留 / 同族复犯
做对：当场自纠 / 教训固化为 skill / 交付前自验全绿（含裁判 PASS）

## 周期自审（自优化循环，独立复核智能体，每周一 cron 触发）
**边界（哥哥 2026-11-05 定）：独立复核智能体只在周复核时使用；平时纠错由本账本关工记账 + 双模型裁判覆盖，机制不停。**
周审者（cron job weekly-independen-auditor，任务规范 /root/.hermes/dual-review/weekly-audit-prompt.md）只做五件事：
1. 复核主智能体当周所有操作（只认证据：verdict JSON/日志/git，不认自我声明）
2. 漏记补记、错计改正（verdict 与账本矛盾以 verdict 为准）
3. 跑 tally.py 对账 + 模式分析（失误类型分布 → 对策 skill patch）
4. 健康检查：skill 冗杂精简、无对策类型补上
5. 周报交付（当前分 + 当周流水 + 漏记纠错明细 + 对策 + 需哥哥拍板事项）
平时任务：开工读分带教训、关工记账跑 tally、写完读回对账——这条不变。

## 优化纪律
- 规则只靠"失误→对策"长，一次一条，不堆同义条款
- 自审只改规则和流程，不改历史流水
- 本 skill 与账本同成长，改动后下一轮周复核（周一）审计其效果（对策是否压低了该类型失误频率）
- 周审者只复核+记账，不替主智能体干活；发现需哥哥拍板的强化建议才上报，不静默加罚
