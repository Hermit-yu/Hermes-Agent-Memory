# Upgrading Hermes Agent itself (git install)

The agent upgrading its own code is the highest-risk routine change: the update
restarts the gateway, which ends the session doing the upgrade. Never start it
without a written plan and an explicit go-ahead — a user asking "update to the
latest" has asked for an assessment plus a plan first, not for an immediate
`hermes update`.

## 1. Read-only assessment (do this before proposing anything)

```bash
hermes --version                     # "Hermes Agent vX.Y.Z+... (date) · upstream <sha>" + Install method
cd "$HERMES_HOME/hermes-agent" && git status --short && git log --oneline -1
git fetch origin && git rev-list --left-right --count HEAD...origin/main   # behind / ahead
git show origin/main:pyproject.toml | grep -m1 '^version'
hermes update --plan                 # read-only: install kind, every running service + supervisor + restart method
hermes update --help                 # confirm flags still exist before quoting them
```

What each answer decides:

- **`Install method: git`** — source is a git checkout, so rollback is `git reset --hard <old sha>`.
  A dirty worktree or local commits are the one thing that makes the update risky; report
  the file count. Clean worktree = no merge conflicts to arbitrate.
- **Behind count** — anything in the tens of thousands means a major version jump
  (0.x → 1.0) with accumulated behaviour changes, not a patch bump. Say so plainly;
  do not present it as a routine update.
- **`--plan` output** — lists each service with its supervisor and restart method.
  This is the authoritative answer to "what breaks", better than guessing from units.

## 2. Assess the breaking changes against THIS home

```bash
git log --oneline HEAD..origin/main --grep='BREAKING'          # full list
git log -1 --format='%B' <sha>                                 # read the actual body, not just the title
grep -n '^_config_version:' "$HERMES_HOME/config.yaml"          # local config schema version
git show origin/main:hermes_cli/config_migrations.py | grep -nE '^    \([0-9]+, '   # versioned migration steps
git show origin/main:hermes_cli/config_defaults.py | grep -n -A20 '"<section>":'
```

Rules that matter:

- **Read the commit body, not the title.** A `BREAKING` label alone does not tell you the
  impact. One such commit removed a CJK FTS5 tokenizer — genuinely breaking for anyone who
  configured `sessions.cjk_fts`, completely inert for a home that never set it (the loader
  returned False on every install, CJK already fell back to trigram/LIKE). Verify with
  `grep -n 'cjk_fts\|HERMES_CJK_FTS\|HERMES_FTS5_CJK' config.yaml .env` before calling it
  a blocker or a non-event.
- **Grep the config and `.env` for every removed key/section named in the migration steps.**
  Config migrations (`run_migrations`, table-driven, `stop_at_failure=True`) transform and
  delete keys automatically — an owned section that disappears (`browser.backend`,
  `extension_control`) is handled, not a blocker, but the user must be told which settings
  the migration will drop and what replaces them.
- **`SUPPORT_FLOOR_VERSION` exists.** A config far below the floor is refused with a message
  telling you to regenerate — if the local `_config_version` is near it, flag that the update
  will hard-stop rather than half-apply.
- **A tool that "left Hermes" usually has a replacement, not a gap.** Read the `REMOVAL NOTE:`
  comment in `config_defaults.py` for that section; it names the surviving path.
- **On the `stable` channel, read the release notes' `⚠️ Upgrade notes` block, not
  `git log --grep`.** A stable tag is one squashed release: `git log <old-tag>..HEAD` returns
  thousands of upstream commits whose titles carry incidental "breaking"/"removed" words.
  Use `gh release view <tag> --json body -q .body | grep -nE 'Upgrade notes|Changed defaults|Removed|no longer'`
  and read that section. A patch release (`x.y.z`, z>0) ships no curated notes — read the
  umbrella `x.y.0` release that rolled up the window.
- **Changed defaults are what bite silently.** After the update, check each new default against
  this home with `hermes config get <key>` and report what is now on. `cron.proactive` (Hermes
  offers to schedule jobs) and `display.prompt_suggestions` are on by default; `lsp.enabled`
  is off by default. Ask before flipping any of them.
- **Check the source for platform scope before recommending a flip.** The release note's cost
  claim can be wrong for this home: `display.prompt_suggestions` only runs where a composer
  exists — `agent/prompt_suggestion.py`'s `_COMPOSER_PLATFORMS = {"cli","tui","desktop"}` —
  so a Telegram session is skipped outright and costs zero extra requests. One grep
  (`grep -n _COMPOSER_PLATFORMS agent/prompt_suggestion.py`) settles it. If a recommendation
  you already reported turns out wrong, correct the report file and commit the fix — do not
  leave the wrong advice standing.

## 3. Backup plan (three independent rollback paths)

