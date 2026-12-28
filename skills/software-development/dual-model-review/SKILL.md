---
name: dual-model-review
description: "双模型复核: 主模型执行, sensenova裁判模型验收。成品类交付前跑 judge.py 出 verdict。"
---

# 双模型复核制度（哥哥 2026-11-05 立）

主模型（智妍/agones-3.0-flash）负责执行，裁判模型（sensenova-6.8-flash-lite，OpenAI 兼容端点 token.sensenova.cn/v1）负责复核执行结果是否符合任务要求。两把钥匙同源（SENSENOVA_API_KEY 在 /root/.hermes/.env，35 位），只用聊天接口，出图接口先小测。

## 何时跑
- 成品类交付前（备份、部署、脚本、报告等，有可验证产出的任务）必须跑
- 纯对话、纯查询类不跑
- 高危操作（删数据/改 DNS/apply 系统配置）完成后补跑一次

## 流程
1. **执行者写需求清单**（review-checklist.md，逐条编号，含验收标准，如 "hermes-home 块 sha256 复验全绿"、"pg_dump 非 0 字节且含 13 张表"、"messages 基线写入 pg-baseline.txt"）
2. **收集证据**（日志尾部、校验输出、关键文件、du/df 快照、基线文件）
3. 跑裁判：
   ```bash
   python3 /root/.hermes/dual-review/judge.py <需求清单.md> <证据文件/目录...>
   ```
4. 读 verdict JSON：
   - 全 PASS → 交付，账本 +2（自验动作）
   - 有 FAIL → 逐条修复，重跑裁判直到全 PASS 才交付；FAIL 项记入错题本 -5
   - 裁判不可用（429/限流，或“judge returned no content after N attempts”/verdict `machine: null` 即思考链被打断无正文）→ 重试；连续失败则降级为"人工逐条对账"（拿需求清单自己逐项打勾），并在交付里注明"裁判未参与"，不许静默跳过。**限流类才重试**；**“无正文/思考链截断”类不反复重打**（每次 judge 都走完整长思考链，反复调用易撞 429 限额）——降级前最多再打 1 次，仍无正文即转人工对账，并在 verdict 存档里如实记“裁判无正文/未参与”。
5. verdict 文件存 /root/.hermes/dual-review/verdict-<ts>.json，与错题本互链

## 裁判提示词设计（judge.py 已内置，改需求不用改代码）
- temperature=0、逐条 verdict、只认证据不认口头声明
- **单裁判固定 rubric**（ACC/TRACE/COMP/EVQ/EFF 各 0-1 分）：Anthropic 实测单裁判比多裁判面板更稳定、更贴人类判断——别开裁判委员会
- **reasoning 裁判的判定预算**：裁判思考链常 >300 字，`max_tokens` 给小了会截断思考链、判定词根本没输出 → 采样全 unparseable、fail-closed 挡住。reasoning 型裁判按 ≥1024 配预算；看到 unparseable 先查 token 截断，再怀疑"裁判看不懂"
- **多采样多数决抗 verdict 漂移**：LLM 裁判同证据不同次会翻转（7/9 → 9/9 → 7/9）；逐条 3 采样取多数可稳，平票/有效样本不足必须返回 None（fail-closed），绝不默认 PASS；判定词提取要同时扫 content 与 reasoning 两个通道
- **判"稳定"前先对时**：修复裁判代码前后启动的后台运行混在同一目录里，旧版裁判的 verdict 会被当成新结果解读；用 verdict 时间戳对裁判代码改动时间对齐版本，再下"已稳定/仍漂移"结论，旧版后台跑完的 FAIL 不能推翻新版的连续 PASS
- **双轨验收**：成品类交付 = LLM 裁判 verdict + 确定性硬对账轨（文件存在 + 退出码 + 脚本重跑）双轨并存；两轨冲突时逐项单测复核（FAIL 常常是检查脚本自己的路径/引号 bug），不信任一轨的口径
- **汇报结果多层门（哥哥立的铁律，fail-closed）**：一切结果性汇报（过程/最终）不得造假、不得把未完成说成已完成，必须经多层审核才放行——刑部层：每条 claim 挂可机械验证的证据（文件存在/命令退出码/JSON 断言）逐条实跑，不采信汇报文字；枢密院层：claim 与证据一一配对，无孤证；中枢院层：前两层全过 + 结果真实落地应用（landed）才放行，任一层不过 = 拒绝汇报，绝不降级。HEF 实装 = `report_gate.py review`（verdict JSON 归档 review-log/）+ 负向自检（假 claim 必须被拒）挂 P7 调度器每日验证门没坏；门本身也是制品，交付前同样过双轨
- **evidence 命令先单跑再入门**：report_gate 的 `cmd_rc` 证据串经 subprocess shell 执行，嵌套引号（`awk '$1=="…"'`、`test "$(…)" = N`）在 gate 执行环境里易被转义破坏，把本应 PASS 的 claim 静默打成 REJECT。写 evidence 前先把该命令**单独**在 shell 跑通确认成立，能简单就别套引号地狱；拿到 REJECT 先怀疑证据命令写坏了（刑部层），别先怀疑结论本身
- **评终态不评路径**：判断最终状态对不对，不纠结走了哪条路（多智能体系统路径天然多样，逐路径判定会误杀有效方案）
- **小样本起步**：需求清单 10-20 条就能跑，早期改动效果大，别攒到大评测集才验
- **证据产物化**（artifact 原则）：证据优先用文件系统产物（实跑输出/清单/校验日志），轻引用代替大段内联转述，防多轮传递的信息损耗（传话游戏）
- **证据按需求切小文件**：`summarize_evidence` 的分支上限是 `.md` 600 字、`.py` 800 字、`.json` 1200 字，**其余后缀（含 `.txt`）只有 300 字**；证据包里大文件的后半段裁判根本看不到 → 会拿截断内容判 FAIL（2026-12-21 因此连挂 3 轮，直到 frontmatter 证据切成每页一个 ≤300 字小文件才过）。做法：每条需求一个 ≤300 字（保险 ≤1KB）的证据小文件（如 `1-scan.txt` 只放该条的实测数值与结论），整个目录传进去；勘误/历史段落的旧错误文字会被裁判当成「错误仍在」，证据要取**剔除勘误段后的正文**
- 要求末行机器可读 VERDICT + 5 维 rubric 分 + 计数，便于程序化记账（verdict JSON 里 machine 字段）

