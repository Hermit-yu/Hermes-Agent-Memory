# Bash 模块化脚本：带 fixture 注入、shellcheck 门禁、sysctl 安全

适用于：纯 Bash 工程（无 Python/awk 核心）、可覆盖的 `/proc`/`/sys` 数据源、独立 `sysctl.d` 配置、默认只读、需回滚。

## 规则（每次执行这个类任务都适用）

- **语法 + 风格门禁在每个模块写完后立即执行，不在最后**：`bash -n file.sh`（语法）+ `shellcheck -S error file.sh`（错误级必须清零）。修完后重跑，不等全部写完再批量检查（WHY：后期修复成本随文件数线性增长，本次 `netdetect.sh` 的数组引用缺花括号在 6 个文件中同时存在，批量修耗时远高于逐个写后立即过）。
- **全局 `set -e` 禁止**：只用 `set -u`。检测失败（缺命令、不可达目标、不可读 `/sys`）必须降级而非退出脚本（WHY：TCP 参数检测在容器/受限环境中常缺 `ss` 数据，若 `set -e` 会直接终止，无法生成报告）。
- **数据源注入通过环境变量，不改脚本本身**：`TWO_BASE_PROC=/path/to/fixture`、`TWO_BASE_SYS=/path/to/fixture`。脚本内部只读 `${TWO_BASE_PROC:-/proc}` 和 `${TWO_BASE_SYS:-/sys}`（为什么：测试 10 轮时直接替换 `/proc` 会污染真实系统读数，环境注入保证测试可复现且不污染真实状态）。
- **数组引用必须带花括号**：`${ARRAY[key]}` 而非 `$ARRAY[key]`，避免 `shellcheck SC1087` 错误（WHY：`bash -n` 不报，但运行时在 `set -u` 下访问未定义键会直接 `unbound variable` 退出，已在 `report.sh` 的 `CFG` 访问中验证）。
- **sysctl / 配置修改的安全顺序（不可调换顺序）**：备份当前原值（独立文件）→ 写独立配置文件（如 `sysctl.d/90-xxx.conf`，带管理标识 `MARKER`/`MARKER_END`）→ 语法检查 → `sysctl -p` 只加载该文件（不 `sysctl --system`，避免碰其他配置）→ 逐项验证（内核实际值 vs 推荐值）→ 失败则自动回滚（写回备份值 + 删自己文件）。
- **回滚只删自己生成的文件，不删用户原配置**：`rm -f /etc/sysctl.d/90-xxx.conf` 是安全的，删 `/etc/sysctl.conf` 是危险的（WHY：本次任务书明确要求，本次实现也验证了回滚后 `sysctl` 值恢复到备份值）。
- **产物目录固定为 `/opt/<TaskName>`**（用户本次要求），脚本内路径不要写死 `/root/` 或相对路径，而是通过 `SCRIPT_DIR` 推导（WHY：脚本从 `/opt/` 执行与从项目目录执行时行为一致，已验证 `tcp-window-optimizer.sh` 在两种上下文下均正常）。
- **发行版无关，别硬套**：面向"所有 Linux 发行版通用"的脚本，探测层（包管理器/防火墙/内核能力/工具可用性）必须在**远端机器上现场判定**再给对应命令，不在本地假设。包管理器按 `for pm in apt dnf yum zypper apk pacman; do command -v "$pm" && break; done` 识别后给装法；防火墙按 `ufw/firewalld/nftables/iptables` 顺序探测活跃后端再自适应放行/撤除；内核 CC 查 `/proc/net/available_congestion_control` + 现值（**别**用 `lsmod | grep tcp_bbr`——新内核 BBR 内置、非模块，lsmod 查不到会误报缺失）（WHY：本例服务端是 Debian13 内核 7.1，`available_congestion_control` 在部分内核读空但现值=CC 才可靠，两条 OR 判定）。写 `sysctl.d`/systemd/logrotate 前探测发行版+root，缺 root 只降级"只能只读探测"，不硬跑。
- **报告文件名不要写死 `/report-...` 到根目录**：必须用配置根目录（`TWO_ROOT` 或项目 `config/reports/`）计算（WHY：第一次实现直接写 `/report-...` 导致报告散落在系统根目录，测试脚本无法找到，修复后改为 `$TWO_ROOT/reports/`）。
- **计算过程可追溯**：每个计算步骤（BDP 公式、内存预算、降级判定、缓冲区上限计算）必须在报告中逐条输出，不只给最终数字（WHY：任务书 §6 要求，且后续用户可根据 `BDP > 内存可分配` 的明确标记判断是否需要手动调高带宽或降档）。
- **未测得数据必须标注可信度和保守默认**：`rtt_trust=low/unmeasured`、`bandwidth_source=保守默认值`。不虚构优化百分比（任务书 §1 要求，本次实现也未在报告中写任何百分比提升，只有"改善方向"的文字描述）。
- **测试必须覆盖多场景，不只成功路径**：小内存（≤512MB）、高内存、高带宽显式指定、无 `cpuinfo`、无 `meminfo`、无 `sysctl`。每轮测试必须验证报告生成、内容含计算过程和推荐参数（WHY：本次 10 轮测试从 0 通过修到 10 通过，核心修复是报告路径和 `CFG` 数组安全访问，不修不会通过任何一轮）。

