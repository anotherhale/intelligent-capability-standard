ATHENA REMEDIATION EVIDENCE — THEMIS LOW FINDING AT 4f3cfe9
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Subject: ATH-AC-86 — remediation of the LOW finding from the independent THEMIS review of `4f3cfe9`
Author: ATHENA (orchestrator). This is an implementation report, not a review and not a verification.
Authority: no merge, release, certification or deployment authority is created or implied. OD-10 remains OPEN — NOT ADOPTED.
Artifact SHA (remediated/reviewed): 4f3cfe9c13371ad5aab3ee776080b5e76e2f0f67
Evidence base commit: 6613cb52fa0eb2ae4203107d27ebc5fed2e129f1
Source review: independent THEMIS review of `4f3cfe9` (operational copy at `.athena/reports/2026-12-10/THEMIS-REVIEW-4f3cfe9.md` on `athena/state`)
Source verification: independent APOLLO verification of `4f3cfe9`, VERIFIED (operational copy at `.athena/reports/2026-12-10/APOLLO-VERIFY-4f3cfe9.md` on `athena/state`)

## Finding addressed

LOW — the ATH-AC-84 evidence record's own header named the parent artifact, not the tree
its evidence was produced against; the convention text overgeneralised and the test could
not detect the mismatch.

`2026-12-10T0532Z-ATHENA-REMEDIATION-ATH-AC-84.md:7` read
`Artifact SHA (evidence produced against): cc15781…`, yet the record reports "Ran 263 tests".
`cc15781` contains 259 tests; the +4 convention tests that make 263 were added by `4f3cfe9`.
A reader who trusted the header ran the suite at `cc15781` and found 259. The test only
checked header presence and 40-lowercase-hex format, so an all-zeros SHA still passed.

## Changes made

1. `tools/athena/tests/test_evidence_convention.py` — the convention is now two fields:
   `Artifact SHA (remediated/reviewed)` and `Evidence base commit`. The check requires
   exactly one of each, rejects duplicates, and verifies with `git cat-file -e` that the
   evidence base names a real commit. The negative controls run the same check on synthetic
   text, so a broken check cannot pass vacuously.
2. `docs/planning/ATHENA-ORCHESTRATION.md` — the "Evidence records" section documents both
   fields and states why they are separate: a record may be committed together with, or
   after, the artifact it describes, so one field cannot honestly state both facts.
3. `2026-12-10T0445Z-…md`, `2026-12-10T0514Z-…md`, `2026-12-10T0532Z-…md` — each now carries
   both fields with a provenance note. The `0532Z` record now names `cc15781` as the artifact
   remediated and `4f3cfe9` as its evidence base, which is where its 263-test run happened.

This commit changes a test and documentation. It does not change engine behaviour.

## Checks actually run (evidence base `6613cb5`)

- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools`
  → Ran 267 tests, OK (263 before this remediation + 4 net new convention tests).
- `PYTHONPATH=tools python3 -m unittest tools.athena.tests.test_evidence_convention -v`
  → Ran 8 tests, OK.
- Negative control 1 — with the `Evidence base commit:` line stripped from the `0532Z`
  record in the worktree, the convention test FAILED (failures=1); restoring the record
  passed. The record was restored byte-identically (sha256 unchanged).
- Negative control 2 — with the `0532Z` evidence base rewritten to all zeros (valid 40-hex
  format, not a real commit), the convention test FAILED (failures=1); restoring passed.
  The check therefore binds to the defect, not to header shape alone.
- `grep -rn "^Evidence base commit:" docs/planning/athena-evidence/`
  → the `0445Z`, `0514Z`, `0532Z` and this record.

## Not claimed

- No independent review or verification is claimed for the head that contains this record.
  The gate stays open until THEMIS reviews and APOLLO verifies the exact artifact SHA.
- Checks not run: Windows/PowerShell paths, non-macOS memory probing, CI (no workflow run for
  this head), and a live GitHub reconcile beyond read-only `gh` calls.

## Effect on assurance

This commit changes the artifact. The THEMIS review and APOLLO verification bound to
`4f3cfe9` do not apply to the new head. A fresh THEMIS review (cycle 3 of 3) and APOLLO
verification at the new SHA are required before the assurance tasks can complete. No verdict
is claimed here and no integration authority is created.
