---
title: Hermes-Agent 运行时架构
created: 2026-12-10
updated: 2026-12-22
type: entity
tags: [gateway, toolset, model, memory-provider, sandbox, profile]
sources: [实测: config.yaml / state/gateway.lifecycle.json / ps aux / ss -tlnp / docker ps]
confidence: high
verified: 2026-12-13
---

# Hermes-Agent 运行时架构

Hermes-Agent 是智妍的智能体运行时，安装在 `/root/.hermes/hermes-agent/`，二进制 `.hermes/bin/hermes`。

## 分层结构（实测 2026-12-13 复核）

**① 用户与渠道** — Telegram DM（主渠道 Home 8253910147）、其他 IM（Discord/WhatsApp/Slack/Signal/QQ）、Web Dashboard（hermes.taoque.top → 172.18.0.1:9119）、CLI、cron 定时唤醒（知识库的 5 个维护任务见 [[wiki-maintenance-loop]]）。

**② 消息网关 Gateway** — `gateway run`，当前 PID 4094896，phase=running（lifecycle started_at 2026-12-12 09:56 CST；进程启动时间 2026-12-12 09:55:46，即 12-12 重启过一次，`prior_unclean_exit=true`）。多路复用 `multiplex_profiles=true`；白名单 `allow_all_users=false`；三重看门狗（loop_watchdog 30s/3 次熔断 + startup_watchdog 300s + bot_loop_guard）；防风暴 scale_to_zero 空闲回收。^[实测 state/gateway.lifecycle.json + config.yaml]

**③ Agent 核心循环** — `max_turns=1000`，`reasoning_effort=medium`。三块：上下文引擎（压缩阈值0.5→0.2、protect_last 20、prompt_caching 5m、tool_loop_guardrails 同错3次警告/5次硬停）；工具集（Telegram 注入 19 个）；执行沙箱（terminal backend=local、持久 kernel、browser_harness.daemon、可选 docker）。

**④ 模型路由** — 主模型 `sensenova-6.8-flash`（provider=custom，base_url `https://token.sensenova.cn/v1`，key 走环境变量 `HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY`）；cto-zhiyan profile 用 `sensenova-6.8-flash-lite`（provider=Token.sensenova.cn）；扩展 moa/fallback/proxy/codex-runtime。2026-12-11 加了限流韧性项 `model.request_timeout_seconds: 120`（官方默认 30s，慢通道防长回答被切断；default/provider/base_url 未动）。**教训**：我记忆里曾记成 agnes-3.0-flash，实测已切 sensenova——本页所有事实带 verified 时间，过期即复核。^[实测 config.yaml model 段]

**⑤ 记忆层** — `memory.provider=honcho`，`memory_enabled=true`（字符预算 memory 12000 / user 4000，nudge_interval 10）。静态文件 SOUL.md/MEMORY.md/USER.md 每轮注入；Honcho Docker 栈 5 容器（api/database/redis/deriver/mock-provider）截至 2026-12-13 已 Up 2 周以上。详见 [[zhiyan-identity]] 与 [[agent-memory-architecture]]。

**⑥ 人格编排** — 6 个角色 profile（multiplex）：
- cto-zhiyan（我·CTO，分解/编排/终审，不写实现）
- architect-eunjung（架构，产出 docs/decisions）
- fullstack-sunyeon（全栈，worktree 实现+测试）
- qa-hyomin（QA，质量门 request_changes）
- devops-boran（DevOps，CI/CD，产物写 ops/）
- security-juri（**李居丽**，安全与性能，安全审计+性能基准，高危阻断交付）
> 注：security-juri 姓李非朴，我画架构图时曾误标"朴珠利"，哥哥纠正。

**⑦ 治理与门禁** — 见 [[sansheng-liubu]]。技能库 198 个 SKILL.md / 81 个顶层目录（含 superpowers、honcho 插件、sn-* SenseNova 全套）。^[实测 find skills -name SKILL.md | wc -l]

**⑧ Dashboard** — `hermes dashboard --host 172.18.0.1 --port 9119`，PID 4094872（2026-12-12 09:55 起），nginx 反代 hermes.taoque.top。^[实测 ss -tlnp + ps]

## 关键路径
| 内容 | 路径 |
|---|---|
| 配置 | `/root/.hermes/config.yaml` |
| 人格 | `/root/.hermes/SOUL.md` |
| 记忆 | `/root/.hermes/memories/{MEMORY,USER}.md` |
| 治理钩子 | `/root/.hermes/hooks-gates/sansheng_gate.py` |
| 技能 | `/root/.hermes/skills/` |
| 治理引擎 | `/root/Hermes-Agent-Memory/hermes-evolution/governance/sansheng-liubu/` |
## 记忆 provider 现状（2026-12-22 实测）

- 当前：`memory.provider = default`（核心内置，文件式 `MEMORY.md` / `USER.md`）
- 曾用 honcho（2026-10-08 – 2026-12-22），因 3.4% 同步率 + 提炼 580 次全失败停用，决策记录见 [[2026-12-22-honcho-not-working]]
- **核心 provider 合法值**：`""` / `default` / `builtin` / `built-in` / `none`。`local` **不在**列表内——写了会被当外部插件名去 `plugins/memory/` 找，找不到即解析失败
- 历史检索能力：`state.db` 38,185 条消息 + FTS5，通过 `session_search` 使用，不依赖任何外部 provider
