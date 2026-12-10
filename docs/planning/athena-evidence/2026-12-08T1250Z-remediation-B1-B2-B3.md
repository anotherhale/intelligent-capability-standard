# Remediation evidence for THEMIS B1/B2/B3 — PR #81

- Date: 2026-12-08 (UoW `ATHENA-ICS-20261208T1245Z-76c317`)
- Repository: `anotherhale/intelligent-capability-standard`
- Branch: `feat/athena-persistent-orchestration`
- PR: #81 (OPEN, draft, not merged)
- Prior review: `docs/planning/athena-evidence/2026-12-08T1220Z-THEMIS-APOLLO-50cde43.md`
  (THEMIS REQUEST CHANGES on `50cde43`, APOLLO verification of `50cde43`).

## Artifact binding

The artifact is the commit that introduces this document, on
`feat/athena-persistent-orchestration`. Its exact SHA is recorded as `end_sha` in
`.athena/state/CURRENT.json` and in the UoW checkpoint for this execution, and is reported on PR #81.

Evidence in this document is bound to that SHA. Any later commit invalidates it.

## Status of this evidence: NOT independent

**THEMIS review and APOLLO verification have NOT been run against this SHA.**

- The prior THEMIS verdict and APOLLO record are bound to `50cde43` and do not carry over.
- No independent reviewer was available in this UoW: the local Agent Canvas delegation backend
  (`http://localhost:8001`) refused connections, so no fresh reviewer conversation could be started.
- The checks below were run by the implementer session. They are regression evidence, not
  independent review or independent verification. Tasks therefore remain `AWAITING_REVIEW`, not
  `COMPLETE`.

## Blocker remediation

### B1 — review requirement was bypassable through the CLI

- `tools/athena/state.py`: a task can no longer be moved to `COMPLETE` by ledger transition alone.
  `_assert_completion_evidence` requires completion evidence that resolves to a recorded review whose
  `artifact_sha` matches the completion SHA exactly.
- `tools/athena/uow.py`: `complete_task` now refuses with an explicit `StateError` when no passing
  review exists for the SHA, before any ledger write.
- `tools/athena/authority.py`: a task whose reviewer is the reviewing skill is refused, so a
  `themis`-assigned task cannot be reviewed by `themis` itself.

Reproduction (fresh state dir, no review recorded):

```
$ athena task transition --task-id R1 --status COMPLETE --sha <sha>
{"detail": "COMPLETE must be recorded through UnitOfWork.complete_task with durable review and
verification records bound to the artifact SHA", "error": "StateError", "ok": false}

$ athena task transition --task-id R1 --status IN_PROGRESS
$ athena task transition --task-id R1 --status AWAITING_VERIFICATION   # ok=True
$ athena complete --task-id R1 --sha <sha> --evidence x
{"detail": "cannot complete R1; no passing review is recorded for <sha>", "error": "StateError"}
```

Regression tests: `test_state.test_transition_to_complete_is_rejected_without_durable_evidence`,
`test_uow.test_verification_requires_prior_review`, `test_uow.test_changed_artifact_invalidates_review`,
`test_authority.test_only_themis_reviews`, `test_authority.test_changed_artifact_invalidates_review`.

### B2 — completion did not require APOLLO verification

- `complete_task` refuses when no passing verification record exists for the same SHA:

```
{"detail": "cannot complete R1; no passing APOLLO verification is recorded for <sha>",
 "error": "StateError"}
```

- `PASS_VERDICTS` covers `PASS`, `APPROVED`, `VERIFIED`; a review alone reaches
  `AWAITING_VERIFICATION` and stops there.

Regression tests: `test_uow.test_completion_requires_a_recorded_verification`,
`test_uow.test_verification_requires_a_recorded_passing_review`,
`test_uow.test_assignee_cannot_verify_own_task`.

### B3 — `finish` did not release the lock on error paths

- `tools/athena/uow.py`: `finish` releases the execution lock in a `finally` block, so a failing
  checkpoint write, report write, or ledger update cannot strand the lock.
- `tools/athena/locks.py`: `release` refuses with `LockError` when ownership changed; `--force`
  cannot clear a live lease held by another execution.

Regression tests: `test_uow.test_finish_releases_lock_when_checkpoint_write_fails`,
`test_run.test_failure_still_checkpoints_and_releases_lock`,
`test_locks.test_heartbeat_refuses_after_ownership_change`,
`test_locks.test_force_release_refuses_a_live_foreign_holder`,
`test_locks.test_live_foreign_holder_is_not_stolen`.

## Major and minor findings addressed in the same commit

- ATH-AC-10: delegation results are recorded idempotently by `child_execution_id`; per-task status is
  no longer last-writer-wins; the no-selector path reports the delegation it chose.
- ATH-AC-09: `tools/athena/observability.py` derives ARGUS signals from the append-only event
  history it observes, including `UOW_BLOCKED`, `RESOURCE_BLOCKED` and `RUN_DEADLINE_EXCEEDED`.
- ATH-AC-07: regression now exercises raw string/int/list blockers in `TASK-LEDGER.json`.
- `reconsider_blocked` tolerates a null dependency `updated_at`.
- A cleanly `RELEASED` lock is no longer archived as `STALE_LOCK_RECOVERED`.

## Checks actually run in this UoW

- `python -m unittest discover -s athena/tests -t .` → **Ran 140 tests, OK**.
- `python -m compileall -q athena` → clean.
- Skills discovery: 9/9 required Pantheon skills resolved, no problems.
- Controlled interruption/recovery experiment: 10/10 checks passed, including lease `HELD` on crash,
  recovery acquiring the lock, interrupted UoW marked, and expired delegation detected.
- Completion-bypass reproductions above, against a throwaway state directory.

## Open items

- Fresh independent THEMIS review and APOLLO verification at the artifact SHA (AC-05). Required
  before any `COMPLETE` transition and before any merge consideration.
- OD-10 remains OPEN — NOT ADOPTED: there is no standing merge authority. Unattended integration
  remains disabled.

## Caveat observed after this record was written

- B3 is covered in-process by tests, but the live `athena finish` CLI run at `e57512f` left
  `.athena/locks/ATHENA.lock` in status `HELD`: that process did not hold the lock fd, so
  `Lock.release()` returned early. The cross-process path is an open finding, not a verified fix.
- The lock was cleared through the documented recovery path (`athena release --force`, `ok: true`,
  `released_at 2026-12-08T12:50:35Z`).
- No THEMIS review or APOLLO verification ran at `e57512f`: the delegation backend was unreachable.
