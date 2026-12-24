#!/usr/bin/env bash
# vault-build.sh — 重打换机密钥包（AES-256-CBC / PBKDF2 200000）
#
# 用法： bash scripts/vault-build.sh [YYYYMMDD]
#   密码来源：$VAULT_PASS_FILE（默认 /root/.hermes/vault-passwords/vault-current.txt）
# 产出：services/vault/hermes-secrets-<日期>.tar.gz.enc + 屏幕打印条目数与 sha256
#
# 收录：.env / config.yaml / auth.json / honcho.json / SSH 密钥 / acme 账户 /
#       sub-store 数据 / nezha agent 配置 / git 全局配置 / web-mysql 凭据
# 纪律：明文永不落盘到仓库；产物必须能被 recovery-check.py 验证解开。
set -euo pipefail

DATE="${1:-$(date +%Y%m%d)}"
LIVE=/root/.hermes
REPO=$(cd "$(dirname "$0")/.." && pwd)
OUT=$REPO/services/vault/hermes-secrets-$DATE.tar.gz.enc
PASS_FILE=${VAULT_PASS_FILE:-/root/.hermes/vault-passwords/vault-current.txt}

[ -f "$PASS_FILE" ] || { echo "缺密码文件 $PASS_FILE"; exit 1; }
STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/.hermes" "$STAGE/ssh" "$STAGE/acme-sh" "$STAGE/sub-store-data"

add(){ [ -f "$1" ] && cp -a "$1" "$STAGE/$2" && echo "  + $2" || echo "  - 跳过 $2（源不存在）"; }

echo "收集："
add "$LIVE/.env"                        ".hermes/env"
add "$LIVE/config.yaml"                 ".hermes/config.yaml"
add "$LIVE/auth.json"                   "auth.json"
add "$LIVE/honcho.json"                 "hermes-honcho-REAL.json"
add "$LIVE/install_id"                  ".hermes/install_id"
add /root/.ssh/id_ed25519               "ssh/id_ed25519"
add /root/.ssh/id_ed25519.pub           "ssh/id_ed25519.pub"
add /root/.ssh/authorized_keys          "ssh/authorized_keys"
add /root/.gitconfig                    "git-global-config"
add /etc/nezha/agent/config.yml         "nezha-agent-config.yml"

# acme 账户私钥（证书续期必需）
if [ -d /root/.acme.sh/accounts ]; then
  cp -a /root/.acme.sh/accounts "$STAGE/acme-sh/"; echo "  + acme-sh/accounts"
fi
# sub-store 数据
if [ -d /opt/sub-store/data ]; then
  cp -a /opt/sub-store/data/. "$STAGE/sub-store-data/" 2>/dev/null && echo "  + sub-store-data"
fi
# web mysql 凭据（若存在）
for f in /root/key/web-mysql-credentials.env /opt/ldnmp/.env; do
  [ -f "$f" ] && cp -a "$f" "$STAGE/web-mysql-credentials.env" && echo "  + web-mysql-credentials.env" && break
done

( cd "$STAGE" && find . -type f ! -name MANIFEST.sha256 -print0 | sort -z | xargs -0 sha256sum > MANIFEST.sha256 )

N=$(wc -l < "$STAGE/MANIFEST.sha256")
tar -czf - -C "$STAGE" . | openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -pass "file:$PASS_FILE" -out "$OUT"

echo
echo "密钥包：$OUT（$N 项，$(stat -c%s "$OUT") 字节）"
echo "sha256：$(sha256sum "$OUT" | cut -d' ' -f1)"
echo "验证：python3 scripts/recovery-check.py"
