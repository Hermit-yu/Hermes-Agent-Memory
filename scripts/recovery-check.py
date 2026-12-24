#!/usr/bin/env python3
"""换机就绪检查 / recovery readiness check。

回答一个问题：现在宿主机挂了，我能不能在干净机器上快速复原？
逐项实测，任一 FAIL → 现在做不到。

用法： python3 scripts/recovery-check.py [--verbose]
退出码：0=可以换机；1=有阻断项
"""
import glob
import os
import re
import subprocess
import sys
import tempfile
import time

LIVE = "/root/.hermes"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASS_FILE = f"{LIVE}/vault-passwords/vault-current.txt"
BACKUP_DIR = "/data/智妍的家"
VERBOSE = "--verbose" in sys.argv

results = []  # (级别, 项目, 说明)


def add(level, item, detail):
    results.append((level, item, detail))


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def newest(pattern):
    files = glob.glob(pattern)
    return max(files, key=os.path.getmtime) if files else None


def age_days(path):
    return (time.time() - os.path.getmtime(path)) / 86400


# 1. 密钥包能否解开
vault = newest(f"{REPO}/services/vault/hermes-secrets-*.enc")
stage = None
if not vault:
    add("FAIL", "密钥包", "services/vault/ 下没有 .enc")
elif not os.path.exists(PASS_FILE):
    add("FAIL", "密钥包", f"密码文件缺失 {PASS_FILE}（包在也解不开）")
else:
    stage = tempfile.mkdtemp()
    r = run(["bash", "-c",
             f'openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass file:{PASS_FILE} '
             f'-in {vault} | tar -xzf - -C {stage}'])
    manifest = os.path.join(stage, "MANIFEST.sha256")
    if r.returncode != 0 or not os.path.exists(manifest):
        add("FAIL", "密钥包", f"解不开：{os.path.basename(vault)}（密码或加密参数不匹配）")
    else:
        c = run(["sha256sum", "-c", "MANIFEST.sha256"], cwd=stage)
        n = len(open(manifest).read().splitlines())
        if c.returncode != 0:
            add("FAIL", "密钥包", "MANIFEST 校验失败（内容被改或损坏）")
        else:
            add("PASS", "密钥包", f"{os.path.basename(vault)}：{n} 项，sha256 全过，{age_days(vault):.0f} 天前")

# 2. 密钥覆盖度：活侧 .env 的每个键，密钥包里都要有
live_env = f"{LIVE}/.env"
vault_env = os.path.join(stage, ".hermes/env") if stage else None
if os.path.exists(live_env) and vault_env and os.path.exists(vault_env):
    def keys(p):
        return {l.split("=", 1)[0] for l in open(p) if re.match(r"^[A-Z][A-Z0-9_]*=", l)}
    lk, vk = keys(live_env), keys(vault_env)
    missing = sorted(lk - vk)
    if missing:
        add("FAIL", "密钥覆盖", f"密钥包缺 {len(missing)} 个现行键：{', '.join(missing[:6])}")
    else:
        add("PASS", "密钥覆盖", f"{len(lk)} 个键全部在包内")

# 3. 配置文件
if vault_env:
    cfg = os.path.join(stage, ".hermes/config.yaml")
    if os.path.exists(cfg):
        same = open(cfg, "rb").read() == open(f"{LIVE}/config.yaml", "rb").read()
        add("PASS" if same else "WARN", "配置", "config.yaml 已入包" + ("且与活侧一致" if same else "，但与活侧不同（配置改过？）"))
    else:
        add("FAIL", "配置", "密钥包里没有 config.yaml")

# 4. restore.sh 引用的路径是否都在
restore = f"{REPO}/hermes-vps/restore.sh"
OPTIONAL = ("services/honcho/",)   # restore.sh 已内置 skip 分支（Honcho 栈下线）
missing_paths = []
for m in re.finditer(r"\$REPO/([\w./-]+)", open(restore).read()):
    p = m.group(1)
    if p.endswith("/") or "*" in p or any(p.startswith(o) for o in OPTIONAL):
        continue
    if not os.path.exists(os.path.join(REPO, p)):
        missing_paths.append(p)
missing_paths = sorted(set(missing_paths))
if missing_paths:
    add("FAIL", "复原脚本", f"引用了 {len(missing_paths)} 个不存在的路径：{', '.join(missing_paths[:5])}")
else:
    add("PASS", "复原脚本", "restore.sh 引用的路径全部存在")

# 5. 身份与工作件
checks = [
    ("记忆", f"{REPO}/hermes-vps/memory/MEMORY.md"),
    ("记忆", f"{REPO}/hermes-vps/memory/USER.md"),
    ("人格", f"{REPO}/hermes-vps/SOUL.master.md"),
    ("技能目录", f"{REPO}/skills"),
    ("cron 定义", f"{REPO}/hermes-vps/cron/jobs.json"),
    ("账本", f"{REPO}/hermes-vps/mistake-ledger/LEDGER.md"),
    ("指令", f"{REPO}/AGENTS.md"),
]
bad = [n for n, p in checks if not os.path.exists(p)]
add("PASS" if not bad else "FAIL", "工作件",
    "记忆/人格/技能/cron/账本/AGENTS 齐全" if not bad else f"缺：{', '.join(bad)}")

# 6. 新鲜度
snap = newest(f"{REPO}/services/state-snapshot/state-*.enc")
if snap:
    d = age_days(snap)
    ok_dec = False
    if os.path.exists(PASS_FILE):
        r = run(["bash", "-c",
                 f'openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass file:{PASS_FILE} '
                 f'-in {snap} | gunzip | head -c 100 >/dev/null'])
        ok_dec = r.returncode == 0
    level = "PASS" if (d <= 30 and ok_dec) else ("WARN" if ok_dec else "FAIL")
    detail = f"{os.path.basename(snap)}，{d:.0f} 天前，" + ("可解密" if ok_dec else "解不开（密码不匹配）")
    if d > 30:
        detail += "（超过 30 天，历史会回退）"
    add(level, "会话历史", detail)
else:
    add("WARN", "会话历史", "无 state 快照（新机从空历史开始，人格与记忆不受影响）")

bk = newest(f"{BACKUP_DIR}/backup-*")
if bk and os.path.isdir(bk):
    add("PASS", "月度全量备份", f"{os.path.basename(bk)}，{age_days(bk):.0f} 天前")
else:
    add("WARN", "月度全量备份", f"{BACKUP_DIR} 下没有备份")

# 7. 离机冗余（备份在不在同一台机器）
add("WARN", "离机冗余", "月度备份与仓库副本都在本机 /data；本机整机报废时只剩 GitHub 上的仓库（含加密密钥包）")

for lvl, item, detail in results:
    print(f"[{lvl:4s}] {item:8s} {detail}")

fails = [r for r in results if r[0] == "FAIL"]
print()
if fails:
    print(f"结论：现在不能安全换机（{len(fails)} 项阻断）")
    sys.exit(1)
print("结论：可以换机 ✅  预计 RTO：25–40 分钟（含 hermes 安装与首次启动验证）")
if stage:
    subprocess.run(["rm", "-rf", stage])
