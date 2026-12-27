#!/usr/bin/env python3
"""agent-text-lint: executable guardrails for agent-facing text assets.

Replaces prose discipline with reproducible checks. Every check maps to a
documented failure (see README.md incident references).

Usage:
  python3 lint.py               # full run, exit 0 clean / 1 fail / 2 warn
  python3 lint.py --json        # machine report
  python3 lint.py --check NAME  # single check
  python3 lint.py --selftest    # prove each check fires on planted fixtures

Checks (id -> failure it prevents):
  manifest_selftest  manifest drift / missing assets            (repo hygiene)
  d3_secrets         secret values committed to git             (2026-12-03 铁律; sync-script D3)
  dead_links         instructions pointing at vanished files    (11-24 KICKOFF Documentation= incident)
  memory_hygiene     bloated/duplicated/stale resident memory   (10-28 audit; 25000-char budget)
  skill_catalog      overlong descriptions & shadowed skills    (10-28 audit: cangjie 511->147)
  cron_grid          schedule collisions in the 09:00-11:59 window (12-24 十分钟网格 rule)
  cron_live          expected jobs missing from the REAL crontab (12-25 整表替换事故)
  crontab_writers    scripts doing `crontab <file>` without `crontab -l` (12-25 事故源头)
  service_persistence restart-policy / dead Documentation= in units
                     (11-23 ocp-sampler + 11-26 orangecat silent-death incidents)
"""
import argparse, datetime, difflib, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- d3_secrets
D3_PATTERNS = [
    r'sk-[A-Za-z0-9]{20,}',
    r'ghp_[A-Za-z0-9]{20,}',
    r'github_pat_[A-Za-z0-9_]{20,}',
    r'BEGIN [A-Z ]*PRIVATE KEY',
    r'xox[baprs]-[A-Za-z0-9-]{10,}',
    r'AKIA[0-9A-Z]{16}',
    r'-----BEGIN OPENSSH PRIVATE KEY-----',
]

def check_d3_secrets(repo_root, extra_patterns=(), allowlist=()):
    """Scan git-tracked regular files (symlinks are not followed by git grep).
    allowlist: documented false-positive paths (pattern docs / test fixtures) —
    they downgrade to WARN, everything else stays FAIL."""
    pats = list(D3_PATTERNS) + list(extra_patterns)
    pat = "|".join(pats)
    out = subprocess.run(
        ["git", "-C", repo_root, "grep", "-lE", pat, "--", "."],
        capture_output=True, text=True)
    hits = [l for l in out.stdout.splitlines() if l.strip()]
    findings = []
    for h in hits:
        if h in allowlist:
            findings.append({"sev": "WARN", "file": h,
                             "why": "D3 pattern hit on allowlisted doc/fixture path (pattern text, not a live secret)"})
        else:
            findings.append({"sev": "FAIL", "file": h, "why": "D3 secret pattern in git-tracked file"})
    # tracked regular .env files that are not symlinks and not *.example -> warn
    st = subprocess.run(["git", "-C", repo_root, "ls-files", "-s", "--", "."],
                        capture_output=True, text=True).stdout
    for line in st.splitlines():
        parts = line.split()
        if len(parts) < 4: continue
        mode, path = parts[0], parts[3]
        if mode == "120000": continue            # symlink object: safe
        base = os.path.basename(path)
        if base == ".env" and mode == "100644":
            findings.append({"sev": "WARN", "file": path,
                             "why": "regular .env tracked in git (symlinks/example are OK)"})
    return findings

# ---------------------------------------------------------------- dead_links
REF_RE = re.compile(r"(?:\[.*?\]\(([^)#\s]+)\)|`([^`]+)`|file://(/\S+))")

def _candidate_targets(text):
    """Return (target, kind) where kind in {link, tick, fileurl}.

    Backticked spans often contain whole commands ("bash scripts/x.sh <ports>",
    "python3 /path/tally.py") — peel the command word and trailing args off so
    the checker tests the real path instead of the sentence."""
    out = []
    for m in REF_RE.finditer(text):
        link, ticked, fileurl = m.group(1), m.group(2), m.group(3)
        if fileurl:
            out.append((fileurl, "fileurl")); continue
        t = link or ticked
        if not t: continue
        if t.startswith("http"): continue
        if any(ch in t for ch in "<>{}*"): continue
        if "YYYY" in t or "MM-DD" in t: continue          # template placeholders
        kind = "tick" if link is None else "link"
        if kind == "tick":
            # command line -> first path-looking token
            for tok in t.split():
                tok = tok.rstrip(".,;:)，。")
                if tok.startswith("-"):
                    break                              # rest are flags
                if tok.startswith("/") or "/" in tok or re.search(r"\.(md|json|sh|txt|ya?ml|py|service)$", tok):
                    t = tok
                    break
            else:
                continue
        if t.startswith("/"):
            out.append((t, kind)); continue
        if "/" in t or re.search(r"\.(md|json|sh|txt|ya?ml|py|service)$", t):
            out.append((t, kind))
    return out

