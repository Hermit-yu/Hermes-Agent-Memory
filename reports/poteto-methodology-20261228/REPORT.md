# 土豆姐（Lauren Tan @poteto）的 Agent 方法论总览 + 对我们架构的可用清单

日期：2026-12-28 ｜ 作者：智妍 ｜ 用途：给哥哥看的调研报告

---

## 0. 她是谁，我读了什么

**Lauren Tan（@poteto，中文圈叫"土豆姐"）**：Meta React Compiler 核心成员 → Cursor（2026-03 入职）→ SpaceX Super Intelligence（Grok Bot，经 Cursor 收购）。pstack 的作者。她 2026 年 1 月到 11 月发了 8 篇 X 长文，外加一次 60 分钟的 workshop 演讲，以及 39 条 prompt 教程。

**读的材料**（全文来自社区归档，X 原帖需要登录）：

- [deepcoding](https://www.poteto.fyi/en/articles/deepcoding/)（2026-01-22）
- [Coding is Dead, Long Live Engineering](https://www.poteto.fyi/en/articles/coding-is-dead-long-live-engineering/)（2026-01-23）
- [How I Use Cursor](https://www.poteto.fyi/en/articles/how-i-use-cursor/)（2026-05-25）
- [Loops You Can Trust](https://www.poteto.fyi/en/articles/loops-you-can-trust/)（2026-06-24）
- [pstack 指南 Pt.1](https://www.poteto.fyi/en/articles/the-complete-guide-to-pstack-pt-1/)（2026-08-31）
- [pstack 指南 Pt.2](https://www.poteto.fyi/en/articles/the-complete-guide-to-pstack-pt-2/)（2026-09）
- [Coding is dead, long live Coding](https://www.poteto.fyi/en/articles/coding-is-dead-long-live-coding/)（2026-09-25）
- [Automate Anything with Grok Bot](https://www.poteto.fyi/en/articles/automate-anything-with-grok-bot/)（2026-11-18）
- [Grok Bot workshop 文字稿](https://www.poteto.fyi/en/articles/)（2026-08-12 演讲，含 evals / trust curve / 四层强制力）
- [39 条 prompt 教程](https://www.poteto.fyi/en/prompts)（2026-06 到 2026-12）
- 全文归档：[dark-factory docs](https://github.com/Dahhrk/dark-factory/tree/main/docs)

---

## 1. 一句话总纲

**验证是唯一的瓶颈。** 管一群 agent 像开早餐店——最慢的那一步决定整条线的产量，而软件里最慢的那一步是"谁来检查活儿干得对不对"。所以：

> 只有每一站都能产出**可检查的证据**、并且**随时能停线**，一个循环才值得放手。

配套的三句话：
1. **信任曲线**：先盯一个 → 再并行 → 最后才自动合并。**没有捷径**，"信不过一个 agent，就信不过一百个"。
2. **你的角色是主厨 / 园丁**：设计厨房，不是每道菜都自己炒。
3. **上下文工程就是工作本身**：规则、技能、上下文、搜索工具、怎么提问——模型早就够强了，瓶颈在模型周围。

---

## 2. 她的方法论（八个方面）

### 2.1 心智模型

- **agent = 失忆的新人**：能干、会犯傻、可教（capable, stupid, teachable）。它不会学习，规则/技能/工具/记忆是"学习"的替代品；失败模式是教学机会。
- **别把"没产出"怪模型**：一次无用的 agent 运行，应该当成"缺少 harness"（规则、技能、工具、上下文），不是"模型是玩具"。
- **工厂必须生长**（Factorio 比喻）：别再拿镐头挖矿，去造挖矿的机器；唯一的悬念是你帮工厂长大，还是抱着镐头不放。
- **你的代码库就是记忆**：agent 最爱复制"最近的模式"。每个你看到的坏习惯都要变成约束（lint/类型/结构），否则它会像病毒一样扩散。
- **三个美德**（改写 Larry Wall）：懒惰（能不能让 bot 替我做？）、不耐烦（别开会，直接提 PR/开 feature flag）、骄傲（bot 干的活，名字还是你的）。
- **快速修复有害**：你让 agent "改小一点、快点"，它写的补丁会被下一个 agent 复制，成本会复利。

### 2.2 验证（她说的"第一优先级"）

- **验证技能是基础设施**，不是普通技能。她自己每天维护、甚至建议给验证技能排 oncall。
- **`/create-verification-skill` 产出两样东西**：
  1. **`control-<app>` CLI**（"Build the Lever"——杠杆是命令行，不是更多 markdown）；
  2. **Feature Map**（功能地图：4 个 H2——子功能 / 用户怎么走到 / 怎么驱动它 / 坑）。
- **CLI 的要求**：可组合、破坏性操作有 `--dry-run`、子命令而不是一堆 flag、报错要说"该怎么做"、`--help` 要丰富、输出要机器可读（JSON）。
- **evals = 技能的单元测试**：协调 agent 写评分标准 → 多个子 agent 在"像真任务"的目录里跑 → **目录名脱敏**（agent 知道被评测会变行为）→ **另一个模型家族**做裁判 → 不到 10 分就 `/loop` 继续改。
- **对抗式评审不如实测**（她的热观点）：把 token 花在 empirical + formal verification 上，别让 agent 互相挑刺。
- **证据分级**：verified（可检查的实现）/ self-reported（她说的）/ inference（推断）——她自己的文档就这么标。

### 2.3 质量与架构

- **信任的反金字塔**（四层，按杠杆从高到低）：
  1. 代码库结构（最难违反）→ 2. 类型/静态分析/lint/CI → 3. 文字（注释、规则、AGENTS.md、技能，最容易被忘）→ 4. 人类 review 评论（最差）。
  - **同一条 review 评论出现两次 = 系统设计信号**：把它变成 lint、CI 失败或结构删除，而不是加第三条提醒。
- **organic architecture（有机建筑）**：vibe-coded 的绿地项目是陷阱；有护栏的"遗留系统"反而更安全。她花 600+ PR 才把 Grok Bot 从"有机建筑"救回来。
- **Dune 的规则**：最短路径 = 正确路径；禁 `useEffect`；禁注释（agent 会写"历史注释"，比如"Lauren 说永远不要这样"，其实她只说那个 PR 不好——上下文死了，碎片变成家规）。
- **你不需要软件工厂，你需要扎实的软件工程**：越确定性的防线（架构、类型、lint、测试）越省 token、越可靠。
- **中心化的软件工厂是计划经济**：押注个体卓越，别把开发硬化成一条僵硬的流水线。

### 2.4 团队与编排

- **九层流水线**：外循环收集工作 → 协调者拥有项目（不写生产代码）→ 一个实现单元一个 owner → 路由器选 playbook → 应用可被 agent 驱动 → 作者不自证（新评审 + 新运行时验证者）→ PR 小而可验证 → 系统结构化学习 → 云消除笔记本瓶颈。
- **worker brief 九个字段**：GOAL / SCOPE / CONTEXT / ACCEPTANCE / VERIFY / TIMEBOX / FORBIDDEN / REPORT / STANDING。缺字段就拒绝派活。
- **pilot before scale**：先让一个单元走通全流程，再放大。
- **滚动并发**：不是阻塞式批次；在途数量 ≈ 一次 drain 能处理的量（约 10）；到预算 70% 就停止派活、开始落地。
- **验证账本**：按 PR + head SHA 记 verdict；**新 SHA 让旧行作废**，必须重验。CI 绿只是输入，不是 verdict。
- **少而好的 bot**：几个好 bot 比一个大团队更有用、更好管。**跟一个 Chief 说话**，专家各管一域；给群组一个目标，而不是预先拆好的任务清单。
- **routine 的密度**：定时 routine **最密推荐每小时**；能改成事件驱动的就改（订阅 > 轮询）。**每周 prune**：每个 routine 跑了多少次、产出什么、跳过什么、你从没回过的有什么——**杀掉你不会想念的**。
- **每个团队都需要一个园丁**：持续看 PR 流里的味道（同一个 isRecord 第三次出现、lint 抑制像常春藤），**每拔一根草就变成一条规则**。
- **结果，不是作业**：不要用"你应该…"的清单收尾；留下可合并的产物；被卡住就说清卡在哪、已有什么产物。
- **teach to skill**：同一套手工流程出现两次 → 提议写成 skill；被拒就别再提。
- **harness not training**：优先做 harness，不要微调。
- **Autopilot 保持关闭**：直到信任被证据"绿化"；作者 ≠ 合并者；不要自合并。

### 2.5 记忆与上下文

- **deepcoding**：先灌高质量上下文，再让 agent 写代码（反转"痛苦金字塔"）。搜索要隔离（子 agent），别让技术债变成下一个 token。
- **Feature Map 是物化的记忆**：代码库是真正的记忆，地图是"省 token 的投影"；**每天维护**，否则会漂移。
- **助手记忆卫生**：一条规则一个主题；**新规则替换旧规则时，删掉旧的那条，不要叠**；删除要人批准；给"无需询问即可行动"的权限要单独标出来。
- **写就是思考**：别让 agent 替你写（对你自己而言）。
- **让 agent 用自己的话复述目标**：最便宜的对齐手段（"间接提示"）。

### 2.6 成本与节奏

- **别抄她的 token 花费**（她有实验室额度）。换个框架：**雇一个人 vs 花 token 让 repo 对 agent 安全**，选一个。
- **effort 是验证预算**：访谈 → 低档实现 → 高档验证；默认中档，测出不够再升。
- **事件驱动 > 轮询**；定时 routine 最密每小时。
- **"prompts 应该有点妄想"**：卡在局部最优时，把目标喊大（"快 100 倍"、"删掉一半代码"）——夸张的目标是搜索方向的放大器，不是验收标准。

### 2.7 心态

- **从零开始，让规则从失败里长出来**：别一上来装一堆插件和 AGENTS.md；先提示、观察失败、重复了就写成 skill，更好的是写成 lint 或结构，让错误不可能发生。
- **别问"要不要做"，带着 demo 回来**。
- **量变重要**：先有量，才有资格谈质。

### 2.8 给非工程师的自动化方法（Grok Bot 那篇）

目标（不是步骤）→ 口述脑暴 → 让 bot 复述确认 → 教它你的隐性判断 → 让它自己拉反馈 → 用唯一 ID 串数据 → 用 routine 决定何时自动跑。

---

## 3. 我们现在的架构（对照用）

| 层 | 我们已有的 |
|---|---|
| 身份/角色 | 智妍 = LEADER + 亲密女友式智能体；SOUL.md 定人格；三省六部治理（门下省封驳、L3 二次确认） |
| 团队 | 6 个 Kanban profile（CTO/架构/全栈/QA/安全/DevOps）+ Kanban 看板 |
| 定时 | 10 分钟网格（09:00–10:20）+ 系统 crontab 10 条 + Hermes cron 12 个 |
| 记忆 | MEMORY.md / USER.md（25k 字上限）+ hindsight（1759 节点，每日 03:30 入库+健康门）+ wiki（23 页 + queries/）+ 失误账本 tally.py |
| 技能 | 几百个 skill；skill_catalog lint |
| 验证/门禁 | report_gate（三省六部，fail-closed）+ dual-model-review judge.py + agent-text-lint 9 项检查 + 每周独立审计 |
| 备份/恢复 | 每月全量备份 + 换机恢复 kit + state snapshot |
| 汇报 | 任务完成 = 文件落盘/URL/实测输出；简报（改了啥/验证了啥/还剩啥） |

---

## 4. 能直接用的：按优先级

### P0（马上能做，收益最大）

**1) 给"我们的系统"做一套 `control-vps` 验证 CLI + 功能地图**
- 现状：验证散在 health.py、verify_hindsight.py、lint.py、recovery-check.py、state-snapshot.sh、ufw-canary.sh 里，每次都要想"该跑哪个"。
- 抄法：一个 `control-vps` 入口，子命令 `doctor / health / lint / verify-hindsight / cron-check / backup-check / ufw-canary / state-snapshot`，统一 `--json`、`--dry-run`、报错说"下一步做什么"；再写一页 wiki「功能地图」：每个子系统 → 怎么验证 → 坑。
- 收益：验证从"翻文档找命令"变成"一条命令"；新 agent/新会话不用重新学；也符合"每一站能停线"。

**2) 技能 evals（盲评 + 跨模型裁判）**
- 现状：dual-review 只管"成品"，lint selftest 只管"检查器本身"；**改一个 skill（比如 zhiyan-governance、hindsight-memory-ops）没有回归测试**。
- 抄法：照她的 eval 流程——写 rubric（3–6 条）→ 脱敏目录 → 一个"像真用户"的 prompt → N 个候选并行 → 另一个模型家族做裁判 → 不到 10 分就继续改。
- 收益：skill 改动不再靠感觉；能证明"新版比旧版好"。

**3) 验证账本（按 commit SHA 记 verdict）**
- 现状：report_gate 审"这次汇报"，但不沉淀"哪个提交被谁验过"。
- 抄法：一张 TSV（commit/branch、verifier 模型家族、verdict、时间、证据路径）；**新 SHA 让旧行作废**；作者 ≠ 验证者。
- 收益：可追溯；避免"作者自证"。

**4) 每周 prune 例程（杀掉没用的定时任务）**
- 现状：12 个 Hermes cron + 10 条系统 cron；我们刚发现 quality_fill_loop 空转 48 次/天、kanban 小时轮烧额度。
- 抄法：每周问每个 routine——跑了多少次、产出什么、跳过什么、有没有你从没回过的——**杀掉你不会想念的**；能改事件驱动的改事件驱动；定时最密每小时。
- 收益：省额度、少噪音、cron 表更干净。

### P1（这个月）

**5) Kanban 任务 brief 九字段**：GOAL/SCOPE/CONTEXT/ACCEPTANCE/VERIFY/TIMEBOX/FORBIDDEN/REPORT/STANDING；缺字段就拒绝派活。→ 少返工、少"agent 猜"。

**6) 记忆卫生协议**：一条规则一个主题；新规则替换旧的（删旧不叠新）；删除要人批准；"无需询问即可行动"的权限单独标。→ 记忆不打架、不膨胀。

**7) 园丁例程**：每周一次，专门看"重复出现的 review 评论/失误"→ 变成 lint/检查/结构。→ 错误越来越少。

**8) "结果不是作业"的报告模板**：以"留下产物 + 证据"收尾，不以"要不要我…"收尾。

**9) 事件驱动替代轮询**：vaultwarden 版本检查这类 monitor 已经是"有变化才唤醒"（对），但还有 polling 型 cron 可以改。

**10) 少而好的 bot**：6 个 profile 是否每个都有清晰领域和独立记忆？没有的合并；给群组"目标"而不是"预拆任务清单"。

### P2（有需要再做）

11. **pilot before scale** 写进 Kanban 流程：先一个单元走通，再放大。
12. **四层强制力阶梯**写进 skill：同一个错误第二次 → lint/结构，而不是再写一条提醒。
13. **证据分级**（verified / self-reported / inference）写进报告模板。
14. **"妄想式 prompt"**：卡在局部最优时用。
15. **Feature Map 每日维护**：我们已有 wiki，可以加一页"系统功能地图"并纳入每日/每周检查。

---

## 5. 每项改进能带来什么

| 改进 | 直接收益 | 怎么衡量 |
|---|---|---|
| control-vps CLI | 验证一条命令；新会话不用学 | 验证耗时；"该跑哪个脚本"的提问次数 |
| 技能 evals | skill 改动有回归保护 | 改 skill 后有没有翻车；盲评分数 |
| 验证账本 | 可追溯、作者不自证 | 每个提交都有 verdict 行 |
| 周度 prune | 省额度、少噪音 | cron 数量；每月无效运行次数 |
| brief 九字段 | 少返工 | blocked/重开比例 |
| 记忆卫生 | 记忆不打架 | MEMORY.md 重复条目数（已有 lint） |
| 园丁例程 | 错误不复发 | 失误账本同族复犯次数 |
| 结果非作业 | 汇报可执行 | 报告里"待办清单"占比 |

---

## 6. 不建议照搬的

- **她的 token 预算和云 agent 规模**（她有实验室额度，我们没有）——只抄机制，不抄花费。
- **600+ PR 的 Dune 重写**——成本太高，我们规模不需要。
- **全自动 merge / Autopilot**——信任曲线还没到那一档；我们的门禁（L3 二次确认）是对的。
- **禁注释**——她的语境是大型代码库防"历史注释化石"；我们中文运维注释有价值，别一刀切。
- **"adversarial review 没用"**——她的结论建立在有 empirical + formal verification 的前提下；我们还没有那层，所以双模型复核（judge.py）暂时保留。

---

## 7. 参考链接

- [poteto.fyi 文章索引](https://www.poteto.fyi/en/articles)
- [poteto.fyi 39 条 prompt](https://www.poteto.fyi/en/prompts)
- [pstack 插件仓库](https://github.com/cursor/plugins/tree/main/pstack)
- [verification-skill 示例](https://github.com/poteto/verification-skill-example)
- [dark-factory 全文归档](https://github.com/Dahhrk/dark-factory/tree/main/docs)
- [Andy Grove《High Output Management》](https://www.amazon.com/dp/0679762884)
