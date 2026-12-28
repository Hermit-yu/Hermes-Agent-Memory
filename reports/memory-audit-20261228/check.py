#!/usr/bin/env python3
"""记忆体检复现脚本：统计 + 断言，exit 0 = 报告里的数字都成立。"""
import subprocess, re, collections, sys

env = {}
for line in open('/data/hindsight/.env'):
    if '=' in line and not line.startswith('#'):
        k, v = line.strip().split('=', 1)
        env[k] = v.strip().strip('"').strip("'")


def q(sql):
    p = subprocess.run(['docker', 'exec', '-e', f"PGPASSWORD={env.get('HINDSIGHT_DB_PASSWORD','')}",
                        'hindsight-db', 'psql', '-U', env.get('HINDSIGHT_DB_USER', 'hindsight_user'),
                        '-d', env.get('HINDSIGHT_DB_NAME', 'hindsight_db'), '-t', '-A', '-F', '\x1f', '-c', sql],
                       capture_output=True, text=True)
    return p.stdout


rows = [l.split('\x1f', 1) for l in q("select fact_type, text from memory_units").splitlines() if '\x1f' in l]
total = len(rows)
stale = sum(1 for t, x in rows if '25000' in x and '65535' not in x)
proc = sum(1 for t, x in rows if re.search(r'交付自验|验证结果', x))
sha = sum(1 for t, x in rows if re.search(r'提交\s*[0-9a-f]{7}', x))
prof6 = sum(1 for t, x in rows if '6 个 profile' in x)
pref = collections.defaultdict(list)
for t, x in rows:
    pref[x[:26]].append(t)
dupg = sum(1 for k, v in pref.items() if len(v) > 1)
dupr = sum(len(v) for v in pref.values() if len(v) > 1)

print(f'total={total} stale25000={stale} proc={proc} sha={sha} prof6={prof6} dupe_groups={dupg} dupe_rows={dupr}')

top = subprocess.run(['python3', '/root/.hermes/scripts/hindsight/recall.py', '记忆字符上限是多少'],
                     capture_output=True, text=True, cwd='/data/hindsight', timeout=180).stdout.splitlines()
print('recall_top1=', top[0][:120] if top else 'NONE')

ok = (stale == 11 and total >= 2000 and dupg >= 100 and '25000' in (top[0] if top else ''))
print('OK' if ok else 'MISMATCH')
sys.exit(0 if ok else 1)
