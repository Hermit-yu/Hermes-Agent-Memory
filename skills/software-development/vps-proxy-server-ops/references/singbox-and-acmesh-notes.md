# sing-box 与 acme.sh 的实操坑表（VPS 代理服务端迁移类任务用）

## sing-box hyst2 inbound 字段（1.14.x 实测，逐字段 check 验证过）

最小可用形状：
```json
{
  "inbounds": [{
    "type": "hysteria2",
    "listen": "::",
    "listen_port": 57689,
    "users": [{ "name": "u1", "password": "...", "level": 0 }],
    "tls": {
      "enabled": true,
      "server_name": "example.tld",
      "certificate_path": "/path/fullchain.pem",
      "key_path": "/path/privkey.pem"
    }
  }],
  "outbounds": [{ "type": "direct" }]
}
```

实测可选字段（单独 `sing-box check` 全 PASS）：`up_mbps`、`down_mbps`、`bbr_profile`（值如 `conservative`）、`masquerade`（值如 `https://www.youtube.com/`，对应旧 hysteria 的 masquerade type=proxy url 伪装）。

实测不支持 / 易踩的：
- `users[].type` 不存在（密码认证是 hyst2 默认，不需要声明 type）
- `auth` 字段不存在（inbound 级没有 `auth.type`）
- `inbounds[].network` 字段不存在（hyst2 本身是 UDP，写 `"network":["udp"]` 会 decode 失败）
- **1.14 的 DNS server 是扁平对象（嵌套形才是被移除的 legacy）**：`dns.servers[]` 写字符串（`"223.5.5.5"`）或嵌套 `"server":{"type":"udp",...}` 都报 FATAL `legacy DNS server formats ... removed in sing-box 1.14.0`。正确形：`{"type":"udp","tag":"cf","server":"1.1.1.1"}`；DoH 为 `{"type":"https","server":"doh.example"}`（不带 scheme）。`strategy`（如 `"ipv4_only"`）写在 `dns` 顶层或 `dns.rules` 里，**不进 server 条目**。`dns.rules` 可带 `outbound` 字段按出站分 DNS。启用 dns 块后，带拨号目标的 outbound（direct/dns 等）需显式 `domain_resolver` 指向某 server（1.14.4 实测：漏了 check 失败，补上即过）。写带 dns/routing 的配置前必须 `sing-box check` 一次过才可用，报错文本里的 migration 链接（`sagernet.org/migration`）是版本差异的唯一权威（WHY：社区示例 1.11/1.12 嵌套形与 1.14 扁平形并存流传，照抄必炸；`sing-box check` 是唯一事实，且 check 与 mv 必须 `&&` 链式执行）。
- 不确定就逐字段 `sing-box check`，报错才是事实

方法规则：新增候选字段前先单字段 `sing-box check` 一遍，PASS 的才进最终配置。社区博客的 hysteria 字段和 sing-box 的字段经常对不上，实测是唯一事实。

装 sing-box 二进制：GitHub SagerNet/sing-box 最新 release，`sing-box-<ver>-linux-amd64.tar.gz`；解包后在 `<version>/` 子目录里（用 `find -name sing-box` 定位，别假设 `./sing-box`）；先 `ldd --version` 确认 glibc；`sing-box version` 必须含 `with_quic` tag。

## acme.sh v3.x 签发坑（Debian 13 上实测）

