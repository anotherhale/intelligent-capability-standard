# Assurance evidence — THEMIS review and APOLLO verification of PR #81 @ 59e8293

Repository: anotherhale/intelligent-capability-standard
Branch: feat/athena-persistent-orchestration (PR #81, draft)
Artifact SHA (remediated/reviewed): 59e82932b0e39a2d0b78aaf756268d2071e76651
Evidence base commit: 59e82932b0e39a2d0b78aaf756268d2071e76651
Recording authority: ATHENA orchestration only. This record is a transcription of two
independent child executions; it is not itself a review or a verification, and it
confers no merge, release, certification, deployment, or integration authority.

> One tree, by construction: both child executions ran against a checkout at
> `59e8293`, so the reviewed artifact and the evidence base are the same commit. A
> transcript of verdicts bound to one SHA has no second tree, and
> `test_evidence_convention.py` permits the shared commit only for
> `-ATHENA-ASSURANCE-` transcripts.

## Independent child executions

| Role | Skill | Child execution id | Verdict |
|---|---|---|---|
| THEMIS | themis-independent-pr-review | `agent-canvas:edd77185-3f28-44f7-a8b3-92d7f54f6069` | **APPROVE_WITH_NOTES** |
| APOLLO | apollo-verification | `agent-canvas:0b2d62d1-e06f-429d-8f5a-bb6bc33efb66` | **VERIFIED_WITH_GAPS** |

Both verdicts are bound to the exact artifact SHA `59e8293`. Independence basis is a
distinct delegated child identity plus overlapping evidence; every record carries
`attestation: ledger-only` and `process_independence_verified: false`. This is a
ledger-level guarantee, not a process-level attestation.

## APOLLO verification (VERIFIED_WITH_GAPS) — AC1..AC9

APOLLO independently exercised the `tools/athena` engine at `59e8293` (299 tests OK) and
recorded every directive acceptance criterion as PASS:

- AC1 all nine Pantheon skills dispatchable; AC2 bounded `run` entrypoint + watchdog;
- AC3 GitHub/owner-decision reconciliation; AC4 ZEUS adjudication integrated;
- AC5 ARGUS observability; AC6 resource checks; AC7 durable state;
- AC8 interruption/recovery experiment (13/13); AC9 no silent authority creation.

The verdict is `VERIFIED_WITH_GAPS`, not `VERIFIED`, because of process gaps that cannot
be closed in this environment:

- **G1** — independence is ledger-only (cannot prove separate OS processes).
- **G2** — no committed assurance record was bound to the reviewed head at review time.
- **G3** — planning-doc status line carried a stale test count.
- **G4** — GitHub-side PR metadata not independently re-read by the child.

## THEMIS review (APPROVE_WITH_NOTES) — findings

THEMIS read-only reviewed the engine at `59e8293`. No blocking defect; material findings:

- **M1 (MEDIUM)** — `PASS_VERDICTS` accepts `APPROVED` but not the THEMIS skill's
  canonical `APPROVE`, so a real THEMIS approval would be inverted. Tracked: ATH-AC-103.
- **M2 (MEDIUM)** — exact-SHA binding silently degrades to a no-op outside a git
  checkout (`is_git=False`), weakening fail-closed evidence. Tracked: ATH-AC-104.
- **M3 (LOW)** — the "a worker cannot approve its own work" guarantee is identity-blind;
  it fails closed only incidentally. Tracked: ATH-AC-105.
- **L1/L2 (LOW)** — adjudication scope check covers only `actions`; requester/adjudicator
  separation is optional. Tracked: ATH-AC-106.
- **L3 (LOW)** — stale planning-doc test count; closed in this cycle (doc updated to 299).
- **L4 (LOW)** — evidence-convention exemption keyed on filename; no action required now.

## Disposition (ZEUS Option A, decision ZEUS-20261210T1105Z-73f7d9)

- `VERIFIED_WITH_GAPS` stays OUT of `PASS_VERDICTS`; a gap-bearing verification does not
  complete a task. ATH-AC-85 therefore returns to `IN_PROGRESS` with the gaps recorded as
  tracked tasks (ATH-AC-103..106) and requires a fresh `VERIFIED` to close.
- ATH-AC-101 carries a passing THEMIS review at `59e8293` and awaits independent APOLLO
  verification.
- The evidence-convention gate is green at `59e8293`; this transcript plus the L3 doc fix
  address G2/G3 at the resulting head.
- No merge, release, certification, or deployment authority is created. OD-10 remains
  OPEN; unattended integration stays disabled.

## Commands actually run (this recording)

```
python3 -m athena delegation-result ... --result SUCCEEDED   # THEMIS, APOLLO, THEMIS
python3 -m athena review --task-id ATH-AC-85  --verdict APPROVE_WITH_NOTES --sha 59e8293
python3 -m athena review --task-id ATH-AC-101 --verdict APPROVE_WITH_NOTES --sha 59e8293
python3 -m athena verify --task-id ATH-AC-85  --verdict VERIFIED_WITH_GAPS --sha 59e8293
python3 -m athena task add ATH-AC-103..106
python3 -m unittest discover -s tools/athena/tests -t .
```
