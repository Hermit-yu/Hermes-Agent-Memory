# Kanban 任务 brief（九字段）

> 用法：填完这九个字段 → `python3 scripts/kanban-brief-check.py <brief.md>` 校验 → `bash scripts/kanban-new.sh <brief.md> "<标题>" --assignee <profile>`
> 缺字段 = 拒绝派活（worker 看不到你的聊天，猜不出来）。

## GOAL（目标）
一句话说清要达成什么；陌生人没看聊天也能执行。

## SCOPE（范围）
可写路径 / 禁止路径；独占的 worktree 或分支。

## CONTEXT（上下文）
文件 / PR 指针；上游报告原文贴进来（兄弟卡看不到彼此）。

## ACCEPTANCE（验收）
可检查的判据，一行一条。

## VERIFY（验证）
确切的命令，或 `control-vps` 子命令 + 已知的坑。

## TIMEBOX（时限）
到期返回部分发现并停止。

## FORBIDDEN（禁止）
不许 rebase / force-push / 越界修；单元级禁令写在这里。

## REPORT（回报）
状态、分支、head SHA、PR、verdict、跑了什么、偏差。

## STANDING（常设）
preferences 原文贴进来（每次 spawn 都要带）。
