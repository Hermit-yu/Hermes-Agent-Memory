#!/usr/bin/env python3
"""从 hindsight 库清理「已下线项目的运维细节」（G7 铁律）。

判断规则（与 gate.py G7 一致，另加文档级兜底）：
  1) 单元文本含已下线项目名 + 运维细节标记，且无墓碑标记 → 删
  2) 单元所属文档含已下线项目名 + 单元文本有运维细节标记，且无墓碑标记 → 删（兜底，抓没带项目名的细节）
保留：墓碑（全拆/已过期/仅遗留 DNS/AGPL 只蒸馏思想/坑及解法）和跨项目教训。

用法：
  python3 prune_dead.py --dry-run     # 只列清单不删
  python3 prune_dead.py               # 备份后删除
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate import DEAD_PROJ, OP_MARK, TOMB_MARK  # noqa: E402

PSQL = ["docker", "exec", "hindsight-db", "psql", "-U", "hindsight_user", "-d", "hindsight_db", "-t", "-A", "-F", "\x1f"]
BAK = "/root/.hermes/hindsight/prune-dead.jsonl"


def q(sql):
    r = subprocess.run(PSQL + ["-c", sql], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    return r.stdout.strip()


def rows(sql, n=2):
    """字段分隔符 = \\x1f（见 PSQL -F）；SQL 里已把文本内的换行/制表符规范化，避免切碎记录。"""
    out = q(sql)
    if not out:
        return []
    res = []
    for line in out.splitlines():
        if not line:
            continue
        parts = line.split("\x1f") + [""] * (n - 1)
        res.append(parts[:n])
    return res


def main():
    dry = "--dry-run" in sys.argv

    units = rows("SELECT id, REPLACE(REPLACE(COALESCE(text,''), E'\\n',' '), E'\\t',' '), "
                 "COALESCE(document_id,'') FROM memory_units ORDER BY id;", n=3)
    docs = rows("SELECT id, REPLACE(REPLACE(COALESCE(original_text,''), E'\\n',' '), E'\\t',' ') FROM documents;",
                n=2) if rows("SELECT 1 FROM documents LIMIT 1;") else []
    doc_dead = {d[0]: bool(DEAD_PROJ.search(d[1])) for d in docs}

    flagged = []
    for uid, text, doc_id in units:
        t = text or ""
        dead_txt = bool(DEAD_PROJ.search(t))
        dead_doc = doc_dead.get(doc_id, False)
        op = bool(OP_MARK.search(t))
        tomb = bool(TOMB_MARK.search(t))
        if tomb:
            continue                       # 墓碑/教训一律保留
        # 单元本身提到已下线项目 → 删（模块细节也删）；或所属文档是已下线项目且单元有运维细节 → 删
        if dead_txt or (dead_doc and op):
            flagged.append({"id": uid, "text": t[:160], "document_id": doc_id,
                            "via": "unit" if dead_txt else "doc"})

    print(f"待清理：{len(flagged)} 条（库总 {len(units)}）")
    for f in flagged:
        print(f"  [{f['via']}] {f['text']}")

    if dry or not flagged:
        print("DRY-RUN 未删。真删请去掉 --dry-run")
        return 0

    os.makedirs(os.path.dirname(BAK), exist_ok=True)
    with open(BAK, "w") as f:
        for it in flagged:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"已备份 {len(flagged)} 条 → {BAK}")

    ids = [f["id"] for f in flagged]
    in_ids = ",".join("'" + i + "'" for i in ids)
    # 先删子表（FK），再删单元
    for sql in (f"DELETE FROM unit_entities WHERE unit_id IN ({in_ids});",
                f"DELETE FROM memory_links WHERE from_unit_id IN ({in_ids}) OR to_unit_id IN ({in_ids});",
                f"DELETE FROM memory_units WHERE id IN ({in_ids});"):
        print("  " + q(sql).splitlines()[-1] if q(sql) else "  ok")
    print(f"删除完成：{len(flagged)} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main())
