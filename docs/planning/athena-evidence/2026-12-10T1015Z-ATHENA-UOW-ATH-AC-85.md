ATHENA UoW EVIDENCE — ATH-AC-85 review gate (implementation, not assurance)
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Artifact SHA (remediated/reviewed): b0dd4d8b32c5d393acc6bbe9efd090a1a7e5af5c
Evidence base commit: 4e09c2fc7d9a8688477757568854a08b9c26c5c1
Author: ATHENA orchestration (implementation by hephaestus-engineering scope)
Execution: ATHENA-ICS-20261210T1005Z-325f0f
Assurance status: THEMIS review NOT performed at this SHA; APOLLO verification NOT performed at this SHA

> Errata (UoW ATHENA-ICS-20261210T1011Z-0544fe). This record originally used the
> label `Artifact SHA (implementation under review)` and reused `b0dd4d8` as the
> evidence base, so it violated the convention enforced by
> `tools/athena/tests/test_evidence_convention.py` (decision
> ZEUS-20261210T0308Z-ccb2b2) and left the suite red at `4e09c2f`. Both headers are
> now explicit and name distinct commits: the artifact reviewed is `b0dd4d8`, and
> the checks below were re-run on the `4e09c2f` tree.

## Scope

1. ATH-AC-85 — TaskLedger.transition refuses AWAITING_VERIFICATION or COMPLETE
   unless a passing review is bound to the task artifact SHA.
2. PR #81 runtime-state hygiene — the branch tracked 276 `.athena/` files although
   `.gitignore` ignores `.athena/` and `test_no_athena_state_file_is_tracked`
   requires none. The tracked copies were removed from the branch; durable state
   continues to live on the `athena/state` branch.

## Change summary

- `tools/athena/state.py` (+27): `_assert_passing_review_bound` runs on every
  transition into AWAITING_VERIFICATION or COMPLETE.
- `tools/athena/tests/test_state.py` (+67): ReviewGateTests cover no-review,
  wrong-SHA review, and non-passing-verdict refusal plus the passing-review path.
- `tools/athena/tests/test_uow.py`, `test_delegation.py`: fixtures aligned with the
  stricter transition contract.

## Evidence actually obtained

1. Full suite at b0dd4d8:
   `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools`
   -> `Ran 296 tests ... OK` (exit 0).
2. Live CLI probe, temporary state dir, task ATH-DEMO at AWAITING_REVIEW:
   `athena task transition --status AWAITING_VERIFICATION --sha aaaa...`
   -> `{"detail": "cannot move ATH-DEMO to AWAITING_VERIFICATION without a
   passing review bound to aaaa...", "error": "StateError", "ok": false}`, exit 2,
   task remained AWAITING_REVIEW.
3. Same probe after recording a REJECT review -> identical refusal, exit 2.
4. Same probe after recording APPROVE_WITH_NOTES -> transition accepted, exit 0.
5. `athena authority-check` -> `{"ok": true}`; `athena observe` reported health
   UNKNOWN with 0 blockers and no severe events at the start of the UoW.
6. `git ls-files .athena` -> empty at b0dd4d8 (previously 276 entries).
7. Re-verified item 1 in a detached worktree at b0dd4d8
   (`git worktree add --detach /tmp/wt-b0dd4d8 b0dd4d8`):
   -> `Ran 296 tests in 1.798s / OK` (exit 0).
8. Suite at `4e09c2f` (this record's evidence base) before the errata above:
   -> `Ran 296 tests in 1.879s / FAILED (failures=1)`, the single failure being
   `2026-12-10T1015Z-ATHENA-UOW-ATH-AC-85.md: ["expected exactly one 'Artifact SHA
   (remediated/reviewed)' header, found 0"]`. The suite was red at head because of
   this record alone.
9. Suite on the working tree after the errata, same commit content otherwise:
   -> recorded in the UoW `ATHENA-ICS-20261210T1011Z-0544fe` checkpoint together
   with the commit that carries this correction.

## Not evidence

- No independent THEMIS verdict and no APOLLO verification exist for b0dd4d8.
  ATH-AC-85 stays AWAITING_REVIEW until a distinct child execution reviews it.
- No merge, release, certification or deployment authority is created here.
  OD-10 remains OPEN — NOT ADOPTED; unattended integration remains disabled.