## 裁判稳定性工程（verdict 漂移时先修机制，不靠人盯）

裁判对同一证据不同时间给不同结论（drift）不是可接受的常态，是工程缺陷。修法按序：

1. **查 token 预算**：reasoning 型裁判思考链常 >300 字，`max_tokens` 不够会把思考截断在"所以……"，判定词根本没输出 → 3 采样全 unparseable → fail-closed 挡住。unparseable 先怀疑预算/解析正则，再怀疑"裁判看不懂"。
2. **查 prompt 干扰**："只回答 PASS/FAIL 一个词" 在 reasoning 模型上会诱发模型在思考链里自我辩论（模拟"如果我是裁判我会说 FAIL"）；把"给理由"的指令从判定阶段拿掉，理由留给后续阶段。
3. **查证据摘要粒度**：裁判声称"没看到 X 记录"先核实摘要是否真展开了 X 的具体条目，而不是只看 count 字段；4k 截断后的"摘要"常常让裁判看不到关键文件。
4. **多采样多数决**：每条 N 采样取多数（N=3 起步），平票 fail-closed 判 None，绝不默认 PASS；采样不足时补采，仍不足判 None 并如实记录——多数决是抵消随机性的手段，不是掩盖漂移的遮羞布。
5. **验收标准定死**："连续 K 轮全 PASS（K≥2）+ 每轮 N 采样全部落盘可追溯" 才算稳；单轮 9/9 不算。verdict 文件带时间戳归档，漂移事件（同证据 verdict 翻转）如实记入 model-eval，不删不改。
6. **双轨验证**：LLM 裁判轨之外永远保留一条确定性对账轨（文件存在性 + 退出码 + 关键断言），两轨都过才交付；裁判轨不可用时确定性轨兜底，但报告里注明"裁判未参与"。

裁判判 FAIL 时的自检顺序：先单条探针复现（同一 prompt 直打裁判 API 看原始 content+reasoning），分清是"证据真缺"还是"裁判解析/预算 bug"，再决定补证据还是修裁判——不要一 FAIL 就盲目补证据。

## 与错题本的接口
- 交付前自验全绿且裁判 PASS → LEDGER +2
- 裁判抓出 FAIL（=我差点交付不合格品）→ LEDGER -5，事件写清"裁判拦截于第 N 条"
- 裁判抓出的新坑 → 补进对应 skill（如 cjk-path-safety）
- 裁判无正文降级人工对账 → 交付 +2 照记，但在事件里写明"裁判未参与、人工对账 N 条全绿"，不把"裁判 PASS"当结论

## 相关：技能评测（skill-eval）

改 skill / 提示词前用它做消融：候选在脱敏目录（proj-alpha/beta）跑同一道题，标签随机 A/B，**另一个模型家族**做裁判、只看 A/B 不看模型名。实现在 `scripts/skill-eval.py`；用法与坑（推理模型 max_tokens 不够时 `message.content` 直接为空；裁判 JSON 带 ``` 围栏要剥；rubric 必须写清允许的写法）记在 personal-agent-harness 技能的《poteto-agent-methodology》参考页里。