```bash
TS=$(date +%Y%m%d-%H%M%S); B="$HOME/backups/hermes-update-$TS"; mkdir -p "$B"
cd "$HERMES_HOME/hermes-agent" && git rev-parse HEAD > "$B/OLD_COMMIT"
tar czf "$B/hermes-config.tar.gz" "$HERMES_HOME/config.yaml" "$HERMES_HOME/.env" \
    "$HERMES_HOME/memories" "$HERMES_HOME/cron/jobs.json" "$HERMES_HOME/skills"
sqlite3 "$HERMES_HOME/state.db" ".backup '$B/state.db'"   # online, no lock, no downtime
```

**Back up `state.db` with `.backup`, never with `tar`.** It is a live multi-hundred-MB
SQLite database; a plain copy can capture a torn WAL. `.backup` is the official
consistency snapshot and does not stop the gateway. Keep the source commit sha and the
config/secret/skill tarball separate from the db dump so each can be restored alone.

`hermes update --backup` also takes its own quick snapshot + `HERMES_HOME` zip — it does
not replace the explicit `state.db` backup.

## 4. Execute

```bash
hermes update --check          # update actually available
hermes update --plan           # re-read after fetch; confirm service list
hermes update --backup --yes   # --yes accepts config-migration prompts; let it restart services
```

- Do **not** pass `--no-gateway-restart` to avoid the interruption; the gateway restart is
  the thing being verified. Let it restart itself.
- Do not `--no-backup`. Do not `--force` unless the plan reported a blocker.

### 预估耗时（先给数，再动手）

Estimate from the previous receipt's stage timestamps, not from the version delta:

```bash
python3 - "$(ls -t "$HERMES_HOME/logs/update_receipts"/update_*.json | head -1)" <<'PY'
import json,sys; d=json.load(open(sys.argv[1]))
for s in d.get("stages", []): print(s["name"], s["outcome"], s["at"])
PY
```

Stages run `plan → snapshot → apply → deps → build`; **`apply` (git fetch/pull) is the bulk** —
on a `blob:none` partial clone a few thousand new commits ran ~38 of ~43 minutes, deps+build
~5 min. Quote a window from that (e.g. "约 40–50 分钟"), and say the gateway restarts at the end
so the chat drops about a minute. No receipt yet → use the `=== hermes update started` line at
the top of `logs/update.log` against the file's mtime.

### 从正在运行的聊天轮里升级会怎样

`hermes update` started from a tool call inside a gateway session waits for idle
(`hermes-gateway: draining (up to 1885s)`), then prints `Could not pause every gateway …
restarting them`, restarts the gateway — and that restart kills the updater before its last
steps (`Preparing pinned cua-driver`, post-update notices, lock cleanup). This is normal, not
a failed update: judge by the **receipt stages all `success`** plus a `Starting Hermes Gateway`
line in `gateway.log` later than the `build` stage, not by the log tail (it stops at the drain
line).

Leftovers after the cut are harmless and do not block the next update:
- `.git/hermes-update.lock` — an flock kernel lock, released when the process exits; the file
  staying on disk is expected.
- `.git/hermes-update-recovery/<old-sha>/` — the pre-update recovery code.
- `~/.hermes/.hermes-update-in-progress` should be gone once the gateway is back — check it.

## 5. Verify with real output, then report

```bash
hermes --version                                  # new version string
hermes doctor                                     # no ERROR
systemctl --user is-active hermes-gateway         # gateway usually lives in USER systemd
systemctl is-active hermes-dashboard              # or whatever --plan reported
hermes config get model.default                   # survived migration unchanged
ls "$HERMES_HOME/skills" | wc -l                  # >= pre-update count
hermes kanban list | head -3                      # board readable
hermes chat -q "回复：升级验证通过"                # model path alive
```

On a home whose gateway is a plain process (`hermes … gateway run`), `systemctl is-active
hermes-gateway` reports `inactive` / unit-not-found while the gateway is fine — check
`pgrep -af 'gateway run'` and the last `Starting Hermes Gateway` line in `gateway.log`.

Checks that caught real state after a mid-flight cut (all cheap):
```bash
python3 - "$(ls -t "$HERMES_HOME/logs/update_receipts"/update_*.json | head -1)" <<'PY'
import json,sys; d=json.load(open(sys.argv[1])); print([(s["name"], s["outcome"]) for s in d["stages"]])
PY
grep "Starting Hermes Gateway" "$HERMES_HOME/logs/gateway.log" | tail -1   # must be later than the build stage
hermes cron list | grep -cE '^[[:space:]]*[0-9a-f]{12}'                    # same job count as before
ls -d "$HERMES_HOME/profiles"/*/ | wc -l                                    # profiles intact
grep -n "config format updated" "$HERMES_HOME/logs/update.log"             # profile migrations applied
hermes update --check                                                       # "Up to date with ..."
```

- **`hermes doctor` findings are not proof of a bad update** — read each line: the legacy
  `custom_providers` list-format notice, npm audit warnings and sub-plugins disabled for an
  invalid schema predate the update. Report only what the update introduced.

Check the non-Hermes stack too, to prove nothing leaked: `docker ps` container count and
status should be identical to the pre-update baseline. `hermes update` only touches the
git checkout and its venv — Postgres, nginx, and unrelated containers must show zero change;
if they do not, that is a finding to report, not to gloss over.

