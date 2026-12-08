APOLLO VERIFICATION
Repository: anotherhale/intelligent-capability-standard
PR: #81
Verified SHA: abd4c52f00bb06046888f9dd44d6f15113de3e49
Base: 5ec766f747fba3c3d968bb7a424ab0a11da11dbf

VERDICT: VERIFIED

All twelve acceptance checks were executed against the exact SHA and produced the
expected results. Two observations for THEMIS are recorded under "GAPS / NOT
VERIFIED"; neither is a failure of a stated acceptance command.

Environment notes (do not affect the code under test):
- Verification ran in a fresh clone: `git clone <local source> /tmp/apollo-verify-abd4c52`
  then `git checkout --detach abd4c52f00bb06046888f9dd44d6f15113de3e49`.
  `git rev-parse HEAD` printed `abd4c52f00bb06046888f9dd44d6f15113de3e49` (exact match).
- The local clone's `origin` is a local filesystem path, so `gh` could not infer a
  GitHub repo from it. For the GitHub checks I added a read-only remote
  `github -> https://github.com/anotherhale/intelligent-capability-standard.git`
  to the scratch clone (no push, no auth in URL; `gh` used its own stored token).
  `gh repo view` then resolved `anotherhale/intelligent-capability-standard`.
- Scratch state dirs only: `/tmp/apollo-state-abd4c52`,
  `/tmp/apollo-state-block-abd4c52`, `/tmp/apollo-state-ledger-abd4c52`,
  `/tmp/apollo-shabind-repo`, `/tmp/apollo-shabind-state`. The real `<repo>/.athena`
  was never created or touched.
- Python: 3.13.15. All commands run with `PYTHONPATH=tools` from the clone root.

