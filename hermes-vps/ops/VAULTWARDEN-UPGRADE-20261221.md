# Vaultwarden 升级记录：1.37.5 → 1.38.0

执行时间：2026-12-21 11:03–11:06（CST）
站点：https://pass.taoque.top
结果：**成功，数据零丢失，其他 13 个容器未受影响**

## 升级前后

| 项 | 升级前 | 升级后 |
|---|---|---|
| Vaultwarden | 1.37.5 | **1.38.0** |
| Web-Vault | 2026.10.1 | **2026.11.5** |
| 镜像 ID | `sha256:4fe17f41…` | `sha256:56a42f2a…` |
| 数据库 | SQLite `db.sqlite3`（WAL） | 同（未迁移，schema 兼容） |
| 数据 | 1 用户 / 50 条密码 / 0 组织 | 完全一致 |

## 为什么升

1.38.0（2026-12-20 发布）含**两项安全修复**，均为 Medium：

- Admin panel role changes — GHSA-mjm7-vhfm-hjp7（6.8）
- Account recovery enrollment — GHSA-9f85-5g8x-mrr8（5.7）

## 部署形态

- compose project `web`，文件 `/home/web/docker-compose.yml`
- 服务定义：`image: vaultwarden/server:latest`、`restart: always`、网络 `web_default`、无端口映射（走 nginx 反代）
- 数据：bind mount `/home/web/html/pass.taoque.top/bitwarden/data → /data`
- 自带 HEALTHCHECK（`/healthcheck.sh`）

## 步骤（实际执行）

```bash
# 0. 记录回滚锚点 + 拉镜像（不停机）
docker inspect vaultwarden --format '{{.Image}}'            # 旧镜像 ID
docker pull vaultwarden/server:latest
docker run --rm vaultwarden/server:latest /vaultwarden --version   # 确认 1.38.0

# 1. 停容器（让 WAL 安全 checkpoint）
docker stop vaultwarden

# 2. 备份（含 -wal/-shm，保留 uid 82）
cp -a /home/web/html/pass.taoque.top/bitwarden/data /root/backups/vaultwarden-20261221-110352/data

# 3. 校验备份
sqlite3 <backup>/db.sqlite3 "PRAGMA integrity_check;"        # ok

# 4. 重建（只动 vaultwarden 一个服务）
cd /home/web && docker compose up -d --force-recreate vaultwarden

# 5. 等 healthy（约 45 秒）
docker inspect vaultwarden --format '{{.State.Health.Status}}'
```

## 验证结果

| 检查 | 结果 |
|---|---|
| 容器状态 | `Up (healthy)`，`RestartCount=0` |
| 版本 | 1.38.0 / Web-Vault 2026.11.5 |
| 启动日志 | 无 error/warn/panic，无迁移失败 |
| SQLite | `integrity_check` = ok |
| 数据 | users=1 / ciphers=50（与升级前一致）|
| `/identity/accounts/prelogin` | 200 |
| Web vault `index.html` | 200（23KB），JS 资源正常 |
| 其余 13 个容器 | 全部 Up / healthy，无一异常 |
| 7 个站点 | pass/guanfu/www/komari/sub/subs 200，hermes 302（正常跳登录）|

## 回滚

```bash
cd /home/web
docker compose stop vaultwarden
docker tag sha256:4fe17f415f90087377d37c755e0ea3cf189dcc6794e49cdd2a9adbb4937d9e1f vaultwarden/server:rollback-1.37.5
# 临时把 compose 的 image 指向 rollback-1.37.5，或：
docker rm -f vaultwarden
docker run -d --name vaultwarden --network web_default --restart always \
  -v /home/web/html/pass.taoque.top/bitwarden/data:/data \
  vaultwarden/server:rollback-1.37.5
```

若数据也需回退：停容器后用 `/root/backups/vaultwarden-20261221-110352/data` 覆盖 `/data`（升级未改 schema，通常不需要）。

备份：`/root/backups/vaultwarden-20261221-110352/`（`data/` + `rollback-image.txt` + `container-config.json`）

> **2026-12-21 更新**：服务验证正常后，用户已自行手动备份，按指令删除服务器端备份。版本回滚仍可行——旧镜像 `sha256:4fe17f41…` 保留在本机 Docker 中；数据回退需用用户本地备份。

## 注意事项

1. **`ENFORCE_SINGLE_ORG_WITH_RESET_PW_POLICY` 默认值改为 `true`**（对齐 Bitwarden）。当前无组织（orgs=0），不受影响；将来建组织且启用重置密码策略时行为会不同，需要时显式设 `false`。
2. **客户端兼容**：1.38.0 创建的账户 / 升级到 V2 加密的账户，无法用 2026.10.1 之前的客户端。当前 Web-Vault 已是 2026.11.5。
3. **既有配置问题（非本次引入）**：容器未设 `DOMAIN` 环境变量，`/api/config` 返回 `"api":"http://localhost/api"`。Web vault 用相对路径所以正常；浏览器扩展 / 手机 App 若读取该字段可能连不上。需要时在 compose 里加 `environment: DOMAIN: https://pass.taoque.top`。
