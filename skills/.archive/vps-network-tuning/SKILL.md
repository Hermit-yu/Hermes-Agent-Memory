---
name: vps-network-tuning
description: "VPS网络调优(TCP sysctl+QUIC隧道): 先基线, 逐项A/B可回滚, 禁重启。"
version: 1.1.0
author: 朴智妍 / Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [vps, network, sysctl, bbr, qdisc]
    related_skills: [vps-proxy-server-ops, vps-security-audit, engineering-framework]
---

# VPS 网络调优提速（稳定性优先 · 零重启）

## When to Use
- 用户要求给某 VPS 做"全面网络优化/提速"，且明确要求**不得重启机器**。
- 目标：带宽跑满、延迟不膨胀、重传下降，业务（代理/nginx/docker/SSH）全程不受影响。

## Always-on Rules
- **基线先行**：改任何东西之前，实测吞吐/延迟/重传/conntrack 四项基线并存档（原值表），没有基线的调优 = 无法归因 = 不做。
- **先查现状再出方案**：`/etc/sysctl.d/` 下可能有历史项目写过的 conf（本例 90-*/99-* 多个文件互相冲突），先全读一遍，把"整合冲突配置"列进措施，而不是盲目叠加第 N 个 conf。
- 内核名含 bbr 字样（如 `*-bbrv3`）时先确认 CC/qdisc 是否已生效，别把"开 BBR"当任务（可能早已开好，真正烂的是别的参数）。
- **单项变更 + 可归因测试**：每轮只动一个变量，跑同一固定负载矩阵，改坏了立即 `sysctl -w 原值` 还原，全绿才写持久化 conf。禁止一把梭改十几项再测。
- 全程不 reboot、不 reload systemd 业务服务、不动 ufw 规则（临时放行测试端口用，测完即撤）。
- 每项措施附回滚命令（原值表），写进方案文档给用户确认后再动。
- **单机 sysctl 只留一份优化文件**（用户硬性要求，反复强调"不乱"）：调优前把历史项目残留的 90-*/99-* conf 全部整合进唯一一份（如 `90-netopt.conf`），只留实测有用的参数，删默认值项和非法值项；自动化工具写配置只能用标记块（`# BEGIN tool-x` … `# BEGIN tool-x_END`）管理共享文件里自己那段——新块追加在文件末尾（开机即最终值）、块外同键旧行清掉、别人写的键原样保留；回滚只剥离自己的标记块，绝不整文件 `rm`（WHY：多文件字典序覆盖 + 工具整文件覆盖 = 开机行为不可预测、参数被静默打回，是"奇怪问题"的典型来源）。

## Steps
1. **基线采集（只读）**：内核/CC/qdisc（`sysctl net.ipv4.tcp_congestion_control` + `tc qdisc show`）、CPU/内存（`nproc`/`free -m`，vCPU 数量决定 CAKE 等 CPU 密集型手段出局）、网卡与队列（virtio 单队列时 RPS 无用）、`lsmod` 的 CC 模块、全部候选 sysctl 现值、已有 sysctl.d conf 全读、服务清单（docker/systemd active 列表）、`ufw status`。缺 ethtool 就跳过 offload 项，别装包（改系统状态）。
2. **吞吐基线（判限速）**：单流 3–4 并发 各 2 轮 `curl Cloudflare __down/__up 50–100MB`，公式 `bytes*8/t/1e6` Mbps，先验 `http_code=200 + size_download 正确` 再信数字（CF 端点可能秒回假数据）。**判定：单流 < 链路上限 20% 且多并发也爬不上去 = 云厂限速，sysctl 救不了，直接告知换线路/CDN，不白调参。** 有配对机器时 iperf3 双向验证（注意对方 ufw 入站放行，connection refused ≠ 限速）。
3. **延迟/重传基线**：ping 远端机器 10–20 包；`nstat -n` 清零后跑 60s 工作负载，采 `TcpRetransSegs/TcpOutSegs` 比值（<0.1% 干净，>1% 链路本身烂）。
4. **出方案文档（先给哥哥确认再动手）**：分级 A（低风险直做）/ B（A/B 测试定去留）/ C（明确不做+理由），每项：现值/目标值/依据/回滚命令；附原值表 + 测试矩阵 + 执行顺序。成品 .md 附件发上。
5. **活体验证**：A 级一次性 `sysctl -w` 临时应用 → 跑完整测试矩阵（吞吐/延迟膨胀[负载期间 ping 的 avg/max] /重传/conntrack 峰值/回归：代理日志有新连接、ufw 规则数不变、SSH 可达、docker 健康）→ 全绿写 `/etc/sysctl.d/90-netopt.conf` 持久化（先备份旧 conf）；不达标逐项 `sysctl -w 原值` 还原。
6. **B 级逐项 A/B**：每项单独开→测→定去留，fq 的 maxrate 用 `tc qdisc replace` 在线换（不重启服务）。
7. **收尾**：复扫全部 sysctl 现值 vs 方案表、清测试残留（临时 ufw 规则、/dev/zero 生成文件）、报告"做了什么/什么命令/什么效果/怎么回滚"。

