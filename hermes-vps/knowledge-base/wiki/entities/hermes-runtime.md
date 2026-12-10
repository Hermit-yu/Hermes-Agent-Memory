---
title: Hermes-Agent 运行时架构
created: 2026-12-10
updated: 2026-12-10
type: entity
tags: [gateway, toolset, model, memory-provider, sandbox, profile]
sources: [实测: config.yaml / state/gateway.lifecycle.json / ps aux]
confidence: high
verified: 2026-12-10
---

# Hermes-Agent 运行时架构

Hermes-Agent 是智妍的智能体运行时，安装在 `/root/.hermes/hermes-agent/`，二进制 `.hermes/bin/hermes`。

## 分层结构（实测 2026-12-10）

**① 用户与渠道** — Telegram DM（主渠道 Home 8253910147）、其他 IM（Discord/WhatsApp/Slack/Signal/QQ）、Web Dashboard（hermes.taoque.top → 172.18.0.1:9119）、CLI、cron 定时唤醒。

**② 消息网关 Gateway** — `gateway run`，PID 921469，phase=running（2026-12-10 06:33 起）。多路复用 `multiplex_profiles=true`；白名单 `allow_all_users=false`；三重看门狗（loop 30s/3次熔断 + startup 300s + bot_loop_guard 20事件/300s冷却）；防风暴（restart 3次/60s + respawn 5次/120s + scale_to_zero 空闲2min）。^[实测 state/gateway.lifecycle.json + config.yaml]

**③ Agent 核心循环** — `max_turns=1000`，`reasoning_effort=medium`。三块：上下文引擎（压缩阈值0.5→0.2、protect_last 20、prompt_caching 5m、tool_loop_guardrails 同错3次警告/5次硬停）；工具集（Telegram 注入 19 个）；执行沙箱（terminal backend=local、持久 kernel、browser_harness.daemon、可选 docker）。

**④ 模型路由** — 主模型 `sensenova-6.8-flash`（provider=custom）；cto-zhiyan profile 用 `sensenova-6.8-flash-lite`（provider=Token.sensenova.cn）；扩展 moa/fallback/proxy/codex-runtime。**教训**：我记忆里曾记成 agnes-3.0-flash，实测已切 sensenova——本页所有事实带 verified 时间，过期即复核。^[实测 config.yaml model 段]

**⑤ 记忆层** — `memory.provider=honcho`，`memory_enabled=true`。静态文件 SOUL.md/MEMORY.md/USER.md 每轮注入；Honcho Docker 栈（5 容器 healthy 2 周）做语义记忆；Git 仓库做长期归档。详见 [[zhiyan-identity]] 与 [[agent-memory-architecture]]。

**⑥ 人格编排** — 6 个角色 profile（multiplex）：
- cto-zhiyan（我·CTO，分解/编排/终审，不写实现）
- architect-eunjung（架构，产出 docs/decisions）
- fullstack-sunyeon（全栈，worktree 实现+测试）
- qa-hyomin（QA，质量门 request_changes）
- devops-boran（DevOps，CI/CD，产物写 ops/）
- security-juri（**李居丽**，安全与性能，安全审计+性能基准，高危阻断交付）
> 注：security-juri 姓李非朴，我画架构图时曾误标"朴珠利"，哥哥纠正。

**⑦ 治理与门禁** — 见 [[sansheng-liubu]]。技能库 65 个 SKILL.md / 80 目录，含 superpowers、honcho 插件。

## 关键路径
| 内容 | 路径 |
|---|---|
| 配置 | `/root/.hermes/config.yaml` |
| 人格 | `/root/.hermes/SOUL.md` |
| 记忆 | `/root/.hermes/memories/{MEMORY,USER}.md` |
| 治理钩子 | `/root/.hermes/hooks-gates/sansheng_gate.py` |
| 技能 | `/root/.hermes/skills/` |
| 治理引擎 | `/root/Hermes-Agent-Memory/hermes-evolution/governance/sansheng-liubu/` |