def check_dead_links(repo_root, doc_paths, strict=(), allowlist=()):
    """doc_paths: files to scan; strict: subset where missing refs = FAIL.
    Bare backticked filenames without a slash are WARN (generic mentions,
    e.g. `SKILL.md`); markdown links / file:// urls / slashed paths are FAIL
    when the doc is in strict (the active instruction docs).
    allowlist: refs that legitimately don't exist on THIS host (other machines'
    paths) — downgraded to WARN, never silently dropped."""
    findings = []
    topdirs = {d for d in os.listdir(repo_root)
               if os.path.isdir(os.path.join(repo_root, d)) and not d.startswith(".")}
    EXT = re.compile(r"\.(md|json|sh|txt|ya?ml|py|service|cmd|ps1|js|ts|dump|enc|gz|tar|db|png|jpg)$")
    for doc in doc_paths:
        p = doc if os.path.isabs(doc) else os.path.join(repo_root, doc)
        if not os.path.isfile(p):
            findings.append({"sev": "FAIL", "file": doc, "why": "instruction doc itself missing"})
            continue
        text = open(p, encoding="utf-8", errors="replace").read()
        seen = set()
        for target, kind in _candidate_targets(text):
            if target in seen: continue
            seen.add(target)
            tp = target if target.startswith("/") else os.path.join(repo_root, target)
            if kind == "tick" and not target.startswith("/"):
                if target[:1] in "()=,、，":
                    continue                    # 表格单元格/半截表达式
                has_ext = bool(EXT.search(target))
                top = target.split("/")[0]
                # 反引号里不一定是路径：表格文字/中文短语/半截表达式一律跳过
                if not has_ext and top not in topdirs:
                    continue
                # 纯文件名（无目录）允许全仓唯一匹配，如 `restore.sh` → hermes-vps/restore.sh
                if "/" not in target and not os.path.exists(tp):
                    hits = [x for x in glob.glob(os.path.join(repo_root, "**", target), recursive=True)]
                    if len(hits) >= 1:
                        continue
            if not os.path.exists(tp):
                if any(target == a or target.startswith(a) for a in allowlist):
                    findings.append({"sev": "WARN", "file": doc, "ref": target,
                                     "why": "allowlisted: not a path on this host"})
                    continue
                sev = "FAIL" if not (kind == "tick" and doc not in strict) else "WARN"
                findings.append({"sev": sev, "file": doc, "ref": target,
                                 "why": "referenced file does not exist"})
    return findings

# ---------------------------------------------------------------- memory_hygiene
ENTRY_SPLIT = re.compile(r"^(?:§\s*)$", re.M)

def _entries(text):
    return [e.strip() for e in ENTRY_SPLIT.split(text) if e.strip()]

def check_memory_hygiene(memories, budget_chars=25000, dup_ratio=0.65,
                        whitelist_prefixes=()):
    findings = []
    for rel, path in memories.items():
        if not os.path.isfile(path):
            findings.append({"sev": "FAIL", "file": path, "why": "memory file missing"})
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        n = len(text)
        sev = "FAIL" if n > budget_chars else ("WARN" if n > budget_chars * 0.8 else "OK")
        if sev != "OK":
            findings.append({"sev": sev, "file": path, "chars": n,
                             "why": f"{n}/{budget_chars} chars ({n*100//budget_chars}% of budget)"})
        entries = _entries(text)
        for i in range(len(entries)):
            for j in range(i + 1, len(entries)):
                r = difflib.SequenceMatcher(None, entries[i][:400], entries[j][:400]).ratio()
                if r >= dup_ratio:
                    findings.append({"sev": "WARN", "file": path,
                                     "entries": [i, j], "similarity": round(r, 2),
                                     "why": "near-duplicate entries inflate resident context"})
        # stale absolute paths (skip URL artifacts: "//github.com/...", API paths, "~/", filename lists)
        wl = list(whitelist_prefixes)
        for m in re.finditer(r"(?:^|(?<=[\s\(（\"「：，、]))(/[\w./-]{2,})\b", text, re.M):
            pth = m.group(1)
            prev = text[m.start() - 1] if m.start() > 0 else ""
            if prev == "~":
                continue                       # ~/relative, not absolute
            if pth.startswith("//"):
                continue
            if pth.startswith("/."):
                continue                       # dot-dir artifact
            if re.match(r"^/[\w.-]*\.[a-z]{2,}(/|$)", pth):
                continue                       # first path component is a domain (github.com/...)
            if re.match(r"^/(api|v\d+)(/|$)", pth):
                continue                       # HTTP API endpoint, not a filesystem path
            if any(pth.startswith(w) for w in wl):
                continue
            if not os.path.exists(pth) and not pth.startswith("/tmp"):
                findings.append({"sev": "WARN", "file": path, "ref": pth,
                                 "why": "absolute path no longer exists on disk"})
    return findings

