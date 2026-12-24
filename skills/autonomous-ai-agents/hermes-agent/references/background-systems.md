# Durable & Background Systems

Four systems run alongside the main conversation loop. Quick reference
here; full developer notes live in `AGENTS.md`, user-facing docs under
`website/docs/user-guide/features/`.

### Delegation (`delegate_task`)

Spawn a subagent with an isolated context + terminal session.

- **Single:** `delegate_task(goal, context)`.
- **Batch:** `delegate_task(tasks=[{goal, ...}, ...])` runs children in
  parallel, capped by `delegation.max_concurrent_children` (default 3).
- **Background:** `delegate_task(background=true)` returns a handle
  immediately and keeps the parent loop going; the child's result
  re-enters the conversation as a new turn when it finishes.
- **Roles:** `leaf` (default; cannot re-delegate) vs `orchestrator`
  (can spawn its own workers, bounded by `delegation.max_spawn_depth`).
- **Not durable.** A backgrounded child is still process-local — if the
  parent process exits, the child is lost. For work that must outlive
  the process, use `cronjob` or
  `terminal(background=True, notify_on_complete=True)`.

Config: `delegation.*` in `config.yaml`.

### Cron (scheduled jobs)

Durable scheduler — `cron/jobs.py` + `cron/scheduler.py`. Drive it via
the `cronjob` tool, the `hermes cron` CLI (`list`, `add`, `edit`,
`pause`, `resume`, `run`, `remove`), or the `/cron` slash command.

- **Schedules:** duration (`"30m"`, `"2h"`), "every" phrase
  (`"every monday 9am"`), 5-field cron (`"0 9 * * *"`), or ISO timestamp.
- **Per-job knobs:** `skills`, `model`/`provider` override, `script`
  (pre-run data collection; `no_agent=True` makes the script the whole
  job), `context_from` (chain job A's output into job B), `workdir`
  (run in a specific dir with its `AGENTS.md` / `CLAUDE.md` loaded),
  multi-platform delivery.
- **Invariants:** 3-minute hard interrupt per run, `.tick.lock` file
  prevents duplicate ticks across processes, cron sessions pass
  `skip_memory=True` by default, and cron deliveries are framed with a
  header/footer instead of being mirrored into the target gateway
  session (keeps role alternation intact).
- **CLI arg shape:** in `hermes cron create`, `schedule` and `prompt` are
  **positional** — `hermes cron create '0 9 * * *' '<prompt>' --name X --deliver
  origin`. `--schedule` / `--prompt` are flags of `edit` only; passing them to
  `create` fails with "unrecognized arguments". Rewrite a job's description with
  `hermes cron edit <job_id> --prompt '<new text>'`.
- **Write job prompts in plain language, not shorthand.** The prompt is what the
  scheduled run reads; jargon ("D3 护栏", "P0/P1", "promote", "heartbeat",
  "taxonomy") makes the run guess and produces reports the user cannot read.
  Give each step as an ordinary sentence ("每天早上帮我检查一下任务看板…"), keep only
  real paths/commands verbatim, and state the no-work outcome ("没有新资料就说一句").
  Write the commit/delivery summary in the same plain register.
- **`hermes cron run <id>` blocks until the run finishes** — minutes for a real
  job. A foreground subprocess timeout kills it mid-run and the execution lands
  `status=unknown` with no delivery: it reads as a job failure but it is the
  caller being reaped. Trigger detached, then poll:
  `subprocess.Popen(["hermes","cron","run",id], start_new_session=True)`, then
  `SELECT status, delivery_outcome, started_at, finished_at FROM executions WHERE
  `job_id=? ORDER BY rowid DESC LIMIT 1` on `~/.hermes/cron/executions.db` every
  ~2 min until status leaves `running`.
- **Two different reasons a direct trigger lands `status=unknown` — tell them apart.**
  If `executions.error` says `Gateway connection failed; no local fallback`, the direct
  trigger needed the gateway and the gateway was busy running the very turn that fired
  it — a caller-side limitation, not a broken job; scheduled ticks run inside the
  gateway and are unaffected. If it was your own foreground wait that timed out, that is
  the reaping case above. Either way, verify the job's real work by running its core
  command by hand, not by concluding the job is broken.
- **"Triggered / succeeded" from the CLI is not evidence the job did work.**
  Verify three things: `executions.db` shows `status=completed` and
  `delivery_outcome=delivered`; the run's answer is readable in
  `~/.hermes/cron/output/<job_id>/<timestamp>.md` (read its `## Response`
  section); and whatever the job claims to have produced actually changed on
  disk (file mtime, `git log`/HEAD, log tail). Completed with no output file and
  no artifact change means it did nothing.
- **Record a baseline before triggering side-effect jobs, and re-run detached
  after a caller-kill.** Snapshot HEAD/status/file mtimes first so pre-existing
  dirty files are not misattributed to the job, and stage only the intended
  scope afterwards. If status lands `unknown` because your own foreground
  wait timed out and reaped the CLI, that is a caller failure, not a job
  failure — re-trigger detached and poll, instead of reporting it failed.
  After `cron edit`, reload `jobs.json` and confirm the new prompt persisted,
  jargon-free, with schedule/deliver unchanged.