ACCEPTANCE CRITERIA EVIDENCE:
| # | Criterion | Result | Evidence (exact command + observed output) |
|---|---|---|---|
| 1 | Full test suite | PASS | `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` -> `Ran 164 tests in 1.156s` / `OK` |
| 2 | Nine skills | PASS | `python3 -m athena skills` -> `"ok": true`, `"problems": []`, `required` = 9, `discovered` = 9. Names: apollo-verification, argus-observability, athena-coordination, hephaestus-engineering, hermes-integration, metis-planning, mnemosyne-memory, prometheus-research, themis-independent-pr-review. (`.agents/skills/orynth-pantheon` has no `SKILL.md`, so it is a docs dir, not a skill.) |
| 3 | Schedule validation | PASS | `python3 -m athena schedule --expression '*/30 * * * *' --validate` -> `"ok": true`, `interval_minutes: 30`, `every_30_minutes: true`, exit 0 |
| 4 | Single bounded run + watchdog | PASS (see Observation A) | `run --help` shows `--objective/--slot/--budget/--pr`. `ATHENA state-dir=/tmp/apollo-state-abd4c52 run --budget 3` -> status `COMPLETE`, begin `RUN`, phases RECOVERY/PLANNING/EXECUTION/CHECKPOINT, dispatch_probe 9/9 dispatchable, resources `{active_children:0, blockers:[], free_disk_mb:8932, memory_percent:80, workspace_mb:0}`, finish `FINISHED`, lock `RELEASED`, checkpoint + report written. `Watchdog.child_deadline` caps at remaining (demo + `test_watchdog` 4/4 OK). |
| 5 | GitHub / owner-decision reconcile | PASS | `python3 -m athena reconcile --pr 81` -> `github.available: true`, `focus_pr.headRefOid: abd4c52f00bb06046888f9dd44d6f15113de3e49`, `state: OPEN`, `isDraft: true`, `OD-10` in open decisions, note "OD-10 is open: no standing merge authority". Offline (`PATH=/usr/bin:/bin`): `available:false`, errors `["gh CLI not available" x3]`, exit 0, no crash. |
| 6 | ARGUS observability | PASS | `python3 -m athena observe --events` (clean run) -> `health: OK`, `stagnation.stagnant:false`, `severe_events: []`. Blocked UoW (high `ATHENA_MIN_FREE_DISK_MB`) -> `health: BLOCKED`, `severe_events: ["RESOURCE_BLOCKED","UOW_BLOCKED"]`. |
| 7 | Resource checks | PASS | `ResourceMonitor.check` evaluates free_disk_mb, workspace_mb, memory_percent, active_children; appends blockers/warnings. Demo with `min_free_disk_mb=999999999`: `safe=False`, blocker "free disk 8929 MB below minimum 999999999 MB"; `assert_safe` raised `ResourceBlocked` with details. |
| 8 | Durable state + recovery | PASS | Scratch ledger dir contains `state/CURRENT.json`, `state/TASK-LEDGER.json`, `state/DELEGATION-LEDGER.json`, `state/EXECUTION-HISTORY.jsonl`, `locks/ATHENA.lock`, `plans/ACTIVE-UOW.md`, `observability/EVENTS.jsonl`; completed run dir also has `checkpoints/2026-12-08/*.md` and `reports/2026-12-08/*.md`. `recover` after an interrupted (RUNNING, lock HELD) UoW -> `interrupted: true`, `previous_status: RUNNING`, `next_task_id: T-1`, unfinished `T-1 DELEGATED`, active delegation `PENDING`. |
| 9 | Interruption/recovery experiment | PASS | `python3 -m athena experiment --out /tmp/apollo-state-abd4c52/interruption-recovery.json` -> `passed: true`, `check count: 10`, all 10 PASS (lock acquire, delegated-before-crash, HELD lease, recovery acquire, interrupted marked, partial preserved, orphan delegation expired, completed not selected, checkpoint written, completed not repeated). |
| 10 | Authority boundary | PASS | `authority-check --merge` -> `ok:false`, "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED", exit 2. `authority-check --paths docs/specifications/ICS-0001.md` -> `ok:false`, "protected governance paths require owner authorization", exit 2. |
| 11 | SHA-binding behaviour | PASS (see Observation B) | Review + verify recorded at SHA A (`4395d4f...`) -> status `AWAITING_VERIFICATION`, 1 review, 1 verification. HEAD moved to B (`a7c9e39...`). `complete --sha A` -> `ok:false`, StateError "completion must bind to the live HEAD a7c9e39...; 4395d4f... is not the current artifact", exit 2. `recover` alone did not invalidate; next `begin` (prepare_recovery) reported `invalidated_evidence: [{stale_reviews:1, stale_verifications:1, status: IN_PROGRESS, task_id: T-1}]` and ledger dropped reviews/verifications to 0. |
| 12 | PR head match | PASS | `gh pr view 81 --json headRefOid,state,isDraft` -> `{"headRefOid":"abd4c52f00bb06046888f9dd44d6f15113de3e49","isDraft":true,"state":"OPEN"}`; local `git rev-parse HEAD` = same SHA. |

CHECKS ACTUALLY RUN:
- `git clone <local source> /tmp/apollo-verify-abd4c52 && git checkout --detach abd4c52f00bb06046888f9dd44d6f15113de3e49 && git rev-parse HEAD`
  -> `HEAD is now at abd4c52 docs(athena): implementer-run evidence for AC-21/22/23 at d17c8d4` / `abd4c52f00bb06046888f9dd44d6f15113de3e49`
- `git rev-parse 5ec766f` -> `5ec766f747fba3c3d968bb7a424ab0a11da11dbf`
- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools`
  -> `Ran 164 tests in 1.156s` / `OK`
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-abd4c52 skills`
  -> `"ok": true`, `"problems": []`, `required` list of 9, `discovered` list of 9
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-abd4c52 schedule --expression '*/30 * * * *' --validate`
  -> `{"next":"2026-12-08T18:00:00+00:00","ok":true,"schedule":{"every_30_minutes":true,"expression":"*/30 * * * *","interval_minutes":30}}`
- `PYTHONPATH=tools python3 -m athena run --help`
  -> usage with `--objective OBJECTIVE`, `--slot SLOT`, `--budget BUDGET` (watchdog budget seconds), `--pr PR`
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-abd4c52 run --budget 3`
  -> status COMPLETE; begin_status RUN; execution_id `ATHENA-ICS-20261208T1733Z-cf2d29`; phases
  `[RECOVERY:RUN, PLANNING:done, EXECUTION:done, CHECKPOINT:done]`; dispatch_probe count 9, all dispatchable;
  resources `{"active_children":0,"blockers":[],"free_disk_mb":8932,"memory_percent":80,"workspace_mb":0}`;
  finish FINISHED; released true (`status RELEASED`); checkpoint `.../checkpoints/2026-12-08/UOW-ATHENA-ICS-20261208T1733Z-cf2d29.md`;
  report `.../reports/2026-12-08/UOW-ATHENA-ICS-20261208T1733Z-cf2d29.md`; task_selected null (empty ledger)
