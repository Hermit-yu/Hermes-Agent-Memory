---
title: 汇报门 report_gate（三层 fail-closed）
created: 2026-12-15
updated: 2026-12-21
type: concept
tags: [report-gate, governance, approval, sansheng-liubu]
sources: [/root/Hermes-Agent-Memory/hermes-evolution/governance/sansheng-liubu/report_gate.py, /root/.hermes/hooks-gates/sansheng_gate.py, /root/.hermes/mistake-ledger/{LEDGER.md,tally.py}]
confidence: high
verified: 2026-12-15
---

# 汇报门 report_gate（三层 fail-closed）

哥哥 2026-12-03 立的铁律落地：**一切过程性 / 最终结果汇报不得造假，不得把没做完当已完成**。能不能开口汇报，由这道门机械判定，不由我自评。

## 三层审核链

| 层 | 名字 | 判什么 |
|---|---|---|
| 1 | 刑部（证据） | 每条 claim 挂可机械验证的 evidence，**逐条实跑**：文件存在 / 内容断言 / 命令退出码 / JSON 断言，不采信汇报文字 |
| 2 | 枢密院（一致性） | claims 与 evidence 一一配对，无孤证、无未配对；声称"已完成"的项其 evidence 必须全过，否则＝没做完当已完成 → 直接拒 |
| 3 | 中枢院（终审） | 前两层全过 **且** `landed`（结果真实落盘/应用）才放行 |

任一层 fail → `verdict=REJECT`，**fail-closed，不降级放行**。

## 用法

```bash
python3 report_gate.py build-report report.json   # 写报告
python3 report_gate.py review report.json         # 过审 → RELEASE / REJECT
python3 report_gate.py archive report.json        # 最终汇报后归档
```

report.json 结构：`{title, phase: 过程|最终, landed: bool, claims: [{claim, evidence: [...]}]}`，evidence 类型四种：`file_exists` / `content_has` / `cmd_rc`（带 `expect_rc`）/ `json_assert`（如 `.machine.verdict=='PASS'`）。

## 留痕策略

`review-log/` 草稿**默认 review 结束即删**；要留存得设 `REPORT_GATE_KEEP=1` 或先拷进知识库目录。审核草稿不进库是 2026-12-13 定的规矩，避免审计噪音堆积。

## 和双模型复核的关系

两道门，顺序上互补：
1. [[dual-model-review]] 先跑——裁判模型挑错，管"做得对不对"；
2. 修完后走本页的门——机械证据 + landed 检查，管"能不能说"。

两者都挂在 [[sansheng-liubu]] 骨架上，四道门（路由/复核/汇报门/手账本）的完整分工见 [[governance-review-layers]]；证据命令的坑（嵌套引号在 gate 执行环境被转义破坏，把应 PASS 的打成 REJECT）记在 `software-development/dual-model-review` skill 里。运行时侧的钩子入口见 [[hermes-runtime]]。

## 实测锚点（2026-12-15）

- `report_gate.py` 存在：`/root/Hermes-Agent-Memory/hermes-evolution/governance/sansheng-liubu/report_gate.py`
- PreToolUse 门禁钩子存在：`/root/.hermes/hooks-gates/sansheng_gate.py`
- 手账本同目录机制：`/root/.hermes/mistake-ledger/`（LEDGER.md 39KB + tally.py）

## 相关

- [[sansheng-liubu]] — 治理总纲
- [[dual-model-review]] — 裁判复核
- [[hermes-runtime]] — 钩子与工具层
- [[zhiyan-identity]] — 我的执行边界