- **Reschedule by full round-trip, not partial update.** List the jobs first and
  carry the original `prompt` / `skills` / `workdir` / `monitor` back in the update
  payload, changing only `schedule`; a partial payload is a whole-record write, so
  an omitted field is a cleared field. Then re-list and read `next_run_at` for each
  job — the schedule string echoing back is not proof the next run moved.
- **Stagger same-hour jobs; the user wants 9–11 点 each 10 minutes apart.** Multiple
  LLM-backed cron jobs firing on the same minute collide on the model quota and
  rate-limit each other. Keep the slot map (09:00 / 09:10 / … / 10:10) when adding
  or moving a job, and when the user asks to "错开", move every job in the window,
  not just the new one. Jobs outside the window (early-morning compiles, weekly
  archive, cert renewal) stay put — don't sweep them into the stagger.

### Monitor mode (change-gated cron)

`cronjob` accepts a `monitor` field: a script path **relative to `~/.hermes/scripts/`** (pass just the filename, e.g. `vaultwarden-version-check.sh`) or an http(s) URL. Cheap, no LLM.

- **The script runs every tick; its output is hashed as exact bytes.** Unchanged output suppresses the agent run entirely (silent `no_change` tick); changed output wakes the agent with a `MONITOR CHANGE DETECTED` diff injected into the prompt. The first tick always runs as the baseline.
- **Output must be deterministic.** No timestamps, no random ordering, no "generated at" lines — anything that differs per-run makes every tick look changed and the agent runs every tick, defeating the gate. Print only the fields you compare, e.g. two stable lines `upstream=<latest release tag>` and `local=<installed version>`.
- **Script must be executable and self-contained** (`chmod +x`); it runs from `~/.hermes/scripts/`, so use absolute paths inside it for anything outside that dir.
- **Run the script twice by hand before wiring it up** to confirm the two runs are byte-identical — this is the single check that proves the gate will stay quiet. Then fire one manual `cronjob action=run` to establish the baseline so the first scheduled tick doesn't surprise-wake.
- **Use it for "tell me when upstream publishes a new version"** checks (self-hosted apps, model releases): keep the agent out of the loop until the value actually changes.

User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/cron

### Curator (skill lifecycle)

Background maintenance for agent-created skills. Tracks usage, marks
idle skills stale, archives stale ones, keeps a pre-run tar.gz backup
so nothing is lost.

- **CLI:** `hermes curator <verb>` — `status`, `usage`, `run`, `pause`,
  `resume`, `pin`, `unpin`, `archive`, `restore`, `list-archived`, `prune`,
  `backup`, `rollback`.
- **Slash:** `/curator <subcommand>` mirrors the CLI.
- **Scope:** only touches skills with `created_by: "agent"` provenance.
  Bundled + hub-installed skills are off-limits. **Never deletes** —
  max destructive action is archive. Pinned skills are exempt from
  every auto-transition and every LLM review pass.
- **Cost:** the deterministic inactivity/prune sweep runs for free. The
  aux-model "consolidate overlapping skills into umbrellas" pass is
  **off by default** — opt in with `curator.consolidate: true` or
  `hermes curator run --consolidate`. Routine background curation costs
  zero tokens.
- **Telemetry:** sidecar at `~/.hermes/skills/.usage.json` holds
  per-skill `use_count`, `view_count`, `patch_count`,
  `last_activity_at`, `state`, `pinned`.

Config: `curator.*` (`enabled`, `interval_hours`, `min_idle_hours`,
`stale_after_days`, `archive_after_days`, `backup.*`).
User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/curator

### Kanban (multi-agent work queue)

Durable SQLite board for multi-profile / multi-worker collaboration.
Users drive it via `hermes kanban <verb>`; dispatcher-spawned workers
see a focused `kanban_*` toolset gated by `HERMES_KANBAN_TASK`, and
orchestrator profiles can opt into the broader `kanban` toolset. Normal
sessions still have zero `kanban_*` schema footprint unless configured.

- **CLI verbs (common):** `init`, `create`, `list` (alias `ls`),
  `show`, `assign`, `link`, `unlink`, `comment`, `complete`, `block`,
  `unblock`, `archive`, `tail`. Less common: `watch`, `stats`, `runs`,
  `log`, `dispatch`, `daemon`, `gc`.
- **Worker/orchestrator toolset:** `kanban_show`, `kanban_complete`,
  `kanban_block`, `kanban_heartbeat`, `kanban_comment`, `kanban_create`,
  `kanban_link`; profiles that explicitly enable the `kanban` toolset
  outside a dispatcher-spawned task also get `kanban_list` and
  `kanban_unblock` for board routing.
