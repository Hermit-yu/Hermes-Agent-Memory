# 土豆姐（Lauren Tan @poteto）Agent 方法论 → 我们架构的可用清单

来源：@poteto 的 8 篇 X 长文（deepcoding / Coding is Dead / How I Use Cursor / Loops You Can Trust / pstack 指南 Pt.1-Pt.2 / Coding is dead long live Coding / Automate Anything with Grok Bot）+ 39 条 prompt 教程 + 2026-08 的 Grok Bot workshop。社区归档在 poteto.fyi（每篇有 `.md`），全文归档在 GitHub `Dahhrk/dark-factory/docs`。报告本体在 `Hermes-Agent-Memory/reports/poteto-methodology-*/REPORT.md`。

## 总纲（一句话）

**验证是唯一的瓶颈。** 管一群 agent 像开早餐店：最慢那一步决定整条线产量，而软件里最慢那一步是「谁来检查活儿干得对不对」。只有每一站都能产出**可检查的证据**、并且**随时能停线**，循环才值得放手。

- **信任曲线**：先盯一个 → 再并行 → 最后才自动合并。没有捷径——「信不过一个 agent，就信不过一百个」。
- **你的角色是主厨 / 园丁**：设计厨房，不是每道菜都自己炒。
- **上下文工程就是工作本身**：规则、技能、上下文、搜索工具、怎么提问——瓶颈在模型周围，不在模型。

## 可执行的规则（按杠杆排序）

### 1. 验证技能 = 基础设施
- `/create-verification-skill` 产出两样：`control-<app>` CLI（Build the Lever：杠杆是命令行不是更多 markdown）+ Feature Map（功能地图，4 个 H2：子功能 / 用户怎么走到 / 怎么驱动它 / 坑）。
- CLI 要求：可组合、破坏性操作 `--dry-run`、子命令而非一堆 flag、报错说「该怎么做」、`--help` 丰富、输出 JSON。
- Feature Map 每天维护（代码库是真正的记忆，地图是省 token 的投影）。
- evals = 技能的单元测试：rubric（3-6 条，只给裁判看）→ 脱敏目录（agent 知道被评会变行为）→ 一个「像真用户」的 prompt → N 个候选并行 → **另一个模型家族**做裁判 → 不到 10 分就继续改。
- 对抗式评审不如实测（她的热观点）：token 花在 empirical + formal verification 上。

### 2. 四层强制力（质量阶梯）
1. 代码库结构（最难违反）→ 2. 类型 / 静态分析 / lint / CI → 3. 文字（注释、规则、AGENTS.md、技能，最容易被忘）→ 4. 人类 review 评论（最差）。
- **同一条 review 评论出现两次 = 系统设计信号**：变成 lint / CI / 结构，而不是加第三条提醒。

### 3. 团队与编排
- 九层：外循环收工作 → 协调者拥有项目（不写生产代码）→ 一单元一 owner → 路由器选 playbook → 应用可被 agent 驱动 → 作者不自证（新评审 + 新运行时验证者）→ PR 小而可验证 → 系统结构化学习 → 云消除笔记本瓶颈。
- worker brief 九字段：GOAL / SCOPE / CONTEXT / ACCEPTANCE / VERIFY / TIMEBOX / FORBIDDEN / REPORT / STANDING。缺字段就拒绝派活。
- pilot before scale；滚动并发（在途 ≈ 一次 drain 能处理的量，约 10）；到预算 70% 停止派活开始落地。
- 验证账本按 PR + head SHA 记 verdict；**新 SHA 让旧行作废**；CI 绿是输入不是 verdict；作者 ≠ 验证者 ≠ 合并者。
- 少而好的 bot：几个好 bot 比大团队好管；跟一个 Chief 说话；专家各管一域；给群组**目标**而不是预拆任务清单。
- routine 密度：定时最密每小时；能事件驱动就事件驱动（订阅 > 轮询）；**每周 prune**——杀了你不会想念的。
- 每个团队需要园丁：每拔一根草就变成一条规则。
- 结果不是作业：别用「你应该…」清单收尾；留下可合并的产物。
- teach to skill（同一手工流程出现两次 → 提议写成 skill）；harness not training；Autopilot 保持关闭直到证据绿化。

### 4. 记忆与上下文
- deepcoding：先灌高质量上下文再让 agent 写代码；搜索隔离（子 agent）别让技术债变成下一个 token。
- 助手记忆卫生：一条规则一个主题；新规则替换旧的（删旧不叠新）；删除要人批准；「无需询问即可行动」的权限单独标出。
- 写就是思考（别让 agent 替你写）；让 agent 用自己的话复述目标。

### 5. 成本与节奏
- 别抄她的 token 花费；换框架：雇一个人 vs 花 token 让 repo 对 agent 安全。
- effort 是验证预算：访谈 → 低档实现 → 高档验证；默认中档，测出不够再升。
- 「prompts 应该有点妄想」：卡在局部最优时把目标喊大（放大器，不是验收标准）。

