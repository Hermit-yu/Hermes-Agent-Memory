#!/usr/bin/env python3
"""清理结果复现：exit 0 = 报告里的数字都成立。"""
import subprocess, sys, os, re

env = {}
for line in open('/data/hindsight/.env'):
    if '=' in line and not line.startswith('#'):
        k, v = line.strip().split('=', 1)
        env[k] = v.strip().strip('"').strip("'")


def q(sql):
    p = subprocess.run(['docker', 'exec', '-e', f"PGPASSWORD={env.get('HINDSIGHT_DB_PASSWORD','')}",
                        'hindsight-db', 'psql', '-U', env.get('HINDSIGHT_DB_USER', 'hindsight_user'),
                        '-d', env.get('HINDSIGHT_DB_NAME', 'hindsight_db'), '-t', '-A', '-c', sql],
                       capture_output=True, text=True)
    return p.stdout.strip()


total = int(q("select count(*) from memory_units"))
stale = int(q("select count(*) from memory_units where text like '%25000%' and text not like '%65535%'"))
cron = int(q("select count(*) from memory_units where text like '%11:00%' and text like '%1722e4088637%'"))
mem = open('/root/.hermes/memories/MEMORY.md').read()
size = len(mem)
print(f'total={total} stale25000={stale} cron1100={cron} memory_bytes={size}')
ok = (total < 1900 and stale == 0 and cron == 0 and size < 17000
      and '会话与记忆规矩' in mem and '周一 10:10 cron 1722e4088637' in mem
      and '11:00 cron 1722e4088637' not in mem)
print('OK' if ok else 'MISMATCH')
sys.exit(0 if ok else 1)