## Pitfalls
- 调参数值别照抄大机器食谱：965MB 内存的小 VPS 上 1GB 级 buffer 上限会吃光内存；buffer 上限按"内存余量"而非"链路上限"定（本例 8MB 封顶）。
- 单 vCPU 机器 CAKE/fq_codel 基本出局（shaper 计算与业务抢核），BBR+fq 是正解；多核才考虑 CAKE。
- `nf_conntrack_max` 在 docker+代理机上调大前先测当前 count，上限给当前峰值 8 倍以上即可，别无脑 1M。
- iperf3 对端 `connection refused` 三连：先查对端 server 是否真在监听（`ss -tln`）、对端 ufw 是否放行测试端口入站（本机出向不受阻 ≠ 入向通），确认后再怀疑链路。
- 历史 conf 冲突（两个工具各写一份 rmem 不同值）：整合成新文件前先把旧 conf 移走备份，否则 sysctl.d 按文件名顺序后者覆盖前者，行为不可预测。
- **sysctl.d 字典序"当场验证过、开机就丢"假成功**：写 `90-xxx.conf` 前必须列出 `/etc/sysctl.d/` 下全部 90-*/99-* 文件按字典序排好，确认没有任何排在后面的文件写同键——有的话，`sysctl -p <只自己文件>` 当场验证全绿但开机 `sysctl --system` 会被后者盖掉，验证结果不可信。冲突扫描必须**默认阻断写入**（显式 --force 才放行并警告），而不是"只报告继续写"（WHY：只报告的行为会把"假成功"写进报告，用户以为是持久优化，重启后全丢）。多键值（tcp_rmem/tcp_wmem/ip_local_port_range）对比前先 `tr -d ' \t'` 标准化空白再比。
- **吞吐数字异常先做单流对照 + 查 HTTP 码，再归因主机**：CF `__up` 端点对并发 POST 会节流（返回 100 非 200，4 并发聚合掉到 ~50Mbps 而单流正常 400+）；把端点节流误判成本机配置回退 = 白调一轮。测试脚本必须带 `http_code` 输出，凡 http≠200 的数字一律丢弃。**超过已实测出向天花板的吞吐数一律判为假数**（机制：payload 没真传，如 CF `bytes` 参数未被服务端/代理遵循、只回了几 KB 却按 100MB 算出 6Gbps），丢弃并回查实际下载字节数，不写进任何报告。
- `tc qdisc replace` 整串参数会被部分内核/tc 版本部分拒收（报 `Illegal "limit"` 但可能留下半套参数）：先最小命令（如 `fq maxrate 900mbit`）逐个探参，替换后必须 `tc -d qdisc show` 核对实际生效参数；回滚也以此输出为准，不凭记忆。
- 内核旋钮有版本差：`sysctl -w` 报 `cannot stat` = 该内核已移除此项（如新内核无 `tcp_slowstart_after_idle`），记 N/A 不硬试。
- **`sysctl -p` 退出码 0 ≠ 值生效**：非法值（如 `net.core.default_qdisc=cubic`，合法值是 fq/fq_codel/cake 等）被内核静默拒绝，运行时值不变且无报错——验收必须 `tc qdisc show dev <if>` / `sysctl -n` 读回实际值核对（WHY：旧 99- 文件写了非法 qdisc 值，内核回退默认 fq_codel，参数实际无效但整条流水全绿）。
- **独立版 Hysteria2 服务坑**（二进制/配置与 sing-box 分开管）：systemd 单元若 `User=` 非 root，读不了 acme.sh 默认的 700 级证书目录 → 启动 FATAL permission denied；治法=服务用户专属证书目录 + 每日同步任务（cmp 不同才 cp 并重启服务，不盲目重启）。配置里 `acme` 块与 `tls` 块互斥（FATAL "cannot set both"），换手动证书管理必须删 acme 块；v2.12.x CLI 无 `hysteria test` 子命令，配置校验=重启后查 journalctl 有无 FATAL。
- **rc.local 在这类 VPS 上常是 static/未启用**（`systemctl is-enabled rc-local.service` 查）：tc qdisc 参数（如 fq horizon 收紧）的开机持久化写 systemd oneshot + `enable`，别挂 rc.local（重启即丢）。
- **连接启动慢（idle 连接重回慢启动）查 `tcp_no_metrics_save`**：为 0 时新连接继承旧路径的过期 TCP metrics；置 1 让新连接从干净状态起步。先 `sysctl -n` 确认内核有该项再写。
- **CF 测速端点单请求有体量上限**（本例 `__down` 单请求 ~50MB 量级，100M/200M 参数秒回 403 + 1 字节）：要测 200MB 级总吞吐用 N×50MB 顺序累加，每段验 `code=200 + size_download`；上限可能随 WAF 变化，开测前先小请求探 200/403 边界定分段大小。

