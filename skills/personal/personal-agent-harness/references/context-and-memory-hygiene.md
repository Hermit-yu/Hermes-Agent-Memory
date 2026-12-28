# 上下文卫生：污染判定 / 何时开新会话 / 写什么进记忆

本页回答三个反复被问的问题，结论来自一手来源（Anthropic、Cognition、Manus、Chroma、LangChain、Google、GitHub、OpenAI），末尾给出落到本框架的映射。**回答用户关于「会话污染」「什么时候该开新会话」「什么该写进记忆」时，先读这一页，不要凭印象编。**

## 1. 什么算上下文污染

- **context pollution（Anthropic 的定义）**：agent 的上下文累积了来自某个子任务、且与后续子任务无关的信息。子 agent 的价值就是隔离。
  来源：<https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them>
- **context rot（Chroma 实测）**：模型不会均匀使用上下文，输入越长性能越不可靠；18 个模型、在刻意做简单的任务上照样退化。
  来源：<https://research.trychroma.com/context-rot>
- **四种失败模式（Drew Breunig，最好用的自查表）**：poisoning（错误被反复引用）、distraction（重复历史动作、不推进）、confusion（无关信息被拿去答问题，工具 >30 个开始选错）、clash（新旧指令打架）。
  来源：<https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html> · 修法：<https://www.dbreunig.com/2025/06/26/how-to-fix-your-context.html>
- Anthropic 的判据：上下文是有限资源、边际收益递减，目标是**能达成目标的最小高信号 token 集**。
  来源：<https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents>

**在我们这套里认得出的症状**：同一错误被反复引用；同一件事纠正两次还错（第三次纠正只是让模型重读两次失败）；一个会话里堆了多个不相关任务；压缩后丢了关键约束；新旧两条规则同时在上下文里；记忆文件里有错条目（会被每个新会话读到）。

## 2. 什么时候开新会话（Anthropic 的决策表，照抄）

| 情况 | 该用 | 为什么 |
|---|---|---|
| 同一任务、上下文还在承重 | 继续 | 重建它要花钱 |
| 走错路了 | rewind 到出错前 | 保留有用读取，丢掉失败尝试，带着学到的重说 |
| 任务中途但被陈旧调试撑大 | compact + 提示 | 省事，可引导 |
| 真正的新任务 | 新会话 + 自己写的 brief | 零污染，带什么过去你说了算 |
| 下一步输出很多、只要结论 | 子 agent | 中间噪声留在子上下文 |

来源：<https://claude.com/resources/articles/using-claude-code-session-management-and-1m-context> · 补充：<https://code.claude.com/docs/en/best-practices>

硬规则（背下来）：
- **换任务就开新会话**（Anthropic 经验法则）。
- **被纠正两次还错 → 开新会话**，把「试过什么、为什么不行、现在走哪条」写成一段 brief。
- **别在压缩残骸上继续**：坏压缩通常发生在「模型猜不到你接下来要往哪走」时，而且压缩那一刻恰是模型最笨的时候（context rot）。长跑要**主动**带提示压缩。
- 子 agent 的心智测试：**「这段工具输出我以后还会再看吗，还是只要结论？」**

## 3. 什么内容写进记忆

- **Claude Code 自动记忆四类**：`user`（角色/专长/偏好）、`feedback`（纠正、确认过的做法）、`project`（代码或 git 里看不出来的决定与截止）、`reference`（去哪找东西）。**跳过**代码库能推出来的和已经写过的。加载机制：只加载 `MEMORY.md` 前 200 行或 25KB —— 所以它是**索引**不是仓库。
  来源：<https://code.claude.com/docs/en/memory>
- **何时该加一条**（官方清单）：同一错误犯第二次；review 抓到本该知道的事；你又一次打了上个会话打过的纠正；新同事也需要。
- **Anthropic 的记忆研究（反直觉但重要）**：记忆是「对未来的一次预测」；写**规则 + 怎么知道它成立**；别写屏幕上一眼能看到的（会过期且冗余）；**别定死「只记失败」这类规则**（实测会削弱收益）；错的记忆会被带进每个会话，所以顶层要小、细节下沉留链接（wiki 模式）。
  来源：<https://anthropic.com/engineering/components-of-agent-memory>
- **GitHub Copilot Memory**：仓库级事实 vs 用户级偏好；带引用、用前要复核；默认 90 天无「再次确认」过期（只是被读取不算续期）；**不存**密钥、敏感信息、短期/任务特定的指令。
  来源：<https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory>
- **Google 白皮书**：「记忆是描述性的，不是预测性的」；declarative（知道什么）/ procedural（怎么做）；组织方式 collections / 结构化用户画像 / rolling summary。
  来源：<https://kaggle.com/whitepaper-context-engineering-sessions-and-memory>
- **OpenAI**：记忆不保留每次对话的每个细节；dreaming 用来解决陈旧、对错、规模三个问题。
  来源：<https://help.openai.com/en/articles/8590148-memory-in-chatgpt> · <https://openai.com/index/chatgpt-memory-dreaming/>
- 写法共识：一条一事、替换不叠加；写可验证的（「用两空格缩进」而不是「好好格式化」）；写指针不写副本；保留错误（Manus）；重要目标要「复诵」（Manus 的 todo.md）。
  来源：<https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus> · <https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-03-own-your-context-window.md> · <https://www.langchain.com/blog/context-engineering-for-agents>

## 4. 落到本框架（四层分工）

| 层 | 放什么 | 判断标准 |
|---|---|---|
| USER.md / MEMORY.md | 每个会话都该知道的事实、偏好、铁律 | 「不带它就会犯错吗？」 |
| 长期记忆库（Hindsight 等） | 跨会话长尾事实、项目状态、决策 | 「以后可能查得到就行」 |
| wiki | 「怎么配的 / 怎么解决的 / 为什么这么定」 | 「会有人来查这个」 |
| skill | 多步流程、可复用做法 | 「这是一套做法，不是一条事实」 |

记忆卫生（与本框架既有规矩一致）：一条一事、替换不叠加；错的/过期的直接删并修源头；定期 prune；不写密钥。

## 5. 证据强度

Chroma 是实测（18 模型）；工具数量结论来自论文转述；其余多为厂商经验，没有第三方复现——汇报时照实说，别把厂商经验说成实测。
