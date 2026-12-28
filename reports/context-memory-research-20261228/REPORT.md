# 会话污染、何时开新会话、什么该写进记忆
## 大厂 Agent 负责人怎么说（2025–2026）

- 调研日期：2026-12-28
- 问题：什么情况算「会话污染」？什么时候该开新会话？什么内容该写进记忆文档？
- 口径：只取一手来源（厂商工程博客、官方文档、技术报告、公开演讲整理），不采信二手转述；所有结论后面挂原始链接。

---

## 0. 三句话结论

1. **污染不是「对话变长」，是上下文里混进了不该在的东西**：错的信息、无关的历史、互相打架的指令。长度只是放大器——Anthropic 把 context pollution 定义为「上下文里累积了与后续子任务无关的信息」，Chroma 用 18 个模型实测「输入越长，性能越不稳」。
2. **换任务就开新会话**（Anthropic Claude Code 的官方经验法则）；同一任务里**被纠正两次还错，也开新会话**，把学到的写成一句话 brief 重新开始，比第三次纠正有效。
3. **写进记忆的只有「下次还会用到、且现在不写就丢了」的东西**：用户偏好、被纠正过的反馈、代码/仓库里看不出来的项目决定、去哪找东西的指针，以及自己**验证过的规则（附上怎么知道它成立）**。不写：能现查的、会过期的、一次性的。

---

## 1. 谁在说（人物 / 机构 / 代表作）

