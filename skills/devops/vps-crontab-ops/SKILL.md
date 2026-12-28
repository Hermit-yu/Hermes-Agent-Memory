---
name: vps-crontab-ops
description: "VPS system crontab: merge-safe edits, lost-job forensics."
version: 1.1.0
author: 智妍
license: MIT
metadata:
  hermes:
    tags: [cron, crontab, vps, ops, incident]
    related_skills: [vps-system-hygiene, zhiyan-shouzhangben]
---

# VPS 系统 crontab 运维

管理、恢复、排查系统 crontab（`/var/spool/cron/crontabs/root`）。

## When to Use

- 新增 / 修改 / 删除系统 crontab 条目
- 排查「定时任务是不是丢了 / 什么时候停的 / 谁改的」
- 从备份恢复 crontab，或审查恢复/部署脚本里的 crontab 写入

## 铁律：绝不用 `crontab <文件>` 写 crontab

`crontab file` 是**整表替换**——文件里没有的条目全部消失，且 crond 不写日志、事后 `crontab -l` 只能看到结果、看不到发生过什么。任何恢复/安装脚本里的 `crontab "$REPO/ops/system-crontab.txt"` 都是事故源（换机恢复脚本、部署脚本最常见）。

合并式写法（唯一正确姿势）：

```bash
TMP=$(mktemp); crontab -l > "$TMP" 2>/dev/null || : > "$TMP"
cp "$TMP" "$BAK"                      # 写前备份
while IFS= read -r l; do
  [ -z "$l" ] && continue; case "$l" in \#*) continue;; esac
  grep -qxF "$l" "$TMP" 2>/dev/null || echo "$l" >> "$TMP"
done < entries.txt
crontab "$TMP"
```

自查：任何脚本里出现 `crontab <非 -l>` 的写法先当隐患查（`grep -rnE 'crontab[[:space:]]+[^l-]' ... --include='*.sh' --include='*.py'`）。仓库里已把这条做成自动检查：`scripts/agent-text-lint/lint.py` 的 `crontab_writers`（脚本写了 `crontab <file>` 却没 `crontab -l` → FAIL）和 `cron_live`（读真实 `crontab -l`，逐条断言预期任务在不在）。改检查器后 `--selftest` 必须全过；fixture 放 `fixtures/`，且扫描要带 `skip_fixtures=False` 自测才扫得到。

## 写前写后

- 写前：`crontab -l` 存一份带时间戳备份到 scratch。
- 写后：核对 `crontab -l | grep -vE '^\s*(#|$)' | wc -l` 与预期条数一致，并逐条 `grep -qxF` 验证在列。
- 装条目之前先验证它引用的脚本存在（fail-closed）：`[ -e "$script" ]` 不存在就不装，别留一条永远失败的 cron。
- `crontab -l` 在空表时返回非 0（`no crontab for root`）→ 用 `|| :` 兜底，否则 `set -e` 脚本直接退出。

## 写 crontab 的脚本必须自己验（写后自查）

写 crontab 的那一步要自己验完再退出，别指望下一个 job 来发现（教训：整表替换后 7 条丢了 7 小时，直到早上巡检才看到）。脚本里写死：

- 装完立刻 `crontab -l | grep -cvE '^\s*(#|$)'` 和装之前的条数比：**变少就回滚 `crontab <备份>` 并 exit 1**。
- `system-crontab.txt` 里每条都要在 `crontab -l` 里逐条 `grep -xF` 命中，缺一条就 exit 1。
- 自查通过才 echo 成功。

沙盒验证：用 `PATH` 放一个假 `crontab`（`-l` 读文件 / 带文件参数写文件），把 step 逻辑跑一遍，确认「原有条目保留 + 新增条目进去 + 条数没降」再上真机。

## 检查器必须读地面真相

纸面清单会和现实分叉：manifest 里写 scout 09:40 / health 10:00，真实 crontab 是 09:00 / 09:45——检查器对照 manifest 报 `0 FAIL`，可 7 条已经丢了。规则：

- 校验「任务在不在」必须 `crontab -l` 读真表，不要读 manifest / 文档里的日程表。
- manifest 里的 `system_participants` 等日程值要和真实 `crontab -l` 一致；改真表后同步改 manifest，否则冲突检查（10 分钟网格）算的是假数据。
- 真表一读，冲突会自己冒出来（看板巡检 09:00 与 scout 09:00 撞 0 分钟；health_covers 09:45 与 vaultwarden 09:50 差 5 分钟）——报给用户定，别默默改时间。

## 10 分钟网格（用户规则）

哥哥的硬要求：**所有固定时间的定时任务排成 10 分钟网格**——相邻两条正好隔 10 分钟，不许撞同一分钟。

