# P0 四项落地报告 — 智妍的工具箱

日期：2026-12-28 ｜ 执行：智妍 ｜ 依据：土豆姐（@poteto）方法论 P0 清单

---

## 一、做了什么

| # | 项目 | 落地物 |
|---|---|---|
| 1 | 验证 CLI + 功能地图 | `scripts/control-vps`（子命令 doctor / health / lint / cron / verify / backup / recovery / all，`--json`，只读）；功能地图 = wiki 页 `entities/zhiyan-toolbox.md`「智妍的工具箱」 |
| 2 | 技能 evals | `scripts/skill-eval.py`（盲评 + 跨模型裁判：agnes 判 sensenova，候选在脱敏目录 `proj-alpha/beta` 里跑，裁判只看 A/B）；首评 `crontab-merge-ablation` |
| 3 | 验证账本 | `scripts/verify-ledger.py`（`/root/.hermes/verify-ledger.tsv`，按 repo+sha 记 verdict；新 SHA 作废旧行；`check` 返回 HEAD 有没有 verdict） |
| 4 | 每周 prune | `scripts/cron-prune.py`（只读，列每个 cron 跑了啥/产出啥/该不该杀）+ 新 Hermes cron `858e8471c0f7` 周一 10:30 |

**顺手修的一个真问题**：`hermes-vps/restore.sh` 的 pre-backup 写进 `$REPO/ops/...`，被 `recovery-check.py` 的 `$REPO/` 路径扫描判成缺失（1 项阻断）→ 改到 `/tmp`，恢复检查重新变绿。

## 二、怎么验证的（实跑）

```
$ control-vps all
== doctor ==      ✓ 依赖 5 项 / 文件 6 项 / 容器 2 项 / 仓库可读
== health ==      ✓ Hindsight 健康：1806 节点，对齐 100%，增量 4.3 小时前
== lint ==        ✓ agent-text-lint — 0 FAIL / 63 WARN
== cron ==        ✓ crontab 10 条；cron_live 0 FAIL；cron_grid 0 FAIL；crontab_writers 0 FAIL
== verify ==      ✓ 全部命中，零缺失
== backup ==      ✓ backup-20261224（3.6 天前）；hindsight-20261228.dump（0.5 天前）
结果：全绿 ✓   (rc=0)

$ control-vps recovery
  ✓ 换机就绪 — 可以换机 ✅（修 restore.sh 路径后）

$ python3 scripts/skill-eval.py --config ... 
  winner A（with-skill），A 五项全 10，B 两项 0
  （首轮暴露两个问题：max_tokens 2000 被"思考"吃光无 content → 改 8000 并自动翻倍；
    裁判 JSON 带 ``` 围栏 → 去围栏 + 正则兜底；rubric 第 5 条有歧义 → 改精确后复跑）

$ python3 scripts/verify-ledger.py check --repo /root/Hermes-Agent-Memory
  HEAD b3bd16448a09 → PASS（control-vps+skill-eval+cron-prune 实跑）

$ python3 scripts/cron-prune.py
  Hermes 12 个 + 系统 10 条；关注 2 个（产出很小：agent-text-lint weekly / hindsight 每日入库）

$ python3 .../lint_wiki.py /data/Hermes-Agent-KnowledgeBase/wiki
  LINT OK: 25 pages, no issues
```

## 三、证据

- 评测报告：`reports/skill-evals/crontab-merge-ablation-20261228-153657/report.md`
- 账本：`/root/.hermes/verify-ledger.tsv`（1 行 PASS）
- 功能地图：`/data/Hermes-Agent-KnowledgeBase/wiki/entities/zhiyan-toolbox.md`
- 提交：`b3bd164 feat(toolbox): P0 四件`

## 四、还没做 / 下一步

- 技能 evals 目前只跑了 1 个 skill（vps-crontab-ops 的消融对照）；其他核心 skill（ziyan-governance、hindsight-memory-ops）还没建 rubric。
- 验证账本目前 1 条记录；以后每次「验完一个提交」要记得 `add`。
- 每周 prune 定时任务下一次运行是 2027-01-04 10:30，届时看它给的三张清单。
- `control-vps` 还没有被任何 cron 调用（只读、手动用）；可以以后挂到每周巡检里。
