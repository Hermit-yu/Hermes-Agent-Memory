事故教训(2026-10-23)：清理主机凭据文件前必须先查近 7 天登录日志、用成功记录里的 key 指纹对齐，确认要删的记录是否仍被使用（注释名不可靠——当时按注释删掉 yuntong-mgr 记录，实际是哥哥家用登录 key；事后凭拆除记录里的完整 base64 按指纹 0DCZoMja 双向校验恢复）。旧 .bak 只含最早一条记录，不是全量兜底。
§
实际操作工作区固定：/root/Hermes-Agent-Memory/Workspace/（架构文件在父目录）；先完整阅读参考源码再动手改，反对直接在 /root 写新文件。当前项目：墨白 (Ink-White / Mo-Bai)。
§
139.28.232.33 hysteria2 走 UDP 57689(QUIC)，ufw 已放行。教训：ufw 改规则后必须当场 canary 验证（两次翻车：139 误全拒/167 enable 被管道吞掉），未验证=未生效；canary 已编码为 scripts/ufw-canary.sh。watcher 端口事件要同时扫 TCP+UDP（ss -tlnp 与 -ulnp）。
§
云瞳平台(2026-10-23 全拆)：本机与 139 均无实物。仅遗留：DNS yuntong.taoque.top 仍指 38.14.254.100（未下线，彻底关停需另改 DNS）；SSHD 99-hardening.conf 保留（全局安全项）。
§
方法论/流程/架构类准则默认蒸馏成跨项目底层 skill（现=software-development/engineering-framework，KPanel 思想级蒸馏，AGPL 不抄码/字段名/JSON shape/文档措辞）；项目专属不变量才下沉项目内。新方法论照此两层分，别锁进单项目 skill。
§
PHP RCE(CVE-2026-109618/19)已处置(10-22)：38/139 php 已升 8.5.12，回滚锚点 kjlion/php:8.3.31-rollback-20261022 与 139 php:8.4.27-rollback-20261022；php74 已 stop+restart=no；167 已过期不续费。细节见 Hindsight。
§
换机恢复 kit(2026-12-25 重打)：ops/RECOVERY-RUNBOOK.md + scripts/recovery-check.py（就绪自检，exit0=可换机）+ scripts/vault-build.sh（重打密钥包）。密钥包 services/vault/hermes-secrets-<日期>.tar.gz.enc（AES-256-CBC/PBKDF2 iter 200000，解包必须带 -iter 200000，否则报错当损坏）；密码唯一副本 /root/.hermes/vault-passwords/vault-current.txt（600，不入 git，需离线另存）。复原：clone → bash hermes-vps/restore.sh <密码> → 再跑 recovery-check；演练实测 RTO 25-40 分钟。已知短板：state 快照陈旧(历史回退)、月备份同机、仓库 PUBLIC。纪律：明文密钥永不进 git，提交前 D3 全树扫；ufw 改完当场 canary。换机后：新 IP 写 ops/dns-notes.txt + 旧私钥 GitHub 撤权。
§
交付质量门（2026-10-26 视频任务确立，跨任务适用）：成品交付前多轮自审+迭代（抽帧/全量对账，修完复验）；自取素材（配乐/参考）核实版权并署名；成品与参考素材同目录区别命名。
§
vp 工具链（Vite+，/root/.local/share/vite-plus/bin/vp）正式命名「全栈工具箱」：全栈编程核心工具链，任何时候不得删除（连同 ~/.cache/ms-playwright）。删过 580M 验证项目 vp-demo 但工具箱保留；相关 skill=software-development/vibestart-fullstack-coding。
§
仓颉(cangjie-skill)+女娲(huashu-nuwa) 两元 skill 在 /root/.hermes/skills/ 全局（仓颉=长内容蒸馏成可执行 skill，女娲=人物思维框架蒸馏）；仓颉产出 eval 符合 darwin 格式。
§
倪海厦视角 skill：/root/.hermes/skills/ni-haixia-perspective/（514 份一手 md，源 gitee nihaixia/hantang-nihaixia）。
§
Skill 表述精简杠杆（writing-for-agents）：description 是常驻指针每个词都花钱→触发词 1 分支 1 词、砍同义重复、否定式改正向；假阳性（hard guardrail/模板共用行）不剪。超 500 字与缺失 description 现已由 scripts/agent-text-lint 的 skill_catalog 检查兜底。
§
sn-* SenseNova 技能库（37 skill，源 OpenSenseNova/SenseNova-Skills）：共享 env 在 sn-env/.env 软链各目录（git 里存链接本体 mode 120000，密钥不进 git）；key 复用 HERMES_CUSTOM_APIHUB_AGNES_AI_COM_API_KEY；pip 依赖全装（唯 deepxiv-sdk 失败）；sn-search-image 需 Serper 未配。长线任务（调研→报告→PPT→视频）优先 sn- 流水线。注意：sn- 目录是同步来的，本地改 description 会在下次 sn-update 时被覆盖。
§
Hermes 主模型=sensenova-6.9-flash（custom provider token.sensenova.cn/v1，key=HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY，别名 sensenova/-flash/-img 在 config.yaml）；备用 fallback=Api.agnes-ai.cn / agnes-3.0-flash（key=HERMES_CUSTOM_API_AGNES_AI_CN_API_KEY，12-29 实测 live ready 2.2s）。fallback 的 provider 名必须等于 custom_providers.name 否则静默失效，验法=hermes fallback check --live。updates.check 必须保持 false：开启时每次 CLI 调用后台 git fetch，42k 提交仓库拖垮整机（hermes --help 120s 超时先例）。每周一 10:10 cron 1722e4088637 只跑 update --check 不自动升级（monitor 脚本，版本变才唤醒）。可免确认直接调 sensenova 接口，出图先小测。
§
网络优化项目交付标准（Network-VNO-AI）：所有功能必须实际运行验证（菜单/CLI/JSON 有效/无机器文/备份回滚/执行报告）并记录真实结果，骨架/桩不算交付；测速真实记录（0 Mbps 也照实记）。文件命名固定 /opt/Network-VNO-AI/。
§
Horizon 新闻雷达(/opt/horizon)：docker compose 一次性流水线（跑完 exit 0）；AI=data/config.json provider=openai/model=agnes-3.0-flash；密钥 /etc/horizon/horizon.env(0600)；client.py 带浏览器 UA 绕 WAF（改后需 compose build）；Agnes 免费档 429 自动重试；crontab 每日 8 点抓 24h + Hermes cron ec3f986cb48f 周一 8:30 跑 168h 出《AI 科技圈热点简报》存 /opt/AI NEWS/ 附 MEDIA。未决：horizon.taoque.top 无 CF DNS 记录、证书未签（纯流水线无 web 界面，域名待确认）。
§
智妍手账本（skill=zhiyan-shouzhangben，哥哥 11-05 立）：账本 /root/.hermes/mistake-ledger/LEDGER.md + tally.py（唯一事实源重算累计列，⛔绝不 awk 手算）。失误 -5/做对 +2/基准 100/同族复犯额外 -5。每周独立复核 cron b6d74b841745（09:20 周一，spec=/root/.hermes/dual-review/weekly-audit-prompt.md，只认证据不认自我声明）。双模型复核 skill=dual-model-review（judge.py）成品交付前必跑。
§
report_gate 草稿处置（2026-12-13 立）：治理审核草稿（review-log）默认跑完即删不入库（REPORT_GATE_KEEP=1 才留，.gitignore 已屏蔽目录），除非哥哥特别要求存知识库。
§
YunSu(云速) 网络优化(11-08)：/opt/YunSu/ + GitHub Hermit-yu/Yunsu(master,SSH)。detect 实测(bw/RTT/核/内存/CC)→recommend BDP→autotune 闭环（回退>30% 自动回滚）。实测 139 bw=2137/rtt=14.9ms，45 bw=847/rtt=4.4ms，45 闭环 +19%。同键冲突默认阻断需 --force。139 是境外 DC（离 1.1.1.1=1.5ms，8.8.8.8 被污染返回 baidu IP，阿里 223.5.5.5 通/114 不通），139 sing-box 保持全直连（哥哥明确不分流）。配置 yunsu.conf(139)/yunsu-45.conf。坑：sing-box 1.14 移除 legacy DNS server 格式（1.12 deprecate），写 DNS 配置查新文档。
§
139 隧道服务端当前=sing-box hyst2：systemd sing-box-hyst2.service（active+自启），配置 /etc/sing-box/hyst2.json（in-band DNS cf1/cf2+domain_resolver+log warning，密码外置）。坑：inbound 只认 up_mbps/down_mbps，写 gbps 会 FATAL "unknown field" 拒启动（11-08 翻车后备份 hyst2.json.bak-upgbps-20261108）。独立版 Hysteria2 v2.12.3 备用：/usr/local/bin/hysteria + /etc/hysteria/config.yaml（YAML 可写 gbps）+ hysteria-server.service（已 disable），证书 /etc/hysteria/certs/（cron 每日 08:50 h2-cert-sync.sh 同步 acme.sh）。45 客户端=sing-box h2 127.0.0.1:7890 /tmp/sb-h2-client-45.json（非 systemd，setsid 拉起）。切换：stop sing-box-hyst2 启 hysteria-server，反向同理。基线：经隧道 CF 中位 ~156ms。
§
139 延迟优化成果(11-08)：sing-box 加 DNS(1.1.1.1/1.0.0.1 udp)+cache_capacity 20000+optimistic+domain_resolver=cf1(1.14 强制)+log warning。45 经隧道 CF TTFB p90 334.7→189.2ms，加载惩罚 +5.4→+1.0ms。sing-box 1.14 三坑：①raw_inbound 不存在（quic-go fork 自动 GSO）②DNS server 条目禁写 strategy（属 dns 顶层）③配 DNS 后 dial 出站必须显式 domain_resolver。resolv.conf VPS 商托管只读；busy_poll/udp_mem/netdev_budget 在 139 单核机 A/B 实测无收益已回滚。
§
38(taoque) 证书三套管理方(11-10 理清)：①acme.sh(/root/.acme.sh) 管 komari/pass/www→/home/web/certs/*_cert.pem（cron 每日 11:20）；②docker certbot(sub-taoque-cert-renew.timer) 管 sub/subs→/home/web/certs/live/；③宿主 certbot=迁移前僵尸遗留，已清除（timer mask+目录删，备份 /root/backup/letsencrypt-host-legacy-20261110.tgz）。坑：certbot conf [webroot_map] 逐域名行优先级高于顶层 webroot_path；nginx 容器 acme 路由 root=/var/www/letsencrypt 实挂宿主 /home/web/letsencrypt。
§
sysctl 单文件惯例（11-10 哥哥立）：每台机器只留 /etc/sysctl.d/90-netopt.conf 一份，只保留实测有用参数，多份互相覆盖视为故障源。YunSu 脚本=标记块模式（[BEGIN/END hyst2-netopt]，apply 只合并自己那段，回滚只删块不删文件）。配置卫生总则：先查清哪些活着哪些遗留，活的保留，遗留备份后清除。
§
hermes.taoque.top 控制台(11-11)：hermes-dashboard.service 绑 172.18.0.1:9119，nginx 容器反代(WS)，basic_auth=hermes/密码在 /root/key/hermes-dashboard-20261110.txt(0600)；dashboard.public_url=https://hermes.taoque.top（Host 白名单漏配→400）；证书 docker certbot 管（-0001 后缀因预建占位目录）；同期修复 komari/pass/www 单证书缺中间 CA（切 fullchain+acme.sh 钩子同步）。
§
橘猫面板(11-24 全拆)留存经验：KPanel AGPL 独立重构=单根 Go module+宿主 root agent(Unix socket 白名单 dispatcher)+非特权 web panel+单文件前端。三坑：ANSI/OSC 转义被当文字→xterm.js 真模拟器；中文跨 SSE 帧切 U+FFFD→跨帧 TextDecoder({stream:true})；输入吞 CJK→xterm onData 接管 IME。PTY 全局 16 会话上限，测试残留孤儿会话顶满致 409。
§
视频下载(12-21 哥哥立)：一律下 /data/Video/（已写入 /root/.config/yt-dlp/config 默认模板）；yt-dlp=/usr/local/bin/yt-dlp(2026.12.12 独立二进制)；YouTube 提取必须装 deno（/usr/local/bin/deno 2.9.9），否则报 bot 验证；config 内置 player_client 多 client 轮换。/root/.hermes/tools/node-26.7.0 被 sub-store 服务硬编码引用，不可删。
§
长期知识库（12-22 立）：/data/Hermes-Agent-KnowledgeBase/wiki，skill=llm-wiki。「以前怎么配的/怎么解决的/为什么这么定」先读 wiki/index.md 定位再查页；Hermes 官方文档 254 篇全文在 raw/docs/ 可 grep。查明白一件事按 SCHEMA 模板写进 queries/ 沉淀。5 个 cron 维护（每日编译/每周 Lint/每周自我进化/每周归档/每周备份同步）。
§
每月全量备份(12-24 建)：/root/.hermes/scripts/fullbackup-monthly.sh + cron 每月 1 号 03:00，日志 /var/log/fullbackup-monthly.log。硬规则：新备份先落 .new-<TS>，rsync 校验（sha256 -c+体积非零）全绿才 mv 成 backup-<TS> 并删其他 backup-*；/data 空间预检 ≥12G 否则中止。覆盖 9 块（hermes-home/caches/memory-repo/home-web/opt/data-assets/etc/db+docker/清单签名）。
§
定时任务 10 分钟网格（12-24 立，12-28 落地）：09:00 看板巡检(每日)、09:10 wiki-Lint(周一)、09:20 独立审计(周一)、09:30 wiki 自我进化(周一)、09:40 scout_pipeline(每日)、09:50 vaultwarden 检查(周一)、10:00 health_covers(每日)、10:10 hermes 版本检查(周一)、10:20 agent-text-lint 周检(周一)、10:30 每周 prune(周一)、10:40 园丁例程(周一)。区间外：02:00/02:30 wiki 归档/备份(周日)、03:00 全量备份(1号)、03:30 hindsight、04:00 memory-sync、04:30 backup_hindsight、07:00 wiki 编译、08:00 horizon、08:30 热点周报(周一)、11:20 acme。改 cron 必须 crontab -l 合并式，禁整表替换（12-25 02:01 restore.sh step5 整表替换丢 7 条已修 commit 601990e；lint 新增 cron_live 读真 crontab 断言 + crontab_writers 拦 crontab <file>）。12-28 调：quality_fill_loop TARGET 1000→3000；kanban_round_dispatch 5 * * * * → 5 0,3,6,12,15,18,21 * * *（3 小时一轮，避开 09:00 网格）；resource-monitor 不动。备份只留 crontab.bak-20261224-130600（10 条）。
§
记忆字符上限：MEMORY.md 与 USER.md 均 65535 字符（12-24 立 25000，12-28 哥哥改 65535）。落点：/root/.hermes/config.yaml 嵌套键 memory.memory_char_limit / memory.user_char_limit（必须 `hermes config set memory.memory_char_limit 65535`，写顶层键会生成重复条目需 unset 清）；代码默认值 hermes_cli/config_defaults.py 同步改（改完是本地 dirty 文件，update 会 autostash 保留）。运行中 agent 的 MemoryStore 在 agent_init 建好，新值要等新 agent（网关空闲 TTL 回收或重启）才生效。超限拒写/批量合并/原子写逻辑不变。display.prompt_suggestions 已设 false（Telegram 本来就不触发，仅为桌面/TUI 省心）。
§
Hermes CLI 沙箱隔离坑(12-24 实测)：`HERMES_HOME=<临时目录> hermes chat -q` 起不来——网关按 profile 名复用（host gateway 已服务 default），报「gateway exited with status 0 before it could serve」；要隔离实验必须用 `hermes --profile <新profile> chat -q "..." --oneshot -Q --max-turns N`（新建 profile 立即被网关服务，无需重启）。新 profile 的 skills/ 是实物拷贝不是软链，可整目录替换为空/软链。另：`--oneshot`/`-Q` 单查询模式下远端 git push 被审批门拦下（本地 commit 正常），测「推送成功」类任务要另设判据。
§
hindsight 记忆系统（12-25 接入，skill=hindsight-memory-ops）：质量门 gate.py G1-G6（只收重要+有实际作用，REJECT 写 rejects.jsonl）；自动链路 hindsight-daily.sh cron 517993b8f0ab 每日 03:30 绿静默红播报；召回入口 recall.py（semantic≥0.45）。
§
智妍的工具箱（2026-12-28，按土豆姐方法论 P0 落地）：control-vps（scripts/control-vps，/usr/local/bin 软链）子命令 doctor/health/lint/cron/verify/backup/recovery/all，--json，只读；配套 skill-eval.py、verify-ledger.py（/root/.hermes/verify-ledger.tsv）、cron-prune.py（cron 858e8471c0f7 周一 10:30）、memory-hygiene.py、gardener.py（cron bdd597e238ac 周一 10:40）、kanban-brief*、report-template/lint、hermes-version-check.sh（monitor）；profile 6→3（cto-zhiyan/fullstack-sunyeon/qa-hyomin，备份 /root/backup/profiles-20261228.tar.gz）。完整地图见 wiki 页 entities/zhiyan-toolbox.md。坑：verify 的 cwd 要 /data/hindsight；recovery 不在 all 里；restore.sh pre-backup 已改 /tmp。
§
Hindsight 清理规则（2026-12-28 哥哥令）：发现旧版本/不正确/与事实不符的记忆条目直接删除（不等确认），同时修源头（MEMORY.md / 文档原文 / ingest-state 哈希），否则下次入库会再进来。已删 4 条 toolbox 错误记忆（归属写成土豆姐、路径写成 /root/.hermes/scripts/control-vps）。
§
Hermes v1.1.2 升级（2026-12-28，43 分钟，commit d8778557d325，stable 通道）：报告 reports/hermes-upgrade-20261228/（commit c8f9d59，更正 a3b4e3c）；网关等会话空闲才自重启，留 .git/hermes-update.lock（flock 无害）。v1.1.0 默认值：cron.proactive=true、lsp.enabled=false、终端命令不再看到 HERMES/插件密钥（需 terminal.env_passthrough）；prompt_suggestions 只对 cli/tui/desktop 生效，Telegram 跳过（已设 false）。
§
会话与记忆规矩（2026-12-28 调研立，报告 reports/context-memory-research-20261228/）：①换任务就开新会话；同一任务被纠正两次还错也重开，先写 brief。②下一步噪声大（批量抓取/长命令）派子任务，只要结论。③记忆只写「下次还会用、现在不写就丢」：user/feedback/project/reference 四类；不写代码能推出来的、已写过的、会过期的、一次性的。④写规则要带「怎么知道它成立」。⑤错的记忆会被每个新会话读到，发现就删并修源头。
§
观复战役的搜索核验类任务创建时限统一按 30 分钟上限（原 20 分钟常不够，12-31 哥哥指令；每日 09:00 看板巡检 cron 记录）。