# ---------------------------------------------------------------- skill_catalog
def _skill_description(path):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except Exception:
        return ""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m: return ""
    fm = m.group(1)
    dm = re.search(r"^description:\s*(.+?)(?=\n[a-z_]+:|\Z)", fm, re.S | re.M)
    if not dm: return ""
    d = dm.group(1).strip().strip('"').strip()
    if d in ("|", ">", "|-", ">-"):
        rest = fm[dm.end():].splitlines()
        out = []
        for ln in rest:
            if ln.strip() and not ln.startswith(" ") and re.match(r"^[a-z_]+:", ln): break
            out.append(ln.strip())
        d = " ".join(out)
    return d.strip()

def check_skill_catalog(skills_dir, fail_over=500, warn_over=160):
    findings = []
    seen = {}
    for root, dirs, files in os.walk(skills_dir):
        if "node_modules" in root or os.path.basename(root).startswith("."):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            continue
        if "SKILL.md" not in files: continue
        rel = os.path.relpath(root, skills_dir)
        base = os.path.basename(rel)
        d = _skill_description(os.path.join(root, "SKILL.md"))
        seen.setdefault(base, []).append(rel)
        if len(d) > fail_over:
            findings.append({"sev": "FAIL", "skill": rel, "desc_chars": len(d),
                             "why": "catalog description >500 chars burns resident context"})
        elif len(d) > warn_over:
            findings.append({"sev": "WARN", "skill": rel, "desc_chars": len(d),
                             "why": "catalog description >160 chars"})
        elif not d:
            findings.append({"sev": "WARN", "skill": rel,
                             "why": "missing description: loader cannot match this skill"})
    vpat = re.compile(r"^(.*)-v?\d+\.\d+\.\d+$")
    for name, locs in seen.items():
        m = vpat.match(name)
        if m and m.group(1) in seen:
            findings.append({"sev": "FAIL", "skill": locs[0], "shadow_of": m.group(1),
                             "why": "version-suffixed dir shadows/unshadowed alongside base skill"})
    return findings

# ---------------------------------------------------------------- cron_grid
def _cron_firings(expr, ref_monday):
    """Yield (day_index, minute_of_day) for next 7 days for a 5-field cron expr."""
    fields = expr.split()
    if len(fields) != 5: return []
    fmin, fhour, fdom, fmon, fdow = fields
    def ok(field, val, is_dow=False):
        if field in ("*", "?"): return True
        if field.startswith("*/"):
            step = int(field[2:]); return val % step == 0
        for part in field.split(","):
            if "-" in part and not part.startswith("@"):
                a, b = part.split("-")
                if int(a) <= val <= int(b): return True
            elif part.isdigit() and int(part) == val:
                return True
        return False
    out = []
    for di in range(7):
        day = ref_monday + datetime.timedelta(days=di)
        dows = [(day.isoweekday() % 7)]          # 0=Sun
        if not ok(fdow, dows[0]) and not (fdow in ("*", "?") and ok(fdom, day.day) is False and False):
            pass
        dow_ok = ok(fdow, dows[0]) or fdow in ("*", "?")
        dom_ok = ok(fdom, day.day) or fdom in ("*", "?")
        mon_ok = ok(fmon, day.month) or fmon in ("*", "?")
        if not (dow_ok and dom_ok and mon_ok): continue
        for h in range(24):
            if not ok(fhour, h): continue
            for m in range(60):
                if not ok(fmin, m): continue
                minute = h * 60 + m
                if 540 <= minute <= 719:
                    out.append((di, minute))
    return out