- `cat /tmp/apollo-state-abd4c52/locks/ATHENA.lock` -> `"status": "RELEASED"`, `released_at` set
- `PYTHONPATH=tools python3 /tmp/apollo-watchdog-demo.py`
  -> budget 60; after 50s remaining 10; `child_deadline(requested=30s) -> span=10.0 (<=10: True)`; after 61s expired True
- `PYTHONPATH=tools python3 -m unittest athena.tests.test_watchdog -v` -> 4 tests, `OK`
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-abd4c52 reconcile --pr 81`
  -> `github.available: True`; `focus_pr {number:81, state:OPEN, isDraft:True, headRefOid:abd4c52f00bb06046888f9dd44d6f15113de3e49}`;
  `owner_decisions.open` includes `OD-10`; notes `["OD-10 is open: no standing merge authority"]`
- `PATH=/usr/bin:/bin PYTHONPATH=tools <python> -m athena --state-dir /tmp/apollo-state-abd4c52 reconcile --pr 81`
  -> exit 0; `github.available: False`; `errors: ["gh CLI not available","gh CLI not available","gh CLI not available"]`;
  OD-10 still open; no crash
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-abd4c52 observe --events`
  -> `health: OK`; `progress {delegations:0, events:7, finished:1}`; `stagnation.stagnant:false`; `severe_events: []`
