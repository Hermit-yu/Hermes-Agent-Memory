#!/usr/bin/env python3
"""泄露审计：每次运行实际打开了哪些文件 + 系统提示词体积。用法 leak.py [A|B|C ...]"""
import glob, json, os, re, sqlite3, sys

AB = "/root/.hermes/cache/scratch/ablate"
CONDS = sys.argv[1:] or ["A", "B", "C"]
rows = []

for C in CONDS:
    prof = f"/root/.hermes/profiles/ablate-{C.lower()}"
    db = f"{prof}/state.db"
    if not os.path.exists(db):
        continue
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    for out in sorted(glob.glob(f"{AB}/results/{C}/*/stdout.txt")):
        run = os.path.basename(os.path.dirname(out))
        txt = open(out, errors="replace").read()
        m = re.search(r"session_id:\s*(\S+)", txt)
        sid = m.group(1) if m else None
        rec = {"cond": C, "run": run, "session": sid, "files": [], "tools": {},
               "prompt_chars": None}
        if sid:
            r = con.execute("select system_prompt from sessions where id=?", (sid,)).fetchone()
            if r and r[0]:
                rec["prompt_chars"] = len(r[0])
            for name, tc in con.execute(
                    "select tool_name, tool_calls from messages where session_id=? and tool_calls is not null",
                    (sid,)):
                rec["tools"][name] = rec["tools"].get(name, 0) + 1
                try:
                    calls = json.loads(tc)
                except Exception:
                    continue
                for c in (calls if isinstance(calls, list) else [calls]):
                    fn = (c or {}).get("function", {}) if isinstance(c, dict) else {}
                    nm = fn.get("name") or name
                    rec["tools"][nm] = rec["tools"].get(nm, 0) + 1
                    args = fn.get("arguments")
                    if isinstance(args, str):
                        try: args = json.loads(args)
                        except Exception: args = {}
                    if not isinstance(args, dict):
                        continue
                    p = args.get("path") or args.get("file_path") or args.get("file")
                    if p and isinstance(p, str):
                        rec["files"].append(os.path.basename(p.rstrip("/")))
                    sk = args.get("name")
                    if fn.get("name") == "skill_view" and sk:
                        rec["files"].append(f"skill:{sk}")
        rec["files"] = sorted(set(rec["files"]))
        rows.append(rec)
    con.close()

json.dump(rows, open(f"{AB}/results/leak.json", "w"), ensure_ascii=False, indent=1)
for r in rows:
    print(f"{r['cond']} {r['run']:8s} prompt={r['prompt_chars']} tools={r['tools']} opened={r['files'][:6]}")
