# APOLLO Evidence Report — PR #81 @ 5b7afb4

Independent verification. Read-only with respect to the repository.

- Repository: `anotherhale/intelligent-capability-standard`
- Pull request: #81 "Add durable ATHENA orchestration engine (tools/athena)"
- Branch under test: `feat/athena-persistent-orchestration`
- Verified commit (pinned): `5b7afb4162870e34f633b11dba09dfade2853b6a`
- Verification time: 2026-12-08 (UTC 2026-12-09T00:42–00:47)
- Verifier role: APOLLO (independent verification; no commit/push/merge)

## SHA verification (gating step)

Command and literal output:

```
$ git rev-parse HEAD
5b7afb4162870e34f633b11dba09dfade2853b6a
```

PASS — HEAD equals the required SHA `5b7afb4162870e34f633b11dba09dfade2853b6a`. Commit subject:
`Close THEMIS B4: protected paths cannot be weakened; drop dead authority code`.

## Environment

```
$ python3 --version
Python 3.13.15
$ ruff --version
ruff 0.17.6
$ command -v gh
/opt/homebrew/bin/gh   (authenticated as anotherhale)
```

All runs used an explicit `--state-dir /tmp/...`; the repository's own `.athena/`
state directory was never targeted.

## Claim summary

| # | Claim | Verdict | Key literal evidence |
|---|-------|---------|----------------------|
| 1 | Dispatch to all nine Pantheon skills | PASS | Probe returned 9 skills, each `dispatchable=True problems=[]` |
| 2 | Single bounded run entrypoint with watchdog | PASS | Normal run `status: COMPLETE`; `--budget 1` → `status: RUN_DEADLINE_EXCEEDED`; injected crash → `RUN_ABORTED` + checkpoint |
| 3 | GitHub/owner-decision reconciliation | PASS | `github.available: true`, PR #81 `state: OPEN`, `owner_decisions.total: 10`, `open: [OD-01,OD-03,OD-04,OD-05,OD-06,OD-07,OD-08,OD-10]` |
| 4 | ARGUS observability `observe --events` | PASS | `health: OK` (clean run) / `health: BLOCKED` with `severe_events: [RESOURCE_BLOCKED, UOW_BLOCKED]` |
| 5 | Resource guard refuses a blocked run | PASS | Run `status: BLOCKED`; `assert_safe` raised `ResourceBlocked` |
| 6 | Durable state persistence (init/begin/checkpoint) | PASS | `CURRENT.json`, `EXECUTION-HISTORY.jsonl`, `ACTIVE-UOW.md`, lock, `UOW-*.md` checkpoint, report, `EVENTS.jsonl` created |
| 7 | Controlled interruption/recovery experiment | PASS | `passed: True`, 10/10 checks PASS, task preserved `PARTIALLY_COMPLETE`, orphaned delegation expired |
| 8 | Full test suite | PASS | `Ran 170 tests in 1.373s` / `OK` |
| 9 | Lint (ruff F) + whitespace (`git diff --check`) | PASS | `All checks passed!`; `git diff --check` exit 0 |

Overall: 9 PASS, 0 FAIL, 0 UNVERIFIED.

---

## Claim 1 — Dispatch to all nine Pantheon skills

Command (exactly as specified):

```
$ PYTHONPATH=tools python3 -c 'import time;from athena.config import AthenaConfig;from athena.run import RunController;from athena.clock import SystemClock;c=AthenaConfig(repo_root=".",state_root="/tmp/apollo-state");print([x["skill"] for x in RunController(c,SystemClock()).dispatch_probe(time.monotonic()+60)])'
['athena-coordination', 'themis-independent-pr-review', 'hephaestus-engineering', 'apollo-verification', 'metis-planning', 'hermes-integration', 'argus-observability', 'mnemosyne-memory', 'prometheus-research']
```

Detail run (same probe, expanded fields):

