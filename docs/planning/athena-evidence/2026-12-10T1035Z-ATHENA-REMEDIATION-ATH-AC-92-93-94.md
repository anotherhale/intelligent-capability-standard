ATHENA REMEDIATION EVIDENCE — ATH-AC-92/93/94 (violation accumulation, contract SHA validation, force-push prohibited)
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Subject: ATH-AC-92 (THEMIS cycle-7 F1), ATH-AC-94 (THEMIS cycle-7 F3), ATH-AC-93 (`ZEUS-20261210T0933Z-a9029c`)
Author: ATHENA (orchestrator). This is an implementation report, not a review and not a verification.
Authority: no merge, release, certification or deployment authority is created or implied. OD-10 remains OPEN — NOT ADOPTED.
Artifact SHA (remediated/reviewed): 6fc83901d41055f7d967097b2a28be2ae01e4a9f
Evidence base commit: 73a633def027c96137bdd7ef15f746511bc09b5f
Source decision: `docs/planning/athena-evidence/2026-12-10T1030Z-ZEUS-DECISION-ATH-AC-93-a9029c.md` (`CONDITIONAL`, Option 1, authority class `delegated`)
Source findings: THEMIS assurance cycle 7 at `d1e1d72` — `docs/planning/athena-evidence/2026-12-10T0915Z-THEMIS-REVIEW-5fa2d13.md`

## Decisions implemented

**ATH-AC-92 — accumulate violations.** `cmd_authority_check` used to overwrite `result` on each
failing probe, so a later permitted probe replaced an earlier violation and the command could
exit 0 with `ok: true` while a merge had been denied. Each probe now appends to a `violations`
list; the command reports `ok: false`, a joined `violation` string and the full `violations` list,
and exits 2 when any probe fails.

**ATH-AC-94 — contract-level SHA validation.** `DelegationContract` gained an optional
`artifact_sha`. When present it is validated with `state.validate_artifact_sha` (exactly 40
lowercase hex characters) before the brief is built, so a malformed SHA cannot reach a reviewer,
and the value is carried onto the delegation record.

**ATH-AC-93 — force-push prohibited.** `force-push` joined `PROHIBITED_ACTIONS`, and the comment
above the set now states that force-push is prohibited rather than claiming an exclusion the code
did not enforce. Bounded non-protected `push` remains permitted, per
`ZEUS-20261210T0843Z-6cb22f`.

All three narrow what a ZEUS adjudication may authorize or what a delegation may carry. None
confers a capability, removes one, or touches a normative requirement, schema, ADR, or protected
governance artifact.

## Changes at 73a633d

| File | Change |
|---|---|
| `tools/athena/cli.py` | `cmd_authority_check` accumulates every probe violation instead of keeping the last |
| `tools/athena/delegation.py` | `DelegationContract.artifact_sha`; validation before the brief is built; SHA carried onto the delegation |
| `tools/athena/adjudication.py` | `force-push` added to `PROHIBITED_ACTIONS`; comment rewritten to match enforcement |
| `tools/athena/tests/test_adjudication.py` | `test_force_push_authorization_is_rejected` |
| `tools/athena/tests/test_cli.py` | `test_authority_check_rejects_force_push_zeus_action`, `test_authority_check_reports_merge_violation_despite_permitted_zeus_action` |
| `tools/athena/tests/test_delegation.py` | malformed-SHA rejection cases and valid-SHA persistence case |

## Evidence produced at 73a633d (ATHENA-reproduced, not independent)

- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` -> `Ran 285 tests ... OK` (280 at the parent `d1e1d72`; five added).
- Live CLI probes with `--state-dir /tmp/ath93-state` (never the repository `.athena`):
  - `authority-check --zeus-action merge` -> `ok: false`, exit 2.
  - `authority-check --zeus-action force-push` -> `ok: false`, violation names `force-push`, exit 2.
  - `authority-check --zeus-action push` -> `ok: true`, `zeus_actions: ["push"]`, exit 0.
  - `authority-check --merge --zeus-action push` -> `ok: false`, violation `merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED`, exit 2, with `zeus_actions: ["push"]` still reported.
- Working tree clean before and after the probes; no `.athena` created in the repository tree.

## Negative control (reproduced)

The nine tests matching `force_push`, `accumulate`, `violation` and `artifact_sha` were run in a
detached worktree at the parent `d1e1d72` with the new test files copied in. Result: 3 failures,
6 errors.

- `test_force_push_authorization_is_rejected` -> `AssertionError: AuthorityViolation not raised`.
- `test_authority_check_rejects_force_push_zeus_action` -> `AssertionError: 0 != 2`.
- `test_authority_check_reports_merge_violation_despite_permitted_zeus_action` -> `AssertionError: 0 != 2`.
- `test_delegate_rejects_malformed_artifact_sha_in_the_contract` (5 subtests) and
  `test_delegate_persists_a_valid_artifact_sha` -> errors, because `DelegationContract` has no
  `artifact_sha` at the parent.

The same nine tests pass at `73a633d` (`Ran 9 tests ... OK`), so the failing tests bind to the
defects they describe.

## Assurance status

No independent THEMIS review and no APOLLO verification exist at `6fc8390` or at the head that
carries this record. ZEUS decision condition 4 requires a fresh cycle bound to the resulting SHA
before ATH-AC-93 is marked COMPLETE, and ATH-AC-95 exists to obtain it. This record claims
implementation and reproduced evidence only; it claims no verdict, no completion, and no
integration authority.
