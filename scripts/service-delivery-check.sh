#!/bin/bash
# service-delivery-check.sh — 机制交付关工「实驻留」对账清单。
# 教训：11-23 ocp-sampler 被级联停掉 4 天无人知 / 11-26 橘猫面板 Restart=on-failure
# 干净退出不自愈、公网 502 四天 / 11-24 KICKOFF 改名留死链每次 daemon-reload 刷 Invalid URL。
# 纪律：交付含服务/cron/定时器时，「创建成功」不等于「驻留」，必须跑本清单。
#
# 用法: service-delivery-check.sh <unit1.service> [unit2.service ...]
#       service-delivery-check.sh --cron <cron-id>      # 核对 cron 注册表
#       service-delivery-check.sh --scan-oldname <旧名> # 大改名后扫 on-host 残留
set -u
MODE="${1:-unit}"; shift || true

fail=0
note(){ echo "  [$1] $2"; }

unit_check(){
  local u="$1" p="/etc/systemd/system/$u"
  if [[ ! -f "$p" ]]; then note WARN "$u 不在 host（可能在本仓库外/远程机，人工确认）"; return; fi
  # 1) 状态 + 自启
  local active enabled
  active=$(systemctl is-active "$u" 2>/dev/null || echo "?")
  enabled=$(systemctl is-enabled "$u" 2>/dev/null || echo "?")
  [[ "$active" == "active" || "$active" == "?" ]] && note OK "is-active=$active" || { note FAIL "is-active=$active"; fail=1; }
  case "$enabled" in
    enabled|static|enabled*) note OK "is-enabled=$enabled" ;;
    *) note WARN "is-enabled=$enabled（oneshot/static 可接受）" ;;
  esac
  # 2) 重启策略：绑定 docker bridge 的服务必须 always 或带等待兜底
  local restart bridge prewait
  restart=$(grep -E '^Restart=' "$p" | head -1)
  prewait=$(grep -E '^ExecStartPre=' "$p" | head -1)
  bridge=$(grep -cE '172\.1[0-9]\.|docker' "$p" 2>/dev/null)
  if grep -qE '^Restart=on-failure' "$p" && { [[ ${bridge:-0} -gt 0 ]] || grep -q 'bridge\|172\.1' "$p"; }; then
    if echo "$prewait" | grep -q 'until\|sleep'; then
      note OK "on-failure 但 ExecStartPre 有等待兜底"
    else
      note FAIL "Restart=on-failure 且绑定 bridge：干净退出不自愈（11-26 教训）→ 改 always 或加 ExecStartPre 等待"
      fail=1
    fi
  else
    note OK "${restart:-no Restart= (oneshot 可接受)}"
  fi
  # 3) Documentation= 死链（11-24 KICKOFF 教训）
  local dl
  dl=$(grep -oE 'Documentation=file://[^ ]+' "$p" | sed 's|Documentation=file://||')
  for f in $dl; do
    if [[ -e "$f" ]]; then note OK "Documentation $f 存在"; else
      note FAIL "Documentation 死链 $f（systemd 会刷 Invalid URL）"; fail=1
    fi
  done
}

case "$MODE" in
  unit)
    for u in "$@"; do unit_check "$u"; done
    [[ -z "${1:-}" ]] && { echo "用法: $0 <unit.service> ... | --cron <id> | --scan-oldname <旧名>"; exit 2; }
    ;;
  --cron)
    cid="$1"; REG="/root/.hermes/cron/jobs.json"
    if grep -q "$cid" "$REG" 2>/dev/null; then
      note OK "cron $cid 在注册表"
      # 最近一次运行结果
      python3 - "$cid" <<'EOF'
import json,sys
cid=sys.argv[1]
d=json.load(open('/root/.hermes/cron/jobs.json'))
jobs=d if isinstance(d,list) else d.get('jobs',[])
for j in jobs:
    if j.get('id','').startswith(cid) or j.get('name','').startswith(cid):
        h=j.get('history') or j.get('last_run') or {}
        print(f"  [OK] 最近运行: {h.get('status', h.get('state','?'))}")
        break
EOF
    else
      note FAIL "cron $cid 不在注册表（11-08 Honcho monitor 消失教训：必须验证实驻留）"
      fail=1
    fi
    ;;
  --scan-oldname)
    old="$1"
    hits=$(grep -rlE "$old" /etc/systemd /etc/*.conf /etc/nginx /root/.hermes/config* 2>/dev/null | grep -v '\.bak' || true)
    if [[ -n "$hits" ]]; then
      note WARN "旧名 '$old' 在 host 配置残留: $hits"
      echo "  处置：逐一确认是死引用（改名扫尾漏网）还是有效引用，改完跑 ufw-canary 等价验证"
    else
      note OK "无 '$old' 残留"
    fi
    ;;
esac

exit $fail