## 映射到我们当前的架构

| 已有 | 对照 |
|---|---|
| 三省六部 + report_gate + dual-model-review | 每一站能停线 / 跨模型裁判 |
| agent-text-lint 9 项检查 + selftest | lint 层，但检查器必须读地面真相 |
| MEMORY/USER + hindsight + wiki + 失误账本 + skills | 记忆分层（居民/长期/结构化/账本/程序性） |
| 10 分钟网格 + cron 守卫 | 排程纪律 |
| 6 个 Kanban profile | 团队（但缺 brief 契约） |
| 周度独立审计 / 手账本 | 园丁 + 复盘 |

## 可直接落地的改进（按优先级）

**P0**
1. `control-vps` 验证 CLI + 功能地图：把 health.py / verify_hindsight.py / lint.py / recovery-check.py / state-snapshot.sh / ufw-canary.sh 收成一个入口（`doctor / health / lint / verify-hindsight / cron-check / backup-check / ufw-canary`），统一 `--json` `--dry-run`，再加一页 wiki 功能地图（子系统 → 怎么验证 → 坑）。
2. 技能 evals：对核心 skill（ziyan-governance / hindsight-memory-ops / vps-*）做盲评 + 跨模型裁判；改 skill 前先跑。
3. 验证账本：TSV 记 commit/branch、verifier 模型家族、verdict、时间、证据路径；新 SHA 作废旧行。
4. 周度 prune：逐个 routine 问「跑了多少次 / 产出什么 / 跳过什么 / 杀掉会不会想念」；能事件驱动的改事件驱动。

**P1**
5. Kanban brief 九字段（缺字段拒绝派活）。
6. 记忆卫生协议（一题一条，替换不叠加，删要人批准）。
7. 园丁例程（每周把重复 review 评论变成 lint/结构）。
8. 「结果不是作业」的报告模板。
9. 事件驱动替代轮询（monitor 型 cron 已有此形态）。
10. 少而好的 bot：6 个 profile 是否每个都有清晰领域和独立记忆？

**P2**
11. pilot before scale 写进 Kanban 流程。
12. 四层强制力阶梯写进 skill。
13. 证据分级（verified / self-reported / inference）写进报告模板。
14. 「妄想式 prompt」用于卡住时。

## 不建议照搬

- 她的 token 预算和云 agent 规模（实验室额度）。
- 600+ PR 的 Dune 重写（成本太高）。
- 全自动 merge / Autopilot（信任曲线还没到那档；L3 二次确认是对的）。
- 禁注释（中文运维注释有价值，别一刀切）。
- 「adversarial review 没用」（她的结论建立在已有 empirical + formal verification 之上；我们还没有那层，双模型复核暂时保留）。

## 已落地的四件工具（本框架实现）

| 工具 | 位置 | 命令 |
|---|---|---|
| 验证 CLI | `scripts/control-vps`（软链 `/usr/local/bin/control-vps`） | `control-vps doctor/health/lint/cron/verify/backup/recovery/all`，`--json`，只读 |
| 技能 evals | `scripts/skill-eval.py` | `python3 scripts/skill-eval.py --config <json> --out reports/skill-evals` |
| 验证账本 | `scripts/verify-ledger.py` + `/root/.hermes/verify-ledger.tsv` | `add / check / list` |
| 周度 prune | `scripts/cron-prune.py` + Hermes cron 周一 10:30 | `python3 scripts/cron-prune.py --days 14` |

功能地图是 wiki 页 `entities/zhiyan-toolbox.md`「智妍的工具箱」。

**control-vps 的约定**：子命令统一返回 0/1；`all` 只跑 6 项只读检查（不含 recovery，因为要解密快照）；`verify` 的 cwd 必须是 `/data/hindsight`；flags 可以写在子命令前后——先把 `--json`/`--verbose` 拆出来再取 positional，否则 `control-vps --json cron` 会报未知子命令。