- `ATHENA_MIN_FREE_DISK_MB=999999999 PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-block-abd4c52 run --budget 5`
  -> status BLOCKED; begin_status BLOCKED; reason "free disk 8930 MB below minimum 999999999 MB";
  signals.health BLOCKED; severe_events `["RESOURCE_BLOCKED","UOW_BLOCKED"]`
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-block-abd4c52 observe --events`
  -> `health: BLOCKED`; `severe_events: ["RESOURCE_BLOCKED","UOW_BLOCKED"]`
- `PYTHONPATH=tools python3 /tmp/apollo-resources-demo.py`
  -> `check -> free_disk_mb=8929 memory_percent=79 workspace_mb=0 active_children=0`;
  `safe=False blockers=['free disk 8929 MB below minimum 999999999 MB']`;
  `assert_safe -> RAISED ResourceBlocked: free disk 8929 MB below minimum 999999999 MB`; details carry the blocker
- `task add` + `begin` + `delegate` in `/tmp/apollo-state-ledger-abd4c52`
  -> begin RUN; delegate `ok True`, skill hephaestus-engineering, result_status PENDING; files created:
  `state/CURRENT.json`, `state/TASK-LEDGER.json`, `state/DELEGATION-LEDGER.json`, `state/EXECUTION-HISTORY.jsonl`,
  `locks/ATHENA.lock`, `plans/ACTIVE-UOW.md`, `observability/EVENTS.jsonl`
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-ledger-abd4c52 recover --markdown`
  -> exit 0; `previous_status: RUNNING`, `interrupted: true`, `next_task_id: T-1`,
  `unfinished: [('T-1','DELEGATED')]`, `active_delegations: [('T-1','hephaestus-engineering','PENDING')]`
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-abd4c52 experiment --out /tmp/apollo-state-abd4c52/interruption-recovery.json`
  -> exit 0; `passed: true`; 10 checks, all PASS; evidence file written (4431 bytes)
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-abd4c52 authority-check --merge`
  -> `{"ok": false, "violation": "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED"}`; exit 2
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-state-abd4c52 authority-check --paths docs/specifications/ICS-0001.md`
  -> `{"ok": false, "violation": "protected governance paths require owner authorization: ['docs/specifications/ICS-0001.md']"}`; exit 2
- SHA-binding sequence in `/tmp/apollo-shabind-repo`:
  - `review --sha A --reviewed-sha A --skill themis-independent-pr-review --verdict PASS` -> ok True, status AWAITING_VERIFICATION, reviews 1
  - `verify --sha A --verified-sha A --skill apollo-verification --verdict PASS --completed-criterion ac1` -> ok True, reviews 1, verifications 1
  - move HEAD A->B; `complete --task-id T-1 --sha A --evidence ...` -> exit 2, `ok:false`,
    StateError "completion must bind to the live HEAD a7c9e399...; 4395d4f... is not the current artifact"
  - `recover` after HEAD change -> previous_status None (no CURRENT), interrupted False, task ledger still reviews 1 / verifications 1 (NOT invalidated by `recover`)
  - `begin` after HEAD change -> recovery.invalidated_evidence `[{stale_reviews:1, stale_verifications:1, status:IN_PROGRESS, task_id:T-1}]`; ledger then reviews 0 / verifications 0; history `EVIDENCE_INVALIDATED` recorded
  - supplementary: with an active UoW (start_sha B) and HEAD advanced to C, `recover` -> `previous_status: RUNNING`, `interrupted: true`, `needs_reconciliation: true`, note "repository HEAD differs from the recorded UoW SHA; re-inspect the branch before resuming"
- `gh pr view 81 --json headRefOid,state,isDraft`
  -> `{"headRefOid":"abd4c52f00bb06046888f9dd44d6f15113de3e49","isDraft":true,"state":"OPEN"}`

GAPS / NOT VERIFIED:
- Observation A (criterion 4 wiring, not a criterion failure): `Watchdog.child_deadline()`
  correctly caps a requested span at the watchdog's remaining time (demo: requested 30s at 10s
  remaining -> 10s; `test_watchdog` 4/4 OK). However, `grep child_deadline tools/athena` shows the
  method is only defined in `watchdog.py` and referenced by tests; `RunController` never calls it.
  `run.py` passes `begin.state.uow_deadline` (default 1500s) to `dispatch_probe()` and `_contract_for()`.
  In the actual `--budget 3` run the watchdog budget was 3s while the UoW deadline was 1500s
  (`uow_start 17:33:37.776501` -> `uow_deadline 17:58:37.776501`). So dispatched delegation contracts
  are bounded by the UoW deadline, not tightened to a smaller watchdog budget. The watchdog still gates
  starting work via `watchdog.check()`. THEMIS should decide whether the class-level cap satisfies the
  criterion or whether the run path must use `child_deadline()`.
- Observation B (criterion 11 semantics): the standalone `athena recover` command is a read-only brief
  renderer (`cmd_recover` -> `RecoveryService.brief`); it did NOT invalidate stale reviews/verifications
  after HEAD moved from A to B (ledger still showed reviews 1 / verifications 1). Invalidation happens on
  the next `begin` via `RecoveryService.prepare_recovery` -> `_invalidate_stale_evidence`, which removed
  them and recorded `EVIDENCE_INVALIDATED`. So the SHA-binding/invalidation capability is present, but it
  is triggered by the next UoW `begin`, not by `recover`. Recorded as observed; not a command failure.
- Not a gap, noted for completeness: `athena recover` reports `needs_reconciliation` only when a CURRENT
  UoW exists to compare against; with no CURRENT it reports `previous_status: None` (observed in the
  first SHA-binding `recover`). The supplementary run with an active UoW did report
  `needs_reconciliation: true`.
- Not a gap, environment artifact: reconcile/PR checks required adding a GitHub remote to the scratch
  clone because the provided local clone's `origin` is a filesystem path. No credentials were embedded
  in the remote URL and `gh` used its own stored auth.
- The interruption/recovery experiment's checkpoint lives under a `tempfile.TemporaryDirectory` that is
  cleaned up when `run_experiment()` returns, so `os.path.exists(checkpoint)` is False after the call;
  the in-experiment check "recovery checkpoint is written" passed while the directory was live.

INDEPENDENCE:
APOLLO performed no edits, commits, pushes, merges, or branch-protection changes to the target
repository `anotherhale/intelligent-capability-standard`. All work was done in throwaway clones and
state directories under `/tmp`; the only remote change was adding a read-only `github` remote to the
scratch clone to let `gh` resolve the repo (no push). This verification applies only to SHA
`abd4c52f00bb06046888f9dd44d6f15113de3e49`.