def check_cron_grid(hermes_jobs_path, system_participants, window=("09:00", "11:59"), min_gap=10):
    lo = window[0]; hi = window[1]
    lo_m = int(lo[:lo.index(':')]) * 60 + int(lo[lo.index(':') + 1:])
    hi_m = int(hi[:hi.index(':')]) * 60 + int(hi[hi.index(':') + 1:])
    today = datetime.date.today()
    ref = today + datetime.timedelta(days=(7 - today.isoweekday()) % 7)  # next Monday
    events = []
    if os.path.isfile(hermes_jobs_path):
        data = json.load(open(hermes_jobs_path))
        jobs = data if isinstance(data, list) else data.get("jobs", [])
        for j in jobs:
            expr = (j.get("schedule") or {}).get("expr") or j.get("schedule", "")
            if not isinstance(expr, str): continue
            if j.get("paused"): continue
            for di, minute in _cron_firings(expr, ref):
                if lo_m <= minute <= hi_m:
                    events.append((di, minute, f"hermes:{j.get('id','?')[:12]}"))
    for sp in system_participants:
        parts = sp["cron"].split()
        if len(parts) != 5: continue
        for di, minute in _cron_firings(sp["cron"], ref):
            if lo_m <= minute <= hi_m:
                events.append((di, minute, f"system:{sp['name']}"))
    findings = []
    for di in range(7):
        ev = sorted((m, n) for (d, m, n) in events if d == di)
        for (m1, n1), (m2, n2) in zip(ev, ev[1:]):
            if m2 - m1 < min_gap:
                findings.append({"sev": "FAIL", "day": ref.isoformat(),
                                 "a": f"{n1}@{m1//60:02d}:{m1%60:02d}",
                                 "b": f"{n2}@{m2//60:02d}:{m2%60:02d}",
                                 "gap_min": m2 - m1,
                                 "why": "agent tasks inside 09:00-11:59 closer than the 10-min grid (12-24 rule)"})
    return findings, sorted({n for _, _, n in events})


def check_cron_live(expected_scripts, live_text=None):
    """Read the REAL crontab (ground truth) and assert expected jobs still exist.

    2026-12-25 incident: restore.sh step5 did `crontab <file>` (full replace) at
    02:01:52 and wiped 7 jobs; cron_grid reported 0 FAIL because it compared the
    manifest's prose, not `crontab -l`. This check reads the live table.
    """
    findings = []
    if live_text is None:
        try:
            r = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=15)
            live_text = r.stdout if r.returncode == 0 else ""
        except Exception as e:
            return [{"sev": "FAIL", "why": f"crontab -l failed: {e}"}]
    lines = [l for l in live_text.splitlines() if l.strip() and not l.strip().startswith("#")]
    for name in expected_scripts:
        if not any(name in l for l in lines):
            findings.append({"sev": "FAIL", "job": name,
                             "why": f"missing from live crontab (crontab -l has {len(lines)} entries)"})
    return findings


