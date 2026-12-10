ATHENA REMEDIATION EVIDENCE — THEMIS FINDINGS F2–F7 AT c41a1df
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Subject: ATH-AC-87 — remediation of the MEDIUM/LOW findings from the independent THEMIS review of `c41a1df`
Author: ATHENA (orchestrator). This is an implementation report, not a review and not a verification.
Authority: no merge, release, certification or deployment authority is created or implied. OD-10 remains OPEN — NOT ADOPTED.
Artifact SHA (remediated/reviewed): e6199f9abdf7c5acca9dcedc7c483c1ecdf5ee51
Evidence base commit: 64797463e39317626dd9cb4fbe3979d58ece62ef
Source review: independent THEMIS review of `c41a1df` — `docs/planning/athena-evidence/2026-12-10T0643Z-THEMIS-REVIEW-c41a1df.md`
Source verification: independent APOLLO verification of `c41a1df` — `docs/planning/athena-evidence/2026-12-10T0643Z-APOLLO-VERIFY-c41a1df.md`

## Findings addressed

| # | Severity | Finding | Remediation |
|---|----------|---------|-------------|
| F2 | MEDIUM | `RecoveryService.brief()` read the caller's own freshly-persisted `RUNNING` `CURRENT.json` as a prior interruption and wrote "Interrupted: True" into `plans/ACTIVE-UOW.md`. | `brief(execution_id, recovery=None)` detects `current.execution_id == execution_id` and takes `previous_status`/`interrupted` from the authoritative `recovery` result instead. `cmd_begin` passes `result.recovery`. Regression tests cover both the service and the `UnitOfWork` path. |
| F3 | MEDIUM | The evidence-convention check validated only the evidence-base commit, never the artifact SHA, and accepted an artifact equal to the evidence base despite claiming "two distinct commits". | `check_record` now validates the artifact SHA with `git cat-file -e` and rejects an artifact identical to the evidence base. Negative controls added for both cases. |
| F4 | LOW | The guide status header was stale (263 tests, ATH-AC-84) while the artifact had 272 tests and ATH-AC-87. | `docs/planning/ATHENA-ORCHESTRATION.md:3` now states 272 tests and the assurance state at `c41a1df`. |
| F5 | LOW | `DecisionRecord.from_dict` accepted persisted `confers_integration_authority` / `merge_authority_granted` values, so tampered state could surface `true` in `zeus list --verbose`. | `from_dict` forces both flags to `False` on load; persisted state cannot carry an authority claim. |
| F6 | LOW | Prior-cycle verdicts for `cc15781` and `4f3cfe9` were not inspectable from the tree. | The `4f3cfe9`, `cc15781` and `c41a1df` THEMIS/APOLLO reports are committed under `docs/planning/athena-evidence/`. |
| F7 | LOW | The "real dispatch probe" wording overstated what the probe proves. | `RunController.dispatch_probe` docstring now describes dispatch-contract readiness, not invocation. |

F1 (HIGH) is an assurance-gate gap, not a code defect: it requires independent APOLLO verification and a THEMIS review bound to the exact artifact SHA. That work is dispatched separately as ATH-AC-88 and recorded in `docs/planning/athena-evidence/` for `e6199f9`.

## Changes made at e6199f9

- `tools/athena/recovery.py`, `tools/athena/cli.py` — F2 self-window handling.
- `tools/athena/tests/test_recovery.py` — F2 regression tests.
- `tools/athena/tests/test_evidence_convention.py` — F3 artifact-SHA and distinctness checks with negative controls.
- `tools/athena/adjudication.py` — F5 authority-flag normalisation on load.
- `tools/athena/run.py` — F7 docstring accuracy.
- `docs/planning/ATHENA-ORCHESTRATION.md` — F4 status header.
- `docs/planning/athena-evidence/` — F6 prior-cycle reports.

## Checks actually run by ATHENA at e6199f9

| Command | Observed result |
|---|---|
| `git rev-parse HEAD` | `e6199f9abdf7c5acca9dcedc7c483c1ecdf5ee51` |
| `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` | `Ran 272 tests in 1.833s — OK` |
| `PYTHONPATH=tools python3 -m athena skills` | `ok: true`, 9 required skills, `problems: []`, `adjudication: ["zeus-adjudication"]`, 10 discovered |
| `PYTHONPATH=tools python3 -m athena experiment` | `passed: true`, 13/13 checks |
| `PYTHONPATH=tools python3 -m athena authority-check --merge` | refused: `merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED` (exit 2) |
| `PYTHONPATH=tools python3 -m athena authority-check --zeus-action merge` | refused: technical adjudication is not integration authority (exit 2) |
| `PYTHONPATH=tools python3 -m athena run --objective "watchdog probe" --budget 1` | `status: RUN_DEADLINE_EXCEEDED`, `budget.expired: true` |
| `PYTHONPATH=tools python3 -m athena observe` | keys include `budget`, `health`, `progress`, `resources`, `stagnation` |

## THEMIS findings on this record

THEMIS LOW-2 asked for exactly this record. LOW-1 (status line omitted F6) is fixed in the same commit. LOW-4 (abbreviated SHAs in file names) is documented, not enforced. LOW-3 (`recover --execution-id <crashed-id>` under-reporting) stays open as a documented edge case: the `begin` and default `recover` paths are correct.

## Authority and assurance status

- Owner decisions: OD-10 remains OPEN — NOT ADOPTED; no standing merge authority exists.
- ZEUS: no new adjudication was required for this bounded remediation; the applicable decision remains `ZEUS-20261210T0308Z-ccb2b2` (evidence-record convention).
- THEMIS review of `e6199f9`: APPROVE_WITH_NOTES - F2-F7 confirmed remediated, no CRITICAL/HIGH/MEDIUM (`docs/planning/athena-evidence/2026-12-10T0732Z-THEMIS-REVIEW-e6199f9.md`).
- APOLLO verification of `e6199f9`: PASS - AC1-AC9 and the four supporting requirements reproduced (`docs/planning/athena-evidence/2026-12-10T0732Z-APOLLO-VERIFY-e6199f9.md`).
- Integration authority: none. A verified implementation is not an authorized integration.

This record applies only to `e6199f9abdf7c5acca9dcedc7c483c1ecdf5ee51`; any change to that artifact invalidates it.