- 只对**固定时间**任务（每日/每周/每月在某个分钟触发）排网格。`*/30` 和每小时 `:05` 这种高频任务**进不了网格**（每 30/60 分钟必落在网格点上）——别硬塞，向用户说明并单独问要不要降频。
- 09:00–11:59 窗口的网格是固定的：09:00 看板巡检 / 09:10 wiki-Lint / 09:20 独立审计 / 09:30 wiki 自我进化 / 09:40 scout_pipeline / 09:50 vaultwarden / 10:00 health_covers / 10:10 hermes 版本检查 / 10:20 agent-text-lint。区间外固定任务保持 ≥30 分钟间隔（02:00/02:30/03:00/03:30/04:00/04:30/07:00/08:00/08:30/11:20）。
- 挪系统 crontab 条目：合并式（`crontab -l` 备份 → 只改那一行 → 装 → 验证）；crontab 内容在管道里，改单行用 shell 文本替换，改普通脚本文件用 `patch` 工具。**同时把 manifest 的 `system_participants` 改成真值**，否则网格检查算的是假数据。
- 改完必须 `python3 scripts/agent-text-lint/lint.py --check cron_grid` → 0 FAIL，再打印全天固定任务的时间间隔表确认没有 <10 分钟的。
- **降频别用 `*/3`**：它会在 09:05 落在网格里。用显式小时列表跳过网格那小时，如 `5 0,3,6,12,15,18,21 * * *`。
- 用户说「其余不做任何更改」时只动点名的条目，改完逐条报告「改了什么 / 没动什么」。
- 改「目标值/阈值」类脚本常量（如 `TARGET=${TARGET:-1000}` → 3000）时先 `cp` 一份备份再 `sed -i`，改完 `bash -n` + grep 确认那一行。

## 定时任务审计（哪些在空转）

- 系统 cron：每个任务看 syslog 最后一次触发 `grep -E 'CRON.*\(root\) CMD.*<脚本名>' /var/log/syslog | tail -1`，再看它日志文件的 mtime/大小；两者都停 = 没在干活。
- Hermes cron 是另一套：`hermes cron list` 看 `Last run` + 状态（ok/error/interrupted），`~/.hermes/cron/jobs.json` 的 last_run_at/last_status；错误任务去 `~/.hermes/cron/output/<id>/` 看输出（0 字节 = 没产出）和 `~/.hermes/logs/*.log` 找原因。改 Hermes 任务日程用 `hermes cron edit <job_id> --schedule '<expr>'`（别手改 jobs.json），改完 `hermes cron list` 看 `Next run` 确认。
- 有些 Hermes 任务是 monitor-script 型（脚本输出不变就不唤醒 agent，如版本检查）——它们不每次都烧额度，审计时别按「每天跑」算成本。
- 审计结果报给用户让他定去留，不擅自删任务。
- 周度 prune 已脚本化：`scripts/cron-prune.py`（只读，输出「Hermes 任务表 + 系统 cron 表 + 关注列表」），配 Hermes cron 周一 10:30 读它后给用户三张清单（杀/降频/保留）。它查的：从未运行 / 上次失败 / 14 天无产出 / 上次产出为空 / 脚本不存在 / 产出很小。
- 读 `jobs.json` 的坑：Hermes job 的 `script` 可能是**裸文件名**（如 `hindsight-daily.sh`）→ 按 `workdir` 解析，没 workdir 默认 `/root/.hermes/scripts`；系统 cron 里 `cd /path && python scripts/x.py` → 相对路径按 `cd` 的目录解析；命令里根本没有 `.sh`/`.py` 的（如 `docker compose run`）别报「找不到脚本路径」。
- 「产出很小（<300B）」只是提醒：no_agent / monitor-script 型任务本来就输出小。

## 排查「定时任务丢了没」

1. 列当前：`crontab -l`。同时看三处别漏：`/etc/cron.d/`、`/etc/crontab`、`systemctl list-timers --all`。**Hermes 定时任务是另一套**（`~/.hermes/cron/jobs.json`），和系统 crontab 不混，别拿一套的清单去比另一套。
2. 找每个任务最后一次触发：`grep -E 'CRON.*\(root\) CMD.*<脚本名>' /var/log/syslog | tail -1`。最后触发停在哪一刻，就能判断从什么时候起没跑。
3. 精确定位「被谁重写」：`ls -la --time-style=full-iso /var/spool/cron/crontabs/root` —— mtime 精确到秒就是重写时刻。cron 守护进程不记录表内容变更，syslog 里查不到是正常的，别以为「没线索」。
4. 找写手：`grep -rnE 'crontab[[:space:]]+[^l-]' /root/.hermes/scripts /root/Hermes-Agent-Memory /opt --include='*.sh' --include='*.py'`。**当前 crontab 内容与某个脚本/文件逐条一致 = 坐实是它干的**。
5. 对比备份：用丢失前那份完整备份逐条 diff，得出丢失清单（条目 / 作用 / 最后触发 / 影响）。

**只看自己的会话和 syslog 往往查不到写手**——答案常在仓库脚本的 `crontab` 写模式里。

## 恢复

从丢失前备份取缺失条目 → 逐条校验脚本存在 → 合并式安装 → 事后逐条验证。恢复完把写手脚本改成合并式并提交，否则下次换机/重跑还会覆盖。

## 用户偏好

- 备份只留**一份**完整的（丢失前）crontab 备份；恢复过程的临时文件（pre-restore / merged / final）用完就删，别在 scratch 里堆一堆。
- 报「丢了没」要给：丢了几条、每条是干什么的、最后触发时间、丢了多久（影响）。
