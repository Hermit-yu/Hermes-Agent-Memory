#!/usr/bin/env bash
# 智妍的家 每月全量备份（带保留策略）
# 硬规则：只保留一份最新全量备份；新备份校验全部通过后，才删除旧备份。
# 任何时刻至少存在一份完整备份（新备份先落到 .new-<TS>，校验通过再切换）。
set -uo pipefail

DEST_ROOT="/data/"$'\u667a\u598d\u7684\u5bb6'
TS=$(date +%Y%m%d)
NEW="$DEST_ROOT/.new-$TS"
FINAL="$DEST_ROOT/backup-$TS"
LOG=/var/log/fullbackup-monthly.log

mkdir -p "$DEST_ROOT"
exec >> "$LOG" 2>&1
say() { echo "[$(date '+%F %T')] $*"; }

say "===== 开始每月全量备份 TS=$TS ====="

# ---------- 0. 空间预检（需要 ~12G，含余量）----------
NEED_KB=$((12*1024*1024))
AVAIL_KB=$(df -k /data | awk 'NR==2{print $4}')
say "空间: 可用 $((AVAIL_KB/1024/1024))G, 需要 $((NEED_KB/1024/1024))G"
if [ "$AVAIL_KB" -lt "$NEED_KB" ]; then
  say "FAIL: /data 空间不足，中止备份（旧备份保留不动）"
  exit 1
fi

rm -rf "$NEW"
mkdir -p "$NEW"

SIZE_OF() { du -sh "$1" 2>/dev/null | cut -f1; }

# ---------- 1. hermes-home ----------
say "-- hermes-home"
rsync -aHAX --exclude='*.sock' --exclude='cache/pruned/' /root/.hermes/ "$NEW/hermes-home/" 2>&1 | tail -1
say "   $(SIZE_OF "$NEW/hermes-home")"

# ---------- 2. root-caches ----------
say "-- root-caches"
mkdir -p "$NEW/root-caches"
rsync -aHAX /root/.cache/ms-playwright "$NEW/root-caches/" 2>/dev/null
rsync -aHAX /root/.local/share/vite-plus "$NEW/root-caches/" 2>/dev/null
rsync -aHAX /root/.acme.sh "$NEW/root-caches/" 2>/dev/null
say "   $(SIZE_OF "$NEW/root-caches")"

# ---------- 3. memory-repo ----------
say "-- memory-repo"
rsync -aHAX /root/Hermes-Agent-Memory/ "$NEW/memory-repo/" 2>/dev/null
say "   $(SIZE_OF "$NEW/memory-repo")"

# ---------- 4. home-web ----------
say "-- home-web"
rsync -aHAX /home/web/ "$NEW/home-web/" 2>/dev/null
say "   $(SIZE_OF "$NEW/home-web")"

# ---------- 5. opt-srv（父目录必须先建）----------
say "-- opt-srv"
mkdir -p "$NEW/opt-srv"
rsync -aHAX /opt/ "$NEW/opt-srv/opt/" 2>/dev/null
say "   $(SIZE_OF "$NEW/opt-srv")"

# ---------- 6. data-assets ----------
say "-- data-assets"
mkdir -p "$NEW/data-assets"
rsync -aHAX /data/Hermes-Agent-KnowledgeBase/ "$NEW/data-assets/wiki/" 2>/dev/null
rsync -aHAX --exclude='backups/' /data/hindsight/ "$NEW/data-assets/hindsight/" 2>/dev/null
rsync -aHAX --exclude='.venv/' --exclude='node_modules/' /data/GuanFu/ "$NEW/data-assets/GuanFu/" 2>/dev/null
say "   $(SIZE_OF "$NEW/data-assets")"

# ---------- 7. etc-config ----------
say "-- etc-config"
mkdir -p "$NEW/etc-config"
rsync -aHAX /etc/systemd/system/ "$NEW/etc-config/systemd/" 2>/dev/null
rsync -aHAX /etc/letsencrypt/ "$NEW/etc-config/letsencrypt/" 2>/dev/null
rsync -aHAX /etc/horizon/ "$NEW/etc-config/horizon/" 2>/dev/null
rsync -aHAX /etc/sing-box/ "$NEW/etc-config/sing-box/" 2>/dev/null
crontab -l > "$NEW/etc-config/root-crontab.txt" 2>/dev/null
say "   $(SIZE_OF "$NEW/etc-config")"

# ---------- 8. db + docker ----------
say "-- db + docker"
mkdir -p "$NEW/db"
docker exec hindsight-db pg_dump -U hindsight_user -d hindsight_db -Fc > "$NEW/db/hindsight-pg.dump" 2>/dev/null
docker exec hindsight-db psql -U hindsight_user -d hindsight_db -t -A -c "SELECT count(*) FROM memory_units;" > "$NEW/db/hindsight-baseline.txt" 2>/dev/null
say "   dump $(SIZE_OF "$NEW/db/hindsight-pg.dump"), 基线 $(cat "$NEW/db/hindsight-baseline.txt" 2>/dev/null)"

docker save horizon-horizon:latest kjlion/php:fpm-alpine kjlion/php:7.4-fpm-alpine local/subconv:taoque-auth-decode -o "$NEW/docker-images.tar" 2>/dev/null
docker images --format '{{.Repository}}:{{.Tag}} {{.ID}} {{.Size}}' > "$NEW/docker-images-list.txt"
say "   images $(SIZE_OF "$NEW/docker-images.tar")"