## 具体命令模板（复制可用）

```bash
# 语法 + 错误级检查（每模块写完立刻执行）
bash -n src/lib/<module>.sh && shellcheck -S error src/lib/<module>.sh

# 测试注入（不污染真实 /proc）
export TWO_BASE_PROC=tests/fixtures/proc
export TWO_BASE_SYS=tests/fixtures/sys
export TWO_LIB_DIR=/opt/TCP\ Window\ Optimizer/src/lib
./tcp-window-optimizer.sh --detect

# 应用（必须 root + 确认，已备份在 config/backup/）
sudo ./tcp-window-optimizer.sh --apply

# 回滚（只删自己 conf，不碰用户配置）
sudo ./tcp-window-optimizer.sh --rollback
```

## 常见坑与修复（已在本次任务中实际发生并修复）

1. `local rmin="$4096"`（字符串而非数字）→ 改为 `local rmin=4096`（WHY：后续 `(( rmin < ... ))` 在 `set -u` 下若 `rmin` 是字符串会出错）。
2. `cp` 或 `mkdir` 在无写入权限的目录执行时不退出（因为无 `set -e`），但必须用 `||` 捕获并 `two_log_if WARN` 记录（WHY：容器中可能无 `/etc/sysctl.d` 写入权限，应用前需检查 `root`，已在 `apply.sh` 的 `preflight` 中验证）。
3. `net.ipv4.tcp_rmem` 当前值读取包含制表符（`4096\t131072\t6291456`），比较时必须先标准化空白（`tr -d ' '` 或 `gsub`），否则 `[[ "$cur" != "$rec" ]]` 永远判为变化（WHY：本次报告生成中已处理，比较逻辑在 `two_apply_verify` 中已考虑）。
4. `ss -ti` 解析 `rtt:` 值时取到包含冒号的字符串（如 `wscale:10,7ms`），必须用 `gsub(/[^0-9.]/, ...)` 提取纯数字（已修在 `netdetect.sh`）。
5. 测试脚本中 `grep -oE` 提取 `BDP` 数值后 `(( $bdp > 0 ))` 在 `set -uo pipefail` 下若 `bdp` 为空字符串会直接退出——必须先 `bdp="${bdp:-0}"` 再比较（已修在 `tests/run_tests.sh`）。

6. **主入口必须加 `two_load_libs` 硬校验**（本次修复验证）：若用户只拷主脚本而未带 `src/lib/`，9 个 `source` 静默失败，运行时满屏 `command not found`。修：主脚本载入前检查每个模块文件存在（`two_load_libs`），缺任何一个立即报错并打印修复指引（要求带完整目录或设置 `TWO_LIB_DIR`），退出码 2，不蒙混继续执行。

7. **主动测速 `curl` 默认开启但受限**（本次 `netdetect.sh` 验证）：默认下载 ≤20MB、限时 30s、`-o /dev/null` 不落盘、失败不阻断检测。可通过 `--no-speedtest` / `TWO_DISABLE_SPEEDTEST=1` 关闭，`--speedtest-url <URL>` / `--speedtest-mb <N>` 控制。测速成功时 `bandwidth_source=主动网速测试`、速率由 `bytes*8/1000000/s` 计算（原 `/1000` 错误修正）；失败时退回保守默认并在报告标 `参考带宽=主动测速.../测试数据不足`。

8. **BDP 引擎的空变量绑定**（本次 `bdp.sh` 验证修复）：`local bw=""` 或 `local rtt=""` 会让 `two_is_uint` 失败、计算退回默认值（100Mbps / 100ms），而不是真实测得值。修：`local bw="${NET[bandwidth_mbps]:-0}"`、`local rtt="${NET[rtt_ms]:-100}"`，确保引擎读取已填充的检测数组而不是空字符串。