Smoke-testing is not optional for a major-version jump: unlabelled behaviour changes in a
large commit range only surface at runtime.

## 6. Rollback

```bash
systemctl --user stop hermes-gateway; systemctl stop hermes-dashboard
cd "$HERMES_HOME/hermes-agent" && git reset --hard "$(cat "$B/OLD_COMMIT")"
hermes update --no-gateway-restart --force || python -m pip install -e .
tar xzf "$B/hermes-config.tar.gz" -C / && sqlite3 "$HERMES_HOME/state.db" ".restore '$B/state.db'"
systemctl --user start hermes-gateway; systemctl start hermes-dashboard
hermes --version     # back to the old version
```

State the rollback trigger conditions up front (doctor ERROR, gateway restart loop, model
calls failing, dashboard 502, lost skills/memory) so the decision is not made under pressure.

## 7. What the plan must state before asking for go-ahead

Current version and target, install method, clean/dirty worktree, breaking-change list with
per-item impact on this home, every service that restarts with its expected downtime,
services explicitly untouched, the three rollback paths, and the verification commands.
Ask for a time window — the agent itself goes dark for the restart — and note any cron job
whose next tick could be skipped. Quote the duration from the last receipt's stage timings
(see `预估耗时` in §4) instead of guessing; the chat drops for about a minute at the end.

## 8. Post-upgrade symptoms that are NOT the update failing

Check these before reporting a problem or rolling back.

- **Every `hermes` call spawns a background `git fetch` when `updates.check` is true.**
  On a big checkout (tens of thousands of commits, `blob:none` partial clone) that fetch
  saturates IO/CPU and drags the whole box down: `hermes --help` times out at 120 s,
  `hermes kanban list` goes 5 s → 10-21 s, even `docker ps` times out and swap fills.
  Diagnose with `ps -eo args | grep '[g]it-core/git.*fetch'` while a CLI call is slow.
  Fix: `hermes config set updates.check false` (explicit `hermes update --check` still
  works) and `hermes config set updates.pre_update_backup quick`. Measure before/after.
- **`hermes doctor` can exit 124 on timeout while the install is healthy.** Its dashboard
  import probe is slow and blocks the rest of the report. Verify the surface directly:
  `curl -s -o /dev/null -w 'HTTP %{http_code} in %{time_total}s' http://<bind>:<port>/`
  (a 302 to the sign-in page is a pass).
- **`hermes cron run <id>` (direct trigger) needs the gateway and fails when it is busy** —
  `Gateway connection failed; no local fallback`, recorded as `status=unknown` with no
  output file. This is not a broken job; scheduled ticks run inside the gateway and work.
  Verify a job's real work by running its core command by hand, not by direct-triggering
  it from inside a live chat turn.
- **After the update the checkout may sit on the `stable` channel**, so
  `hermes update --check` reports `No newer release ... this checkout is newer`. That is
  normal for a `main` checkout — not a stuck update.

## Pitfalls

- **An old `browser_harness` daemon from the previous venv survives the update and breaks
  `browser_exec`.** The update swaps the Python venv; a daemon started before it keeps
  running under the old interpreter and never answers the new client — `new_tab` succeeds
  but `Runtime.evaluate timed out after 30s`. Find it with
  `ps -eo pid,args | grep '[b]rowser_harness.daemon'` (note the old `python-3.x.y+<date>`
  path), kill it by PID, then retry: the tool relaunches on the new venv. The first call
  after the update also cold-starts Chromium (~1-2 min), so one timeout is not a failure —
  retry once before diagnosing further.
- **`pkill -f 'git.*fetch'` kills the shell running it**, because the pattern matches the
  command's own argv — the terminal returns SIGTERM (-15). Resolve PIDs first
  (`ps -eo pid,args | grep '[g]it-core/git'`) and kill by PID, or narrow the pattern so it
  cannot match itself.
- **A systemd unit that warns it lacks `RestartPreventExitStatus=78` crash-loops on a
  permanent refusal instead of parking.** Add a drop-in rather than editing the unit:
  `printf '[Service]\nRestartPreventExitStatus=78\n' >> /etc/systemd/system/<unit>.d/override.conf`
  then `systemctl daemon-reload`; verify with
  `systemctl show <unit> -p RestartPreventExitStatus`.
- **`hermes update` does not touch Docker, Postgres, nginx, or other profiles' data.**
  Saying "it might break the stack" without checking `--plan` is a fabricated risk; the
  reverse — assuming nothing can break — is worse. `--plan` answers it.
- **The gateway is usually a `systemd --user` unit** (`systemctl --user is-active
  hermes-gateway`), not a system unit. Verify the session can reach it before promising a
  restart will self-heal; with `Restart=always` + `Linger=yes` it does.
- **`git grep` across `origin/main` on a large checkout can hang for minutes.** Scope it
  (`-- 'agent/*.py' 'hermes_cli/*.py'`) and set a timeout, or read `config_defaults.py`
  comments instead of grepping the whole tree.
- **Never report the update as done from `hermes update` exit 0 alone.** Version string +
  doctor + live model call + unchanged container count are the evidence.
