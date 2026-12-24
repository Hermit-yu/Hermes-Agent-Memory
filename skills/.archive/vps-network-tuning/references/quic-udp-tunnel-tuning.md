# UDP/QUIC 隧道（hysteria2 / sing-box 等代理/VPN）提速配方

适用于"让代理/VPN 隧道更快更稳"。这类瓶颈与 TCP sysctl 调优不同——sysctl 只影响 TCP，影响不了 UDP/QUIC。核心结论：瓶颈在隧道**拥塞控制配置层**，不在内核、多数情况也不在 CPU。

## 瓶颈层判定（先做，避免白调）
- **最大杠杆 = 隧道 CC 配置，不是内核。** hysteria2 的 `up_mbps`/`down_mbps` 一旦设值，强制客户端回退 Hysteria 自研 CC 并**禁掉 BBR CC**。服务端 + 客户端两边带宽上限都去掉（走 BBR），单流吞吐可翻 2-3 倍（本类实测 57→178Mbps）。`bbr_profile` 用 `standard`；`aggressive` 在单核上更抖、实测更差（回滚）。
- quic-go 的 GSO 在**内核≥5 自动启用**，`GODEBUG=quic_gso=1` 开关无效、无需特编二进制（WHY：新版 quic-go fork 的 GSO 是运行时判内核版本 `isGSOEnabled`，不是 build tag）。先查内核版本再决定要不要折腾编译。
- **`raw_inbound` 是 Hysteria2 独立版的 GSO 开关，sing-box 的 hyst2 inbound 没有此字段**（`sing-box check` 报 `unknown field`）。别往 sing-box 配置里加 GSO 相关开关，quic-go fork 的自动 GSO 已覆盖。
- **完整字段不通用清单（先认引擎）**：独立版 Hysteria2 独有 `quic` 接收窗口块 + `bandwidth: up/down: X gbps`；sing-box hyst2 只认 `up_mbps`/`down_mbps`/`bbr_profile`/`masquerade`/`obfs`。用户贴来的参数若含 `bandwidth: 1 gbps`、`quic: initStreamReceiveWindow` 等，一律是独立版语法。处置二选一：整体迁到独立版二进制跑，或翻译进 sing-box（`X gbps`→`up_mbps/down_mbps`、丢弃 quic 窗口块）。两边引擎的合法 `bbr_profile` 集合不同且随构建变（写前逐个 `sing-box check` 探，某构建只接受 standard/conservative，aggressive/normal/disabled/experimental 全拒；独立版额外接受 aggressive）。带宽键 sing-box 只收 `*_mbps`，写 `up_gbps`/`down_gbps` 直接 unknown-field FATAL、服务起不来——改配置后必须 `check && restart && is-active` 三步连做，check 失败时坏配置留在盘上、systemd 连快启 5 次后自停，服务静默挂掉且不报错。
- **独立版 hysteria 服务以非 root 用户跑**（systemd 单元 `User=hysteria`）→ 读不了 acme.sh 的 `root:root 700` 证书目录（FATAL permission denied，`namei -l` 查权限链定位）。治法：建一个归该服务用户属主的证书目录（`/etc/hysteria/certs` 之类），放 fullchain/privkey（privkey chmod 600、归 hysteria 属主），再加一条每日 cron 从 acme.sh 目录 `cmp` 同步、变了才 `systemctl restart`。别去改 acme.sh 原目录权限（会让 acme.sh 自身续期出权限问题）。
- 任何 sing-box 配置变更，check 与写盘必须 `&&` 链在一起：`sing-box check -c x.json.new && mv x.json.new x.json`（WHY：check 失败后若 mv 仍执行，坏配置会盖上活服务，重启即挂，且服务可能短暂带旧配置跑着不报错，隐患被延迟暴露）。
- sing-box ≥1.14 拒绝旧版 DNS server 字符串格式（报 legacy formats removed），写 routing/DNS 分流配置时用新版对象格式并**先过 `sing-box check` 再部署**；分流拓扑只在客户端做（服务端只有 direct 一条出网路径，字面"国内直连+国外走隧道"套不上，先实测地理定位再向用户澄清）。

## "最大速度"请求：先量天花板，no-op 不算失败
用户要求"以机器最大速度运行"时，按层量三个数再动手：
1. 机器出向天花板：直连 CF `__down` 单流 best-of-3 + 4 并发（bytes*8/t/1e6）。
2. 机间链路天花板：测试床直连 VPS 下载（不过隧道）。
3. 当前隧道同口径值。