9. **条件判断缺默认值**（本次 `bdp.sh` 修复）：`[[ "" == "yes" ]]` 永远假，导致降档判定永不触发。修：`[[ "${REC[downgraded]:-}" == "yes" ]]`，对所有可能为空的关联数组访问均加 `${...:-}` 保护（`set -u` 下必做）。

10. **`ss -ti` RTT 提取修正**（本次 `netdetect.sh` 修复）：`ss -ti` 输出为 `rtt min/avg/max/mdev = X/Y/Z` 形式，提取应找含 `rtt:` 的字段、按 `/` 分割取第一段；旧 `awk -F'/' '{print $1}'` 在多字段行中取到错误值。修后用逐字段 `split` 提取并校验为数字范围，避免取到 `wscale` 等无关数值。
11. **远端脚本里的文件名/字符串拼接必须带花括号隔离变量边界**：`bigfile-$MBm.bin` 会被 shell 解析成变量 `MBm`（未定义），`set -u` 下直接 `unbound variable`。正确写 `bigfile-${MB}m.bin`（WHY：变量名贪婪吃到第一个非字母数字，`$MBm` = 变量 `MBm` 而非 `$MB`+`m`）。凡"变量紧跟普通字符"的拼接一律 `${VAR}` 隔离，生成远端 heredoc 前先本地 `bash -n` 干跑。
12. **`bash -s` 远端 heredoc 里别再用 `while read` 读备份**：`bash -s <<H` 时 heredoc 本身就是 stdin，被逐行消耗；其内 `while IFS= read -r ...; do ... done` 的 stdin 也是同一个已耗尽的流，循环体一次都不执行（静默"回滚了 0 项"）。改为**本地**逐行读备份文件、每行单独一次 `ssh "sysctl -w ..."`（WHY：`bash -s` 的 stdin 被 heredoc 占用，无第二个数据源可 read）。回滚/批量远端写都适用。
13. **远端多值键（`ip_local_port_range`/`tcp_rmem` 等）比较前先标准化空白**：`sysctl -n` 输出多值键含空格或制表符（`10000\t65535`），本地目标串与远端值都要 `tr -d ' \t'` 归一后再 `[[ -eq ]]`，否则永远判"不一致"（与坑 3 同族，多值键是高频复现点）。远端读不到的键（内核已移除）单独降级标注，不误触发全量回滚。

14. **跨模块加同名函数前先 grep 全部已加载模块**：`source` 多个 `src/lib/*.sh` 时，后加载模块里的同名函数**静默覆盖**先加载的（bash 无告警），你以为调的是 A 模块的实现、实际跑的是 B 模块的。新增/搬迁函数前 `grep -rn 'func_name()' src/lib/` 确认唯一；同一功能只在一个模块定义，其他模块只调用（WHY：`autotune.sh` 里又写了一份 `h2n_bench`，`autotune` 后 source 导致 `bench.sh` 版被吃掉，行为错乱且无任何报错）。

15. **循环里复用会写共享全局的 helper 前先快照**：一个函数（如 bench）若把结果写进 `H2N_AFTER_SINGLE` 等共享变量，闭环里调两次（基准 + 重测）会让第二次盖掉第一次。在第二次调用**前**把第一次结果存进专用局部变量（`BASE_SINGLE=$AFTER_SINGLE`），评价时读专用变量（WHY：基准值在重测后被覆盖成空，报告"基准=未测"，只能靠快照隔离两次的结果）。

16. **改 heredoc 引号前先在本地干跑验证本地/远端展开边界**：远端脚本从 `<<'EOF'`（本地不展开）改成 `<<EOF`（本地展开注入变量）后，所有本该在远端跑的 `$(sysctl...)`/`$var` 都在本地执行机展开了。改完用桩函数（拦截远程调用、把「实际发给远端的脚本」原样打印）核对：远端意图的 `$(...)` 必须写成 `\$(...)`、`$var` 写成 `\$var`，只有注入值保持无转义（WHY：无引号 heredoc 在解析期本地展开，会偷偷在本地跑掉本应远端执行的命令，写错主机还难察觉）。

## 本次任务新增（TCP Window Optimizer 实测验证过）

