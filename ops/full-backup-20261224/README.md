# 全量备份索引 — 2026-12-24

- **本体位置**：本机 `/data/智妍的家/backup-20261224/`（不入 git，体积约 11G）
- **内容清单**：同目录 `MANIFEST.txt`
- **校验**：逐块 `SHA256.*.txt.gz`，`cd` 到本目录后 `zcat SHA256.<块>.txt.gz | sha256sum -c -`
- **顶层校验**：`sha256sum -c SHA256SUMS.txt`
- **DB 基线**：`db/hindsight-baseline.txt`（memory_units = 310）
- **复原手册**：`/root/Hermes-Agent-Memory/ops/RECOVERY-RUNBOOK.md`

## 备份块

| 块 | 体积 |
|---|---|
| hermes-home（/root/.hermes 灵魂层） | 6.6G |
| root-caches（playwright/vite-plus/acme） | 1.1G |
| memory-repo（git 仓库） | 400M |
| home-web（站点+mysql+密钥服务） | 503M |
| opt-srv（/opt 全部） | 1.3G |
| data-assets（wiki + hindsight + GuanFu） | 480M |
| etc-config（systemd/证书/密钥/crontab） | 384K |
| db（hindsight pg_dump） | 5.7M |
| docker-images.tar（自构建镜像） | 370M |
| docker-volumes.tgz（具名卷） | 21M |

## 与上一版差异

- 上一版（2026-11-05）数据本体已丢失，仅剩索引与签名在 git 仓库
- 本版新增：Hindsight 记忆库、LLM-Wiki 知识库、GuanFu 项目、sing-box 配置
- 本版 docker save 只存自构建镜像，公有镜像清单见 `docker-images-list.txt`（可 pull 回来）
