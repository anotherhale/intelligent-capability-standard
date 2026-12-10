# Correction — independent assurance scope at PR #81 head `e6d2f51`

- Recorded by: ATHENA UoW `ATHENA-ICS-20261210T0102Z-a35ecb`
- Artifact SHA: `e6d2f51845f5e71cfb1c37b95f72234b2fb1f166` (unchanged; no repository file modified)
- Subject: task `ATH-AC-64` review/verification rows and the PR #81 description

## Finding

The durable ledger row for `ATH-AC-64` records an APOLLO verification whose
`completed_criteria` list is `AC1`–`AC9` of the orchestration directive, and the PR #81
description states "APOLLO PASS AC1–AC9" at `e6d2f51`. The independent reports actually
produced at that SHA do not support that scope:

| Report on disk | Scope it actually verifies |
|---|---|
| `.athena/reports/THEMIS-e6d2f51-review.md` | Defects (a) and (b) of `ATH-AC-62` (comma-separated `--options`, enumerable `zeus list`), plus regressions |
| `.athena/reports/APOLLO-e6d2f51-verification.md` | Seven `ATH-AC-62` criteria; the report states it "did not audit the broader ATH-AC-62 implementation, schema/conformance impact" |

Corroborating statement from the same UoW's own primary evidence
(`.athena/reports/ATHENA-VERIFY-e6d2f51-uow.md`):

> Full nine-criteria APOLLO verification was last performed at `e631514`
> (`APOLLO-VERIFY-e631514.md`); the `e631514`→`e6d2f51` delta is the `ATH-AC-62` CLI fix
> plus the `a0c8744` F1–F6 remediation, both independently reviewed/verified at their own
> SHAs.

## Conclusion

- Independent review and verification at `e6d2f51` are genuine and PASS, but they cover the
  `ATH-AC-62` delta, not directive §11 `AC1`–`AC9` in full.
- The `AC1`–`AC9` completion claim at `e6d2f51` is therefore an overstatement and must not be
  relied on. `ATH-AC-64` stays `COMPLETE` for the delta it actually closed; its recorded
  criteria are corrected here and re-scoped by `ATH-AC-65`.
- The engine forbids appending evidence to a `COMPLETE` task
  (`complete` → `StateError: cannot complete ATH-AC-64 from COMPLETE`; direct transition to
  `COMPLETE` is also refused). This report plus `ATH-AC-65` carry the correction so the
  original row is preserved rather than rewritten.

## Required follow-up

`ATH-AC-65` — obtain genuine full-scope (`AC1`–`AC9`) independent THEMIS review and APOLLO
verification at the PR #81 head by distinct delegated child executions, and record both
against the artifact task. Until then, PR #81's assurance is: full `AC1`–`AC9` at `e631514`,
delta reviews at `a0c8744` and `e6d2f51`.

## Authority

This correction changes no artifact and confers no merge, release, certification, or
deployment authority. OD-10 remains OPEN — NOT ADOPTED; unattended integration stays
disabled.
