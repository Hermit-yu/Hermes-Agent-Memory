#!/usr/bin/env python3
"""Lint an llm-wiki vault. Usage: lint_wiki.py <wiki_path>

Checks: orphan pages (0 inbound), broken wikilinks, <2 outbound links,
index completeness + Total-pages header mismatch, required frontmatter,
taxonomy-external tags, pages >200 lines, raw/ sha256 drift.
Exit 1 if any issue, else 0. Stdlib only.
"""
import glob, os, re, sys, hashlib

WIKI = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("WIKI_PATH", os.path.expanduser("~/wiki"))
LAYERS = ["entities", "concepts", "comparisons", "queries"]
REQUIRED = ["title", "created", "updated", "type", "tags", "sources"]
issues = []

pages = []
for d in LAYERS:
    pages += glob.glob(os.path.join(WIKI, d, "*.md"))
slugs = {os.path.splitext(os.path.basename(p))[0]: p for p in pages}

# taxonomy: tags listed after the colon on "- ..." lines in SCHEMA.md Tag Taxonomy section
taxonomy = set()
schema_path = os.path.join(WIKI, "SCHEMA.md")
if os.path.exists(schema_path):
    in_tax = False
    for line in open(schema_path, encoding="utf-8"):
        if re.match(r"#{1,6}\s.*[Tt]axonomy", line):
            in_tax = True; continue
        if in_tax and re.match(r"#{1,6}\s", line):
            in_tax = False
        if in_tax and line.lstrip().startswith("- ") and ":" in line:
            taxonomy.update(re.findall(r"[a-zA-Z0-9][a-zA-Z0-9\-]*", line.split(":", 1)[1]))
else:
    issues.append("SCHEMA.md missing")

inbound = {s: 0 for s in slugs}
for slug, path in sorted(slugs.items()):
    txt = open(path, encoding="utf-8").read()
    links = [l.strip() for l in re.findall(r"\[\[([^\]|#]+)", txt)]
    if len(links) < 2:
        issues.append(f"{slug}: only {len(links)} outbound wikilink(s), minimum 2")
    for l in links:
        if l in inbound: inbound[l] += 1
        else: issues.append(f"{slug}: broken wikilink [[{l}]]")
    fm = re.match(r"^---\n(.*?)\n---", txt, re.S)
    if not fm:
        issues.append(f"{slug}: missing frontmatter block"); continue
    for field in REQUIRED:
        if not re.search(rf"^{field}:", fm.group(1), re.M):
            issues.append(f"{slug}: frontmatter missing '{field}'")
    tm = re.search(r"^tags:\s*\[(.*?)\]", fm.group(1), re.M | re.S)
    if tm and taxonomy:
        for t in [x.strip() for x in tm.group(1).split(",") if x.strip()]:
            if t not in taxonomy:
                issues.append(f"{slug}: tag '{t}' not in SCHEMA taxonomy")
    n = len(txt.splitlines())
    if n > 200:
        issues.append(f"{slug}: {n} lines > 200, candidate for splitting")
for slug, c in inbound.items():
    if c == 0:
        issues.append(f"{slug}: orphan (0 inbound links)")

# index completeness + header total
index_path = os.path.join(WIKI, "index.md")
if os.path.exists(index_path):
    idx = open(index_path, encoding="utf-8").read()
    for slug in slugs:
        if f"[[{slug}]]" not in idx:
            issues.append(f"{slug}: not listed in index.md")
    hm = re.search(r"Total pages:\s*(\d+)", idx)
    if hm and int(hm.group(1)) != len(pages):
        issues.append(f"index.md header says {hm.group(1)} pages, actual Layer-2 pages: {len(pages)}")
else:
    issues.append("index.md missing")

# raw sha256 drift: hash body after closing --- with leading blank lines stripped
for p in glob.glob(os.path.join(WIKI, "raw", "**", "*.md"), recursive=True):
    txt = open(p, encoding="utf-8").read()
    sm = re.search(r"^sha256:\s*([0-9a-f]{64})", txt, re.M)
    if not sm: continue
    parts = txt.split("---", 2)
    if len(parts) < 3: continue
    body = parts[2].lstrip("\n")
    got = hashlib.sha256(body.encode()).hexdigest()
    if got != sm.group(1):
        issues.append(f"{os.path.relpath(p, WIKI)}: sha256 drift (stored {sm.group(1)[:12]} vs recomputed {got[:12]})")

if issues:
    print(f"LINT FAIL: {len(issues)} issue(s) in {WIKI}")
    for i in issues: print(" -", i)
    sys.exit(1)
print(f"LINT OK: {len(pages)} pages, no issues")