| 机构 | 人 | 代表作 | 核心主张 |
|---|---|---|---|
| Anthropic | Thariq Shihipar（Claude Code 团队） | [Using Claude Code: session management and 1M context](https://claude.com/resources/articles/using-claude-code-session-management-and-1m-context) | 会话管理五选一：继续 / rewind / clear / compact / 子 agent |
| Anthropic | 工程团队 | [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | 上下文是有限资源；compaction、结构化笔记、子 agent 三件套 |
| Anthropic | 工程团队 | [The components of agent memory](https://anthropic.com/engineering/components-of-agent-memory) | 记忆是「对未来的一次预测」；写规则要写「怎么知道它成立」 |
| Anthropic | Cara Phillips 等 | [Building multi-agent systems: when and how to use them](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them) | 「context pollution」的正式定义；三种情况才值得多 agent |
| Anthropic | 官方文档 | [Claude Code memory](https://code.claude.com/docs/en/memory) · [Best practices](https://code.claude.com/docs/en/best-practices) | 自动记忆四类（user / feedback / project / reference）；CLAUDE.md 何时加 |
| Cognition（Devin） | Walden Yan | [Don't Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents) | 两条上下文原则：共享完整上下文；动作携带隐含决策 |
| Manus | Yichao "Peak" Ji | [Context Engineering for AI Agents: Lessons from Building Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) | KV-cache 命中率是第一指标；文件系统当上下文；todo 复诵；保留错误 |
| Chroma | Kelly Hong、Anton Troynikov、Jeff Huber | [Context Rot: How Increasing Input Tokens Impacts LLM Performance](https://research.trychroma.com/context-rot) | 「上下文腐烂」实测报告：18 个模型，越长越不稳 |
| Amp（前 Twilio Segment） | Drew Breunig | [How Long Contexts Fail](https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html) · [How to Fix Your Context](https://www.dbreunig.com/2025/06/26/how-to-fix-your-context.html) | 四种失败模式 + 六种修法 |
| LangChain | 官方博客 | [Context Engineering for Agents](https://www.langchain.com/blog/context-engineering-for-agents) | 四大策略：write / select / compress / isolate |
| Google（Kaggle 白皮书） | Kimberly Milam、Antonio Gulli | [Context Engineering: Sessions & Memory](https://kaggle.com/whitepaper-context-engineering-sessions-and-memory)（2025-11，约 70 页） | 会话与记忆的生命周期；记忆是描述性的，不是预测性的 |
| GitHub（微软） | 官方文档 | [About GitHub Copilot Memory](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory) | 仓库级事实 vs 用户级偏好；带引用；90 天过期；不存密钥 |
| OpenAI | 官方 | [Memory in ChatGPT](https://help.openai.com/en/articles/8590148-memory-in-chatgpt) · [Dreaming: better memory](https://openai.com/index/chatgpt-memory-dreaming/) | 记忆不保留每个细节；用离线整理解决「陈旧 / 对错 / 规模」 |
| HumanLayer | Dex Horthy | [12-Factor Agents · Factor 3: Own your context window](https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-03-own-your-context-window.md) | 上下文窗口是你自己的责任，别交给框架 |
| AWS 中国 | 官方博客 | [Agentic AI 基础设施实践经验（九）：Context Engineering 上下文工程](https://aws.amazon.com/cn/blogs/china/agentic-ai-infrastructure-practice-series-nine-context-engineering) | 中文视角：上下文检索、处理、管理三层框架 |

---

## 2. 什么情况算「会话污染」

### 2.1 两个词，一个意思

- **context pollution（上下文污染）**——Anthropic 的正式定义：*「当一个 agent 的上下文累积了来自某个子任务、且与后续子任务无关的信息时，就发生了上下文污染。」* 子 agent 的价值就是隔离，每个都在自己的干净上下文里干活（[Building multi-agent systems](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them)）。
- **context rot（上下文腐烂）**——Chroma 的实测：*「模型不会均匀地使用上下文，输入越长，性能越不可靠。」* 他们测了 18 个模型（GPT-4.1、Claude 4、Gemini 2.5、Qwen3 等），在「重复单词」「问答」这类刻意做简单的任务上，性能照样随长度下降，而且下降方式不规律（[Context Rot](https://research.trychroma.com/context-rot)）。

Anthropic 自己的说法更直白：*「上下文是有限资源，存在边际收益递减」*，好的上下文工程就是**找到能达成目标的最小高信号 token 集合**（[Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）。

### 2.2 四种失败模式（Drew Breunig，最好用的自查表）

| 模式 | 定义 | 典型症状 |
|---|---|---|
| **Poisoning 中毒** | 幻觉或错误进了上下文，还被反复引用 | 模型围绕一个错的前提不断「推理」；改不动 |
| **Distraction 分心** | 上下文太长，模型过度依赖历史、忽略训练学到的东西 | 重复历史动作、抄历史里的做法、不推进 |
| **Confusion 混淆** | 无关信息被拿去生成低质量回答 | 选错工具、调用无关工具、答非所问 |
| **Clash 冲突** | 新进的信息/工具和已有内容互相打架 | 指令矛盾，模型随便挑一个执行 |

（[How Long Contexts Fail](https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html)）

几个有数字的佐证：
- **工具超过 30 个**，工具描述开始重叠、选择变差；**超过 100 个**，DeepSeek-v3 基本必错。用 RAG 选到 30 个以内，选择准确率最多好 3 倍（[How to Fix Your Context](https://www.dbreunig.com/2025/06/26/how-to-fix-your-context.html)）。
- Llama 3.1 8B 给 46 个工具会失败，给 19 个就成功——这是**混淆**，不是窗口不够。
- Gemini 2.5 Pro 上下文超过 **10 万 token** 后，开始倾向于重复历史动作而不是规划新步骤（Breunig 引 Gemini 2.5 报告）。
- Claude Code 侧：*「一个会话里塞了三个不相关任务，第四轮起每轮都要重读这三个」*（[Best practices](https://code.claude.com/docs/en/best-practices)）。

### 2.3 会话污染在我们这种长跑会话里的样子

把上面翻译成能一眼认出来的现象：

- **同一段错误被反复引用**：一次错判（错的路径、错的假设）留在上下文里，后面每一步都建立在它上面。
- **越改越乱**：同一件事你纠正了两次，第三次纠正只是让模型反复重读两次失败（Claude Code 官方原话：「/clear 加一条把学到的都折进去的新提示，几乎总是更好」）。
- **上下文里堆了多个任务**：每轮请求都为前几个任务的残渣付钱。
- **压缩后丢约束**：自动压缩把「为什么不能用 A 方案」丢了，模型又开始试 A。
- **工具/规则打架**：新旧两条规则同时在上下文里，模型随机挑。
- **记忆文件本身脏了**：错的笔记会被**每一个新会话**读到——Anthropic 专门写过这个风险（「一条错的笔记会被带进每一次会话」）。

---

## 3. 什么时候应该开新会话

### 3.1 Anthropic 的经验法则（最直接）

> **「我们的经验法则是：当你开始一个新任务时，就应该同时开一个新会话。」**（[session management](https://claude.com/resources/articles/using-claude-code-session-management-and-1m-context)）

同一篇给了五选一的决策表，照抄如下：

| 情况 | 该用 | 为什么 |
|---|---|---|
| 同一任务，上下文还有用 | **继续** | 窗口里每样东西都还在承重，重建它要花钱 |
| 走错路了 | **rewind（回到出错前）** | 保留有用的文件读取，丢掉失败尝试，带着学到的重说 |
| 任务中途，但会话被陈旧的调试/探索撑大了 | **/compact <提示>** | 省事，模型决定什么重要；可以给提示引导 |
| 开始一个真正的新任务 | **/clear** | 零污染；你完全控制带什么过去 |
| 下一步会产生大量输出、你只要结论 | **子 agent** | 中间过程留在子 agent 里，只把结论带回来 |

子 agent 的心智测试也是官方的：**「这段工具输出我以后还会再看吗，还是只要结论？」**

### 3.2 什么时候别开新会话

- **相关任务，部分上下文还需要**：Anthropic 举的例子是「给刚实现的功能写文档」——开新会话 Claude 得重读刚写的文件，更慢更贵。
- **上下文还在承重**：继续。

### 3.3 什么时候必须开（污染已经发生）

- **被纠正两次还错** → 开新会话，把「试过什么、为什么不行、现在该走哪条」写成一段 brief（[Best practices](https://code.claude.com/docs/en/best-practices)）。
- **压缩后丢了关键约束** → 别在压缩残骸上继续，写 brief 重开。
- **一个会话里混了两个以上不相关任务** → 拆开。
- **上下文里进了错误前提**（错的文件路径、错的结论）→ 回滚到进错之前，或重开。

### 3.4 开新会话怎么开（brief 怎么写）

Anthropic 对 /clear 的说明：**你要自己写下重要的东西**，例如「我们在重构 auth 中间件，约束是 X，关键文件是 A 和 B，已经排除了 Y 方案」——比 /compact 多干活，但「得到的上下文就是你亲自判断为相关的东西」。

对比 **/compact**：模型来总结，有损，但不用你自己写，且可能更全面。**坏的压缩**通常发生在「模型猜不到你接下来要往哪走」的时候（例如长调试之后你突然说「顺便修另一个警告」，那个警告已经被摘掉了）。而且**由于上下文腐烂，模型在压缩那一刻恰好是它最笨的时候**（[session management](https://claude.com/resources/articles/using-claude-code-session-management-and-1m-context)）。

所以实操：
- 要长跑：**主动**压缩，带提示（「保留 API 改动和测试命令」），别等自动压缩。
- 换任务：**clear + 一段 brief**。
- 下一步噪声大：**子 agent**。
- 走错：**rewind**，不是继续解释。

---

## 4. 什么内容应该被写进记忆文档

### 4.1 Claude Code 的官方分类（四类，可直接照搬）

Claude Code 的自动记忆把每条笔记分成四类（写在 frontmatter 的 `type` 里）（[Claude Code memory](https://code.claude.com/docs/en/memory)）：

- **user**：你的角色、专长、工作偏好
- **feedback**：你给 Claude 的纠正、你确认过的做法
- **project**：正在进行的工作、截止日期、**代码或 git 历史里看不出来的决定**
- **reference**：去哪找项目外的信息（issue 跟踪器、看板等）

**明确跳过**：能从代码库推出来的（架构、文件路径、调试修复），以及 CLAUDE.md 里已经写过的。*「Claude 不会每个会话都存东西，它按『这条信息在未来对话里有没有用』来决定。」*

### 4.2 什么时候该往 CLAUDE.md 里加一条（官方清单）

> - Claude 同一个错误犯了**第二次**
> - code review 抓到了 Claude **本该知道**的东西
> - 你**又一次**在聊天里打了和上个会话一样的纠正
> - 一个新同事也需要同样的上下文才能干活

并且：*「只留每个会话都该知道的事实：构建命令、约定、项目布局、『总是这样做』的规则。如果是多步流程、或者只对项目某一部分重要，就挪到 skill 或按路径生效的规则里。」*（同上）

### 4.3 Anthropic 对「记忆笔记」的最新研究（很反直觉，但很重要）

来自 [The components of agent memory](https://anthropic.com/engineering/components-of-agent-memory)（2026）：

- **记忆是「对未来的一次预测」**：写下一条规则，就是预测这个模式还会再出现；写下一条验证过的事实，就是预测以后可以不再复核。
- **写「规则 + 怎么知道它成立」**。他们观察最强的模型：条目里既有规则，也有「我是怎么知道这条为真的」，还有「踩过的坑」的警告。
- **别写屏幕上一眼能看到的东西**。Pokémon 实验里，弱模型写了 413 个文件、225 个文件夹（每场战斗、每个道具都记），只拿到 1 个徽章；强模型只写 9 个文件 + 一个 global.md，拿到 4 个徽章。因为「钱有多少、人在哪」每回合都能从画面上读到，写下来是冗余且**会过期**的；而**策略、计划、试出来的规则**不写就永远消失。
- **不要给模型定死「只记失败」这种规则**。他们测过：把规则设成「只记录失败」，Opus 5 和 4.7 的记忆收益都掉了一大截。对强模型，**给自由让它自己判断什么值得记**，比预设规则更有效。
- **错的记忆会被带进每一次会话**，所以顶层记忆必须**保持小**，细节往下沉、留链接；他们用的模式是 **wiki**（一主题一页、互链）+ 搜索。
- 加载机制：Claude Code 只加载 `MEMORY.md` 的**前 200 行或 25KB**（先到为准），所以 MEMORY.md 是**索引**，不是仓库。

### 4.4 GitHub Copilot Memory：什么不该存

- 两种：**仓库级事实**（编码约定、架构决定、构建/测试命令）与**用户级偏好**（你希望怎么被对待、哪些操作要你批准、跨项目的工作流）。
- **带引用**：仓库事实的引用指向支撑它的代码；Copilot 用之前要拿引用去对当前分支，判断还对不对。
- **会过期**：默认 90 天没有「再次确认」就过期；只是被读取不算续期。
- **不存**：密钥/凭据（检测到直接拒收）、敏感个人信息、机密、**短期的或只对本次任务有效的指令**——*「记忆是用来记长期为真的东西的」*（[About GitHub Copilot Memory](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)）。

### 4.5 Google 白皮书：记忆的类型学

- **「记忆是描述性的，不是预测性的」**（memories are descriptive, not predictive）。
- 分 **declarative（知道什么）** 与 **procedural（知道怎么做）**；组织方式三选一：**collections**（一条条独立记忆）、**结构化用户画像**、**rolling summary**（滚动摘要，常用来压缩长会话）。
- 每条记忆 = content + metadata（id、归属、来源标签）（[Context Engineering: Sessions & Memory](https://kaggle.com/whitepaper-context-engineering-sessions-and-memory)）。

### 4.6 OpenAI：记忆不是全量存档

- 「Memory 不会保留每次对话的每个细节」——ChatGPT 决定哪些信息与当前回答相关（[Memory in ChatGPT](https://help.openai.com/en/articles/8590148-memory-in-chatgpt)）。
- 「Dreaming」是为了解决把记忆放到几亿用户、多年时间尺度上时的三个问题：**陈旧、对错、规模**（[Dreaming](https://openai.com/index/chatgpt-memory-dreaming/)）。

### 4.7 写法上的共识（跨来源）

- **一条一事**，能替换就替换、别叠加（Anthropic 的 wiki 是「合并重复、对照来源校验」；Claude Code 是「一行一条，细节挪到主题文件」）。
- **写可验证的**：「用两空格缩进」而不是「好好格式化」；「提交前跑 npm test」而不是「测试你的改动」（[Claude Code memory](https://code.claude.com/docs/en/memory)）。
- **写指针，不写副本**：去哪找，比把内容抄一遍更耐放。
- **保留错误**（Manus）：*「agent 会犯错，这不是 bug 是现实」*，把失败留在上下文里让模型自己纠偏，比把痕迹擦干净更有用（[Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)）。
- **重要目标要「复诵」**：Manus 的做法是不断重写 todo.md，把全局计划推到最近注意力里（同上）。
- **别把记忆交给框架**：HumanLayer 的 Factor 3 就是「Own your context window」（[12-Factor Agents](https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-03-own-your-context-window.md)）。

---

## 5. 落到我们这套（Hermes + MEMORY.md / USER.md + Hindsight + wiki）

### 5.1 什么情况在我们这儿算会话污染

- 一个 Telegram 会话里连续做了 3 件不相关的事（升级、改配置、调研），后面的每一轮都在为前面付 token。
- MEMORY.md / USER.md 里堆了过期条目（例如「记忆上限 25000」这种已经改掉的数）。
- Hindsight 里出现旧版本、错归属、和事实不符的条目——**它会污染每一次召回**。
- 会话被一次失败的调试撑大，然后继续在残骸上修。
- 两条规则同时在上下文里（新旧做法并存）。

### 5.2 我们该照搬的三条硬规则

1. **换任务 = 开新会话**；同一任务**被纠正两次还错**也开新会话，附一段 brief（我们这边就是 `/new` 之前先写好 brief）。
2. **下一步噪声大（批量抓取、跑长命令、读大仓库）→ 派子任务**，只把结论带回来。（我们用 `delegate_task` 有 429 前科，所以这条要按场景慎用。）
3. **写记忆只写「下次还会用 + 现在不写就丢」**：偏好、纠正、代码里看不出来的决定、去哪找东西；外加**验证过的规则**（带「怎么知道它成立」）。

### 5.3 写到哪里（四层分工，建议）

| 层 | 放什么 | 判断标准 |
|---|---|---|
| **USER.md / MEMORY.md** | 每个会话都该知道的事实、偏好、铁律 | 「不带它就会犯错吗？」 |
| **Hindsight** | 跨会话的长尾事实、项目状态、决策 | 「以后可能查得到就行」 |
| **wiki（llm-wiki）** | 结构化的「怎么配的 / 怎么解决的 / 为什么这么定」 | 「会有人来查这个」 |
| **skill** | 多步流程、可复用做法 | 「这是一套做法，不是一条事实」 |

### 5.4 记忆卫生（我们已有，和上面一致）

- 一条一事、替换不叠加。
- 错的/过期的**直接删**，并修源头（哥哥 12-28 立的规矩）。
- 定期 prune（我们有 cron-prune 与 gardener）。
- 记忆里不写密钥。

---

## 6. 证据强度与边界

- 以上全部是一手来源（厂商博客、官方文档、技术报告、白皮书）。
- **Chroma 的 context rot 是实测**（18 个模型），**Breunig 的工具数量结论来自论文转述**（DeepSeek-v3、Llama 3.1 8B、Berkeley Function Calling Leaderboard），**其余多为厂商经验**，没有第三方复现。
- 时间上：Chroma 报告 2025-07，Breunig 两篇 2025-06，Manus 2025-07，Cognition 2025-06，Google 白皮书 2025-11，Anthropic 记忆研究 2026，Claude Code 会话管理文章为近期更新。
- 没有采信任何中文二手转述（阿里云那篇抓取失败，未使用）。
