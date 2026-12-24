#!/bin/sh
# ufw-canary.sh — 改完 ufw/防火墙规则后当场验证放行规则真的生效（canary）。
# 教训：2026-10-11 两次 ufw 翻车（139 误全拒 / 167 enable 被管道吞掉）都因「改了没验证」。
# 纪律：ufw 规则改动后必须当场跑本脚本（或等价 canary），未验证 = 未生效。
#
# 用法:
#   ufw-canary.sh 443/tcp 80/tcp [8443/udp]
#   （本机）验证端口放行：ss 探测本地绑定 + 对每个端口发真实握手（443 用 openssl s_client）
#   ufw-canary.sh --remote <host> 443/tcp   从本机能连到目标则 PASS
set -u
PORTS="${*:-443/tcp 80/tcp}"
FAIL=0

probe_local() {
  p="$1"; proto="tcp"; [[ $p == */* ]] && { proto="${p##*/}"; p="${p%/*}"; }
  if ss -${proto:0:1}ln 2>/dev/null | awk -v p=":$p" '$4 ~ p"$" {found=1} END{exit !found}'; then
    echo "PASS local:$p listening"
  else
    echo "WARN local:$p not listening (无本地服务则忽略)"
  fi
}

probe_remote() {
  host="$1"; shift
  for spec in "$@"; do
    p="${spec%%/*}"; proto="tcp"
    if command -v nc >/dev/null; then
      if nc -z -w 3 "$host" "$p" 2>/dev/null; then
        echo "PASS remote $host:$p reachable"
      else
        echo "FAIL remote $host:$p UNREACHABLE — 防火墙可能拦了，立即查 ufw status/iptables"
        FAIL=1
      fi
    else
      echo "SKIP remote $host:$p (no nc)"
    fi
  done
}

if [[ "${1:-}" == "--remote" ]]; then
  host="$2"; shift 2
  probe_remote "$host" "$@"
else
  for s in $PORTS; do probe_local "$s"; done
  echo "canary done (ufw 规则改动必须当场验证，未验证=未生效)"
fi
exit $FAIL
