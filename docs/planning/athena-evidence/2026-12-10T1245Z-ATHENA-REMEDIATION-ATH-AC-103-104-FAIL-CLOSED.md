# ATHENA remediation — ATH-AC-103 / ATH-AC-104 fail-closed verdict gate

Repository: anotherhale/intelligent-capability-standard
Branch: feat/athena-persistent-orchestration (PR #81, draft)
Artifact SHA (remediated/reviewed): 15f1c6bb7a5b131e114873f3b0814a3bfed6e512
Evidence base commit: 8c4d6a9f75e8e4c8a07129d034d668fdf314d4d8
Superseded artifact SHA: cd6573fa925838cc54cdee23ec74681b52732338

Recording authority: ATHENA orchestration only. This record documents a bounded
implementation of two THEMIS findings. It is not an independent review or
verification, and it confers no merge, release, certification, deployment, or
integration authority.

## Findings remediated

Both findings were raised by the independent THEMIS review of `cd6573f`.

- **M1 → ATH-AC-103 (MEDIUM, canonical verdict).** `PASS_VERDICTS` is a single
  shared vocabulary, so a review recorded with a verification verdict
  (`VERIFIED`) passed the review gate, and a verification recorded as `APPROVE`
  passed the verification gate. Role-mismatched verdicts must not unlock a gate.
- **M2 → ATH-AC-104 (MEDIUM, exact-SHA gate).** The exact-SHA gate accepted any
  review or verification bound to the artifact SHA whose verdict passed. An
  earlier `APPROVE` therefore outvoted a later `REQUEST_CHANGES` at the same SHA:
  a blocking finding could be silently overridden by stale evidence. This is the
  same fail-open class as the earlier `is_git=False` degradation.

## Changes at `15f1c6b`

| File | Change |
|---|---|
| `tools/athena/state.py` | Split `PASS_VERDICTS` into `REVIEW_PASS_VERDICTS` and `VERIFY_PASS_VERDICTS` (with `PASS_VERDICTS` retained as their union for compatibility). The review gate, verification gate, and completion gate now read the **newest** record bound to the SHA and require that record to pass; a newer blocking record fails the gate closed. Completion evidence is re-checked against the newest review and verification at the SHA. |
| `tools/athena/uow.py` | `record_review` / `record_verification` / `complete_task` use the role-specific vocabularies and the newest-at-SHA rule. `_working_tree_dirty` is recorded on each review and verification record so provenance shows whether the assessed tree matched the commit. |
| `tools/athena/tests/test_state.py` | `LatestVerdictGateTests`: later blocking review overrides an earlier approval; later approval after a blocking review unlocks; completion refuses a stale approval; role-mismatched verdicts do not pass. |
| `tools/athena/tests/test_uow.py` | `test_blocking_review_after_approval_blocks_verification_and_completion`: an approval followed by a `REQUEST_CHANGES` at the same SHA blocks both `record_verification` and `complete_task`. |

`VERIFIED_WITH_GAPS` remains outside both pass sets. The ATH-AC-101 ZEUS decision
(`2026-12-10T1107Z-ZEUS-DECISION-ATH-AC-101-73f7d9.md`, Option A) is preserved.

## Commands actually run

```
PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools
# at 15f1c6b: Ran 307 tests ... OK   (302 at cd6573f; five added)
# at 8c4d6a9 (evidence base, before this file was corrected): Ran 307 tests ...
#   FAILED (failures=1) -- test_evidence_convention rejected this record for a
#   malformed Artifact SHA header and a missing Evidence base commit header.
#   Headers corrected above; the suite is re-run at the corrected tree below.
```

The convention failure is recorded rather than hidden: the first version of this
record broke the two-header rule enforced by
`tools/athena/tests/test_evidence_convention.py`. The suite result that accompanies
this record is the re-run at the corrected evidence commit.

## Status and open gates

- ATH-AC-103 and ATH-AC-104 are implemented at the remediation commit; tests pass.
- ATHENA performed the change directly. No separate HEPHAESTUS child execution was
  dispatched, so this is a single-agent implementation, not a delegated child result.
- The THEMIS and APOLLO children delegated at `cd6573f` produced no report at the
  expected path and their backend is no longer reachable, so their status is
  unknown and their evidence is not incorporated. `cd6573f` is superseded.
- Independent THEMIS review and APOLLO verification have NOT run against the new
  head. Fresh executions are required at the remediation head before either task
  can leave `AWAITING_REVIEW`.
- ATH-AC-105 (M3) and ATH-AC-106 (L1/L2) remain open.
- OD-10 remains OPEN — NOT ADOPTED. No merge or integration authority is created by
  this remediation. Unattended integration stays disabled.

## Provenance note

The artifact SHA line above records the code commit created for this remediation.
Confirm it with `git log --oneline -1` on the branch; the evidence commit that adds
this file necessarily has a later SHA, and the review gate binds to the code commit,
not to the evidence commit.
