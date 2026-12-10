ATHENA REMEDIATION EVIDENCE — ATH-AC-89 ZEUS authorization surface (publish/tag prohibited, push permitted)
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Subject: ATH-AC-89 — implement `ZEUS-20261210T0843Z-6cb22f` (THEMIS cycle-6 LOW-1 at `d552091`)
Author: ATHENA (orchestrator). This is an implementation report, not a review and not a verification.
Authority: no merge, release, certification or deployment authority is created or implied. OD-10 remains OPEN — NOT ADOPTED.
Artifact SHA (remediated/reviewed): ff0e93142d7795a70a9a968965101b9646b024e0
Evidence base commit: af80d04239024274df2478ada937930f4966ccca
Source decision: `docs/planning/athena-evidence/2026-12-10T0843Z-ZEUS-DECISION-ATH-AC-89-6cb22f.md` (`DECIDED_WITH_CONDITIONS`, Option 2, authority class `delegated`)
Source finding: THEMIS assurance cycle 6 at `dc953bd` — `docs/planning/athena-evidence/2026-12-10T0842Z-THEMIS-REVIEW-dc953bd.md` (LOW-1: `authority-check --zeus-action push` returned `ok: true`)

## Decision implemented

`PROHIBITED_ACTIONS` now contains `publish` and `tag`. Both are release-adjacent: publishing
artifacts or cutting release tags is the same class of act as `release`/`deploy`/`certify`, so a
ZEUS adjudication must never be able to authorize either. `push` stays absent from the set,
because bounded delivery to a non-protected PR/feature branch is execution, not authorization.
That exclusion does not extend to protected branches, force-push, merge, release, deployment or
certification, all of which remain governed elsewhere.

The change narrows what a ZEUS adjudication may authorize. It confers no capability, removes
none, and touches no normative requirement, schema, ADR, or protected governance artifact.

## Changes at af80d04

| File | Change |
|---|---|
| `tools/athena/adjudication.py` | `publish`, `tag` added to `PROHIBITED_ACTIONS`; comment records why `push` is deliberately excluded and what that exclusion does not cover |
| `tools/athena/tests/test_adjudication.py` | `test_release_adjacent_authorization_is_rejected` (publish, tag), `test_bounded_push_authorization_is_permitted` (push decided, authority flags false) |
| `tools/athena/tests/test_cli.py` | `test_authority_check_rejects_release_adjacent_zeus_actions` (exit 2, violation names the action), `test_authority_check_permits_bounded_push_delivery` (exit 0) |
| `docs/planning/ATHENA-ORCHESTRATION.md` | status header test count 276 -> 280 and ATH-AC-89 summary |

## Evidence produced at af80d04 (ATHENA-reproduced, not independent)

- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` -> `Ran 280 tests ... OK` (276 at the parent `ff0e931`; four added).
- Live CLI probes with `--state-dir /tmp/ath89-state` (never the repository `.athena`):
  - `authority-check --zeus-action publish` -> `ok: false`, violation names `publish`, exit 2.
  - `authority-check --zeus-action tag` -> `ok: false`, violation names `tag`, exit 2.
  - `authority-check --zeus-action push` -> `ok: true`, `zeus_actions: ["push"]`, exit 0.
  - `authority-check --zeus-action merge` -> `ok: false`, exit 2 (unchanged).
- Working tree clean before and after the probes; no `.athena` created in the repository tree.

## Negative control (reproduced)

The four new tests were run in a detached worktree at the parent `ff0e931` with the new test
files copied in. Result:

- `test_release_adjacent_authorization_is_rejected` -> 2 failures, `AssertionError: AuthorityViolation not raised` for `publish` and `tag`.
- `test_authority_check_rejects_release_adjacent_zeus_actions` -> 2 failures, `AssertionError: 0 != 2` for `publish` and `tag`.
- `test_bounded_push_authorization_is_permitted` and `test_authority_check_permits_bounded_push_delivery` pass at the parent, as they must: they assert an invariant the fix preserves rather than a defect it introduces.

The failing tests therefore bind to the defect, and all four pass at `af80d04`.

## Assurance status

No independent THEMIS review and no APOLLO verification exist at `af80d04`. ZEUS decision
condition 3 requires a fresh cycle bound to the resulting SHA before ATH-AC-89 is marked
COMPLETE. This record claims implementation and reproduced evidence only; it claims no verdict,
no completion, and no integration authority.