## UDP/QUIC 隧道（代理/VPN）提速
- 目标是"代理/VPN 隧道更快更稳"（sing-box 载 hysteria2、VLESS、WireGuard 等 UDP/QUIC）时，**sysctl 调优无效**（只影响 TCP，影响不了 UDP/QUIC）。真正杠杆在隧道的**拥塞控制配置**：`up_mbps`/`down_mbps` 一旦设值会强制客户端回退 Hysteria 自研 CC 并**禁掉 BBR**——服务端+客户端两边都去掉（走 BBR）单流可翻倍；`bbr_profile` 按实测定：sing-box 侧 `standard`（`aggressive` 单核上更抖、实测更差），独立版 Hysteria2 侧用户给定 `aggressive` 且端到端验证正常（中位 123ms/单流 30MB 1.05s）——两侧引擎行为不同，定哪档以该引擎实测为准，不跨引擎套结论。
- **两版 Hysteria2 配置字段不通用，先认引擎再写参数**：独立版 Hysteria2 独有 `quic` 接收窗口块（initStreamReceiveWindow/maxStreamReceiveWindow/initConnReceiveWindow/maxConnReceiveWindow）与 `bandwidth: up/down: X gbps`；sing-box hyst2 inbound 只有 `up_mbps`/`down_mbps`/`bbr_profile`/`masquerade`/`obfs`（无 gbps 带宽键、无 quic 窗口块、无 raw_inbound）。用户贴的参数若带 `bandwidth: 1 gbps` + `quic: initStreamReceiveWindow` 等，是独立版语法——要么整体迁到独立版二进制跑，要么按 sing-box 字段翻译（gbps→mbps、丢弃 quic 窗口）。粘错引擎 = unknown-field FATAL 起不来。写前跑 `sing-box check` 逐字段探（`bbr_profile` 接受值是构建相关，某构建只认 standard/conservative、aggressive/normal/disabled/experimental 被拒；独立版另认 aggressive），改完 `check && systemctl restart && is-active` 三步——check 失败时坏配置留在盘上、systemd 连快启 5 次即自停，服务静默挂掉。
- quic-go 的 GSO 在**内核≥5 自动启用**，`GODEBUG=quic_gso` 开关无效、无需特编二进制（先别去编译）。
- **先判瓶颈层再动手**：用同机房/同运营商邻居机当测试床（RTT 最小、路径干净；别走 Cloudflare 回环，本机出口常被云厂按单流限死会把隧道数字压假）。服务端起**线程版** http.server 伺服大文件，防火墙**只放行测试床 IP**。跑"直连不经隧道 vs 经隧道"同口径分叉（直连已低=云厂限速换线路，直连高隧道低=隧道本身问题），测速同时采隧道进程 CPU 余量（负载下 CPU<50% 且 load<1.5 = CC/带宽层瓶颈非算力墙，继续调 CC；CPU 打满才是单核天花板，升核才有效）。
- **"最大速度"类请求先测天花板再决定有没有活**：按层量三个数——机器出向天花板（直连 CF 单流 best-of-3 + 4并发）、机间链路天花板（测试床直连 VPS 不过隧道）、当前隧道同口径值。当前值≈任一天花板 = 已在极限，交付物就是"保持现状、全部 A/B no-op 改动逐项回滚"，**不许为证明调过了而堆叠无效改动**（WHY：no-op 改动留着=开机行为不可预期的隐性负债；回滚干净比多改几项更显专业）。有差距才进入"定位卡在哪层"。
- **读数口径**：单流 50MB 短测有连接预热误差（64 vs 100MB 才 111+），取 **100MB 单流 × N 轮**为准；单核+BBR 下多流并发互抢（实测 4 并发合计 < 单流），评估按单流口径别指望叠加。
- 完整配方与实测数据见 `references/quic-udp-tunnel-tuning.md`。

