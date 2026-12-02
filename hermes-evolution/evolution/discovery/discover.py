#!/usr/bin/env python3
"""
discover.py — HEF Phase 6 Evolution Engine E1 能力自动盘点

真实读取本机环境（不假设路径）：Hermes 版本、config、skills、providers、
toolsets、cron、运行服务。输出机器可读能力清单。
所有输出可复查，不编造。
"""
import json, os, re, subprocess, sys
from datetime import datetime, timezone

def _detect_hermes_home():
    """§2.1 禁止假设路径: 动态发现 Hermes 安装根。
    优先级: 环境变量 HERMES_HOME > 脚本位置反推(逐层验证 config.yaml) > 锚点探测(逐个验证存在)。
    返回 (路径, 探测方式) 元组; 全部失败才落到兜底值并标记 fallback。"""
    env = os.environ.get("HERMES_HOME")
    if env and os.path.isdir(env):
        return env, "env:HERMES_HOME"
    here = os.path.dirname(os.path.abspath(__file__))
    parts = here.split(os.sep)
    for i in range(len(parts), 0, -1):
        cand = os.sep.join(parts[:i])
        if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "config.yaml")):
            return cand, "script-location-backtrack"
    for p in ["/root/.hermes", os.path.expanduser("~/.hermes")]:
        if os.path.isdir(p) and os.path.exists(os.path.join(p, "config.yaml")):
            return p, "anchor-probe(verified)"
    return "/root/.hermes", "fallback(UNVERIFIED)"

HERMES_HOME, HERMES_HOME_DETECTION = _detect_hermes_home()
CONFIG = os.path.join(HERMES_HOME, "config.yaml")
HERMES_AGENT = os.path.join(HERMES_HOME, "hermes-agent")

def now():
    return datetime.now(timezone.utc).isoformat()

def sh(cmd, timeout=60):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr

def hermes_version():
    """真实 Hermes 版本: 优先 `hermes --version` CLI(动态探测), 兜 .bytecode-fingerprint。"""
    rc, so, _ = sh("command -v hermes >/dev/null && hermes --version 2>/dev/null | head -1")
    if rc == 0 and so.strip():
        return so.strip()[:80]
    fp = os.path.join(HERMES_AGENT, ".bytecode-fingerprint")
    if os.path.exists(fp):
        return "fingerprint:" + open(fp).read().strip()
    return None

def count_skills():
    d = os.path.join(HERMES_HOME, "skills")
    n = 0
    if os.path.isdir(d):
        for root, _dirs, files in os.walk(d):
            if "SKILL.md" in files:
                n += 1
    return n

def cron_jobs():
    p = os.path.join(HERMES_HOME, "cron", "jobs.json")
    if os.path.exists(p):
        try:
            j = json.load(open(p, encoding="utf-8"))
            jobs = j.get("jobs", j) if isinstance(j, dict) else j
            return len(jobs)
        except Exception:
            return None
    return 0

def running_services():
    """实际探测监听端口（不假设）。"""
    out = {}
    for name, probe in [
        ("hermes-gateway", "ss -tlnp 2>/dev/null | grep -E ':(9119|3000|8891)' | head -3"),
    ]:
        rc, so, _ = sh(probe)
        out[name] = {"found": bool(so.strip()), "sample": so.strip()[:120]}
    return out

def parse_providers():
    """从 config.yaml 提取 provider 名称（不解析敏感 key）。"""
    provs = []
    if os.path.exists(CONFIG):
        text = open(CONFIG, encoding="utf-8").read()
        # 找 model.providers 或 custom_providers 块里的名称
        for m in re.finditer(r'^\s*-?\s*name:\s*(\S+)', text, re.M):
            provs.append(m.group(1))
        # 也抓 model.default
        md = re.search(r'default:\s*([\w-]+)', text)
    return provs[:20]

def main():
    inv = {
        "generated_at": now(),
        "engine": "E1 Capability Discovery",
        "hermes_home": HERMES_HOME,
        "hermes_home_detection": HERMES_HOME_DETECTION,
        "hermes_home_path_verified": os.path.isdir(HERMES_HOME) and os.path.exists(CONFIG),
        "hermes_agent_dir_exists": os.path.isdir(HERMES_AGENT),
        "hermes_version": hermes_version(),
        "config_exists": os.path.exists(CONFIG),
        "skills_with_SKILL_md": count_skills(),
        "cron_jobs": cron_jobs(),
        "providers_named": parse_providers(),
        "services": running_services(),
    }
    # 写盘
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, "capability-inventory-live.json")
    json.dump(inv, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(inv, ensure_ascii=False, indent=2))
    print(f"\n[saved] {out}")

if __name__ == "__main__":
    main()