- **Dispatcher** runs inside the gateway by default
  (`kanban.dispatch_in_gateway: true`) — reclaims stale claims,
  promotes ready tasks, atomically claims, spawns assigned profiles.
  Auto-blocks a task after `failure_limit` consecutive spawn failures
  (default 2; configurable via `kanban.failure_limit` or per-task
  `max_retries`).
- **Isolation:** board is the hard boundary (workers get
  `HERMES_KANBAN_BOARD` pinned in env); tenant is a soft namespace
  within a board for workspace-path + memory-key isolation.
- **Per-task runtime cap is set at creation, not in global config.**
  `hermes kanban create ... --max-runtime 30m` (seconds or durations like
  `90s`, `2h`) stores `max_runtime_seconds`; the dispatcher kills only tasks
  where it is set, and run logs show `limit_seconds`. There is no kanban-wide
  timeout in `config.yaml` to bump — do not hunt for one, and editing
  finished/archived task rows changes nothing. For heavy research/verification
  tasks (many searches + per-site checks) set `--max-runtime 30m` upfront;
  20m repeatedly ends at `elapsed > limit` and burns a retry.
- **Recovering cards blocked by the runtime cap:** `hermes kanban edit` has no runtime
  flag, and `unblock` alone re-runs the same 20m wall. Before unblocking, back up
  `~/.hermes/kanban.db`, then `UPDATE tasks SET max_runtime_seconds=1800 WHERE id IN (...)`
  (sqlite3 with `PRAGMA busy_timeout=30000`) and `hermes kanban unblock <id>`. Leave
  `consecutive_failures` alone — the counter resets on the next successful run. Unblock
  several and let `kanban.max_in_progress` queue the rest rather than running them
  all at once. Confirm the run is real: `hermes kanban runs <id>` shows a new
  `(running)` attempt and `ps` shows a `kanban task <id>` worker — `status: running`
  on the board alone is not proof.
- **Dispatcher cadence is read once, at watcher start.** `dispatch_interval_seconds`
  is resolved into `settings.interval` when the embedded dispatcher boots and the
  loop reuses it, so a config edit does nothing until the gateway restarts
  (contrast with the concurrency caps, which are re-read each tick). Read the live
  cadence from `grep 'embedded in gateway (interval=' ~/.hermes/logs/gateway.log |
  tail -1`, not from `hermes config get`. Tick lines appear only when a tick
  actually acted (`spawned=` / `reaped=` / `reclaimed=`), so a quiet log is not
  evidence the dispatcher stopped.
- **`managed_worker_hello_timeout` is a boot budget, not a task failure.** A
  spawned worker must send its hello within `HELLO_SECONDS` (60, hardcoded in
  `gateway/session_managed_worker.py`) or the gateway declares it lost. On a host
  whose profile takes longer than that to load (large skill set, heavy memory),
  every run dies at handshake and the card cycles crashed → blocked no matter how
  small the task. Count it before blaming the card or the prompt:
  `grep -c 'managed_worker_hello_timeout\|managed_worker_failed' ~/.hermes/profiles/<p>/logs/gateway.log`.
  When the work is "run this one command and report the result", skip worker
  dispatch entirely: have cron execute the command itself (an internal `flock`
  already serialises it, which IS the concurrency gate) and then create the card
  and `complete` it immediately as an audit record — a card that exists for
  seconds is never claimed by the dispatcher.
- **A lost worker leaves its child process running.** When the worker is reaped
  mid-run, the spawned bash keeps going as an orphan and still holds the script's
  `flock`, so the retry exits at the lock and looks like a brand-new bug. Find it
  by pid and elapsed time (`ps -eo pid,ppid,etime,args`) and kill that PID.
- **Before unblocking anything, check whether the task is still worth running.**
  Repeated identical-title cards (one per day, each timing out) mean the same work is
  being re-created and re-failed; look at whether a later card already delivered the
  result (`kanban show` on the done sibling). Re-running a duplicate burns quota for
  nothing — archive it instead and say why.

User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban

## Shell scripts behind cron / kanban cards — two traps that fake "nothing to do"

- **`VAR=$(timeout N cmd) || VAR=""` erases the difference between "failed" and
  "empty".** A DB timeout or any non-zero exit lands as an empty value, and the
  caller then reports "queue empty / no candidates" indefinitely while the rows
  sit in the table. Capture the status separately and branch on it:
  ```bash
  OUT=$(timeout 180 cmd); RC=$?
  if [ $RC -ne 0 ]; then log "query failed rc=$RC"; sleep 30; continue; fi
  ```
  Give DB-backed lookups a generous timeout — a 60s budget under a concurrent bulk
  write is the usual trigger. When a long-running job suddenly "has no work",
  check the raw table counts before concluding the source dried up.
- **`pkill -f '<script>.sh'` also matches the shell that launched it.** The
  caller's own command line contains the pattern, so it SIGTERMs itself and the
  rest of the script never runs. Kill the pid you found via
  `ps -eo pid,ppid,etime,args`, or anchor the pattern to interpreter + absolute
  path and exclude `$$`.
