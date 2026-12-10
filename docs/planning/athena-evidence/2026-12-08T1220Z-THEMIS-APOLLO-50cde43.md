# Independent THEMIS review and APOLLO verification — `50cde43`

- Date: 2026-12-08 (UoW `ATHENA-ICS-20261208T1207Z-c4d1e0`)
- Repository: `anotherhale/intelligent-capability-standard`
- Branch: `feat/athena-persistent-orchestration`
- PR: #81 (OPEN, draft)
- Artifact reviewed/verified: `50cde43b93a5034bf9140513e37fffe837df1f61`
- Reviewers: independent fresh conversations, not the implementer.
  - THEMIS: `bb1ec28f-2988-4888-a4d5-75d76e0fd872`
  - APOLLO: `56ec8043-98d0-4804-990c-0fc47abb7fb6`

This evidence is bound to `50cde43`. Any change to the SHA invalidates it and requires a fresh
review and verification.

## THEMIS verdict: REQUEST CHANGES

THEMIS confirmed `git rev-parse HEAD == 50cde43`, made no edits, and ran the suite (128 tests OK).

### Blockers

- **B1 — ATH-AC-08/F2: the review requirement is bypassable through the public CLI.**
  `uow.py:435` infers a prior review from `task.status == AWAITING_VERIFICATION`, which is reachable
  directly from `IN_PROGRESS`/`DELEGATED` via `athena task transition`. Reproduction reaches
  `COMPLETE` with no review. `completion_gate=True` is also a public parameter (`state.py:304-311`)
  and reaches `COMPLETE` directly.
- **B2 — ATH-AC-08: completion does not require verification.**
  A review PASS alone sets `AWAITING_VERIFICATION`, and `complete` then succeeds without an APOLLO
  verification step (`uow.py:475`). Reproduced.
- **B3 — ATH-AC-11: `finish` does not release the lock on error paths.**
  The release at `uow.py:637` is after all writes and there is no `try/finally`. Forcing a checkpoint
  write to raise leaves the lock `HELD` and the flock open. Reproduced.

### Major findings

- ATH-AC-10: per-row partial results are preserved, but task status is still last-writer-wins
  (child-2 FAILED drives the shared task to BLOCKED).
- ATH-AC-10: the no-selector path takes `candidates[-1]` (newest) while its comment says oldest, and
  is silent (`state.py:472-477`).
- ATH-AC-09: not addressed. `observability.py` unchanged; only `run.py` emits.
- ATH-AC-05: not addressed; now structurally blocked because a `themis`-assigned task cannot be
  reviewed by `themis` (`authority.py:161`, `uow.py:381-383`).
- ATH-AC-07: the regression test builds a `Task`, whose `__post_init__` normalizes before writing, so
  it never exercises a raw string blocker in `TASK-LEDGER.json`. The code path itself is correct
  (probed with raw string/int/list blockers through recover/select/run).

### Minor findings

- `reconsider_blocked` can still raise `TypeError` when a blocker has `since` and a dependency's
  `updated_at` is null (`state.py:377`).
- `force_release(force=True)` on a live holder marks the file `RELEASED` while the holder still owns
  the flock (`locks.py:250-287`).
- A cleanly `RELEASED` lock is archived as `STALE_LOCK_RECOVERED` on the next `begin`
  (`locks.py:196-206`).
- No negative test for review/verification SHA mismatch; `finish` early-return does not release;
  `record_result` with an explicit `child_execution_id` raises on legacy rows with `null`.

## APOLLO verification evidence

- SHA: expected `50cde43`, `git rev-parse HEAD` = `50cde43` — MATCH. Worktree clean before and after.
- Tests: `python3 -m unittest discover -s tools/athena/tests -t tools` → **Ran 128 tests, OK**,
  0 skipped, exit 0, three runs identical (Python 3.13.15).
- Experiment: `PYTHONPATH=tools python3 -m athena.experiments.interruption_recovery --out ...`
  → exit 0, `passed: true`, **10/10 checks**:
  lock acquire, delegated before crash, crashed lease HELD, recovery acquires, prior UoW
  INTERRUPTED, partial task PARTIALLY_COMPLETE (attempts=2), orphaned delegation expired,
  completed task not selected, recovery checkpoint written, completed task not repeated.
- CLI: `--help` exit 0, 19 subcommands. `release` refuses a valid lease (exit 2), reclaims a stale
  one, no-op on already-released. Completion gate, review-before-verify, verifier independence and
  SHA binding all refuse correctly through the CLI. Happy path reaches COMPLETE.
- `.athena` was not mutated by APOLLO (31-file hash set identical before/after).

### APOLLO gaps observed (evidence, not judgment)

1. `delegate` is not idempotent by `child_execution_id`; repeated calls create duplicate PENDING
   rows that consume worker slots (`DelegationLedger.add` appends unconditionally).
2. `release --force` clears a valid lease held by a foreign live host (no liveness check).
3. Ledger completion is self-recorded by the orchestrator; `recover` reads it as fact.
4. `heartbeat()` (`locks.py:218`) is not called outside tests.
5. `store.append_jsonl` has no rotation or size cap.
6. No CI gate (`.github/workflows` absent).
7. No explicit ATH-AC traceability in test names.
8. Crash simulation is not a real process kill.
9. Cosmetic clock mix in the experiment (real wall clock for tasks, FakeClock for leases).

## Consequence

- `50cde43` is **not approved**. ATH-AC-05 stays BLOCKED.
- ATH-AC-08 and ATH-AC-11 are reopened; ATH-AC-10 is reopened for the task-status and selector
  majors. Follow-up tasks are added for the APOLLO gaps.
- No merge. OD-10 (owner merge authorization) is OPEN.
