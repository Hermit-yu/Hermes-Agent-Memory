# P1 六件落地（智妍的工具箱 · 2026-12-28）

## 结论

土豆姐 P1 清单六件全部落地并实测通过：Kanban brief 九字段、记忆卫生协议、园丁例程、结果非作业报告模板、事件驱动替代轮询、6 个 profile 收敛。

## 做了什么

1. **Kanban brief 九字段**：`scripts/kanban-brief.md`（模板）+ `scripts/kanban-brief-check.py`（校验）+ `scripts/kanban-new.sh`（校验后建卡）
2. **记忆卫生协议**：`scripts/memory-hygiene.py`（同主题聚类找旧版本 / 重复，只读，人工确认后删旧不叠加）
3. **园丁例程**：`scripts/gardener.py` + 新 cron `bdd597e238ac` 周一 10:40
4. **结果非作业报告模板**：`scripts/report-template.md` + `scripts/report-lint.py`
5. **事件驱动替代轮询**：`/root/.hermes/scripts/hermes-version-check.sh`；hermes 版本检查 job `1722e4088637` 改 monitor 脚本 + 周一 10:10
6. **profile 收敛**：6 → 3（cto-zhiyan / fullstack-sunyeon / qa-hyomin）；删 architect-eunjung / security-juri / devops-boran / ablate-a/b/c；备份 `/root/backup/profiles-20261228.tar.gz`

## 验证（证据）

- `kanban-brief-check.py scripts/kanban-brief.md` → ✓ 九字段齐全，rc=0
- `kanban-brief-check.py` 喂缺字段 brief → ✗ 列出 8 个缺字段 + 空 GOAL，rc=1
- `kanban-new.sh` 喂坏 brief → 拒绝建卡，rc=1（没调 hermes）
- `memory-hygiene.py` 对真实 MEMORY/USER → ✓ 无同主题多条；合成样本 → ⚠ 1 组 2 条并标旧版
- `gardener.py` → 103 笔流水 / 25 笔失误 / 6 个复犯家族；lint WARN 63 条
- `report-lint.py reports/p0-toolbox-20261228/REPORT.md` → ✓ 通过；作业体样本 → FAIL 缺证据 + WARN 作业清单
- `hermes-version-check.sh` 实跑 → local=v1.0.8+35.g37ed0a6 / latest=v1.1.2，4.6s
- `hermes cron edit` → Monitor: hermes-version-check.sh (agent runs only on output change)
- `hermes profile list` → default / cto-zhiyan / fullstack-sunyeon / qa-hyomin
- lint：0 FAIL，63 WARN；wiki lint：LINT OK 25 pages

## 未完成 / 风险

- 园丁例程首次自动跑 2027-01-04 10:40；hermes 版本检查首次按新 schedule 跑 2027-01-04 10:10
- 三个被删 profile 的 kanban 历史卡仍显示旧 assignee 名（on disk=no），历史记录不动
- `memory-hygiene.py` 目前对现有记忆 0 命中（条目差异大），是设计如此；靠人看报告
- 备份 tar 51MB 在 /root/backup/，确认无误后可删
