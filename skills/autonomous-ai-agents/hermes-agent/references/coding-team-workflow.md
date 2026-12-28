# Coding Agent Team — Multi-Profile Build

How to stand up a named, role-specialized coding team of Hermes profiles that
work a shared Kanban board, following the official multi-profile + Kanban + Git
Worktrees architecture. The two pitfalls at the end cost a real worker crash.

## Procedure

1. **Create the shared workspace** before any profile: `mkdir -p
   "<team_root>"/{docs,src,tests,ops,security,reports,decisions,archive}` and
   write a `README.md` that fixes the directory contract (what lands where) and
   the handoff pipeline. Every role's SOUL.md points into this same tree.

2. **Create one profile per role** (one is the CTO/orchestrator, the rest are
   workers):
   ```
   hermes profile create <role-id>       # e.g. cto-zhiyan, fullstack-sunyeon, qa-hyomin
   ```
   Use a role+name id (not a bare name) so board routing and logs read clearly.

3. **Write each profile's `SOUL.md`** — who the role is, what it owns, what it
   must never do, and where it writes its deliverables. The CTO/orchestrator
   profile plans and dispatches and does **not** implement; worker profiles
   implement and must produce a concrete file artifact.

4. **Give the dispatcher a routing description** for each profile:
   `hermes profile describe <role-id> --text "<one line: what tasks route here>"`
   The dispatcher matches tasks to profiles from this description, so make it
   concrete ("routes: architecture/design/tasks needing ...").

5. **Sync API keys into every worker profile** — see Pitfall 1. This is the step
   people forget and it is the difference between a working team and a board of
   crashed cards.

6. **Verify end to end with one throwaway card** before trusting the team:
   create a small task, assign it to a worker profile, `hermes kanban tail` and
   watch it spawn → complete, then confirm the promised file actually exists on
   disk. A `gave_up(reason=crashed)` here means the worker's env is incomplete —
   fix Pitfall 1, then re-run with a fresh card (a crashed card does not revive).

## Pitfalls

- **A freshly created profile does NOT inherit the parent's secrets.** Workers
  spawned without their own key crash (`gave_up(reason=crashed)`) — the card
  looks dispatched but the process died on its first model call. After
  `profile create`, copy each key the worker needs (provider + any custom
  provider vars) from the parent `~/.hermes/.env` into the profile's `.env`,
  editing in Python line-by-line and never echoing the values.

- **Never `write_file` over an existing profile `SOUL.md`.** `profile create`
  lays down a default template, so the tool refuses a blind overwrite. Write
  role definitions by rewriting the full content in one pass (a small Python
  script over all profiles is cleaner than six manual edits).

- **When the profiles already exist and their SOUL.md carries working role text
  (tool contracts, deliverable paths, metadata keys), append instead of
  rewriting.** Add one `## 团队治理与运行纪律` section per file with the governance
  mapping, trigger rules and hard invariants; keep the original body byte-for-byte.
  Verify by asserting the original prefix length is unchanged and the new heading
  is present. A rewrite discards conventions the workers are already obeying,
  and a re-run of the same script must be idempotent (skip files that already
  carry the heading).

- **Keep routing logic in the profile `description`, constraints in `SOUL.md`.**
  The description is what the dispatcher reads to pick a worker; SOUL.md is what
  the worker reads to behave. Mixing them (or leaving the description empty)
  sends tasks to the wrong role or leaves the dispatcher unable to route.

- **The CTO/orchestrator profile is a decision-maker, not an implementer.** Put
  the "plan and dispatch, don't code" rule in its SOUL.md up front, or it will
  quietly start doing worker work and starve the board.

## Default single-main; fan out only for large work

Daily work runs on the main agent alone; the board is for work that genuinely
needs parallel roles. Put this in the orchestrator's SOUL.md, or it fans out
trivia and burns quota.

Fan out only when ANY holds: crosses ≥2 execution domains; ≥3 independently
deliverable subtasks; spans days/sessions; needs the full quality gate
(QA + security + deploy); the user explicitly asked for parallel work.