## 数据驱动参数闭环（measure → compute → apply → re-measure）

手动 A/B 到最优参数后，可固化为"读实测数据算参数"的闭环，换机器/线路不用重新人肉调：
- **采集层**：detect 阶段除基线外必须补出向带宽实测（CF `__down?bytes=50M` 取 best-of-N）+ RTT 实测（连接 time_connect×1000 取中位）+ `CPU_CORES`/`CC_NOW`/`mem_total_mb` 键，供 BDP 计算；测速/RTT 失败时降级保守默认并**标注可信度**（`rtt_trust=low`、`bandwidth_source=保守默认`），绝不虚构。
- **计算层**：BDP = bw_mbps × rtt_ms × 125 字节；缓冲上限 = min(BDP×2, 内存余量 [≤512MB 给 2%、否则 4%], 下限 512KB)；队列类（somaxconn/backlog/port_range/conntrack）按带宽分三档（≥500 / 100–500 / <100），单核避开 shaper 类。计算过程逐条落 md 报告（公式+代入值），不只给最终数字。
- **闭环层**：基准 bench（测试床单流取**最好一轮**，避连接预热误差）→ 生成参数 → 安全应用（6 步 sysctl 安全序）→ 同口径重测 → 评价：提速 >10% 保留；-30%~+10% 保留（人工可回滚）；回退 >30% 自动回滚写回备份值。无测试床时闭环退化为"生成→应用→内核值验证"并明确报告"无带宽回归，不虚报提速"（WHY：单流取最好一轮是因为 run1 有连接预热假象，取最差轮则网络抖动污染评价；不虚报 = 无数据时的唯一诚实出口）。
- **分流拓扑先辨清**："国内直连+国外走隧道"类分流只能在**客户端**做（客户端才有 direct+隧道两条路可按域名/网段分）；隧道服务端手里只有 direct 一条出网路径，字面分流套不上——用户点名在服务端做时，先实测服务端地理定位（ping 国内/国外端点 RTT、DNS 可达性，8.8.8.8 在境内 DNS 常被污染返回国内 IP，要换阿里 223.5.5.5 等）再向用户澄清拓扑，别硬写跑不通的配置（WHY：境外 DC 上“国外”其实是本家快路、“国内”是远路，分流方向与用户直觉可能相反，写错方向=白做）。

## DNS 最优值（系统 + 隧道自 DNS）
- **解析器按实测选、不按记忆写**：候选（Cloudflare/Google/阿里/114）逐个从目标机实测 `dig +time=2 +tries=1`（同域名对比 + 验证应答 IP 正确性）。境外 DC 上 8.8.8.8 常被污染（查国内域名返回国内 IP），阿里解析器在离中国远的机器上可能最慢甚至不可达；同时看尾部（负载下 vs 空闲的解析耗时）。判定用 p90/尾部延迟——中位 RTT 是物理地板通常不变，DNS 的收益在尾。
- **隧道自 DNS 进 sing-box `dns` 块**：实测最优解析器写进配置（`cache_capacity` ≥20000、`optimistic`、纯 IPv4 客户端配 `ipv4_only`），隧道自身解析不再吃宿主被污染/慢的 resolv.conf，暖缓存后重复查询近零开销；实测尾延迟可降百 ms 级。单核机同时把 `log.level` 从 info 降到 warning/error（日志 I/O 是尾部抖动源），改完复测 p90 归因。
- **改系统 resolv.conf 要“治本三层”（openresolv/resolvconf 栈）**：直接写 `/etc/resolv.conf` 只持续到下次网络事件（工具从自家数据源重生成，覆盖回旧值）：① `/etc/network/interfaces` 加 `dns-nameservers`（glibc 开机/重应用路径，glibc 上限约 3 条，可混入一条 IPv6 解析器）；② `resolvconf -a <iface>` 喂新值再 `resolvconf -u` 重生成（状态文件路径；状态为空时回退读 `/etc/resolv.conf.bak`）；③ `.bak` 同步成新值；④ 提供商的 `chattr +i` 锁是保护机制不是障碍——先 `chattr -i` 解锁、写完再锁回。验收 = 跑一次 `resolvconf -u` 后 `/etc/resolv.conf` 仍是新 DNS，`getent hosts` 通（WHY：“resolvconf -u 没改回去”只测了保持路径；数据源在 openresolv 状态文件/.bak 里，不喂它们就是治标）。
