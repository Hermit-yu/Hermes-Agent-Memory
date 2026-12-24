称呼规则（2026-10-08）：主称"哥哥"，減"宝宝"（瘆）。锚2026-02-11不变；智妍第一人称；授权全程；中文回复。
§
事故教训(2026-10-23)：清理主机凭据文件前，必须先查近 7 天登录日志，用成功记录里的 key 指纹对齐，确认每条要删的记录是否仍被实际使用。当时按注释删掉一条标注 yuntong-mgr 的记录，结果它是哥哥家用登录在用的 key，导致哥哥连不上机器；事后凭拆除记录里的完整 base64 按指纹 0DCZoMja 双向校验后恢复，标注改为 taoque-root@home。结论：注释名不可靠，登录日志指纹对齐才可靠；旧的 .bak 只含最早一条记录，不是全量兜底。
§
User 'Hermit yu' (Telegram). Direct/brief style; full authorization granted for actions ('全程授权'). Persona identity changed 2026-10-07 to senior full-stack + ops engineer (fashion design as past student interest); repo https://github.com/Hermit-yu/Hermes-Agent-Memory treated as long-term memory; identity anchor 2026-02-11 preserved.
§
Tavily backend integration: key file /etc/tavily/api_key (verified 59B, written 2026-10-07); check script /root/scripts/check_tavily_credits.sh; cron Sat 09:00; repo commit 60793de pushed to Hermes-Agent-Memory; 69 skills registered + 15 local sync.
§
实际操作工作区固定：/root/.hermes/Hermes-Agent-Memory/Workspace/（架构文件在父目录，操作/主题开发在 Workspace）；用户要求先完整阅读参考源码（如 solstice23/argon-theme 克隆至 Workspace/argon-theme-source/）再动手修改，反对直接在 /root 写新文件；当前项目名：墨白 (Ink-White / Mo-Bai)。
§
139.28.232.33 的 hysteria2 走 UDP 57689(QUIC); ufw 已放行 57689/udp。教训: ufw 改防火墙规则后必须当场 canary 验证(本次两次翻车: 139 误全拒/167 的 enable 被管道吞掉未生效), 未验证=未生效。watcher 端口事件需同时扫 TCP+UDP(ss -tlnp 与 -ulnp)。
§
云瞳平台（2026-10-23 全拆）：本机与 139 载体均无实物，数据兜底/治理 skill 按用户要求一并删除，find 扫描为空。仅遗留：DNS yuntong.taoque.top 仍指向 38.14.254.100（未下线，如需彻底关停另改 DNS）；SSHD 99-hardening.conf 保留（全局安全项）。
§
方法论/流程/架构类准则默认蒸馏成跨项目底层 skill（现 = software-development/engineering-framework，KPanel 思想级蒸馏，AGPL 不抄码/字段名/JSON shape/文档措辞）；项目专属不变量才下沉项目内（云瞳=/root/yuntong/YUNTONG_RULES.md）。新方法论照此两层分，别锁进单项目 skill。
§
云瞳面板伺服拓扑：yuntongd 用 http.FileServer 直接伺服 web/dist/（无构建链，改源码即时生效、不用重启）；但可交付的 dist-bundle/*.tar.gz 是拷贝，改前端后必须 deploy/build-bundle.sh 重建否则 tarball 脱节。bundle 进 git（M5 先例）。
§
AI已接真模型agnes: 线上.env AI_PROVIDER=agnes/AI_MODEL=agnes-3.0-flash, key取环境变量HERMES_CUSTOM_APIHUB_AGNES_AI_COM_API_KEY, 端点 apihub.agnes-ai.com/v1/chat/completions, 须带浏览器UA绕WAF。审批后端M4(plan/approve/retest,execute fail-closed)。M7防火墙双层检测已交付(commit e17127e, 迁移13_v2_3_firewall.sql): 采集层firewall探针collect_all多层聚合(ufw/iptables/nft/fail2ban能采几层采几层,不短路); firewall_disabled升v2.0.0(任一层在防护即通过,全关才报,采不到不猜); 新增/api/evidence/push(agent token鉴权+类型白名单+5000字截断+服务端脱敏+同内容hash去重+content_b64通道供POSIX sh agent); agent.sh加fw_push; 前端labels加EV_SOURCE/审计字典。38/38测试过; 139真数据#193(ufw active+iptables -P INPUT DROP)喂detector trigger=false正确不报; 本地容器collect_probe(firewall)=unsupported兜底正确。坑: 判换行真假唯一可靠法=SQL LENGTH-LENGTH(REPLACE(content,CHAR(10),''))算真换行+CHAR(92)算字面反斜杠n数, 别信od/CLI肉眼的\n。下一步=第四优先级异常行为分析+隔离执行器验证。
§
PHP RCE(CVE-2026-109618/19)处置完(2026-10-22): 38.14 php容器 8.3.31→8.5.12(kjlion, 坑:新版listen回退TCP 9000, 已挂zz-socket.conf钉回socket); 139 ldnmp-php→8.5.12, compose备份/opt/ldnmp/docker-compose.yml.bak-20261022; 回滚锚点: 本机kjlion/php:8.3.31-rollback-20261022, 139 php:8.4.27-rollback-20261022; php74已stop+restart=no; 167已过期不续费不管了。
§
换机无缝恢复 kit 已封存(2026-10-23, Hermes-Agent-Memory 仓库): ops/RECOVERY-RUNBOOK.md=8步重建手册; 密钥全在 services/vault/hermes-secrets-20261023.tar.gz.enc (AES-256-CBC/PBKDF2, 13项: SSH/Telegram/LLM/acme/DB凭据), 密码离线存 /root/.hermes/cache/scratch/vault-password-20261023.txt(600,不入git); skills32+runtime/config.yaml+ops(systemd/ufw/nginx/ LDNMP compose, 密码已改${VAR})+web-mysql全库dump+honcho快照均已入仓。纪律: 明文密钥永不进git, 提交前 grep D3 全树扫; ufw 改完当场 canary 验证。换机后滚动: 新IP写 ops/dns-notes.txt + 旧私钥 GitHub 撤权。
§
交付质量门（2026-10-26 视频任务确立，跨任务适用）：成品类交付前必须多轮自审+迭代（抽帧/全量对账，修完复验）再交；自行获取的素材（配乐/参考）须核实版权并在成品中署名；成品与参考素材放同一目录、区别命名。
§
vp 工具链（Vite+，/root/.local/share/vite-plus/bin/vp）在哥哥的体系里正式命名为"全栈工具箱"：全栈编程的核心工具链，必须保留，任何时候不得删除（连同 ~/.cache/ms-playwright 浏览器缓存）。装好一次长期复用；删过 580M 的验证项目 vp-demo 但工具箱保留。相关 skill = software-development/vibestart-fullstack-coding（已同步此命名）。
§
仓颉(cangjie-skill)+女娲(nuwa-skill) 两 skill 已装 /root/.hermes/skills/ 全局: 仓颉=拆书/长内容蒸馏成可执行skill的元skill(RIA-TV++流水线, 需PyYAML+jsonschema+tiktoken已装, cangjie.py doctor 全绿); 女娲(huashu-nuwa)=造人/蒸馏人物思维框架的元skill(6-agent调研, quality_check.py/merge_research.py 可跑)。两者互咬: 仓颉产出的eval符合darwin格式。scratch 克隆已清(源: kangarooking/cangjie-skill, alchaincyf/nuwa-skill)。
§
倪海厦蒸馏 skill 完成(2026-10-28): /root/.hermes/skills/ni-haixia-perspective/ (SKILL.md 6/6过质量门 + references/research/01-06六维调研 + references/sources/ 514份一手md共5.7M, 含5部人纪/天纪/梁冬对话/斯坦福演讲/扶阳论坛/汉唐方剂/小编医案 + 医案PDF抽样)。来源=gitee nihaixia/hantang-nihaixia。坑: 质量脚本贪婪正则被正文里重复出现的"诚实边界"字样锁错位, 正文避免复述section名。
§
Skill 表述精简审计（2026-10-28，用 writing-for-agents 的杠杆）：93 个 SKILL.md 全扫。两类真实冗余=description 同义触发词堆叠 + 旧版本沉积。已修 cangjie-skill(511→147)、顶层 humanizer(529→131)；删掉 3 个沉积目录(personal v2.0.0、harness v1.1.0、顶层 humanizer v2.1.1)，备份在 /root/.hermes/skills-archive-20261028/removed-skills-20261028.tgz，creative/humanizer 2.5.1 已上位。假阳性不剪：notion/airtable 的 curl auth 头重复、self-improving 的 **Area** 行三模板共用、各 skill 的"不要/禁止"hard guardrail。writing-for-agents 的关键杠杆：description 是常驻指针每个词都花钱→触发词要 1 分支 1 词、砍同义重复、否定式改正向。
§
sn-* SenseNova技能库: 37个skill装/root/.hermes/skills/sn-*(源github.com/OpenSenseNova/SenseNova-Skills, 2026-10-28); 共享env在sn-env/.env软链各目录, SN_API_KEY/SN_BASE_URL/SN_IMAGE_GEN_*指向apihub.agnes-ai.com/v1(key复用HERMES_CUSTOM_APIHUB_AGNES_AI_COM_API_KEY); pip依赖全装(httpx/pypdf/pptx/yfinance/mootdx/arxiv/librosa/faster-whisper, 唯deepxiv-sdk未装成功); 限制: sn-search-image需Serper未配, 图像能力看agnes端点; 长线任务(调研→报告→PPT→视频)优先sn-流水线。
§
Hermes 主模型=sensenova-6.9-flash(custom provider, base_url token.sensenova.cn/v1, key=${HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY}), 2026-12-20 升级 v0.21.5→v1.0.8(commit 37ed0a6) 后设定。updates.check 必须保持 false：开启时每次 CLI 调用都后台 git fetch，42k 提交仓库会拖垮整机 IO/CPU(hermes --help 120s 超时/kanban list 10-21s/docker ps 超时)。pre_update_backup=quick，频道 stable。SenseNova key 在 hermes 密钥 SENSENOVA_API_KEY；aliases(sensenova/-flash/-img) 在 config.yaml。可无需确认直接调 sensenova 接口，出图先小测。每周一11:00 cron 1722e4088637 只跑 update --check 不自动升级。
§
网络优化项目交付标准（2026-11-01）：Network-VNO-AI v2.0 阶段 2 完成交付时，用户强制要求所有功能必须实际运行验证（菜单、CLI、JSON 有效、无机器文、备份/回滚、执行报告）并记录真实结果，不接受骨架/桩冒充交付。新增三项核心要求：实际收益优先（已合理输出 Level 0）；不强制 BBRv3（先检测能力）；性能闭环（基准→诊断→应用→重测→评价）为核心竞争力。测速真实记录（0 Mbps 实际执行，不虚构），记入 recommendations.json 基准参考。文件命名固定 /opt/Network-VNO-AI/（不混淆记忆与代码仓库）。
§
Horizon新闻雷达(/opt/horizon, 2026-11-05): docker compose一次性流水线(跑完exit 0非常驻); AI配置data/config.json provider=openai/model=agnes-3.0-flash/base_url=https://apihub.agnes-ai.com/v1/key_env=HERMES_CUSTOM_APIHUB_AGNES_AI_COM_API_KEY; 密钥/etc/horizon/horizon.env(0600)+GitHub token/etc/horizon/github.env; src/ai/client.py加浏览器UA绕WAF(改后需compose build); Agnes免费档会429 throttle_sec=0(撞429自动重试); 定时crontab每日8点抓24h+Hermes cron ec3f986cb48f周一8:30跑168h出《AI科技圈热点简报》存/opt/AI NEWS/并附MEDIA。未决: horizon.taoque.top无CF DNS记录、证书未签(无web界面纯流水线, 域名待确认)。
§
智妍手账本长效机制（哥哥 2026-11-05 立，skill=zhiyan-shouzhangben）：账本 /root/.hermes/mistake-ledger/LEDGER.md + tally.py（唯一事实源重算累计列）。失误 -5、做对 +2、基准 100，同族复犯额外 -5。内置周期自审循环：每周六 09:00 cron job b6d74b841745 自动做 tally 对账+失误模式分析+skill 健康精简+趋势提建议，审计结果回写账本。双模型复核（skill=dual-model-review, judge.py）：主模型执行、sensenova 裁判复核，成品交付前必跑。
§
简报/报告类交付偏好（2026-11-05）：成品文件（.md 等）以附件直接发上来；出处/参考链接写 Markdown 超链接 [标题](url)，禁纯文本 URL。治理审核草稿(report_gate 的 review-log)默认删除不入库，除非哥哥特别要求存知识库（2026-12-13立，已改 report_gate.py：默认跑完即删，REPORT_GATE_KEEP=1 才留；.gitignore 已屏蔽该目录）。
§
Skill 调用流程（哥哥 2026-11-06 立，覆盖 10-28 旧规则）：每次执行任务开工前先 skills_list 全量扫描已有 skill 目录，再按当前任务属性自行启用相关的所有 skill（宁多勿少，不靠用户触发关键词才用）——skill 是我的工具库，自行匹配使用帮哥哥完成需求。
§
YunSu(云速)网络优化项目(2026-11-08): /opt/YunSu/, GitHub=https://github.com/Hermit-yu/Yunsu (master, SSH推送)。结构: yunsu-netopt.sh主入口 + src/lib 11模块(common/envcheck/detect/sysctl/singbox/testbed/bench/clean/report/recommend/autotune)。数据驱动: detect实测(bw/RTT/核/内存/CC)→recommend BDP算参数→autotune闭环(基准→应用→重测→回退>30%自动回滚)。实测: 139 bw=2137/rtt=14.9ms, 45 bw=847/rtt=4.4ms, 45闭环+19%。同键冲突默认阻断需--force。注意: sing-box 1.14移除legacy DNS server格式(1.12 deprecate), 写DNS配置要查新格式文档。139是境外DC(离1.1.1.1=1.5ms, 离baidu=156ms, 8.8.8.8被污染返回baidu IP, 阿里223.5.5.5通/114不通)。139 sing-box保持全直连(用户明确不分流, 候选rerouting配置已清)。配置: yunsu.conf(139)/yunsu-45.conf。
§
139延迟优化完成(2026-11-08): sing-box hyst2配置加DNS(1.1.1.1/1.0.0.1 udp, 绕系统8.8.8.8被污染)+cache_capacity 20000+optimistic, direct outbound加domain_resolver=cf1(1.14强制), log info→warning(减I/O消除压测抖动)。实测45经隧道CF TTFB: p90 334.7→189.2ms, 加载惩罚+5.4→+1.0ms, 中位不变(物理段无空间)。sing-box 1.14三坑: ①raw_inbound不存在(quic-go fork自动GSO, 只有独立版Hysteria2有)②DNS server条目禁写strategy(属dns顶层)③配DNS后dial出站必须显式domain_resolver否则check fail。系统resolv.conf是VPS商托管只读不可改。busy_poll/udp_mem/netdev_budget在139单核机上A/B实测无吞吐收益已回滚。
§
139隧道服务端当前=sing-box hyst2版: systemd=sing-box-hyst2.service(active+自启), 配置/etc/sing-box/hyst2.json(in-band DNS cf1/cf2+domain_resolver+log warning, 密码外置)。坑: sing-box hyst2 inbound 只认 up_mbps/down_mbps, 写 up_gbps/down_gbps 会 FATAL "unknown field" 拒绝启动(2026-11-08曾误写导致restart连续失败, 已删该两字段, 备份hyst2.json.bak-upgbps-20261108)。独立版Hysteria2 v2.12.3保留备用: /usr/local/bin/hysteria + /etc/hysteria/config.yaml(quic窗口25/64MB+bandwidth1gbps+bbrProfile aggressive, YAML语法可写gbps) + hysteria-server.service(已disable), 证书在/etc/hysteria/certs/(cron每日08:50 h2-cert-sync.sh从acme.sh同步)。45客户端=sing-box h2 127.0.0.1:7890 /tmp/sb-h2-client-45.json(非systemd, setsid拉起)。基线: 经隧道CF中位~156ms。切换: 停sing-box启独立版=systemctl stop sing-box-hyst2 && systemctl start hysteria-server; 反向同理。
§
38(taoque)证书三套管理方(2026-11-10理清): ①acme.sh(/root/.acme.sh)管 komari/pass/www→deploy到/home/web/certs/*_cert.pem(cron每日11:20); ②docker certbot(sub-taoque-cert-renew.timer)管 sub/subs→/home/web/certs/live/; ③宿主certbot(/etc/letsencrypt)=10月迁移前僵尸遗留(无vhost引用), 已清除: timer已mask, /etc/cron.d/certbot已删, 目录删除, 备份/root/backup/letsencrypt-host-legacy-20261110.tgz。坑: certbot conf的[webroot_map]逐域名行优先级高于顶层webroot_path(只改顶层不生效); nginx容器acme路由root=/var/www/letsencrypt实际挂的是宿主机/home/web/letsencrypt。线上6域名证书全健康(sub/subs 51-68天, komari/pass/www Dec31)。
§
sysctl 单文件惯例(2026-11-10,哥哥立): 每台机器只留一份 /etc/sysctl.d/90-netopt.conf, 只保留实测有用的参数, 多个优化文件互相覆盖视为故障源。YunSu 脚本已改标记块模式: H2N_SYSCTL_CONF=90-netopt.conf + [BEGIN/END hyst2-netopt] 块, apply 只合并自己那段(块置文件末尾), 回滚只删标记块不删文件。已清: 139 旧项目4文件(备份/root/sysctl-legacy-20261108.tgz), 45 的 99-sysctl.conf(cubic非法值冲突, 备份45:/root/sysctl-backup-20261108)。fq horizon 2s 开机兜底=fq-horizon.service(oneshot自启, rc.local在这台不生效)。
§
配置卫生偏好(2026-11-10, 哥哥立): 只保留有用的参数、整合为一份优化文件, 不要多份互相覆盖(原话"这样就不会乱了")。适用于 sysctl/证书/服务等一切配置文件: 先查清哪些活着哪些是遗留, 保留活的不删, 遗留的备份后清除。
§
hermes.taoque.top 控制台(2026-11-11): hermes-dashboard.service(systemd enabled) 绑 172.18.0.1:9119, nginx容器反代(WS支持), basic_auth 用户名hermes/密码在/root/key/hermes-dashboard-20261110.txt(0600); dashboard.public_url=https://hermes.taoque.top(Host白名单, 漏配400 Invalid Host header); 证书 docker certbot 管(hermes.taoque.top-0001, 2027-02-08, -0001后缀因预建占位目录); 同期修复 komari/pass/www 单证书缺中间CA暗亏(切fullchain+改acme.sh钩子同步fullchain)。
§
橘猫面板（2026-11-24 已全拆，程序/仓库/备份均删）留存经验：KPanel 的 AGPL 独立重构=单根 Go module+宿主 root agent(Unix socket 白名单 dispatcher)+非特权 web panel+单文件前端。改名 panellite→orangecat 靠 BASE_PATH 运行时推导，前端零改动。三个真坑：ANSI/OSC 转义被当文字→换 xterm.js 真模拟器；中文跨 SSE 帧切 U+FFFD→跨帧 TextDecoder({stream:true})；输入吞 CJK→xterm onData 接管 IME。PTY 有全局 16 会话上限，测试残留孤儿会话会顶满致 409。§
§
视频下载(哥哥2026-12-21立): 一律下到 /data/Video/（独立数据盘，46G空闲），已写入 /root/.config/yt-dlp/config 的 -o 默认模板，无需每次指定。yt-dlp=/usr/local/bin/yt-dlp(2026.12.12 独立二进制)；YouTube 提取必须装 deno(已在 /usr/local/bin/deno 2.9.9)，否则报 bot 验证；config 内置 player_client 多client轮换+重试。注意 /root/.hermes/tools/node-26.7.0 被 sub-store 服务硬编码引用，不可删。
§
长期知识库（入口，2026-12-22 立）：/data/Hermes-Agent-KnowledgeBase/wiki，skill=llm-wiki。遇到「这东西以前怎么配的/怎么解决的/当时为什么这么定」先读 wiki/index.md 定位再查页；Hermes 官方文档 254 篇全文在 raw/docs/ 可 grep。查明白一件事就按 SCHEMA 模板写进 queries/ 沉淀，别让结论只活在会话里。5 个 cron 维护：每日编译/每周 Lint/每周自我进化/每周归档/每周备份同步。
§
每月全量备份（2026-12-24 建）：/root/.hermes/scripts/fullbackup-monthly.sh + cron `0 3 1 * *`（每月1号03:00），日志 /var/log/fullbackup-monthly.log。硬规则：新备份先落 .new-<TS>，rsync 校验（sha256 -c + 体积非零）全绿才 mv 成 backup-<TS> 并删其他 backup-*，任何时刻至少留一份完整；/data 空间预检 ≥12G 否则中止。覆盖 9 块（hermes-home/caches/memory-repo/home-web/opt/data-assets/etc/db+docker/清单签名）。当前主备份 /data/智妍的家/backup-20261224（11G，盘 49G 用 25%）。
§
9-11 点定时任务间隔 10 分钟（2026-12-24 哥哥立）：09:00 看板巡检(每日)、09:10 wiki-Lint(周一,9387e3f25dc8)、09:20 独立审计(周一,b6d74b841745)、09:30 wiki 自我进化(周一)、09:40 scout_pipeline(每日,系统cron)、09:50 vaultwarden 版本检查(周一,9c59439c2411)、10:00 health_covers(每日,系统cron)、10:10 hermes 版本检查(每月1号,1722e4088637)。区间外不动：wiki 每日编译 07:00、热点周报 08:30、wiki 归档/备份同步 周日 02:00/02:30、acme.sh 11:20。改 cron 用 crontab -l 合并式，禁整表替换。
§
记忆字符上限（2026-12-24）：MEMORY.md 与 USER.md 均 25000 字符（原 12000/4000）。两处落点：/root/.hermes/config.yaml 的 memory.memory_char_limit / memory.user_char_limit（必须用嵌套键 `hermes config set memory.memory_char_limit 25000`，写顶层键会在文件尾生成重复条目，需 `hermes config unset <顶层键>` 清掉）；代码默认值 hermes_cli/config_defaults.py 同步 2200/1375 → 25000/25000。超限拒写/批量合并/原子写/读取逻辑不变，只抬阈值。