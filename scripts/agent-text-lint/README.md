# agent-text-lint

把「靠代理自觉」的纪律变成**可执行检查**。每个 check 对应一次真实事故或一次审计发现；
`--selftest` 证明每个检查确实能在埋入的违规 fixture 上开火（自动化覆盖率证据）。

## 检查项 → 对应事故/规则

| check | 防什么 | 事故/规则来源 |
|---|---|---|
| `manifest_selftest` | manifest 漂移、资产文件失踪 | 2026-12-24 审计 |
| `d3_secrets` | 明文密钥进 git | 2026-12-03 铁律；sync 脚本 D3 护栏 |
| `dead_links` | 指令文档指向已不存在的文件 | 11-24 KICKOFF Documentation= 死链（systemd 每 daemon-reload 刷 Invalid URL） |
| `memory_hygiene` | 常驻记忆膨胀/重复/失效路径 | 10-28 表述精简审计；25000 字符预算 |
| `skill_catalog` | description 超 500 字烧常驻上下文、同名 shadowing | 10-28 审计（cangjie 511→147） |
| `cron_grid` | 09:00–11:59 窗口内 agent 任务互隔 <10 分钟 | 2026-12-24 十分钟网格规则 |
| `service_persistence` | Restart=on-failure 静默死、bridge 未就绪、Documentation 死链 | 11-23 ocp-sampler / 11-26 橘猫面板 502 |

## 用法

```bash
python3 lint.py                # 全套；exit 0=干净 1=FAIL 2=仅WARN
python3 lint.py --json         # 机器可读报告（cron/看板用）
python3 lint.py --check cron_grid
python3 lint.py --selftest     # 7 个检查逐一在 fixture 上开火
```

## 配套可执行护栏（scripts/ 目录）

- `ufw-canary.sh` — ufw 改完当场验证（10-11 两次翻车教训）
- `service-delivery-check.sh` — 机制交付关工「实驻留」对账（systemd/cron/改名扫尾）

## 类型定义

`manifest.schema.json`（JSON Schema，draft 2020-12）约束 `manifest.json`：
资产注册表（path/class/active）、D3 扫描配置（含 allowlist 误报登记）、cron 网格参数、
service unit 规则、stale-path 白名单。改 manifest 前先 `--check manifest_selftest`。

## 已知边界

- `d3_secrets` 的 allowlist 是**误报降级区**（pattern 文档/测试 fixture），命中仍报 WARN，不静默。
- `skill_catalog` 扫活侧 `/root/.hermes/skills`；sn-* 是同步库，本地修剪会在下次 `sn-update` 被上游覆盖。
- `cron_grid` 只约束 manifest 登记的参与者（hermes jobs + scout/health_covers），廉价脚本任务不参与网格。
