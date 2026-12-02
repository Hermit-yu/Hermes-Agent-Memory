# Phase 5 — 应用工作区七要素映射（大纲 §9.2/9.3）

> 原则（§18.1/18.2 防膨胀）：映射现有真实资产，不另建重复目录。
> 每个工作区七要素：任务模板 / Skill 集合 / 工具配置 / 权限边界 / 验收标准 / 交付格式 / 知识空间。

## Coding Workspace
- 任务模板: `agents/planner` validate_plan.py 的 8 项计划模板
- Skill 集合: software-development/（engineering-framework, test-driven-development, systematic-debugging, requesting-code-review, simplify-code, dual-model-review）
- 工具配置: terminal / execute_code / patch / search_files
- 权限边界: 代码修改 A2（工作区授权内自主）；生产部署 A3（须审批）
- 验收标准: acceptance_gate.py 证据门（exit0/文件存在/输出匹配）
- 交付格式: 可运行产物 + 测试输出 + 回滚方案
- 知识空间: knowledge/projects + knowledge/experiences

## Research Workspace
- 任务模板: "目标/来源/对比维度/结论分事实-推断-假设"
- Skill 集合: research/（arxiv, sn-deep-research, sn-search-academic, sn-search-code, grounded-citations）
- 工具配置: web_search / web_extract / browser_exec
- 权限边界: A0 只读（仅检索与报告）
- 验收标准: 每条结论附证据链接；事实/推断/假设三分（§18.4）
- 交付格式: Markdown 报告，出处用 [标题](url) 超链接（哥哥 2026-11-05 纪律）
- 知识空间: knowledge/technical（调研沉淀）

## DevOps Workspace
- 任务模板: 基线→变更→canary 验证→回滚预案（四段式）
- Skill 集合: vps-*（network-tuning, proxy-server-ops, security-audit, web-deploy）、terminal-killer、service-e2e-shell
- 工具配置: terminal（远程 ssh）/ process_manage
- 权限边界: 网络/防火墙/生产服务=强制人工审批（§4.2.2）；只读检查 A0
- 验收标准: **canary 未验证=未生效**（EXP-002 铁律）；回滚只删自己的标记块
- 交付格式: 实测数值嵌入中文句子（禁止机器文本格式，USER 纪律）
- 知识空间: knowledge/projects/YUNSU/NETOPT139 + experiences/EXP-002/004

## Knowledge Workspace
- 任务模板: feedback_log.py 八类反馈路由
- Skill 集合: writing-for-agents、cangjie-skill（拆书蒸馏）、note-taking/obsidian
- 工具配置: memory / honcho_* / 文件工具
- 权限边界: 删除重要记忆 A4 默认禁止；矛盾信息必须人工确认（§16.3）
- 验收标准: maintain 扫描 0 未处理矛盾；来源可追溯
- 交付格式: user-profile.json / decisions / experiences（本目录结构）
- 知识空间: 本目录 hermes-evolution/knowledge/

## 明确不做（防膨胀记录）
- 未建 Security Workspace 独立目录：安全检查由 security-juri profile + preflight.py + audit.jsonl 覆盖，无需新增
- 未建 Automation Workspace 独立目录：现有 cron 三任务 + cronjob 工具即载体，Phase 7 再评估
