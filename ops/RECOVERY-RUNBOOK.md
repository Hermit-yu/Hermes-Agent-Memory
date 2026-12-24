# 换机复原手册 — Hermes-Agent 全量 (Full Restore Runbook)

> 最后全量同步: **2026-12-25（密钥包重打 + 就绪自检脚本）**；上一版 2026-11-05（全资产快照 v2）。
> 目标: 本机整体损坏时，在干净 VPS (Debian/Ubuntu, root) 上**一次 `git clone` + 一份全量包** 复原全部资产。

## 2026-12-25 就绪自检（新增，换机前 60 秒）

```bash
python3 scripts/recovery-check.py      # 逐项实测：密钥包能否解开 / 键是否齐 / 脚本路径是否活 / 工作件是否在
```
输出 `结论：可以换机 ✅` 才动手；任一 FAIL 先修。

**三步复原**：`git clone` → `bash hermes-vps/restore.sh <密钥包密码>` → 再跑一次 `recovery-check.py` 验收。实测 RTO 25–40 分钟（大头是 hermes 安装与首次启动验证）。

**密钥包**：`services/vault/hermes-secrets-<日期>.tar.gz.enc`（AES-256-CBC/PBKDF2 200000）。
重打：`bash scripts/vault-build.sh`（收录 .env / config.yaml / auth.json / SSH / acme / sub-store / install_id）。
密码：`/root/.hermes/vault-passwords/vault-current.txt` —— **这是唯一一份，必须离线另存**（纸质/密码管理器），本机报废时它跟着没。

**已知短板（2026-12-25 实测）**
1. 会话历史快照由 `scripts/state-snapshot.sh` 维护（VACUUM INTO + gzip，约 77MB，只留最新一份）；`hermes-memory-sync.sh` 检测超过 30 天自动刷新。2026-12-25 已刷新到 40,497 messages / 171 sessions。
2. 月度全量备份（11G）与本机在同一块盘 `/data`，整机报废时不可用；唯一离机冗余是 GitHub 上的仓库本体（含加密密钥包）。
3. **仓库是 PUBLIC**：人格、记忆、审计报告公开可读；密钥包虽加密，仍建议改私有。

## 2026-11-05 全资产快照（v2，新增）
- **大文件实体**（约 11G rsync 活目录块，不入 git）: 本机 /data 分区下中文目录(名含"的"字)的 `backup-20261224/`（最新版）
  - 10 块: hermes-home / root-caches / memory-repo / home-web(LDNMP+MySQL数据) / opt-srv / data-assets(wiki+hindsight+GuanFu) / etc-config(含 /etc/horizon 密钥 600 + sing-box) / docker-images(370M 自构建) / docker-volumes / db(hindsight pg_dump, 锚点 memory_units=310)
  - 校验: `cd 备份目录 && zcat SHA256.<块>.txt.gz | sha256sum -c -` 全 OK 才算完整
  - 清单: `MANIFEST.txt`（本仓 `ops/full-backup-20261224/` 有副本）
- **复原顺序**: 灵魂层 hermes-home → 目录还原 → docker load → compose up → pg_restore 恢复 hindsight(核对 memory_units=310) → crontab/systemd → DNS 切 + 证书重签 + ufw 快照
- 与 kejilion 旧分工的更新: 本次 v2 快照**把网站/基础设施也纳入了全量包**（home-web + docker + systemd + ufw 快照），换机直接用它，无需再找 kejilion 脚本

## 对称保证的边界
本仓的"双边对称"由 `hermes-vps/symmetry/verify.py` 机器校验 (非口头):
- **L→R 可复原**: 本地 `/root/.hermes` 每个持久文件 (排除运行态噪声: 锁/心跳/socket/venv/可重拉参考仓) 在仓库有同路径同内容副本
- **R→L 无孤儿**: 仓库每个文件都能映射回本地真实路径 (复原时知道落哪)
- 全对称 => `verify.py` 退出 0, 即可一次 clone 复原