Hard gates before creating cards — all four must pass: shared decisions
(naming / schema / interface / file format) fixed once and written into every
card body, because workers cannot see sibling cards; each card has a testable
acceptance criterion; the assignee profile actually exists (a missing profile
is a silent dispatcher failure); rate-limit headroom allows the parallelism
(see `references/rate-limit-and-degradation.md`).

## Applying the change safely

Back up first: copy `config.yaml` plus each profile's `SOUL.md` and
`profile.yaml` into `/root/backups/<change>-<TS>/` and write that path into a
`<change>-LATEST.txt` — a later session needs the anchor path, not a timestamp
it has to reconstruct. Apply the change and canary with `hermes kanban list` /
`hermes kanban diagnostics` rather than restarting the gateway (a restart kills
every in-flight worker). **But do not assume every kanban knob hot-reloads:** the
concurrency caps (`max_in_progress`, `max_spawn`, `failure_limit`) are re-read each
dispatcher tick, while `dispatch_interval_seconds` is captured once when the
watcher boots and needs a gateway restart to take effect — see
`references/background-systems.md`. After each write, read back (`yaml.safe_load`
+ print the changed keys) and assert the keys you promised not to touch are
unchanged — e.g. main model `default` / `provider` / `base_url` and an `api_key`
still of the form `${ENV_VAR}`.

## Waking each profile for the first time

A freshly created profile has **zero sessions** — the board may already hold
cards for it, but nothing has ever run inside it. To give every role a live,
independent session without disturbing the main agent's own conversation:

```bash
hermes --profile <role-id> chat -q "用一句话确认你的身份和当前状态，不要调用任何工具。" --oneshot -Q
```

`--oneshot -Q` answers and exits on a non-TTY, so it is safe to loop. Run the
profiles **serially** with a short sleep between them — a parallel burst collides
with provider rate limits. Each run prints `session_id: local-<hash>`.

**Do not verify with `hermes --profile X sessions list`** — it answers
"No sessions found" for these, because it lists interactive/gateway sessions and
filters out `source=oneshot`. The sessions are real and persisted per profile;
query the profile's own store:

```bash
sqlite3 ~/.hermes/profiles/<role-id>/state.db \
  "SELECT substr(id,1,34), source, message_count FROM sessions \
   WHERE source='oneshot' ORDER BY rowid DESC LIMIT 1;"
```

`message_count=2` (one question, one answer) is the proof the model actually ran
— a row with 0 messages means the process died before its first completion.

## Converging the team (merging roles / removing profiles)

When the team is too large for the work (a few good bots beat a big team), fold
roles into the survivors and delete the rest:

1. **Back up every profile dir first**:
   `tar czf /root/backup/profiles-<date>.tar.gz -C ~/.hermes/profiles <names>`.
2. **Merge the retired role's duties into a survivor's `SOUL.md`** — append a
   `## 合并职责（<date> 收敛：<old> → <new>）` section. Then replace every in-SOUL
   mention of the old profile id with the survivor's id: SOUL files cross-reference
   each other by name (`派给 architect-eunjung / qa-hyomin …`), and a dangling
   name makes the survivor dispatch to a profile that no longer exists.
3. **Update the shared team README** (roster table, pipeline line, governance
   mapping) and any wiki/notes page that lists the roster.
4. **`hermes profile delete -y <name>`** for each retired profile, plus any
   leftover experiment profiles (e.g. ablation arms) that no longer have a job.
5. **Verify**: `hermes profile list` shows only survivors. `hermes kanban
   assignees` will still list retired names with `ON DISK = no` — historical cards
   keep their assignee string; that is history, leave it alone.

## Check config key names against the official table first

`kanban.failure_limit` is the only config-level failure cap; `max_retries` is a
**per-task attribute** set at card creation, not a config key, and
`kanban.review_dispatch` is not in the official kanban config table. Grep
`/docs/llms-full.txt` (or the local wiki copy) for the key before writing it
into a recommended config: an unknown key is silently ignored, so the change
looks applied and does nothing.
