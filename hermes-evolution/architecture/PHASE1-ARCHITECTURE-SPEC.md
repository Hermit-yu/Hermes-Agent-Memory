# HEF Phase 1 — 架构规范与治理框架

**阶段**: Phase 1
**目标**: 把 Phase 0 摸清的七层能力盘，落成可执行的架构规范 + 治理框架，明确 L1–L7 对应到 Hermes 现有机制的具体位置和成熟度目标。

## 1. 七层 → Hermes 实际机制映射

| 层 | HEF 名称 | 对应 Hermes 机制 | 现状 | Phase 1 目标成熟度 |
|----|---------|----------------|------|-------------------|
| L1 | Provider | config.yaml `custom_providers` 三套 + openrouter fallback | EXISTING | 稳态：保持三 Provider 容灾，无需动态路由 |
| L2 | Security | command_allowlist / basic_auth / audit log / codex_login_flow | EXISTING | 稳态：保持；新增审计字段一致性检查 |
| L3 | Runtime | gateway(pid) / cron / state.db sessions / sandbox | EXISTING | 稳态：调度稳定，补 preflight 拦截 |
| L4 | Tool | 85 skills dir / 14 superpowers / 69 loaded / toolsets | EXISTING | 增量：技能分批接入 + 风险分级 |
| L5 | Context | SOUL.md / USER.md / MEMORY.md / profiles / project_knowledge | PARTIAL | 强化：五层上下文组装策略 |
| L6 | Agent | main agent / dual-review / weekly-audit-prompt / delegation | PARTIAL | 核心：六角色拆分 + 反思闭环 |
| L7 | Application | Workspace / AI热点 / YunSu / 自提升计划 / cron automation | UNKNOWN | 渐进：按需迁移，不追求七层齐平 |

## 2. 成熟度模型（Phase 1 采用）

对每层采用 P0–P4 成熟度打分，Phase 1 目标不是全 L4，而是按业务价值分配：

- **P0 Disabled / P1 EXISTING basic / P2 PARTIAL / P3 EXISTING mature / P4 Optimizing**

| 层 | 现状成熟度 | Phase 1 目标 |
|----|----------|------------|
| L1 | P3 | P3（保持，不投入） |
| L2 | P3 | P3（补审计字段统一） |
| L3 | P3 | P3（补 preflight） |
| L4 | P2 | P3（技能分批接入） |
| L5 | P2 | P3（组装策略明确） |
| L6 | P2 | **P4（主战场）** |
| L7 | P1 | P2（按需迁移） |

> **原则**: L6 是真实价值投入的主战场；L1/L2/L3 已稳态不追加；L7 不机械追求齐平。

## 3. 治理框架（三省六部 × 六角色）

**决策层（三省）**
- **中枢院**（= 主会话 / 智妍本人）—— 阶段目标拍板、高风险批准、里程碑封版
- **枢密院**（= cto-zhiyan profile）—— 关键任务协调、异常升级监督
- **尚书局**（= fullstack-sunyeon profile）—— 日常任务接管、自动化执行、交付回执

**执行六部**（对应 HEF 六角色）

| 部 | HEF 角色 | Hermes Profile | 默认执行者 | 升级至 |
|----|---------|---------------|----------|-------|
| 吏部 | Planner | architect-eunjung | 尚书局 | 中枢院 |
| 户部 | Resource | devops-boran | 尚书局 | 中枢院 |
| 礼部 | Communicator | fullstack-sunyeon | 尚书局 | 中枢院 |
| 兵部 | Incident | devops-boran | 尚书局 | 中枢院 |
| 刑部 | QA / 审计 | qa-hyomin | 尚书局 | 中枢院 |
| 工部 | Developer | fullstack-sunyeon | 尚书局 | 中枢院 |
| (特) 知识官 | Knowledge | 主会话 | — | 枢密院 |
| (特) 安全官 | Security | security-juri | 尚书局 | 枢密院 |

**Live 引擎（2026-12-03 落地）**: 上表制度已实装为 `governance/sansheng-liubu/charter.json`（七层映射+风险级 L0-L4+审批链）+ `council.py`（`route` 出决策单、`check` 校验 profile 存在性/矩阵悬空引用，fail-closed）。P7 调度器 `council-check` 任务每日跑 `check`。角色仍是工作职责标签（不用 delegate_task），profile 列为未来可切换的专职载体。

## 4. Phase 1 交付物清单

- [x] 七层映射规范（本文档）
- [x] 成熟度模型与目标
- [x] 三省六部 × HEF 六角色对应表
- [ ] Phase 2 建设批次（下一阶段产出）
- [ ] 上下文组装策略（Phase 2 产出）

## 5. 边界与铁律（沿用大纲）

1. 证据为本：所有结论基于实际测试与日志
2. 分阶段验收：未通过不进入下一阶段
3. 人工审批高风险：核心配置 / 安全策略 / 生产部署须确认
4. 可逆变更：重要操作必须有回滚方案
5. 文档服务功能：不为文档而文档
