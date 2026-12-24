#!/usr/bin/env bash
# P3 资源监控 · 记录内存/swap，超阈值打 WARN（2026-12-10 智妍）
LOG=/root/.hermes/logs/resource-monitor.log
mkdir -p "$(dirname "$LOG")"
read -r mem_total mem_avail <<< "$(free -m | awk "/^Mem:/{print \$2, \$7}")"
read -r sw_total sw_used <<< "$(free -m | awk "/^Swap:/{print \$2, \$3}")"
sw_pct=0; [ "$sw_total" -gt 0 ] && sw_pct=$(( sw_used*100/sw_total ))
ts=$(date "+%Y-%m-%d %H:%M:%S")
warn=""
[ "$sw_pct" -ge 90 ] && warn="  WARN: swap>=90%"
[ "$mem_avail" -le 500 ] && warn="${warn}  WARN: avail<=500M"
echo "[$ts] mem_avail=${mem_avail}M/${mem_total}M  swap=${sw_used}/${sw_total}M (${sw_pct}%)${warn}" >> "$LOG"