当前值 ≈ 任一天花板 → 已在极限，**交付物 = "保持现状 + 全部 no-op 改动回滚"**，不堆叠无效改动。典型已试出 no-op 的候选（逐项同负载 A/B、不涨立即 `sysctl -w 原值`）：`net.core.busy_poll`、`net.ipv4.udp_rmem_min/wmem_min` 抬升、`net.core.netdev_budget` 抬升——单核低负载机上这些大概率无效，测完回滚保持系统干净。仍不够才查：单核算力墙（CPU 余量采样）、CC 参数、换链路。

## 干净测试床（判定"隧道慢"还是"链路被云厂限速"）
- 选**同机房/同运营商邻居机**当测试床（RTT 最小、路径干净），**别**走 Cloudflare 回环——本机出口常被云厂按单流限死（本类 38 出口单流仅 ~20Mbps，会把隧道数字压假）。
- 服务端本机起**线程版** http.server（`socketserver.ThreadingMixIn`）伺服 200MB 大文件；单线程 http.server 会把 4 并发串行成假慢。防火墙**只放行测试床 IP**（ufw/firewalld/iptables/nftables 自适应），测完即拆。
- **分叉判定法**：同口径先测"直连不经隧道"与"经隧道"。直连就已经低 = 云厂限速（sysctl/隧道配置救不了，换线路/CDN）；直连高、隧道低 = 瓶颈在隧道本身。

## 口径与读数
- 单流 50MB 短测有**连接预热误差**（本类 50MB 测 64、100MB 才 111+）→ 取 **100MB 单流 × N 轮**为准。
- **单核 + BBR 下多流并发互抢**（实测 4 并发合计 < 单流，还常更抖）→ 评估按单流口径，别指望多流叠加。
- 测速**同时**采服务端隧道进程 CPU 余量：`/proc/<pid>/stat` 第 14+15 列（utime+stime）每 2s 差分 ×100/间隔 = 单核占用%。负载下 CPU 仅 10-40% 且整机 load<1.5 → 瓶颈在 CC/带宽层，继续调 CC 配置；CPU 打满（≈100% 单核）才是单核天花板（升 vCPU 才有效）。
- **超过已量出向天花板的吞吐数 = 假数**：payload 未实际传输（CF `bytes` 参数被无视、秒回小响应却按 100MB 算），一律丢弃，报告里不得出现。

## 提速优先级（本类验证过的顺序）
1. 去服务端+客户端 `up_mbps`/`down_mbps`（让 BBR CC 生效）——**前提是被明显卡在上限之下**。若链路已接近天花板且内核 BBR 已内建（如 `*-bbrv3` 定制内核），去掉上限反而让 BBR 持续过探、制造 10s 级尾部超时，此时保留一个 1000mbps 上限当稳定锚点更好。去留以"当前值 vs 链路上限"的差距实测定，不默认为真。
2. `bbr_profile` = `standard`。
3. 确认内核 GSO 自动开（内核≥5），别再折腾编译、别加 `raw_inbound`。
4. 仍不够 → 采 CPU 余量定是 CC 层还是算力墙；算力墙只能升核。

## 测试床方法论（可复用到其他隧道/吞吐测试）
1. 选邻居测试床，免密（首登推公钥，**明文密码文件立即删**，走 key）。
2. 服务端临时文件服务 + ufw 只放行测试床 IP（测完一键拆）。
3. 单流 100MB×3 + 并发组；`http_code=200` 再信数字（非 200 一律丢弃）。
4. 直连/隧道分叉 + 隧道进程 CPU 余量采样，一锤定音瓶颈层。
5. 全拆：停临时服务、撤 ufw 规则、删大文件、停测试床客户端（不动 sing-box 本体与 sysctl）。

### 并发测速实现
- 并发下载用**测试床上的 Python ThreadPoolExecutor 包 curl**（本地执行工具链会拒绝含 `&` 的 shell 命令，且 shell 后台 job 的字节/耗时统计易错）；每个任务记录 `http_code` 与 `size_download`，算 Mbps 前校验实际下载字节 ≈ 期望值。
- CF `__down` 对 Python 默认 UA 返回 403，自写测速脚本要带浏览器 User-Agent。
