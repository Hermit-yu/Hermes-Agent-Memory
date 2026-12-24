# 验收清单: 智妍的家 全量备份 (2026-11-05, rsync 版)
# 要求逐条编号, 裁判只认证据不认口头声明
1. 备份目录位于 /data 分区(中文父目录下 backup-20261105), 且 6 个内容块齐全: hermes-home, root-caches, home-web, opt-srv, etc-config, db
2. 灵魂层 hermes-home 含 SOUL.md, memories, skills, cron, state, sessions 六件核心目录/文件
3. honcho pg_dump 文件非 0 字节, 且含 13 张表(CREATE TABLE 计数), 基线 messages=685 已写入 pg-baseline.txt
4. docker 镜像 tar 存在且非空(自构建镜像必须 save, 不能靠 pull)
5. docker 具名卷 tgz 存在非空
6. etc-config 含 systemd 服务文件、letsencrypt、horizon 密钥目录(600 权限源)
7. 各块 SHA256 签名文件存在, 且逐块 sha256sum -c 全绿
8. 备份总盘口可查(du -sh), /data 余量充足不超载