def check_crontab_writers(repo_root, skip_fixtures=True):
    """Any script that calls `crontab <file>` (full replace) without first reading
    the current table (`crontab -l`) is a landmine — it wipes every other entry.

    2026-12-25: restore.sh step5 was exactly that. Block it at lint time so the
    rule is structural, not a reminder.
    """
    findings = []
    write_re = re.compile(r'crontab\s+(?!-l\b)(?!-r\b)(?!-i\b)[^\s|;&)]+')
    for path in glob.glob(os.path.join(repo_root, "**", "*.sh"), recursive=True):
        if skip_fixtures and os.sep + "fixtures" + os.sep in path:
            continue                      # 自测夹具不算真脚本
        try:
            txt = open(path, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        hits = []
        for ln in txt.splitlines():
            s = ln.strip()
            if s.startswith("#"):
                continue
            if write_re.search(ln):
                hits.append(s[:120])
        if hits and "crontab -l" not in txt:
            findings.append({"sev": "FAIL", "file": os.path.relpath(path, repo_root),
                             "why": "crontab <file> full-replace without reading current table (crontab -l)",
                             "lines": hits[:3]})
    return findings

# ---------------------------------------------------------------- service_persistence
def check_service_units(unit_names_rules, units_dir="/etc/systemd/system"):
    findings = []
    for u, rule, bridge in unit_names_rules:
        p = os.path.join(units_dir, u)
        if not os.path.isfile(p):
            findings.append({"sev": "WARN", "unit": u, "why": "unit not found (check still applies if it returns)"})
            continue
        txt = open(p, encoding="utf-8", errors="replace").read()
        kv = {}
        for ln in txt.splitlines():
            if "=" in ln and not ln.startswith(("#", ";")):
                k, v = ln.split("=", 1)
                kv.setdefault(k.strip(), []).append(v.strip())
        if rule == "restart_always" or (bridge and rule == "any"):
            restarts = kv.get("Restart", [])
            if not any(r == "always" for r in restarts):
                pre = " ".join(kv.get("ExecStartPre", []))
                if "until" not in pre and "ip -br addr" not in pre:
                    findings.append({"sev": "FAIL", "unit": u, "Restart": restarts,
                                     "why": "bridge-bound service without Restart=always/wait: silent death risk (11-26 lesson)"})
        if rule == "oneshot" and "oneshot" not in " ".join(kv.get("Type", [])).lower():
            findings.append({"sev": "WARN", "unit": u, "why": "marked oneshot but Type!=oneshot"})
        for doc in kv.get("Documentation", []):
            for m in re.finditer(r"file://(/\S+)", doc):
                if not os.path.exists(m.group(1)):
                    findings.append({"sev": "FAIL", "unit": u, "ref": m.group(1),
                                     "why": "Documentation= dead link; systemd logs Invalid URL (11-24 KICKOFF lesson)"})
    return findings

# ---------------------------------------------------------------- manifest
def check_manifest(manifest_path, repo_root):
    findings = []
    try:
        import jsonschema
        schema = json.load(open(os.path.join(HERE, "manifest.schema.json")))
        manifest = json.load(open(manifest_path))
        try:
            jsonschema.validate(manifest, schema)
        except jsonschema.ValidationError as e:
            findings.append({"sev": "FAIL", "why": f"manifest invalid: {e.message}"})
        for a in manifest.get("assets", []):
            p = a["path"]
            ap = p if p.startswith("/") else os.path.join(repo_root, p)
            if not os.path.exists(ap):
                findings.append({"sev": "FAIL", "asset": p, "why": "manifest asset missing on disk"})
    except ImportError:
        findings.append({"sev": "WARN", "why": "jsonschema unavailable; structural check only"})
    return findings

# ---------------------------------------------------------------- selftest
def run_selftest():
    fx = os.path.join(HERE, "fixtures")
    results = []
    def rec(name, ok, detail=""):
        results.append((name, ok, detail))
        print(f"  {'PASS' if ok else 'FAIL'}  {name} {detail}")

    # d3: build a throwaway git repo with a planted secret (reproducible, no nested repos)
    import tempfile
    with tempfile.TemporaryDirectory() as d3root:
        for c in (["git", "init", "-q", d3root],
                  ["git", "-C", d3root, "config", "user.email", "t@t"],
                  ["git", "-C", d3root, "config", "user.name", "t"]):
            subprocess.run(c, check=True, capture_output=True)
        os.makedirs(d3root + "/secrets", exist_ok=True)
        open(d3root + "/secrets/env.txt", "w").write("SN_API_KEY=sk-abcdefghijklmnopqrstuvwxyz1234567890\n")
        open(d3root + "/good.md", "w").write("clean\n")
        subprocess.run(["git", "-C", d3root, "add", "-A"], check=True, capture_output=True)
        subprocess.run(["git", "-C", d3root, "commit", "-qm", "x"], check=True, capture_output=True)
        f = check_d3_secrets(d3root)
        rec("d3_secrets", any(x["sev"] == "FAIL" and "secret" in x["why"] for x in f),
            "(planted sk- key detected)")

    # dead links
    f = check_dead_links(fx, ["bad-links/AGENTS.md"], strict=["bad-links/AGENTS.md"])
    rec("dead_links", any(x.get("ref") == "missing-target.md" for x in f),
        "(missing-target.md flagged)")

    # memory dup
    f = check_memory_hygiene({"MEMORY.md": os.path.join(fx, "bad-memory/MEMORY.md")},
                             budget_chars=25000)
    rec("memory_hygiene", any("near-duplicate" in x.get("why", "") for x in f),
        "(near-dup entries flagged)")

    # skill catalog
    f = check_skill_catalog(os.path.join(fx, "bad-skills"))
    rec("skill_catalog", any(x.get("desc_chars", 0) > 500 for x in f),
        "(>500-char description flagged)")

    # cron grid
    f, _ = check_cron_grid(os.path.join(fx, "bad-jobs.json"),
                            [{"name": "sys-a", "cron": "55 9 * * 1"}],
                            window=("09:00", "11:59"), min_gap=10)
    rec("cron_grid", any(x["gap_min"] == 5 for x in f),
        "(5-min gap flagged)")

    # cron_live: live crontab missing an expected job
    f = check_cron_live(["scout_pipeline.sh"], live_text="0 4 * * * bash /x/sync.sh\n")
    rec("cron_live", any(x.get("job") == "scout_pipeline.sh" for x in f),
        "(missing job in live crontab flagged)")

    # crontab_writers: full-replace without reading current table
    f = check_crontab_writers(os.path.join(fx, "bad-crontab-writer"), skip_fixtures=False)
    rec("crontab_writers", any("crontab <file>" in x.get("why", "") for x in f),
        "(full-replace writer flagged)")

    # service persistence
    f = check_service_units([("bad.service", "restart_always", True),
                             ("badlink.service", "any", False)],
                            units_dir=os.path.join(fx, "units"))
    rec("service_persistence",
        any(x.get("unit") == "bad.service" for x in f) and any(x.get("ref") for x in f),
        "(bad Restart + dead Documentation flagged)")

    # manifest
    f = check_manifest(os.path.join(fx, "bad-manifest.json"), fx)
    rec("manifest_selftest", any(x["sev"] == "FAIL" for x in f),
        "(invalid manifest flagged)")

    ok = all(r[1] for r in results)
    print(f"selftest: {sum(1 for r in results if r[1])}/{len(results)} checks fire as expected")
    return 0 if ok else 1

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--manifest", default=os.path.join(HERE, "manifest.json"))
    args = ap.parse_args()

    if args.selftest:
        return run_selftest()

    manifest = json.load(open(args.manifest))
    repo = manifest["repo_root"]
    live = manifest["live_side"]
    wl = tuple(manifest.get("stale_path_whitelist", []))

    registry = {
        "manifest_selftest": lambda: check_manifest(args.manifest, repo),
        "d3_secrets": lambda: check_d3_secrets(
            repo,
            manifest.get("d3", {}).get("extra_patterns", []),
            manifest.get("d3", {}).get("allowlist", [])),
        "dead_links": lambda: check_dead_links(
            repo,
            [a["path"] for a in manifest.get("assets", [])
             if a["class"] == "repo-doc" and a.get("active", True)],
            strict=["AGENTS.md"],
            allowlist=tuple(manifest.get("dead_links", {}).get("allowlist", []))
            + tuple(manifest.get("stale_path_whitelist", []))),
        "memory_hygiene": lambda: check_memory_hygiene(
            {f"{os.path.basename(live['memories_dir'])}/MEMORY.md": os.path.join(live["memories_dir"], "MEMORY.md"),
             "USER.md": os.path.join(live["memories_dir"], "USER.md")},
            budget_chars=25000, whitelist_prefixes=wl),
        "skill_catalog": lambda: check_skill_catalog(live["skills_dir"]),
        "cron_grid": lambda: (lambda f, ev: f)(
            check_cron_grid(manifest["cron_grid"]["hermes_jobs"],
                            manifest["cron_grid"]["system_participants"],
                            tuple(manifest["cron_grid"]["window"]),
                            manifest["cron_grid"].get("min_gap_min", 10))[0],
            None),
        "cron_live": lambda: check_cron_live(
            manifest.get("cron_live", {}).get("expected_scripts", [])),
        "crontab_writers": lambda: check_crontab_writers(repo),
        "service_persistence": lambda: check_service_units(
            [(u["unit"], u["rule"], u.get("bridge_bound", False))
             for u in manifest.get("service_units", [])]),
    }

    names = [args.check] if args.check else list(registry)
    report = {}
    for n in names:
        out = registry[n]()
        if n == "cron_grid":
            out = out
        report[n] = out if isinstance(out, list) else out[0]

    fails = sum(1 for f in report.values() for x in f if x.get("sev") == "FAIL")
    warns = sum(1 for f in report.values() for x in f if x.get("sev") == "WARN")

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1, default=str))
    else:
        for n, fs in report.items():
            for x in fs:
                if x.get("sev") in ("FAIL", "WARN"):
                    extra = {k: v for k, v in x.items() if k not in ("sev", "why")}
                    print(f"[{x['sev']}] {n}: {x.get('why')} {json.dumps(extra, ensure_ascii=False, default=str)[:200]}")
        print(f"summary: {fails} FAIL / {warns} WARN across {len(report)} checks")

    return 1 if fails else (2 if warns else 0)

if __name__ == "__main__":
    sys.exit(main())
