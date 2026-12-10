# ATHENA remediation — ATH-AC-103 (M1) and ATH-AC-104 (M2)

Repository: anotherhale/intelligent-capability-standard
Branch: feat/athena-persistent-orchestration (PR #81, draft)
Artifact SHA (remediated/reviewed): 59e82932b0e39a2d0b78aaf756268d2071e76651
Evidence base commit: 18dc7b2f55cd42f8d76a692aaec669bba43b9173

Recording authority: ATHENA orchestration only. This record documents a bounded
implementation of two THEMIS findings. It is not an independent review or
verification, and it confers no merge, release, certification, deployment, or
integration authority.

## Findings remediated

Both findings were raised by the independent THEMIS review of `59e8293` (see
`2026-12-10T1155Z-ATHENA-ASSURANCE-ATH-AC-85-ATH-AC-101.md`).

- **M1 → ATH-AC-103 (MEDIUM).** `PASS_VERDICTS` accepted `APPROVED` but not the
  THEMIS skill's canonical `APPROVE`, so a real THEMIS approval was inverted to a
  blocking finding and the task was pushed back to `IN_PROGRESS`.
- **M2 → ATH-AC-104 (MEDIUM).** Exact-SHA binding in
  `UnitOfWork._assert_artifact_is_live_head` degraded to a no-op when the live HEAD
  could not be resolved (`is_git=False` or no commit yet), silently skipping the
  exact-SHA gate and admitting unverifiable evidence.

## Changes at evidence base `18dc7b2`

| File | Change |
|---|---|
| `tools/athena/state.py` | Add `APPROVE` to `PASS_VERDICTS`; keep `APPROVED` for legacy records; comment documents the THEMIS/APOLLO canonical vocabularies and that `VERIFIED_WITH_GAPS` stays out. |
| `tools/athena/uow.py` | `_assert_artifact_is_live_head` raises `StateError` when the live HEAD is unresolvable instead of returning (fail closed). |
| `tools/athena/tests/test_state.py` | `test_themis_canonical_approve_passes` pins `APPROVE` in `PASS_VERDICTS`. |
| `tools/athena/tests/test_uow.py` | `test_canonical_approve_review_reaches_verification_and_completion` proves an `APPROVE` review advances to `AWAITING_VERIFICATION` and completes with `VERIFIED`; `test_review_fails_closed_when_live_head_is_unresolvable` proves `is_git=False` and `head_sha=None` both raise `StateError`. |

`VERIFIED_WITH_GAPS` remains outside `PASS_VERDICTS`. The ATH-AC-101 ZEUS decision
(`2026-12-10T1107Z-ZEUS-DECISION-ATH-AC-101-73f7d9.md`, Option A) is preserved; this
remediation adds only the THEMIS approval form and does not re-admit gap-bearing
verifications.

## Commands actually run (at `18dc7b2`)

```
PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools
# Ran 302 tests in 2.320s  OK   (299 at the parent e81b6c2; three added)
```

## Status and open gates

- ATH-AC-103 and ATH-AC-104 are implemented at `18dc7b2`; tests pass.
- ATHENA performed the change directly. No separate HEPHAESTUS child execution was
  dispatched, so this is a single-agent implementation, not a delegated child result.
- Independent THEMIS review and APOLLO verification have NOT run against the new
  head. That gate is unresolved; fresh THEMIS and APOLLO executions are required at
  the resulting head before either task can be completed.
- ATH-AC-105 (M3) and ATH-AC-106 (L1/L2) remain open.
- OD-10 remains OPEN — NOT ADOPTED. No merge or integration authority is created by
  this remediation. Unattended integration stays disabled.

## Provenance note

The restored `CURRENT.json` carried a `last_checkpoint` path pointing into a
different workspace directory (`3fe51bb7-...`). The checkpoint content itself is
valid; the absolute path is a stale artifact of state restoration and does not affect
this evidence.