- **默认 CA 是 ZeroSSL 不是 Let's Encrypt**：不写 `--server letsencrypt` 会走 ZeroSSL（要 EAB + 先 register email，非交互必挂）。v2 时代默认 LE，v3 改了，必须显式钉 `--server letsencrypt`。
- 签发命令：`acme.sh --issue -d <domain> -w <webroot> --ecc --server letsencrypt`。`--ecc` 后不要再加 `--keylength`（加了触发 usage 报错）；也不要瞎加 `-n`（unknown option 触发 usage）；裸 `-d` 不带 `--issue` 子命令也会打 usage。触发 usage 帮助 ≠ 执行失败，要看输出里有没有 `Cert success`。
- 证书源目录：`/root/.acme.sh/<domain>_ecc/`（`<domain>.cer` 叶子、`fullchain.cer`、`ca.cer`、`<domain>.key`）。
- install-cert（v3）：`--key-file` / `--fullchain-file` / `--reloadcmd` 三个参数，**没有** `--reload-hook` / `--deploy-hook` / `--ca-fullchain-file`（v2/v3 命名不同，报错 Unknown parameter 并整条失败，连文件都不拷）。`--reloadcmd` 里写续期后自动重载新服务的命令；跑一次 install-cert 会立刻执行一次 reloadcmd，正好当验收。
- 装完必须 `acme.sh --list` 确认该域名在续期 cron 范围内，且 NextRenewTime 合理，否则自动续期是空的。
- 签发前必探 HTTP-01 链路（80 被 docker nginx 占着也照样能走，前提是 nginx 有 acme-challenge 路由 + 该 vhost 或 default 能按 Host 命中）：`mkdir -p <webroot>/.well-known/acme-challenge && echo probe > <file>`，然后 `curl -s -H "Host: <domain>" http://127.0.0.1/.well-known/acme-challenge/<file>` 原样取回 + 公网 DNS 指向本 IP + ufw 放行 80 入站，三条齐了再签。

## 原子切换与验证
- 新旧服务同端口：新 unit 只 `enable` 不 `start`，`systemctl stop` 旧 → `start` 新，秒级窗口。
- 成功证据 = 新服务日志里的真实业务连接行（user 名 + outbound 目标），`systemctl is-active` 不算。
- 环回 E2E：目标机本机起 sing-box 客户端（mixed inbound 127.0.0.1:PORT + hyst2 outbound → 127.0.0.1:server_port，`route.final` 指向 hyst2 outbound 名），`curl -x http://127.0.0.1:PORT https://<公网站>`；客户端 JSON 先 `sing-box check`（未 check 的配置不监听端口，curl 全 000 无报错）。
- 拆除面板：`docker inspect --format "{{json .Mounts}}"` 拿数据 bind 目录，连同容器（含 Exited 的旧版备份容器）、镜像、备份目录、`/root/.config/<panel>`、crontab 全清；nginx vhost 和 acme.sh 域条目保留（证书通路不属于面板）。拆完全机 `find -iname` + `pgrep` 复扫为空才算完。

## 独立版 Hysteria2 (apernet v2.x) 服务端字段（区别于 sing-box hyst2）

- 可用字段：`listen: :PORT`、`bbrProfile`（conservative/standard/aggressive，单核避开 aggressive）、`auth{type: password, password}`、`tls{cert, key}`、`masquerade{type: proxy, proxy{url, rewriteHost}}`、`bandwidth{up: 1 gbps, down: 1 gbps}`（带单位写法）、`quic{initStreamReceiveWindow, maxStreamReceiveWindow, initConnReceiveWindow, maxConnReceiveWindow}`。这些在 sing-box hyst2 里全不存在（sing-box 只有 `up_mbps`/`down_mbps`/`bbr_profile`，QUIC 窗口不可配）。
- 大窗口参考值（实测端到端可用）：stream 窗 `26843545`（~25.5MB）、connection 窗 `67108864`（64MB），init=max 同值。
- v2.x 无配置校验子命令：`hysteria test`/`check` 都不存在。验配置 = 起服务后 `journalctl -u <svc> | tail` 看 FATAL 行迭代。
- FATAL 速查：`tls:` 与 `acme:` 同设 → `cannot set both tls and acme`（用外部证书走 tls 块、删 acme 块）；`tls.cert: stat ... permission denied` → systemd `User=` 非 root 时证书路径权限链上任一目录 700 即穿不过去（`namei -l <path>` 逐层查），治法 = 服务用户专属证书目录（chown svcuser，privkey 600）+ 每日 cron：`cmp` 比对 acme.sh live 目录，变了才 cp+chown+`systemctl restart`。
- 独立版密码必须写在 config.yaml 里（无 sing-box 式外置密码通道），已知的可接受风险。
