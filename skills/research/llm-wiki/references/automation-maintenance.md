# Automated Wiki Maintenance (cron)

Use when setting up scheduled compile / lint / synthesis / archive / backup for an llm-wiki.
General rules: resolve real paths before writing prompts, create jobs idempotently, and verify runs — a created job is not a working job.

## 1. Resolve paths first (never copy template placeholders literally)

Templates often contain `~/wiki/...` or other defaults. Before creating any job:

1. Read `WIKI_PATH` from `${HERMES_HOME:-~/.hermes}/.env`; fall back to `~/wiki` only if unset.
2. Create `$WIKI/_lint` and `$WIKI/_archive` inside the real wiki — job prompts must reference those, not a placeholder home path.
3. List existing jobs first (`hermes cron list`) and reuse/skip jobs with the same name or duty; creating duplicates wastes scheduler slots and double-writes the wiki.

## 2. Create syntax that works

Schedule is a **positional** argument, not a `--schedule` flag:

```bash
hermes cron create '0 7 * * *' \
  --name "wiki-每日编译" \
  --deliver origin \
  --workdir /path/to/wiki-parent \
  --skill llm-wiki \
  "<self-contained prompt>"
```

- `--skill llm-wiki` so the scheduled agent loads these conventions.
- `--deliver origin` returns summaries to the originating chat; `--failure-deliver telegram` routes failures elsewhere.
- Check `hermes cron create --help` if unsure — do not guess flags from another tool's CLI.

## 3. The five job archetypes

| Job | Typical cadence | Duty | Safety rule baked into the prompt |
|---|---|---|---|
| Compile | daily, early morning | Scan new/changed `raw/` material, extract entities, update pages, wikilinks, index.md, log.md | Follow SCHEMA: frontmatter, ≥2 outbound links, taxonomy tags only, `verified:` on volatile facts |
| Lint audit | weekly | Orphans, broken links, frontmatter, taxonomy-external tags, stale content, missing cross-links | Run `scripts/lint_wiki.py` first; write report to `$WIKI/_lint/audit-YYYY-MM-DD.md`; summarize in chat |
| Synthesis | weekly | Promote recurring query/entity topics into `comparisons/` or `concepts/` pages | Respect SCHEMA page thresholds (≥2 sources or central entity) before creating pages |
| Archive | weekly | Move `raw/` material untouched >30 days | **Only move if a wiki page already covers it** (grep the page `sources:` / `^[raw/...]` provenance markers); uncovered items stay put and are listed for the user |
| Backup sync | weekly | Commit and push a durable copy | See §4 — secret scan before push, failure notification on |

## 4. Backup/sync when the wiki is not its own git repo

Common shape: the live wiki lives outside a repo, and a mirror copy lives inside a memory/long-term repo. The backup job must then:

1. `rsync -a --delete "$WIKI/" <repo>/<mirror-path>/`
2. Scan the staged diff for plaintext secrets before committing (config files with inline passwords, `.env` files, tokens). Files containing live credentials are **never** committed — commit a redacted `.example` template with `${ENV_VAR}` placeholders instead, and keep `.env`/credential files in `.gitignore`.
3. `git add -A && git commit -m "... <date> ..." && git push` — only when there are changes; a no-change run is expected behavior, not a failure.
4. On failure (including push rejection), notify via the configured failure channel with the concrete reason.

If the wiki *is* its own repo, skip the rsync and commit/push in place.

## 5. Verify — “created” ≠ “running correctly”

After creating jobs:

1. `hermes cron list` — confirm every job, schedule, deliver target, and next-run time.
2. `hermes cron status` — scheduler/gateway healthy, expected active-job count.
3. Trigger the safest job (backup sync) once: `hermes cron run <job-id>`.
4. Confirm effects, not just the trigger echo:
   - `hermes cron runs <job-id>` shows `completed`
   - `diff -rq "$WIKI" <repo-mirror>` is clean after sync
   - `git -C <repo> log --oneline -3` / `git ls-remote origin <branch>` match when a commit was expected
5. Read the run output itself — surface model-fallback/quota warnings as delivery risk instead of silently claiming success.
6. Report honestly by category: verified (list evidence), pending first natural run (jobs whose cadence has not fired yet — say so, do not call them proven), failed/risky (with cause). Never upgrade “created + one test run” into “the whole system is proven”.
