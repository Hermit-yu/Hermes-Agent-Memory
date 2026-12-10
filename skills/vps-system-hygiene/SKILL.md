---
name: vps-system-hygiene
description: "Clean VPS junk/orphan files. Find generator before deleting."
version: 1.0.0
author: 朴智妍 / Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hygiene, vps, cleanup, ops, root-cause]
    related_skills: [software-development/engineering-framework, software-development/vps-security-audit, personal/ziyan-governance]
---

# VPS 系统卫生：垃圾文件根因清理

## Overview

清理 VPS 上的垃圾/残留文件的正确流程。核心纪律：**删除前先找生成源**。

最常见浪费：直接 `rm` 一堆看着像垃圾的文件，过几天它们又冒出来——因为真正生成它的进程/cron 还在跑。删除没有根因确认 = 只清了表面，等于没做。

适用于：`/root` 根散落垃圾、莫名命名文件、孤儿 pid/lock 文件、旧项目搬家遗留路径残留、磁盘被占满排查。

## When to Use

- 用户要求"清理垃圾 / 清残留 / 磁盘满 / 这些文件哪来的"
- 自己发现某目录（尤其 `/root`、`/tmp`、`/opt`、`/data`）散落不明文件
- 搬家/迁移后清理旧路径残留

## Procedure

### Step 1 — 盘点 + 假设分类

列出可疑文件，按"名字/内容/时间"初步归类：

```bash
find /root -maxdepth 1 -type f ! -name '.*' | sort        # 根目录非隐藏文件
ls -la --time-style=full-iso <可疑文件>                    # 看精确 mtime
cat <可疑文件>                                             # 内容常暴露生成者（旧路径/日志行）
```

分类：
- **化石残留**：内容指向**旧路径**（项目已搬家）→ 生成 bug 大概率已修，旧文件安全删。
- **活跃孤儿**：0 字节 pid/lock/空名，或名字像 `9`、`pid,etimes,cmd` 这类 → 必须确认生成进程是否还活着。
- **在用文件**：证书 .pem、生产 dump、配置 → **不动**，除非确认废弃。

### Step 2 — 定位生成源（删除前的关键步）

对每个可疑文件，回答"谁生成它"。从名字/内容推断关键词，全盘搜：

```bash
# 按文件名搜引用
grep -rn '<文件名>' /root/agent.sh /data/*/scripts/ /opt/*/scripts/ /etc/cron* /var/spool/cron/ /etc/systemd/system/ 2>/dev/null
# 按可疑重定向模式搜（如 >9 / exec N> / 时间戳命名）
grep -rnE '>>?\s*<关键词>\s*$' <脚本目录>
```

**判定规则**：
- cron 是否触发 → `crontab -l` + `ls /etc/cron.d/` + `systemctl list-timers --all`
- 时间戳吻合 → `journalctl --since "<文件mtime>"` / `grep '<mtime>' /var/log/syslog`，查那个时间点谁在跑
- 内容含旧路径 → 对比现行脚本 `grep '<VAR>=' <脚本>`，确认变量已改对 = 旧 bug 已修

**铁律**：只删「生成源已消亡」的文件。生成源还活着（进程在跑 / cron 未停 / 脚本仍指向它）→ 先修生成源，或明确告知用户"删了会复发"，不能静默删。

### Step 3 — 留档快照 → 删除 → 验证

```bash
# 留档（万一误删可恢复）
ls -la --time-style=full-iso <待删文件...> | tee <scratch>/cleanup-snapshot-$(date +%Y%m%d).txt
# 删除
rm -v <待删文件...>
# 验证
for f in <待删文件...>; do [ -e "$f" ] && echo "❌ 仍存在 $f" || echo "✓ 已删 $f"; done
```

留档用 `-v` 和 snapshot 双保险；删除后立刻验证，并向用户报"已删清单 + 根因 + 是否会复发"。

## Pitfalls

1. **删除前不查生成源。** 生成源还活着的文件删了会复发，等于没清；先 grep 引用 + 对时间戳，确认源消亡再删。
2. **凭文件名看着像垃圾就删。** 0 字节空文件、时间戳名、单字符名也可能是某个在跑进程的 lock/pid；删前必答"谁写它"。
3. **漏掉时间戳吻合线索。** 文件精确 mtime 对上某个 timer/cron 触发时刻（即使差几十秒，注意 ExecStart 后处理才产生文件），就是最直接的生成源证据；journalctl/syslog 都没记录≠不存在，可能是脚本内部产生。
4. **把在用文件当垃圾误删。** 证书、生产 dump、未确认废弃的配置一律先问用户，不进"安全删"清单。
5. **不留档就删。** 批量删除前 `ls -la` 落一份 snapshot 到 scratch，误删可救。
6. **只报"已删"不报根因。** 用户要知道"会不会再冒出来"——交付必须含已删清单 + 每类根因 + 复发判定。

## Delivery

清理类交付含三件：**已删清单**（路径）· **根因**（谁生成/为何是垃圾）· **复发判定**（已消亡 / 仍活跃需另修）。最后一段收暖，清理完给用户干净感。