## 仓库资产清单 (Hermes-Agent 核心, 已 verify 对称)
| 路径 | 内容 | 复原到 |
|---|---|---|
| `hermes-vps/memory/{MEMORY,USER}.md` | 长期记忆 live 版 (memories/ 子树) | `/root/.hermes/memories/` |
| `hermes-vps/MEMORY.md` / `hermes-vps/USER.md` | **顶层 Layer-1 记忆**（粘贴进提示词顶部, 与 memories/ 不同源, 两份都要） | `/root/.hermes/MEMORY.md` / `USER.md` |
| `hermes-vps/SOUL.core.md` (=SOUL.md) | 核心人格 | `/root/.hermes/SOUL.md` |
| `hermes-vps/runtime/config.yaml` | Hermes 全量配置 (密钥走 `${VAR}`, 无明文) | `/root/.hermes/config.yaml` |
| `hermes-vps/runtime/tools-manifest.txt` | 可重装工具/本体精确版本登记 | 照此重装 |
| `hermes-vps/plugins/` | honcho 插件源码 | `/root/.hermes/plugins/` |
| `hermes-vps/{cron,pending,state,backups}/` | 定时/暂存/心跳/备份 (12K 运行态) | `/root/.hermes/` 对应目录 |
| `services/state-snapshot/state-*.db.gz.enc` | **Hermes 本体对话连续性** (state.db 40,519 messages/171 sessions，VACUUM+gzip+AES，与密钥包同密码) | `/root/.hermes/state.db` |
| `services/state-snapshot/sessions-*.tar.gz` | 会话转储 | `/root/.hermes/sessions/` |
| `hermes-vps/.curator_backups/`（派生缓存） | **不入 git**（可再生）：skills 内容寻址缓存，历史版本曾内嵌共享 DB 活口令；换机只需 `mkdir -p /root/.hermes/.curator_backups/blobs` 占位，运行即自动重建 | restore.sh 已处理 |
| `hermes-vps/workspace/` | Hermes-Agent-Memory (含治理/项目/记忆归档, 已排 venv+参考仓) | `/root/.hermes/Hermes-Agent-Memory/` |
| `skills/` | 32 skill 全量 | `/root/.hermes/skills/` |
| `services/honcho/` | Honcho 栈配置 + PG 快照 | 见其 README |
| `services/vault/hermes-secrets-*.enc` | 加密密钥包 (**14 项**: SSH/.env/Telegram-honcho/LLM/acme/git-config/sub-store/nezha/**auth.json 凭据池**, 值不回显) | 解包回原路径 |
| `ops/system-crontab.txt` | 系统 crontab (acme.sh 每日续证 — 新机不重建证书会静默过期) | `crontab ops/system-crontab.txt` |
| `hermes-vps/restore.sh` | 一键复原脚本 | — |
| `hermes-vps/symmetry/verify.py` + `MANIFEST.json` | 双边对称校验器 (20 条目) + 结果 | — |

## 可重拉/可重装 (不进 git, 版本由 manifest 登记, 对称性=清单齐)
- **Hermes 本体** `/root/.hermes/hermes-agent` — 官方安装器重装, `hermes update` 追新 (manifest 登记当前 v0.21.5)
- **tools/** (ffmpeg/chromium/node/go/python/cua-driver/uv/ripgrep/agent-browser) — 各上游官方源按 manifest 版本重装
- **KPanel 参考源码** = `git clone https://github.com/kejilion/KPanel`
- **argon-theme** = `git clone https://github.com/solstice23/argon-theme.git`
- **Honcho/lancedb/pgvector 镜像** — registry 重拉

## 一次 clone 复原 (标准路径)
```bash
git clone git@github.com:Hermit-yu/Hermes-Agent-Memory.git /root/Hermes-Agent-Memory
cd /root/Hermes-Agent-Memory
bash hermes-vps/restore.sh "<密钥包密码>"   # 密码离线交付, 不入 git
hermes update                                  # 追最新本体 (或用 manifest 钉版本)
```
restore.sh 会自动: 还原 /root/.hermes 持久目录 (含顶层 MEMORY/USER.md + auth.json) → 解密密钥包 (sha256 校验 14 项) → 回填 honcho .env 密钥 + pg_restore → 灌回 state.db/sessions 对话连续性 → 装系统 crontab (acme 续证) → 打印自检。

## 网站/基础设施 (归 kejilion 脚本, 非本仓保证)
LDNMP + 5 域名站点 + web-mysql + WordPress + nezha + sub-store + ufw + DNS —— 这套由你的 kejilion 备份脚本单独负责。本仓不再为其做对称保证 (上单曾入的 web-mysql/WordPress 快照已撤回, 避免与 kejilion 双份脱节)。

## 硬性纪律 (本次踩过坑的)
- 明文密钥永不进 git: 值只出现在加密包内 / `.env`(600) / compose `${VAR}` 引用; 提交前 `verify.py` + D3 全树 grep 双保险
- 密钥包密码持久存于 `/root/.hermes/vault-passwords/hermes-secrets-20261023.txt` (600, 不在会被剪枝的 scratch 里)
- 每次换机后滚动: 新 IP 写 `ops/dns-notes.txt` + 旧 SSH 私钥在 GitHub 撤权 + 重打密钥包 (换新密码)
- 对称性验收 = 跑 `python3 hermes-vps/symmetry/verify.py` 退出 0, 不靠肉眼