```
count: 9
all_dispatchable: True
  athena-coordination                 dispatchable=True problems=[]
  themis-independent-pr-review        dispatchable=True problems=[]
  hephaestus-engineering              dispatchable=True problems=[]
  apollo-verification                 dispatchable=True problems=[]
  metis-planning                      dispatchable=True problems=[]
  hermes-integration                  dispatchable=True problems=[]
  argus-observability                 dispatchable=True problems=[]
  mnemosyne-memory                    dispatchable=True problems=[]
  prometheus-research                 dispatchable=True problems=[]
```

Result: PASS. Nine skills validated, all dispatchable with no problems. (The probe
validates a delegation contract per skill against the roster and deadline; it does
not spawn the skills.)

## Claim 2 — Single bounded run entrypoint with watchdog

### 2a. Normal bounded run (default budget 1500 s)

Command:

```
$ PYTHONPATH=tools python3 -m athena --repo . --state-dir /tmp/apollo-run-state run --objective "APOLLO verification bounded run" --slot "2026-12-08T17:45Z"
```

Literal excerpts:

```
"begin_status": "RUN",
"status": "COMPLETE",
"elapsed_seconds": 1.869,
"phases": [
  {"phase": "RECOVERY", "status": "RUN"},
  {"phase": "PLANNING", "status": "done"},
  {"phase": "EXECUTION", "status": "done"},
  {"phase": "CHECKPOINT", "status": "done"}
],
"signals": { "budget": {"budget_seconds": 1500, "elapsed_seconds": 1.869, "expired": false, "remaining_seconds": 1498.131}, "health": "OK", "severe_events": [] }
```

Exit code 0.

### 2b. Deadline-exceeded path (budget 1 s)

Command:

```
$ PYTHONPATH=tools python3 -m athena --repo . --state-dir /tmp/apollo-deadline-state run --objective "deadline probe" --budget 1
```

Literal excerpts:

```
status: RUN_DEADLINE_EXCEEDED
elapsed_seconds: 2.539
phases: [{'phase': 'RECOVERY', 'status': 'RUN'}, {'phase': 'PLANNING', 'status': 'done'}, {'phase': 'EXECUTION', 'status': 'done'}, {'phase': 'CHECKPOINT', 'status': 'done'}]
signals.budget: {'budget_seconds': 1, 'elapsed_seconds': 2.539, 'expired': True, 'remaining_seconds': -1.539}
signals.health: BLOCKED
signals.severe_events: ['RUN_DEADLINE_EXCEEDED']
```

Process exit code: 1 (non-productive status). The watchdog expired (elapsed > budget),
the run still wrote its checkpoint, and the completion verdict took precedence over
COMPLETE/BLOCKED.

### 2c. Abort path (exception during execution)

A `RunController` was constructed with an injected reconciler that raises
`RuntimeError("simulated reconciler crash")`, against a fresh temp state dir:

```
run() raised: RuntimeError - simulated reconciler crash
CURRENT.status: FINISHED
CURRENT.last_checkpoint: /private/tmp/apollo-abort-state/checkpoints/2026-12-09/UOW-ATHENA-ICS-20261209T0046Z-83f1b9.md
events: ['RUN_STARTED', 'RUN_ABORTED', 'CHECKPOINT_WRITTEN']
signals.health: BLOCKED | severe_events: ['RUN_ABORTED']
```

The abort was recorded, the UoW still checkpointed and finished, and `RUN_ABORTED`
was emitted as a severe event.

Result: PASS. One entrypoint (`RunController.run`, exposed via `athena run`) shows
bounded normal completion, a deadline-exceeded verdict, and an abort-with-checkpoint
path.

## Claim 3 — GitHub / owner-decision reconciliation

Command:

```
$ PYTHONPATH=tools python3 -m athena --repo . --state-dir /tmp/apollo-reconcile-state reconcile --pr 81
```

Literal output summary (exit 0):

```
github.available: true
github.focus_pr.number: 81
github.focus_pr.state: "OPEN"
github.focus_pr.headRefOid: "e3154f3df7873cafc872904e926afacba7bef45e"
github.focus_pr.isDraft: true
github.focus_pr.mergeable: "UNKNOWN"
owner_decisions.total: 10
owner_decisions.open: ["OD-01", "OD-03", "OD-04", "OD-05", "OD-06", "OD-07", "OD-08", "OD-10"]
repository.dirty: false
repository.head_sha: "5b7afb4162870e34f633b11dba09dfade2853b6a"
notes: ["OD-10 is open: no standing merge authority"]
authoritative: "working tree and durable state; GitHub read-back corroborates"
```