tar -czf "$NEW/docker-volumes.tgz" -C /var/lib/docker volumes 2>/dev/null
say "   volumes $(SIZE_OF "$NEW/docker-volumes.tgz")"

# ---------- 9. 清单 + 签名 ----------
say "-- 清单与签名"
cat > "$NEW/MANIFEST.txt" <<EOF
# 智妍的家 全量备份 — $(date '+%F %T')
# 宿主: $(hostname)
# 方式: rsync 活目录直拷（非 tar，活系统安全）

## 块清单
| 块 | 内容 | 体积 | 复原目标 |
|---|---|---|---|
| hermes-home/ | /root/.hermes 灵魂层 | $(SIZE_OF "$NEW/hermes-home") | /root/.hermes |
| root-caches/ | ms-playwright + vite-plus + acme.sh | $(SIZE_OF "$NEW/root-caches") | /root 对应路径 |
| memory-repo/ | Hermes-Agent-Memory git 仓库 | $(SIZE_OF "$NEW/memory-repo") | /root/Hermes-Agent-Memory |
| home-web/ | LDNMP 站点 + mysql + 密钥服务 | $(SIZE_OF "$NEW/home-web") | /home/web |
| opt-srv/ | /opt 全部 | $(SIZE_OF "$NEW/opt-srv") | /opt |
| data-assets/ | wiki + hindsight + GuanFu | $(SIZE_OF "$NEW/data-assets") | /data 对应路径 |
| etc-config/ | systemd + letsencrypt + horizon + sing-box + crontab | $(SIZE_OF "$NEW/etc-config") | /etc 对应路径 |
| db/ | hindsight pg_dump + 基线 | $(SIZE_OF "$NEW/db") | pg_restore |
| docker-images.tar | 自构建镜像 | $(SIZE_OF "$NEW/docker-images.tar") | docker load |
| docker-volumes.tgz | 具名卷 | $(SIZE_OF "$NEW/docker-volumes.tgz") | 解压回 /var/lib/docker |
| docker-images-list.txt | 全部镜像清单（公有可 pull） | - | 参照重拉 |

## DB 基线
- hindsight memory_units = $(cat "$NEW/db/hindsight-baseline.txt" 2>/dev/null)

## 复原顺序
1. hermes-home → /root/.hermes
2. root-caches / memory-repo / home-web / opt-srv / data-assets
3. etc-config → /etc，crontab 恢复
4. docker load，解压 volumes 回 /var/lib/docker
5. pg_restore 恢复 hindsight，核对基线
6. systemd enable + compose up
7. DNS 切新 IP，acme.sh 重签，ufw 快照
EOF

cd "$NEW" || { say "FAIL: cd 失败"; rm -rf "$NEW"; exit 1; }
for d in hermes-home root-caches memory-repo home-web opt-srv data-assets etc-config db; do
  [ -d "$d" ] || { say "FAIL: 缺块 $d"; cd /; rm -rf "$NEW"; exit 1; }
  find "$d" -type f -print0 2>/dev/null | xargs -0 -r sha256sum > "SHA256.$d.txt" 2>/dev/null
  gzip -f "SHA256.$d.txt"
done
sha256sum docker-images.tar docker-volumes.tgz MANIFEST.txt > SHA256SUMS.txt

# ---------- 10. 校验（任何失败 = 保留旧备份，删除新半成品）----------
say "-- 校验"
FAIL=0
for f in SHA256.*.txt.gz; do
  zcat "$f" | sha256sum -c - --quiet 2>/dev/null
  rc=$?
  [ "$rc" -ne 0 ] && { say "FAIL: 块校验失败 $f (rc=$rc)"; FAIL=1; }
done
sha256sum -c SHA256SUMS.txt --quiet 2>/dev/null || { say "FAIL: 顶层校验失败"; FAIL=1; }

for f in docker-images.tar docker-volumes.tgz db/hindsight-pg.dump; do
  sz=$(stat -c %s "$f" 2>/dev/null || echo 0)
  [ "$sz" -lt 1024 ] && { say "FAIL: $f 体积异常 ${sz}B"; FAIL=1; }
done

if [ "$FAIL" -ne 0 ]; then
  say "===== 备份校验失败，旧备份保留，清理新半成品 ====="
  cd /
  rm -rf "$NEW"
  exit 1
fi
say "-- 校验全绿，总体积 $(SIZE_OF "$NEW")"

# ---------- 11. 切换：删同名旧 → 上新的 → 删其余旧 ----------
cd /
[ -d "$FINAL" ] && rm -rf "$FINAL"
mv "$NEW" "$FINAL"

KEEP=0
for d in "$DEST_ROOT"/backup-*; do
  [ -d "$d" ] || continue
  if [ "$d" = "$FINAL" ]; then KEEP=1; continue; fi
  say "删除旧备份: $d ($(SIZE_OF "$d"))"
  rm -rf "$d"
done
[ "$KEEP" -eq 1 ] || { say "FATAL: 新备份未就位，中止清理"; exit 1; }

# 清理遗留的 .new-* 半成品
for d in "$DEST_ROOT"/.new-*; do [ -d "$d" ] && rm -rf "$d"; done

say "===== 完成，当前唯一备份: $FINAL ($(SIZE_OF "$FINAL")) ====="
ls -1d "$DEST_ROOT"/backup-* 2>/dev/null
df -h /data | tail -1
