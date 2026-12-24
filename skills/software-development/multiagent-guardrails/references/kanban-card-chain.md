看板派卡操作链：把一张卡从建卡到交付跑通的命令序列与坑。适用于 hermes kanban 驱动的多智能体协作。

## 建卡到交付的标准链

1. **建卡**：`hermes kanban create "标题" --body-file /tmp/card.md --workspace "dir:/opt/<Project>" --parent <parent_id> --assignee <profile_name> --max-runtime Xm --max-retries N --json`
   - body 先 `cat > /tmp/card.md << 'EOF'` 写任务包（目标/改哪些文件/硬约束/诚实原则），再 create，别用超长 --description。
   - `--workspace` 固定写 `"dir:/opt/<Project>"`，让 worker 落到正确项目目录。
   - `--assignee` 填 profile 名（如 fullstack-sunyeon），不是卡 ID、不是人名。
2. **拿卡 ID（易踩坑）**：`hermes kanban create` 的 stdout **不一定回显新卡的 `t_<id>`**。建完立刻 `hermes kanban list | grep -oE "t_[a-f0-9]+.*<标题关键词>" | grep -oE "t_[a-f0-9]+"` 取真实 ID。别假设返回里有 ID，也别用变量名占位符当 ID 传给 `--parent`。
3. **串依赖**：子卡 `--parent <parent_id>` 建依赖链（父完成才解锁子）。父卡完成后子卡可能仍显示 blocked，需显式 `hermes kanban unblock <child_id> --reason "..."` 解锁，依赖不会总自动级联。
4. **worker 卡死接管**：同一张卡 gave_up ≥2 次或 unblock 重派仍卡在同一阶段 → `hermes kanban reclaim <id> --reason "CTO直接实现"` 停掉 worker，主控自己实现，再 `hermes kanban complete <id> --result "CTO代收尾:..."` 标注。详见 SKILL.md 卡死失败模式。
5. **完成收尾**：`hermes kanban complete <id> --result "..."`。若报 "a live worker is running it"，先 `reclaim` 释放再 complete；确实要强制关闭用 `complete --force`。

## 硬约束
- 密码/凭据明文永不写进卡 body（卡会持久化）；出现即 `[REDACTED]`。
- 派卡前把最难的技术锚点（正确入口/调用形式/返回结构）逐字烤进 body 或 spec——worker 被限流打断最大的隐性损失是重新摸索正确入口。
- 卡 body 写清"诚实原则"：缺真实数据源时诚实降级标注，不伪造。

## 信号识别
看 `/root/.hermes/kanban/logs/<card_id>.log`：反复 `Interrupted during API call` / `timed_out elapsed`、worker 在探索阶段原地打转 = 持续限流，切"走 2"形态（保留卡作记录+验收标准，主控接管）而非死磕 unblock-retry。