- **速度测试默认纳入推荐计算**：`netdetect.sh` 中 `two_net_speedtest()` 默认开启（≤20MB / 30s / `curl -o /dev/null` / 不落盘），失败不阻断检测，成功后 `NET[bandwidth_mbps]` 由测速值填充，计算说明中直接写 `带宽=18.8Mbps(来源:主动网速测试)` 而非保守默认 100Mbps；可关 `--no-speedtest` / `TWO_DISABLE_SPEEDTEST=1`，可改目标/大小 `--speedtest-url` / `--speedtest-mb`。
- **延迟参数纳入计算**：`NET[rtt_ms]` 由 `ping` 多目标或 `ss -ti` 读取，计算说明中直接写 `延迟=0.8ms(可信度:medium)`，BDP 公式同步使用真实 `rtt` 而非固定 100ms；`rtt_trust` 低/未测时明显降级标注。
- **用户信息提示大白话化（用户明确要求）**：脚本所有用户可见信息（网络检测、推荐计算、错误提示、应用差异）必须直接写实际测得值，不用 `TCP_NET: bw=%s` 这类机器格式字符串；错误提示也只说“缺少引擎模块（名字）”，不暴露 `$LIB_DIR/$m.sh` 路径变量。输出格式改为：`网络检测: 带宽=...Mbps 延迟=...ms ...` 和 `推荐计算: 实测带宽=... 实测延迟=... BDP=... 字节`。
- **测速速率计算修正**：`bytes*8/1000000/s` 才是 Mbps（之前写 `/1000` 得到千倍错误，曾得 18794Mbps 假值；修后真实 ~18.8Mbps）。

- **第二代/新项目必须先做阶段 0 审计（未经确认不得重写第一版核心文件）**：参考任务书要求，新项目（如 Network-VNO-AI v2.0）在修改第一版核心文件前，必须完整检查现有项目（目录结构、模块、参数计算、系统检测、备份/回滚逻辑、测试文件、已知问题），输出功能差距矩阵（模块 | 第一版状态 | 第二版目标 | 处理方式），并得到用户确认“阶段 0 通过”后再进入阶段 1（底层检测引擎）；升级前创建完整快照，第二版保留独立版本标识，不盲目重写（WHY：任务书第二章 2.1-2.3 明确要求，未经确认直接重写会破坏已验证的功能）。
- **文件夹命名按项目名走**：新产物放在用户要求的固定目录（如 `/opt/Network-VNO-AI/` 或 `/opt/TCP Window Optimizer/`），不写 `/root/` 临时文件；脚本路径通过 `SCRIPT_DIR` 推导，确保不同工作目录运行一致；目录名直接使用项目名（如 `TCP-Window-Optimizer/` 或 `Network-VNO-AI/`），不随意缩写或改名（WHY：用户明确要求“文件夹命名按项目名走”，且后续 `git push` 到新仓库 `taoque` 时目录名必须可识别为项目名）。
- **所有提示信息必须大白话，无机器文**：检测结果、计算过程、错误提示、应用差异说明全部直接写实际测得的数值（如“带宽=18.4Mbps 延迟=0.8ms 测速状态=OK”“推荐计算: 实测带宽=... BDP=... 字节”），不使用 `TCP_NET:` / `TCP_REC:` / `%s=` / `key=value` 这类结构化机器格式；错误提示也只说“缺少引擎模块（名字）”，不暴露 `$LIB_DIR/$m.sh` 路径变量（WHY：用户明确要求“所有提示信息都要做到通俗易懂 不要出现任何一点机器文”，并在多轮修正后确认）。


## 交互菜单与 JSON 验证（本次 Network-VNO-AI 实际验证经验）

- 菜单函数定义顺序：bash 顺序执行特性决定函数必须在调用前定义。修复 `show_menu: command not found` 的方法：将菜单函数定义置于文件前部，入口在后。已验证：菜单选项 1-11 全部可运行。
- JSON 控制字符清理：由 `sysctl` / `awk` 生成的 JSON 常含 `\t`（tab，0x09），导致 `python -c 'json.load'` 报无效控制字符。清理方法：源脚本生成后立即 `echo ... | tr '\t' ' '`，或 Python `bytes(b for b in data if b>=32 or b in (10,13,9))`。每次生成后必须再运行 `json.load` 确认有效。
- 实际验证优先：用户要求 "必须实际验证全部功能正常才能交付" → 必须逐一运行菜单（1-11）+ CLI（--check/--apply/--rollback/--status/--report）并记录真实输出（执行报告含执行时间/内容/提示），不得仅描述已做的事。
- 执行报告格式：每次操作后打印执行时间（`date -Iseconds`）、执行内容（具体步骤）、数据保存位置、备份状态、提示验证命令，全部大白话直说，无 `TCP_` / `%s` / 变量格式。