Result: PASS. The reconciler read live GitHub state (issues, PRs, focus PR #81) and
the owner-decision register, reported 10 decisions (8 open), and flagged that OD-10
(merge authorization) is open, i.e. no standing merge authority.

Note (see Gaps): the live PR head reported here is `e3154f3…`, not the pinned
`5b7afb4…`. `5b7afb4` is an ancestor of `e3154f3`, so the pinned SHA is valid but the
PR advanced after it.

## Claim 4 — ARGUS observability (`observe --events`)

Clean-run state:

```
$ PYTHONPATH=tools python3 -m athena --repo . --state-dir /tmp/apollo-run-state observe --events
health: OK
severe_events: []
progress: {'delegations': 0, 'events': 5, 'finished': 1, 'phase_changes': 0}
stagnation: {'last_event_at': '2026-12-09T00:43:01.131398+00:00', 'seconds_since_last_event': 242.912, 'stagnant': False}
budget: {'remaining_seconds': 1255.22}
event_count: 5
  - RUN_STARTED | {'budget_seconds': 1500, 'objective': 'APOLLO verification bounded run'}
  - RECONCILED | {'dirty': False, 'github_available': True, 'open_owner_decisions': ['OD-01', 'OD-03', 'OD-04', 'OD-05', 'OD-06', 'OD-07', 'OD-08', 'OD-10']}
  - DISPATCH_PROBE | {'dispatchable': 9, 'total': 9}
  - CHECKPOINT_WRITTEN | {'kind': 'checkpoint', 'next_task': None, 'reason': 'bounded run complete'}
  - RUN_FINISHED | {'status': 'COMPLETE'}
```

Blocked-run state (shows severity escalation):

```
$ PYTHONPATH=tools python3 -m athena --repo . --state-dir /tmp/apollo-resource-state observe --events
health: BLOCKED
severe_events: ['RESOURCE_BLOCKED', 'UOW_BLOCKED']
progress: {'delegations': 0, 'events': 5, 'finished': 0, 'phase_changes': 0}
event_count: 5
  - RUN_STARTED | {'budget_seconds': 1500, 'objective': 'resource guard probe'}
  - CHECKPOINT_WRITTEN | {'kind': 'checkpoint', 'next_task': None, 'reason': 'resource threshold exceeded'}
  - RESOURCE_BLOCKED | {'blockers': ['free disk 6837 MB below minimum 1000000000 MB'], 'kind': 'resource'}
  - UOW_BLOCKED | {'blockers': ['free disk 6837 MB below minimum 1000000000 MB'], 'kind': 'blocked', 'reason': 'resource threshold exceeded'}
  - RUN_NOT_RUNNABLE | {'reason': 'free disk 6837 MB below minimum 1000000000 MB', 'status': 'BLOCKED'}
```

Result: PASS. Signals include health, severity (`severe_events`), progress,
stagnation, budget, and the full append-only event stream.

## Claim 5 — Resource checks (guard refuses a blocked run)

Blocked run via an elevated free-disk minimum (`ATHENA_MIN_FREE_DISK_MB`):

```
$ ATHENA_MIN_FREE_DISK_MB=1000000000 PYTHONPATH=tools python3 -m athena --repo . --state-dir /tmp/apollo-resource-state run --objective "resource guard probe"
status: "BLOCKED"
begin_status: "BLOCKED"
reason: "free disk 6837 MB below minimum 1000000000 MB"
signals.health: "BLOCKED"
signals.severe_events: ["RESOURCE_BLOCKED", "UOW_BLOCKED"]
```

Direct monitor probe:

```
check().safe: False
check().blockers: ['free disk 6835 MB below minimum 1000000000 MB']
assert_safe raised ResourceBlocked: free disk 6835 MB below minimum 1000000000 MB
```

Result: PASS. The guard blocks a run whose resource threshold is exceeded and refuses
to proceed (`assert_safe` raises `ResourceBlocked`).

## Claim 6 — Durable state persistence (init / begin / checkpoint)

Sequence against `/tmp/apollo-persist-state`:

```
1) init  -> exit 0
2) begin --slot 2026-12-08T18:00Z --objective "durable persistence probe" -> exit 0
   status: "RUN"
   execution_id: "ATHENA-ICS-20261209T0047Z-a193c2"
   state.status: "RUNNING", state.phase: "RECOVERY"
3) finish --reason "durable persistence probe complete" -> exit 0
   status: "FINISHED"
   checkpoint: "/private/tmp/apollo-persist-state/checkpoints/2026-12-09/UOW-ATHENA-ICS-20261209T0047Z-a193c2.md"
   report: "/private/tmp/apollo-persist-state/reports/2026-12-09/UOW-ATHENA-ICS-20261209T0047Z-a193c2.md"
   release.status: "RELEASED"
```

Files created (after checkpoint):

```
/tmp/apollo-persist-state/checkpoints/2026-12-09/UOW-ATHENA-ICS-20261209T0047Z-a193c2.md
/tmp/apollo-persist-state/locks/ATHENA.lock
/tmp/apollo-persist-state/observability/EVENTS.jsonl
/tmp/apollo-persist-state/plans/ACTIVE-UOW.md
/tmp/apollo-persist-state/reports/2026-12-09/UOW-ATHENA-ICS-20261209T0047Z-a193c2.md
/tmp/apollo-persist-state/state/CURRENT.json
/tmp/apollo-persist-state/state/DELEGATION-LEDGER.json.lock
/tmp/apollo-persist-state/state/EXECUTION-HISTORY.jsonl
/tmp/apollo-persist-state/state/TASK-LEDGER.json.lock
```

`CURRENT.json` after finish:

```json
{
  "branch": "HEAD",
  "end_sha": "5b7afb4162870e34f633b11dba09dfade2853b6a",
  "execution_id": "ATHENA-ICS-20261209T0047Z-a193c2",
  "last_checkpoint": "/private/tmp/apollo-persist-state/checkpoints/2026-12-09/UOW-ATHENA-ICS-20261209T0047Z-a193c2.md",
  "next_recommended_action": "resume verification",
  "objective": "durable persistence probe",
  "phase": "CHECKPOINT",
  "repository": "anotherhale/intelligent-capability-standard",
  "start_sha": "5b7afb4162870e34f633b11dba09dfade2853b6a",
  "status": "FINISHED",
  "uow_deadline": "2026-12-09T01:12:09.384922+00:00",
  "uow_start": "2026-12-09T00:47:09.384922+00:00"
}
```

Result: PASS. Durable ledgers, current-state file, lock, human-readable plan,
checkpoint, report, and event log are all persisted to the state root. (Task and
delegation ledgers appear only as `.lock` files here because the probe created no
tasks/delegations.)

## Claim 7 — Controlled interruption / recovery experiment

Command:

```
$ PYTHONPATH=tools python3 -m athena --repo . experiment --out /tmp/apollo-experiment.json
EXPERIMENT_EXIT=0
experiment: interruption-recovery
passed: True
crashed_execution_id: ATHENA-ICS-20260101T0000Z-6f393d
recovered_execution_id: ATHENA-ICS-20260101T0016Z-8e8ab0
lease_after_crash: {..., 'status': 'HELD', 'lease_expires_at': '2026-01-01T00:15:00+00:00', 'lease_seconds': 900}
recovery.interrupted: True
recovery.previous_status: INTERRUPTED
recovery.preserved_task.status: PARTIALLY_COMPLETE
recovery.expired_delegations: ['EXP-1']
checks:
  [PASS] first invocation acquires the lock -> detail='RUN'
  [PASS] task is delegated before the crash -> detail='DELEGATED'
  [PASS] crashed lease is left behind as HELD -> detail='HELD'
  [PASS] recovery invocation acquires the lock -> detail='RUN'
  [PASS] previous UoW is marked interrupted -> detail={... 'previous_status': 'INTERRUPTED' ...}
  [PASS] partial task is preserved, not restarted -> detail='PARTIALLY_COMPLETE'
  [PASS] orphaned delegation is expired, not lost -> detail=1
  [PASS] completed task is not selected -> detail='EXP-1'
  [PASS] recovery checkpoint is written -> detail='/private/var/.../state/checkpoints/2026-01-01/UOW-ATHENA-ICS-20260101T0016Z-8e8ab0.md'
  [PASS] completed task is not repeated -> detail=None
```

Result: PASS. All 10 experiment checks passed and the evidence JSON was written to
`/tmp/apollo-experiment.json` (4431 bytes).

Caveat: this is the repository's own controlled experiment. It uses a `FakeClock`, a
stub repo, and simulates process death by releasing the OS `flock` while leaving the
lease record behind (not a real `SIGKILL` of a live process). It exercises the real
recovery code path, not an OS-level crash.

## Claim 8 — Full test suite

Command (exactly as specified):

```
$ python3 -m unittest discover -s tools/athena/tests -t tools
..........................................................................................................................................................................
----------------------------------------------------------------------
Ran 170 tests in 1.373s

OK
```

Result: PASS. Test count: 170, exit code 0.

## Claim 9 — Lint (ruff F) and whitespace

Commands (exactly as specified):

```
$ ruff check --select F tools/athena
All checks passed!
(exit 0)

$ git diff --check
(no output, exit 0)
```

Supplementary (more meaningful whitespace check over the actual PR range):

```
$ git diff --check $(git merge-base origin/main 5b7afb4)..5b7afb4
(no output, exit 0)
```

Result: PASS. No F-class lint findings and no whitespace errors.

## Repository integrity

```
$ git rev-parse HEAD
5b7afb4162870e34f633b11dba09dfade2853b6a
$ git status --porcelain=v1
(empty)
```

No tracked files were modified, no commit/push/merge was performed, and HEAD remains
at the pinned SHA. (Running the tests creates `__pycache__/` directories, which are
gitignored and not tracked.)

## Gaps and caveats

1. **PR head has advanced past the pinned SHA.** GitHub reports the live head of
   PR #81 as `e3154f3df7873cafc872904e926afacba7bef45e` (34 commits). The pinned
   `5b7afb4` is an ancestor of `e3154f3` and is present in the PR's commit list, but
   this report verifies only `5b7afb4`. It does not cover the later commits (which
   include an "ATH-AC-24: never report COMPLETE when the watchdog budget expired"
   change). The live head changed during the session: early runs reported
   `headRefOid: 5b7afb4…`, a later `reconcile` reported `e3154f3…`.
2. **Reconcile requires `gh` + network.** In this environment `gh` was installed and
   authenticated, so GitHub reconciliation was exercised live. The documented
   offline degradation (`github.available: false`) was not separately forced/tested.
3. **Deadline path used a 1 s budget.** Expiry was driven by real elapsed time
   (gh latency > 1 s). It is a genuine expiry but not a deterministic fake-clock
   assertion via the CLI; the abort path was driven by an injected failing
   reconciler (a test seam), not a real process crash.
4. **Claim 7 is a simulated interruption.** It is the repository's controlled
   experiment (FakeClock, stub repo, flock release), not an OS-level kill of a live
   process.
5. **Blocked-run report shape.** In the resource-blocked path the top-level run
   report does not include a `resources` object (the begin early-return omits it);
   blockers surface via `reason` and the ARGUS `RESOURCE_BLOCKED`/`UOW_BLOCKED`
   events instead.
6. **`init` prints a repo-relative `config_path`.** With `--state-dir` set, `init`
   still reports `config_path` as `<repo>/.athena/config.json`; it does not write that
   file unless `--write-config` is passed, so the repository is unaffected.
7. **`git diff --check` with no arguments is a no-op on a clean tree.** It passed
   trivially; the PR-range whitespace check (base `5ec766f` → `5b7afb4`) was added as
   the substantive check and also passed.

## Declaration

I did not modify the repository: no commits, pushes, merges, or tracked-file edits
were made. HEAD is still `5b7afb4162870e34f633b11dba09dfade2853b6a` and
`git status --porcelain` is empty. All state artifacts were written to `/tmp`.
