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

## 空间盘点顺序（bulk reclaim 场景）

磁盘告警或用户要"释放空间"时，按这个顺序扫，别一上来就 find 全盘：

1. `df -h / /data` — 先看是哪块盘满。有第二块盘时（本机 /data 常年几十 G 空闲）大文件优先考虑**迁移**而不是删。
2. `du -xh --max-depth=1 / | sort -rh | head -12`，再对最大的 2-3 个目录往下钻一层。`-x` 必须加，否则把别的挂载点算进来。
3. `docker system df` + `du -sh /var/lib/containerd` — 镜像 / 构建缓存 / 悬空卷是最大的可回收单项之一。
4. `journalctl --disk-usage` + `du -ah /var/log | sort -rh | head` — 日志类。
5. `find / -xdev -type f -size +100M | xargs -r du -h | sort -rh | head -15` — 揪单文件巨无霸（访问日志、监控 DB、旧 dump、swapfile）。
6. `ls -ld /root/.hermes/tools/*/` — 并存的新旧版本运行时目录。

分类三档再动手：**A 可再生/源已消亡**（包管理器缓存、旧版本运行时、已拆项目备份、无轮转日志）→ 留档后直接清；**B 有残留价值**（迁移前 dump、上一版备份、旧浏览器）→ 列出来让用户拍板；**C 绝不动**（swapfile、数据库数据目录、活跃 docker 卷、被进程 argv 引用的运行时）。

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

### Step 2b — 确认"有没有进程在用"（别信 grep）

`ps -eo args | grep '<名字>'` 会把 **grep 自己的命令行**算进结果，给出"有进程在用"的假阳性；`pkill -f '<模式>'` 更危险，模式匹配到自身 argv，会杀掉执行它的那个 shell（终端返回 `exit_code -15`，表现为"命令莫名被杀"）。两者都不能用来下结论。

可靠的两种写法：

```bash
# 1) 有没有进程打开该目录里的文件
lsof +D <目录> 2>/dev/null

# 2) 遍历 /proc，排除自身 PID
for p in /proc/[0-9]*; do
  pid=${p#/proc/}; [ "$pid" = "$$" ] && continue
  tr '\0' ' ' < $p/cmdline 2>/dev/null | grep -q '<关键字>' && echo "PID $pid: $(tr '\0' ' ' < $p/cmdline | cut -c1-100)"
done
```

要按名字杀进程，先用上面拿到 PID 再 `kill <PID>`，不要用 `pkill -f`。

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
7. **"旧版本"目录可能仍是在跑服务的唯一运行时。** 升级会并存新旧版本目录，看着旧的那个可能被 systemd unit / 启动脚本 / compose 文件**写死绝对路径**引用。判据是"进程 argv 命中 + 配置里能 grep 到该路径"，不是目录时间戳；argv 那一关必须用 Step 2b 的 `/proc` 遍历或 `lsof`，`ps | grep` 会自匹配给假阳性（本机 `node-26.7.0` 就是 sub-store 的唯一运行时，删了 sub/subs 站立刻挂）。两关都过才删。
8. **无轮转的日志是最大的持续增长源。** 先 `truncate -s 0`（保留 inode，写它的进程不受影响），再补 `/etc/logrotate.d/` 配置根治。反过来先 `rm` 正在被写入的日志不释放空间（fd 还开着），要重启进程才回收。
9. **journald 没设 `SystemMaxUse` 就是无限长。** 无上限配置下 `--vacuum-size` 可能 freed 0B，看着像没生效；先在 `/etc/systemd/journald.conf` 写 `SystemMaxUse=200M` 再 `systemctl restart systemd-journald`，用 `journalctl --disk-usage` 复核。
10. **已拆项目的备份常躺在 `/var/backups/<项目名>/`，不止 `/opt`。** 拆服务时把 `/var/backups` 一起扫（本机拆除面板半年后还留着 1.9G 的 `ocp-panel`/`ocp-agent`）。判死标准同主流程：无 unit、无容器、无 cron、无 /opt 目录。
11. **包管理器缓存是低风险高收益项。** `~/.hermes/cache/uv`、`~/.hermes/cache/pnpm`、`~/.npm`、`~/go/pkg/mod` 删了只会在下次构建时重新下载，不影响已装好的运行时。清理后要明说"需要时自动重下"，别让用户以为功能被删了。但 pnpm 的**内容寻址 store**（如 `~/.local/share/pnpm`）不是缓存：已装项目的 node_modules 靠硬链指进它，`rm -rf` 会把这些项目直接断链。只跑 `pnpm store prune`（剪掉没被任何项目引用的包）再删，别整目录 rm。
12. **清完立刻回归全部在线服务，不是只看磁盘。** 容器数/健康状态、每个域名状态码、关键 systemd unit 逐个复验；清理过程中动过 journald 这类系统服务的，还要在它重启后再验一遍。
13. **当前工作目录被自己删掉，会让后续命令静默失败。** 在 `cd /tmp/x` 里递归删掉 `/tmp/x` 之后，下一条命令的 `getcwd()` 失败（rsync/cp 报 `No such file or directory`，看着像权限问题）。删临时目录前先 `cd` 到稳定目录（`/root`），或删完立刻 `cd` 回来。同类：清 agent 自己的缓存时别把它的**活临时目录**（如 `~/.hermes/cache/scratch`，常就是当前 shell 的 TMPDIR）一并 `rm -rf`——清完立刻 `mkdir -p` 建回来，否则本 shell 及后续 hermes 调用的 mktemp/临时文件全报 `No such file or directory`。
14. **递归清临时解压目录时，只删解压出来的那份副本。** 用户上传的源文件在 `~/.hermes/cache/documents/` 下，不要连带清掉；解压副本才放 `/tmp`。
15. **`/var/lib/docker` 与 `/var/lib/containerd` 常常是同一份数据的两处统计。** `docker info` 显示 `driver-type: io.containerd.snapshotter.v1` 时，镜像层实际存在 containerd 下，两个 `du` 相加会把占用报成两倍（本机显示 7.7G + 13G，实际只有 13G）。判断：`docker info | grep -E 'Docker Root Dir|driver-type'`；回收量用 `docker system df` 复核，不要拿两个 `du` 之和当目标。
16. **跨分区清理要分分区报数，`df -h /` 不反映 `/data` 的释放。** 删掉 `/data` 下 1.1G 后根分区只多了 1G，因为那是另一块盘。盘点时第 1 步 `df -h / /data` 就是为此；交付时按分区分别列前后对比，否则用户会觉得「清了个寂寞」。
17. **docker 构建缓存和镜像分开算，`docker builder prune -af` 是零风险项。** `docker system df` 的 Build Cache 行常有一两 G，只影响下次重新构建，不进 A 档直接清就行；但**镜像**（含悬空层）别动——`docker system df` 的 RECLAIMABLE 只代表没被容器引用，不代表不是回滚锚点（如旧 php 镜像）。另：升级前自动生成的 `~/.hermes/state-snapshots/<ts>-pre-update` 是回滚锚点，归 **B 档**要用户拍板，不要当缓存删。

## Delivery

清理类交付含三件：**已删清单**（路径 + 每项大小）· **根因**（谁生成/为何是垃圾）· **复发判定**（已消亡 / 仍活跃需另修）。B 档（需拍板）单独列表并给出建议，别混进"已删"里。最后一段收暖，清理完给用户干净感。
