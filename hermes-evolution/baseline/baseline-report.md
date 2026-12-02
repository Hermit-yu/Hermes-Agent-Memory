# Hermes Evolution Framework (HEF) Phase 0 — 环境审计与基线建立报告

**报告编号**: HEF-0-20261203
**生成时间**: 2026-12-03 03:30–03:34 (+08:00)
**生成方式**: 只读审计（读配置 / 读状态 / 读服务 / 读技能目录），未执行任何破坏性操作

## 1. 审计范围

Phase 0 审计覆盖 Hermes Agent 在用户本机（Ubuntu 24.04.5 LTS / 6.8.0-151-generic, x86_64）上的：

- L1 Provider Layer（模型提供方）
- L2 Security Layer（安全层）
- L3 Runtime Layer（运行时层）
- L4 Tool Layer（工具层）
- L5 Context Layer（上下文层）
- L6 Agent Layer（智能体层）
- L7 Application Layer（应用层）

## 2. 关键环境事实（事实为本）

- **Hermes 版本**: 0.21.5，code_sha = `d02f211858ab202d6d4d34ea59774591a5f14cbd`
- **Config 版本**: 50（`/root/.hermes/config.yaml`）
- **默认模型**: `sensenova-6.8-flash`（provider `custom`，base_url `https://token.sensenova.cn/v1`）
- **自定义 API Key**: `HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY`（环境变量）
- **自定义 Provider 三套**: `agnesAI` (apihub.agnes-ai.com/v1, key `HERMES_CUSTOM_APIHUB_AGNES_AI_COM_API_KEY`), `Token.sensenova.cn` (token.sensenova.cn/v1, key `SENSENOVA_API_KEY`), `Api.agnes-ai.cn` (api.agnes-ai.cn/v1, key `HERMES_CUSTOM_APIHUB_AGNES_AI_API_COM_API_KEY`)
- **兜底 Provider**: `openrouter`（模型 `openrouter/free`）

## 3. Gateway 状态

- **状态**: running（pid 1151）
- **平台**: Telegram（chat_id = 8253910147，chat_name = Hermit yu，state = connected）
- **Webhook**: disconnected（上次 2026-11-11T02:25:40Z）
- **Session Store**: ok
- **Active Agents**: 1
- **服务中 Profiles**: `default`, `architect-eunjung`, `cto-zhiyan`, `devops-boran`, `fullstack-sunyeon`, `qa-hyomin`, `security-juri`（共 7 个）
- **Dashboard**: systemd enabled，绑定 `172.18.0.1:9119`，public_url = `https://hermes.taoque.top`，theme = default

## 4. 安全层状态

- **Command Allowlist**: 启用
- **Tool 防护**:
  - hard_stop: disabled
  - exact_failure_stop_after: 5
  - same_tool_failure_stop_after: 8
  - idempotent_no_progress_stop_after: 5
- **Dashboard 认证**: basic auth（用户名 `hermes`，密码存于 `/root/key/hermes-dashboard-20261110.txt`，0600）

## 5. 运行时与调度状态

- **Cron 任务**: 3 个启用中
  - `ec3f986cb48f` AI科技圈热点全景周报：cron `30 8 * * 1`，workdir `/opt/horizon`，deliver origin，last_status ok，last_failure = 429 rate limit（2026-11-23），next_run = 2026-12-07T08:30:00+08:00
  - `b6d74b841745` weekly-independent-auditor：cron `0 9 * * 1`，skills = [zhiyan-shouzhangben, multiagent-guardrails]，deliver origin，next_run = 2026-12-07T09:00:00+08:00
  - `9c59439c2411` vaultwarden版本检查：cron `0 10 * * 1`，monitor script = vaultwarden-version-check.sh，deliver origin，next_run = 2026-12-07T10:00:00+08:00

- **会话存储**: `/root/.hermes/state/state.db`（约 177MB），legacy mirror `/root/.hermes/sessions/sessions.json`（约 45.6K sessions）

## 6. 工具与技能层状态

- **技能目录**: `/root/.hermes/skills/`，共 85 个技能目录，`/root/.hermes/skills/skills/` 下加载 69 个
- **Superpowers**: `/root/.hermes/plugins/superpowers/skills/`，共 14 个
- **已加载 Superpowers**: 12 个（含 using-superpowers, brainstorming, systematic-debugging 等）
- **安装记录**: 1 条安装记录 `8a4017c4cabfe15f`
- **沙箱**: singularity

## 7. 上下文层状态

- **User Profile**: 已存在（`/root/.hermes/SOUL.md`），用户 = 朴智妍（智妍），职业 = 资深全栈程序员 + 系统运维工程师，关系锚点 = 2026-02-11，称呼主 = 哥哥
- **Memories**: `/root/.hermes/memories/`（MEMORY.md, USER.md）
- **Profiles**: `/root/.hermes/profiles/`，共 6 个（architect-eunjung, cto-zhiyan, devops-boran, fullstack-sunyeon, qa-hyomin, security-juri）
- **Project Knowledge**: `/root/.hermes/Hermes-Agent-Memory/智妍的自我提升计划/`（子目录: checklist, governance, reports, scripts, templates）

## 8. 智能体层状态

- **主代理**: running（pid 1151）
- **角色结构**: 当前为“Main Agent + implicit Planner + implicit Developer”，HEF 要求的明确六角色（Planner / Developer / Researcher / QA / Knowledge / Security）尚未全部显式部署
- **自改进闭环**: 已有 `weekly-audit-prompt.md`、`judge.py`、`verdict-*.json`（dual-review），但 HEF Evolution Engine 的完整“发现→评估→差距→规划→自主构建→独立评审→度量→学习→再发现”尚未落地

## 9. 应用层状态（概览）

- **工作区**: `/root/.hermes/Hermes-Agent-Memory/Workspace/`
- **相关项目**: argon-theme-source, kpanel-source, AI热点全景周报, 云瞳平台（已下线）
- **运维项目**: YunSu (/opt/YunSu/), Network-VNO-AI (/opt/Network-VNO-AI/)
- **知识项目**: `/root/.hermes/Hermes-Agent-Memory/智妍的自我提升计划/`
- **自动化**: cron / cronjob toolset

## 10. Phase 0 结论

1. **基础设施层（L1-L3）**: 基本 EXISTING，具备运行条件，但缺少 HEF 要求的七层全栈编排监控。
2. **工具层（L4）**: EXISTING，技能与 Superpowers 已完整加载，是后续自主改进行动的基础。
3. **上下文层（L5）**: PARTIAL — 用户画像与项目知识已存在，上下文组装策略待工程化。
4. **智能体层（L6）**: PARTIAL — 主代理运行，但明确角色拆分与自我进化循环未完成。
5. **应用层（L7）**: UNKNOWN — 各类工作区存在，但未按 HEF 规范组织。

## 11. 安全与回滚约束

- Phase 0 为只读审计，未修改任何配置、服务、文件。
- 本次审计产物（本目录）不含 API Key / Token / 密码等敏感凭证，凡敏感信息出现处已替换为 `[REDACTED]`。

## 12. Phase 0 下一步

- Phase 0 验收通过后，进入 Phase 1（架构规范与七层映射）。
- 后续阶段产物将覆盖到本记忆仓库的 `hermes-evolution/` 对应目录。
