# ATHENA remediation evidence — ATH-AC-18 and ATH-AC-19

- Date: 2026-12-08
- Repository: `anotherhale/intelligent-capability-standard`
- Branch: `feat/athena-persistent-orchestration`
- PR: #81 (OPEN, draft, not merged)
- Code artifact under test: `1091b0c5543bdb1fcc258f10ca29c92653fbeddb`
- Prior review basis: THEMIS `REQUEST CHANGES` / APOLLO `VERIFIED` at `3684f9f`
  (`2026-12-08T1308Z-THEMIS-APOLLO-3684f9f.md`)

## Scope

Closes the two blocking defects that THEMIS raised at `3684f9f`:

| Task | Defect | Status after this change |
|---|---|---|
| ATH-AC-18 | B3: cross-process `begin`→`finish` left the lock `HELD` while `finish` printed `released: true` | Fixed; new regression tests |
| ATH-AC-19 | AC-09: a blocked UoW was reported `health: OK`; `RUN_DEADLINE_EXCEEDED`/`DELEGATION_FAILED` never emitted | Fixed; new regression tests |

## ATH-AC-18 — cross-process lease release

`ExecutionLock.release_owned(execution_id)` (`tools/athena/locks.py`) releases a durable
lease from a process that holds no in-memory fd:

- It takes the advisory `flock` non-blocking to prove the prior holder process is gone.
  If a live process still holds it, it returns `HELD_BY_LIVE_PROCESS` and changes nothing.
- It refuses to release a lease that belongs to a different execution.
- It is idempotent for an already-`RELEASED` lease.

`UnitOfWork.finish` (`tools/athena/uow.py`) now returns the real outcome:
`released` and `release` are taken from the release call, and the hard-coded
`released = True` was removed. `_release_lock_safely` refuses to touch the lock when
the UoW has no execution identity, so `finish` without `begin` cannot clobber a lease.

Acceptance criteria:

| Criterion | Evidence |
|---|---|
| Separate-process begin then finish leaves lock `RELEASED` | `test_cross_process_begin_then_finish_releases_the_lock` (two real `python -m athena` subprocesses) and the manual run below |
| finish output reflects the actual release result | `finish` output carries `release: {released, status, released_at}`; `test_finish_reports_the_real_release_outcome` |
| Regression test for cross-process finish | `tests/test_cli.py`, `tests/test_locks.py` (`test_release_owned_*`) |
| Full suite green | 148 tests, OK |

Manual reproduction of THEMIS's exact scenario (separate processes, same state dir):

```
process 1: begin  -> status RUN,  lock HELD
process 2: finish -> status FINISHED, released True,
                     release {'released': True, 'status': 'RELEASED', ...}
                     lock RELEASED
process 3: begin  -> status RUN, reason "lock acquired"   (not STALE_LOCK_RECOVERED)
```

## ATH-AC-19 — ARGUS observes the lifecycle it reports

- Blocked `begin` now emits `RESOURCE_BLOCKED` and `UOW_BLOCKED` to
  `.athena/observability/EVENTS.jsonl` (`tools/athena/uow.py`), so `observe`/`signals`
  report `health: BLOCKED` with the severe events listed.
- `DELEGATION_FAILED` is emitted when a child result is `FAILED`, when dispatch raises,
  and when a delegation deadline passes before a result is collected.
- `RUN_DEADLINE_EXCEEDED` is emitted when the watchdog expires at reconciliation or at
  dispatch inside `RunController` (`tools/athena/run.py`), and on any deadline that
  escapes `run`.

Acceptance criteria:

| Criterion | Evidence |
|---|---|
| `UOW_BLOCKED` emitted to observability EVENTS | `observe --events` after a blocked `begin` lists `RESOURCE_BLOCKED`, `UOW_BLOCKED` |
| Blocked UoW yields health != OK | `health: BLOCKED`; `test_resource_exhaustion_blocks_and_checkpoints` asserts signals |
| `RUN_DEADLINE_EXCEEDED` and `DELEGATION_FAILED` emitted on their paths | `test_run_emits_deadline_signal_when_the_watchdog_expires`, `test_run_emits_delegation_failed_when_dispatch_fails`, `test_failed_child_result_emits_delegation_failed` |
| Regression test: blocked begin -> signals unhealthy | same UoW test plus the manual `begin`/`observe` run |

Manual reproduction of THEMIS's AC-09 scenario (`ATHENA_MIN_FREE_DISK_MB` forced unsafe):

```
begin (forced)  -> status BLOCKED
observe --events -> health BLOCKED, severe ['RESOURCE_BLOCKED','UOW_BLOCKED']
                    events CHECKPOINT_WRITTEN, RESOURCE_BLOCKED, UOW_BLOCKED
```

## Checks actually run at `1091b0c`

| Check | Result |
|---|---|
| `python -m compileall -q tools/athena` | OK |
| `python -m unittest discover -s tools/athena/tests -t tools` | Ran 148 tests, OK (148/148) |
| Cross-process `begin` -> `finish` -> `begin` (manual, temp state dir) | lock `RELEASED`; next `begin` `RUN` / "lock acquired" |
| Blocked `begin` -> `observe --events` (manual, forced resource block) | `health BLOCKED`; `UOW_BLOCKED` + `RESOURCE_BLOCKED` present |
| `athena run --budget 60` (temp state dir) | `status COMPLETE`, `health OK`, `released True` |
| `athena experiment` (interruption/recovery) | `passed True`, interrupted work preserved |

## Review and verification status — not performed at this SHA

- **No fresh THEMIS review ran against `1091b0c`.** The last THEMIS verdict is
  `REQUEST CHANGES` at `3684f9f`; a changed SHA invalidates that verdict.
- **No fresh APOLLO verification ran against `1091b0c`.** The checks above were run by the
  ATHENA implementer, not an independent verifier.
- Therefore neither ATH-AC-18 nor ATH-AC-19 is moved to `COMPLETE`, and the branch is
  **NOT approved**. PR #81 stays draft and unmerged. No merge authority exists (OD-10 OPEN).

## Residual items not addressed here

These were non-blocking residuals in the `3684f9f` review and remain open:

- `TaskLedger.upsert` can still write `COMPLETE` with no evidence (not reachable from the CLI).
- `DelegationService.delegate` checks the worker limit before dedupe, so re-delegating at
  capacity raises instead of returning the existing row.
- `athena review`/`athena verify` still accept a caller-supplied `--skill`; independence is
  self-recorded, with no attestation that the named agent ran.

## Next action

Start independent THEMIS review and APOLLO verification against `1091b0c` (or the then-current
branch head), then reconcile their verdicts before any further change.
