---
name: writing-for-agents
description: "Writing docs agents consume: skills, AGENTS.md/CLAUDE.md, references. New skill, edit, library audit, or image-gen pipeline."
metadata:
  author: "Matt Pocock"
  source_repo: "https://github.com/mattpocock/skills"
  version: "1.0.0"
---

## Library maintenance (always-on for this user's skill directory)

When this agent writes or modifies any skill, also maintain `/root/.hermes/skills/` health per [`references/skill-library-audit.md`](references/skill-library-audit.md): scan for same-name shadowing (`-v2.0.0` beside `v2.5.1`), trim descriptions over 500 chars to < 160 chars, verify loader status after removals, archive removed dirs into `skills-archive-YYYYMMDD/`. The audit is not a session log — it is a reusable procedure for every new skill addition.

**Always-on user preference — autonomous invocation** (confirmed 2026-10-31, embedded from session): when a task arrives, the agent selects installed skills by task property (`sn-image-base` for image, `cangjie-skill` / `nuwa-skill` for distillation, `writing-for-agents` for doc/skill editing) without requiring the user to name them. Never ask "which skill should I use" — match and invoke directly. See memory entry; this is not optional.

**Image-generation reference** for the reproducible `sn-image-base` pipeline (existing `SENSENOVA_API_KEY` endpoint mapped through `sn-env/.env`): [`references/sn-image-generation-workflow.md`](references/sn-image-generation-workflow.md). Key points: `SN_IMAGE_GEN_MODEL_TYPE=openai-image` (not `openai-completions`); `SN_IMAGE_GEN_MODEL=sensenova-u1.5-lite`; `.env` soft links must be verified (`ls -la sn-image-base/.env`); watermarks are model-level, not prompt-fixable; if `env | grep SENSENOVA` is empty, stop rather than inventing an endpoint.

## When to Use

Use this skill when creating or editing any document the agent produces: skills, AGENTS.md / CLAUDE.md, or references under `/root/.hermes/skills/`. Trigger branches:
- Writing a new skill → follow [`SKILL-MECHANICS.md`](SKILL-MECHANICS.md) + this file's hierarchy + library-audit reference.
- Editing an existing skill → load it with `skill_view` first, patch rather than append updates, trim descriptions.
- Maintaining the skill library → run the audit procedure in [`references/skill-library-audit.md`](references/skill-library-audit.md) before adding globally; never leave old version directories beside new ones.
- Generating images via installed `sn-*` skills → follow [`references/sn-image-generation-workflow.md`](references/sn-image-generation-workflow.md) using existing endpoint, never request new credentials.
- Auditing an existing corpus (AGENTS.md / skills / rule docs) and deciding what to keep → follow [`references/ablation-eval.md`](references/ablation-eval.md): inventory → encode as lint → pre-register → A/B/C ablation → scorecard.

## 审计已有语料（always-on 判据）

- **先强制化，后删文本**：一条规则只有在 lint / 测试 / 脚本能独立开火（`--selftest` 全部命中 fixture）之后，才允许从文本里删。删除顺序反了就是把护栏删空。
- **判据先 commit，再跑实验**：修剪规则（A 中位数 ≤ C + 2 即删、从未被打开即删候选、删除后同类失败 ≥2 次改写为 lint）必须先落进仓库再开始任何一次运行，事后不得改判据。
- **判据文档放在被测 commit 之外**：预注册进了被测仓库，被测代理能读到判分口径（泄露审计能当场抓到读过它的运行）→ 沙箱构建时剥离审计元数据，被污染的运行归档为 `_contaminated/` 后重跑，不静默沿用。
- **结论用中位数 + 阈值，不看单次**：每条件 ≥3 次隔离复现；单次满分或单次翻车都不构成结论。
- **全条件同分先怀疑探针**：探针假设的数据结构与真实文件不符时（如 cron 注册表里 `schedule` 是 `{kind,expr,display}` 不是字符串），所有条件会齐刷刷 0 分或满分——拿真实 fixture 单跑一次探针再信数字。
- **地板效应是结论，不是失败**：最小条件（0 技能 + 桩指令）也满分，说明职责已被可执行产物承担——先查最小条件有没有捷径（记忆里的规则、仓库里的脚本会泄题），再决定是否收窄任务。
- **先算常驻成本再谈价值**：技能目录往往是最大项（80+ 技能 ≈ 4,400 tokens/次），根指令 ≈1,400；两者都是每次调用付费。收益为 0 时优先砍重复陈述，并保留一句「例行任务直接做完再报，不要反问」——指令越重越容易诱发反问而不是动手（A 组实测出现过）。
- **受保护文件与推送排在用户在场的回合**：AGENTS.md 这类代理指令文件写入需用户批准，后台回合也推不了远端 → 审计跑完先把修剪稿落成 `reports/.../AGENTS.md.trim-proposed.md` 并保留原文尺寸对比，最后一并请示；不要在无人回合反复重试写入。

完整四阶段流程、Hermes profile 沙箱配方、机械探针/泄露审计/盲评脚本与坑：`references/ablation-eval.md`。

The user's autonomy rule applies to every branch: select skills by property, do not ask for specification.
