#!/usr/bin/env python3
"""Hindsight 健康门：库活着吗 / 数据在长吗 / 对齐还 100% 吗 / 增量多久没跑。

用法： python3 health.py [--quiet]
退出码：0 健康；1 异常（cron 用它决定要不要播报）
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

BASE = "http://localhost:8888/v1/default/banks/zhiyan-mem"
HS = "/data/hindsight"
STATE = "/root/.hermes/hindsight/ingest-state.json"
MIN_UNITS = 300          # 低于这个数说明库被清过/坏了
MAX_INGEST_AGE_H = 48    # 增量超过 48 小时没跑 = 断链
QUIET = "--quiet" in sys.argv

problems = []


def get(url, timeout=10):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read())


try:
    stats = get(f"{BASE}/stats")
    units = stats.get("total_nodes", 0)
    if units < MIN_UNITS:
        problems.append(f"节点数异常：{units} < {MIN_UNITS}")
except Exception as e:
    problems.append(f"API 不可达：{type(e).__name__}")
    units = None

if units is not None:
    v = subprocess.run([sys.executable, f"{HS}/verify_hindsight.py"], cwd=HS,
                       capture_output=True, text=True)
    if v.returncode != 0:
        problems.append("对齐校验未通过：" + (v.stdout or v.stderr).strip().splitlines()[-1][:120])

age_h = None
if os.path.exists(STATE):
    try:
        last = json.load(open(STATE)).get("last_run")
        if last:
            age_h = (time.time() - time.mktime(time.strptime(last, "%Y-%m-%dT%H:%M:%S"))) / 3600
            if age_h > MAX_INGEST_AGE_H:
                problems.append(f"增量入库 {age_h:.0f} 小时没跑（阈值 {MAX_INGEST_AGE_H}h）")
    except Exception:
        problems.append("状态文件损坏")
else:
    problems.append("无增量状态文件（从没自动入库过）")

# 失败留存不能静默变绿：pending 有内容 = 上一轮有条目没进去
try:
    n_pending = sum(1 for _ in open("/root/.hermes/hindsight/pending.jsonl") if _.strip())
    if n_pending:
        problems.append(f"上轮有 {n_pending} 条入库失败仍留存（pending.jsonl，多为 400/429）")
except FileNotFoundError:
    pass

if problems:
    print("⚠️ Hindsight 异常：")
    for p in problems:
        print(" -", p)
    sys.exit(1)

if not QUIET:
    print(f"Hindsight 健康：{units} 节点，对齐 100%，增量 {age_h:.1f} 小时前")
sys.exit(0)