**skill-eval 的坑**：
- 候选模型（sensenova-6.9-flash）是推理模型：max_tokens 小时 `message.content` 直接不存在、`finish_reason=length`（思考把额度吃光）。默认给 8000，并在 `finish_reason == "length"` 且无 content 时自动翻倍重试。
- 裁判的 JSON 可能带 ``` 围栏 → 先剥围栏再解析，失败用正则兜 `"winner": "A|B|tie"`。
- rubric 必须写清「允许的写法」：只写「不许出现 `crontab <file>`」会把正确的「先读当前表、合并、写临时文件、再 `crontab "$TMP"`」也判 0。改精确后复跑才有区分度。
- 盲评：候选目录名用项目形状（proj-alpha/beta），标签随机 A/B，裁判来自另一个模型家族、看不到模型名。

**verify-ledger 的坑**：
- 账本**不进 git**（放 `~/.hermes/`）：账本若在仓库里，记一笔就改 HEAD，刚记的行立刻作废（鸡生蛋）。
- 规则是「新 SHA 作废旧行」：任何一次提交（包括提交报告本身）都会让 HEAD 变 → `check` 返回 1 → 给新 HEAD 补一行 `add` 才 PASS。report_gate 的 `cmd_rc` 证据跑的就是 `check`，所以提交完报告要补记。
- `check` 只看 HEAD 的最后一行 verdict；`PASS`/`PASS+NOTES` 算过，`FAIL` 算不过。

**cron-prune 的坑**：
- Hermes job 的 `script` 可能是裸文件名 → 按 `workdir` 解析，没有 workdir 默认 `/root/.hermes/scripts`；否则误报「脚本不存在」。
- 系统 cron 里 `cd /path && python scripts/x.py` → 相对路径按 `cd` 的目录解析；命令里根本没有 `.sh`/`.py` 的（如 docker compose run）别报「找不到脚本路径」。
- 「产出很小（<300B）」要提醒，但 no_agent / monitor 型任务本来就输出小，别当异常。

**restore.sh 的坑**：`recovery-check.py` 会扫 restore.sh 里所有 `$REPO/...` 引用，路径不存在就 FAIL。临时备份（pre-backup）写 `/tmp`，别写 `$REPO/ops/...`——否则换机检查被自己的临时文件判缺失。

## 已落地的 P1 六件（同批）

| 项 | 工具 / 位置 | 命令 |
|---|---|---|
| Kanban brief 九字段 | `scripts/kanban-brief.md` 模板 + `scripts/kanban-brief-check.py` + `scripts/kanban-new.sh` | `python3 scripts/kanban-brief-check.py brief.md`；`bash scripts/kanban-new.sh brief.md "<标题>" --assignee <profile>` |
| 记忆卫生协议 | `scripts/memory-hygiene.py` | `python3 scripts/memory-hygiene.py [--threshold 0.5] [文件...]` |
| 园丁例程 | `scripts/gardener.py` + Hermes cron 周一 10:40 | `python3 scripts/gardener.py [--days 60]` |
| 报告模板 | `scripts/report-template.md` + `scripts/report-lint.py` | `python3 scripts/report-lint.py <report.md>` |
| 事件驱动 | `~/.hermes/scripts/hermes-version-check.sh`（monitor） | 挂在 cron job 的 `--monitor-script` |
| profile 收敛 | 6 → 3：cto-zhiyan / fullstack-sunyeon / qa-hyomin | `hermes profile delete -y <name>` |

**P1 的坑**：
- kanban brief 校验按 `## GOAL` 这类标题行匹配，九字段缺一即 exit 1；`kanban-new.sh` 先校验再 `hermes kanban create <title> --body-file <brief>`，校验不过不会建卡。
- `memory-hygiene.py` 用 difflib 对每条前 300 字做相似度：真实 MEMORY 条目互异，0.5 阈值基本不命中（实测最高 0.23）——这是常态，不是 bug；它只抓近似重复。
- `gardener.py` 读 `lint.py --json`：输出结构是 `{check_name: [finding, ...]}`，没有 `findings` 顶层键；按 `findings` 取会得到空列表（「lint 无 WARN」的假阴性）。错题本流水行格式是 `| 日期 | 类型 | 说明 | ±分 | 累计 |`。
- `report-lint.py`：缺「验证 / 证据」小节 → FAIL（exit 1）；结尾 30 行出现「你可以… / 要不要我… / 建议你…」→ WARN。
- monitor 型 cron：`--monitor-script <文件名>` 的脚本放 `~/.hermes/scripts/`，输出必须是**稳定纯文本**（别带时间戳），否则每次都算「有变化」→ 每次都唤醒 agent。设了 monitor 后 schedule 可以更密（只在输出变时才跑 agent）。
- 新增 / 改 cron 落在 09:00–11:59 窗口内要满足 10 分钟网格（新增 10:40 的 job 正好卡在 10:30 之后）；改完跑 `lint.py --json` 看 `cron_grid` / `cron_live` 为空才算过。
- 删 profile：先 `tar czf /root/backup/profiles-<日期>.tar.gz -C ~/.hermes/profiles <names>`；删之前把被删角色的职责写进保留者的 SOUL.md、改掉 SOUL / README / wiki 里对旧名字的引用；kanban 历史卡的 assignee 字符串保留（assignees 列表显示 on disk=no），这是历史，不用动。
- `verify-ledger.py add --sha <短sha>` 会把短 sha 原样写进账本，而 `check` 按 `git rev-parse HEAD` 的完整 sha 精确比对 → 永远「没有 verdict 行」。已在 `cmd_add` 里用 `git rev-parse --verify` 归一化；手写账本行时也要写完整 sha。
