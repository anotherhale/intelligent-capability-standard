# Implementer-run evidence — ATH-AC-21/22/23 remediation

- Produced by: ATHENA orchestration conversation (the implementer). **NOT independent.**
- Implementation commit (artifact): `d17c8d4b0e99ef4a68fbea96b0ce9356e0b2fec5`
- Branch: `feat/athena-persistent-orchestration` (PR #81, DRAFT)
- This document is a documentation-only commit; it changes nothing under `tools/athena`.
- Independent THEMIS review and APOLLO verification at this SHA **did not run** in this
  UoW: the local agent-server at `http://localhost:8001` was unreachable (curl exit 7),
  so no child conversation could be dispatched. Treat this file as implementer
  self-evidence, not assurance. Completion remains gated on a fresh independent pass.

## Remediation of the THEMIS review at aa61eff

| THEMIS finding (aa61eff) | Remediation at d17c8d4 | Test |
|---|---|---|
| [HIGH] Completion accepts stale review/verification evidence after the artifact SHA changes | `UnitOfWork._assert_artifact_is_live_head` resolves the live git HEAD and rejects `record_review`, `record_verification`, and `complete_task` when `artifact_sha != HEAD`. `RecoveryService._invalidate_stale_evidence` drops review/verification records not bound to the live HEAD on recovery and logs `EVIDENCE_INVALIDATED`. | `test_completion_rejects_stale_sha_after_head_moves`, `test_review_must_bind_to_the_live_head`, `test_prepare_recovery_invalidates_evidence_at_a_stale_head` |
| [MEDIUM] A mid-run resource block is reported as a successful COMPLETE run | `run.py` sets `report["status"] = "BLOCKED"` when resource blockers are present and emits `RUN_FINISHED` with that status; it also emits `UOW_BLOCKED`. | `test_mid_run_resource_block_prevents_dispatch_and_reports_blocked` |
| [MEDIUM] The run-path resource check does not evaluate child count | `run.py` passes `active_children=len(self.uow.store.delegations.active())` to `resources.check`. | `test_resource_check_receives_active_child_count` |
| [LOW] Completion evidence does not require the reviewer to be THEMIS | `state._assert_completion_evidence` requires `reviewer_skill == "themis-independent-pr-review"`. | `test_completion_requires_themis_reviewer` |

## Checks actually run (at d17c8d4, repo root, `PYTHONPATH=tools`)

- `git rev-parse HEAD` -> `d17c8d4b0e99ef4a68fbea96b0ce9356e0b2fec5`.
- `python -m unittest discover -s tools/athena/tests -t tools` -> `Ran 164 tests in 1.134s` — **OK**.
- `python -m athena skills` -> `ok: true`, `problems: []`, 9 required == 9 discovered.
- `python -m athena schedule --expression '*/30 * * * *' --validate` -> `ok: true`, `interval_minutes: 30`.
- `python -m athena experiment --out .athena/reports/2026-12-08/interruption-recovery-d17c8d4.json`
  -> `passed: true`, 10/10 checks pass.
- `python -m athena reconcile --pr 81` -> `repository.head_sha = d17c8d4…`, `dirty: false`,
  `owner_decisions.open` includes `OD-10` (merge authorization OPEN).
- `python -m athena observe` -> recorded severe events from prior UoWs (`DELEGATION_FAILED`,
  `RESOURCE_BLOCKED`, `UOW_BLOCKED`); `stagnant: false`.
- `python -m athena authority-check --merge` -> `ok: false`, exit 2, "merge authority is not
  delegated: OD-10 is OPEN / NOT ADOPTED".
- `python -m athena authority-check --paths docs/specifications/ICS-0001.md` -> `ok: false`,
  exit 2, protected governance path requires owner authorization.
- Bounded run probe in an isolated state dir (`/tmp/athena-uow-d17c8d4-*`):
  - `status: COMPLETE`, `begin_status: RUN`, phases RECOVERY/PLANNING/EXECUTION/CHECKPOINT done.
  - `dispatch_probe`: 9/9 skills `dispatchable: true`, no problems.
  - `resources`: `active_children: 0`, `blockers: []`.
  - finish `status: FINISHED`, `released: true`, lock `RELEASED`; checkpoint and report written.

## Independence status

- Implementer-run only. No independent THEMIS verdict and no independent APOLLO verification
  exist for `d17c8d4`. Prior independent artifacts exist only for `aa61eff` and are invalid
  for this SHA (THEMIS verdict there was REQUEST CHANGES).
- Next action: run a fresh independent THEMIS review and APOLLO verification against the
  current HEAD once an agent-server backend is reachable, then record both verdicts bound to
  that exact SHA before any completion or integration. PR #81 stays DRAFT; no merge (OD-10 OPEN).
