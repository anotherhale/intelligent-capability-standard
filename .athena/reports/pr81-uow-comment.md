This comment was written by an AI agent (OpenHands) on behalf of the repository owner.

ATHENA UoW `ATHENA-ICS-20261210T1103Z-4d1687` — checkpoint at `59e8293`. Draft PR, not merged. OD-10 remains OPEN; no merge authority is claimed.

## What changed

- `tools/athena/evidence.py` and `docs/planning/ATHENA-ORCHESTRATION.md`: an `-ATHENA-ASSURANCE-` transcript is exempt from the distinct-commit rule. Every verdict in such a record binds to one SHA, so the record has no second tree to name, and demanding one forced it to invent a commit. Every other covered record still requires two distinct commits. Negative controls pin both the rejection and the exemption. This clears the red evidence-convention gate at the PR head.
- `tools/athena/tests/test_state.py`: moved the misplaced `__main__` guard to the end of the file, where it no longer hides `VerdictVocabularyTests` from direct execution, and pinned that `VERIFIED_WITH_GAPS` stays out of `PASS_VERDICTS`.
- `docs/planning/athena-evidence/2026-12-10T1107Z-ZEUS-DECISION-ATH-AC-101-73f7d9.md`: the ZEUS decision record for the gap-bearing verdict question.

## ZEUS disposition

`ZEUS-20261210T1105Z-73f7d9` — `CONDITIONAL`, option A: `VERIFIED_WITH_GAPS` stays non-passing.

A review verdict and a verification verdict are not interchangeable. `APPROVE_WITH_NOTES` is a reviewer saying nothing blocks the artefact. `VERIFIED_WITH_GAPS` is APOLLO saying acceptance criteria were not demonstrated. Admitting it to `PASS_VERDICTS` would let a disclosed gap count as a pass and skip remediation. Option C, a structured per-criterion gap model, is recorded as follow-up rather than half-implemented. No normative ICS change and no merge authority are involved.

## Checks actually run

`python3 -m unittest discover -s tools/athena/tests -t .` → 299 tests, OK, at `59e8293`.

## Assurance status

THEMIS and APOLLO were not run against `59e8293` in this unit of work. The prior evidence, `APPROVE_WITH_NOTES` and `VERIFIED_WITH_GAPS` at `17e736e`, is superseded. The engine refused to record it against the live head, which is the intended fail-closed behaviour. `ATH-AC-85` stays `IN_PROGRESS` and needs a fresh review and verification at `59e8293`.

## Durable state

Checkpoint `.athena/checkpoints/2026-12-10/UOW-ATHENA-ICS-20261210T1103Z-4d1687.md`, mirrored to the `athena/state` branch.
