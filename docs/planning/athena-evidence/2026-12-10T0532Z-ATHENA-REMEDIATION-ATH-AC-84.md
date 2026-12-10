ATHENA REMEDIATION EVIDENCE — THEMIS LOW FINDING AT cc15781
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Subject: ATH-AC-84 — remediation of the LOW finding from the independent THEMIS review of `cc15781`
Author: ATHENA (orchestrator). This is an implementation report, not a review and not a verification.
Authority: no merge, release, certification or deployment authority is created or implied. OD-10 remains OPEN — NOT ADOPTED.
Artifact SHA (remediated/reviewed): cc15781faec68043cf54056b86aaa95990e425df
Evidence base commit: 4f3cfe9c13371ad5aab3ee776080b5e76e2f0f67
Evidence base note: the checks below ran on the working tree that carries this record's own
changes, which became `4f3cfe9`. The earlier single-field header named `cc15781` for both
facts, so an auditor running the suite at `cc15781` would find 259 tests, not the 263 claimed
here; the two fields now state each fact separately. A fresh review and verification must
bind to the commit that contains this file.
Source review: docs/planning/athena-evidence/2026-12-10T0510Z-THEMIS-REVIEW-3979984.md (prior round)
Source verdict at this SHA: THEMIS APPROVE_WITH_NOTES; APOLLO VERIFIED (delegated children 8d6b9c8d, 660a21d6; operational copies under `.athena/reports/assurance-cc15781/` on `athena/state`)

## Finding addressed

LOW — the remediation evidence record did not bind itself to the SHA it was produced against.

- `docs/planning/athena-evidence/2026-12-10T0514Z-ATHENA-REMEDIATION-THEMIS-3979984.md`
  carried Repository/PR/Subject/Author/Authority fields but no `Artifact SHA` field, so a
  reader of that record alone could not tie its "Ran 259 tests, OK" and CLI claims to a
  commit. THEMIS recommendation: add the header to that record and to every future evidence
  record, and state the convention in the ATH-AC-73 evidence convention.

## Changes made

1. `docs/planning/athena-evidence/2026-12-10T0514Z-ATHENA-REMEDIATION-THEMIS-3979984.md`
   — added `Artifact SHA (evidence produced against): cc15781faec68043cf54056b86aaa95990e425df`.
   The header names `cc15781`, the commit the report's tests and probes actually ran at. The
   report is documentation-only and its claims are unchanged.
2. `docs/planning/ATHENA-ORCHESTRATION.md` — new "Evidence records" section stating the
   convention: file name carries the reviewed SHA, body restates it, every record carries the
   `Artifact SHA (evidence produced against): <40-hex>` header, superseding records keep the
   original claim visible in an errata block, and a changed SHA invalidates prior evidence.
3. `tools/athena/tests/test_evidence_convention.py` — mechanical enforcement: every
   ATHENA-authored record from the convention's adoption (`2026-12-10T0445Z`) onward must
   carry exactly one valid 40-character lowercase header. Review and verification records are
   excluded by design; independent verdicts are not edited to satisfy a formatting rule.

This commit changes documentation and adds a test. It does not change engine behaviour.

## Checks actually run

- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools`
  → Ran 263 tests, OK (259 before this remediation + 4 convention tests).
- `PYTHONPATH=tools python3 -m unittest tools.athena.tests.test_evidence_convention -v`
  → Ran 4 tests, OK.
- Negative control — with the header removed from the `0514Z` record in a scratch copy, the
  convention test fails; restoring it passes. The test therefore binds to the defect rather
  than to the fix.
- `grep -rn "Artifact SHA (evidence produced against):" docs/planning/athena-evidence/`
  → the `0445Z`, `0514Z` and this record.

## Effect on assurance

This commit changes the artifact. The THEMIS review and APOLLO verification bound to
`cc15781` do not apply to the new head. A fresh THEMIS review and APOLLO verification at the
new SHA are required before the assurance tasks can complete. No verdict is claimed here and
no integration authority is created.
