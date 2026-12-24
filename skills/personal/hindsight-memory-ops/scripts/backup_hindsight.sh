#!/usr/bin/env bash
# Hindsight 记忆库每日备份：全量 pg_dump + 可读文本导出 + 同步进记忆仓库
# crontab: 30 4 * * * /data/hindsight/backup_hindsight.sh >> /data/hindsight/backups/backup.log 2>&1
set -euo pipefail

BK=/data/hindsight/backups
REPO=/root/Hermes-Agent-Memory/hermes-vps/hindsight
TS=$(date +%Y%m%d)
mkdir -p "$BK" "$REPO"

# 1. 全量二进制备份（可完整恢复）
docker exec hindsight-db pg_dump -U hindsight_user -d hindsight_db -Fc > "$BK/hindsight-$TS.dump"

# 2. 可读文本导出（进 git，人可看可检索）
docker exec hindsight-db psql -U hindsight_user -d hindsight_db -t -A -c \
"SELECT coalesce(json_agg(json_build_object('type',fact_type,'text',text,'proof',proof_count) ORDER BY created_at),'[]') FROM memory_units;" \
> "$BK/memory_units-$TS.json"

# 3. 清理 7 天前
find "$BK" -name 'hindsight-*.dump' -mtime +7 -delete
find "$BK" -name 'memory_units-*.json' -mtime +7 -delete

# 4. 最新文本同步进记忆仓库（供 git 追踪）
cp -f "$BK/memory_units-$TS.json" "$REPO/memory_units.json"

COUNT=$(docker exec hindsight-db psql -U hindsight_user -d hindsight_db -t -A -c "SELECT count(*) FROM memory_units;")
SIZE=$(du -h "$BK/hindsight-$TS.dump" | cut -f1)
echo "$(date '+%F %T') 备份完成: $COUNT 条记忆, dump=$SIZE"
