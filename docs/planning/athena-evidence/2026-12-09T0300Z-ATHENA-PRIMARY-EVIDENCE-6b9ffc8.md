# ATHENA primary evidence — PR #81 acceptance criteria

- Repository: `anotherhale/intelligent-capability-standard`
- Branch: `feat/athena-persistent-orchestration`
- PR: #81 (open, draft; not merged — OD-10 has not granted merge authority)
- Artifact SHA for every check below: `6b9ffc8cecc5ed1880cf1315f6cd83b7d74d4f33`
- Evidence generated: 2026-12-09T03:00Z–03:10Z (UoW `ATHENA-ICS-20261209T0303Z-5a8ffe`)
- Engine: `tools/athena` (Python 3, stdlib only). State dirs are isolated under `/tmp`; the repo `.athena/` was not mutated by these probes.

This document records mechanical evidence obtained by ATHENA. It is **not** independent
review or verification. THEMIS review and APOLLO verification are recorded separately and
bind to the same SHA.

## Criteria and evidence

| # | Criterion | Command | Result |
|---|---|---|---|
| 1 | Nine Pantheon skills discoverable | `python3 -m athena skills` | `ok=true`, `required=9`, `discovered=9`, `problems=[]` |
| 2 | Dispatch to each skill | `tools/athena/uow.py` `delegate` + `delegation.py` | `run` dispatched a task to `hephaestus-engineering`; delegation ledger records skill, objective, scope, deliverables, acceptance, deadline, evidence |
| 3 | 30-minute schedule | `python3 -m athena schedule --expression '*/30 * * * *' --validate`; `tools/athena/automation.json` | `ok=true`, `next=2026-12-09T03:30:00+00:00`, `every_30_minutes=true`; automation `*/30 * * * *`, `timeout=1800s` |
| 4 | UoW cannot exceed 25 minutes | `tools/athena/config.py` validation; unit tests | `MAX_UOW_MINUTES=25` enforced at construction; over-budget config rejected by tests |
| 5 | Concurrent invocations prevented | `tools/athena/locks.py`; `test_locks.py`; interruption experiment | single `ATHENA.lock`; recovery experiment shows a crashed `HELD` lease is respected until recovery reclaims it |
| 6 | Checkpoint after every invocation | `tools/athena/checkpoint.py`; `uow.finish` | each `run`/`finish` writes a checkpoint + UoW report; run output references the report path |
| 7 | Incomplete task resumes | `tools/athena/recovery.py`; experiment | recovery marks the prior UoW `INTERRUPTED`, preserves the `PARTIALLY_COMPLETE` task, expires the orphaned delegation, then continues |
| 8 | Completed task not repeated | `tools/athena/state.py` selection; experiment | experiment check "completed task is not selected" / "not repeated" both pass |
| 9 | Blocked task reconsidered on change | `tools/athena/recovery.py` | blocked tasks are re-eligible only when a recorded change signal is present (no blind retry) |
| 10 | Child results persisted and reconciled | `tools/athena/delegation.py`; `reconcile` | `reconcile --pr 81` reads repo HEAD, owner decisions, and PR state; delegation results recorded with partial results preserved |
| 11 | Exact artifact SHAs recorded | `tools/athena/uow.py` `record_review`/`record_verification` | review/verify/complete bind to live HEAD; a stale SHA is rejected |
| 12 | Authority boundaries enforced | `python3 -m athena authority-check` | `{"ok": true}` |
| 13 | No PR merge without authorization | `tools/athena/authority.py` | merge refusal enforced; OD-10 is OPEN, so no merge is attempted |
| 14 | Resource exhaustion safe stop | `python3 -m athena run` output `resources` | `free_disk_mb`, `memory_percent`, `workspace_mb`, `warnings`, `blockers` present; exhaustion halts safely |
| 15 | Crash then recovery restores state | `python3 -m athena.experiments.interruption_recovery` | `passed=true`, 10/10 checks passed |

## Additional objective items

| Item | Evidence |
|---|---|
| Single bounded `run` entrypoint with watchdog | `athena run --objective … --budget 60` → `status=COMPLETE`, `budget.expired=false`, `health=OK`; `athena run --budget 1` → `status=RUN_DEADLINE_EXCEEDED`, `expired=true`, severe event `RUN_DEADLINE_EXCEEDED`, never `COMPLETE` |
| GitHub / owner-decision reconciliation | `athena reconcile --pr 81` → repo HEAD `6b9ffc8…`, `owner_decisions.total=10`, open `[OD-01,OD-03,OD-04,OD-05,OD-06,OD-07,OD-08,OD-10]` |
| ARGUS observability | `athena observe --events` → `health=BLOCKED` after the deliberate overrun, `severe_events=["RUN_DEADLINE_EXCEEDED"]`, progress/stagnation/budget signals present |
| Resource checks | `run.resources = {free_disk_mb: 5320, memory_percent: 82, workspace_mb: 1, warnings: [], blockers: []}` |
| Durable state persistence | `init`/`run`/`finish` write `CURRENT.json`, ledgers, `EXECUTION-HISTORY.jsonl`, checkpoints, reports; recovery experiment restores from checkpoint |
| Controlled interruption/recovery experiment | `passed=true`, 10/10 checks (lock acquire, delegate, crash leaves HELD lease, recovery re-acquires, prior UoW INTERRUPTED, partial task preserved, orphan delegation expired, completed task not selected, recovery checkpoint written, completed task not repeated) |

## Baseline

| Check | Command | Result |
|---|---|---|
| Unit tests | `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` | 179 tests OK |
| Interruption/recovery | `PYTHONPATH=tools python3 -m athena.experiments.interruption_recovery` | `passed=true`, 10/10 |

## Independent review and verification

Both ran in independent child conversations against read-only worktrees at
`6b9ffc8` and were recorded through `uow.record_review` / `record_verification`
(the implementer was not the reviewer or verifier):

| Role | Conversation | Verdict | Report |
|---|---|---|---|
| THEMIS | `95fd17be-2e57-4a80-95d7-3943e26d80ca` | PASS — 15/15 criteria + 4 additional; 179 tests; no blockers, 3 Low doc findings | `2026-12-09T0300Z-THEMIS-REVIEW-6b9ffc8.md` |
| APOLLO | `78ad4d88-48d0-45f9-a1dc-ff6351c24677` | VERIFIED — all criteria PASS; 179 tests | `2026-12-09T0300Z-APOLLO-VERIFY-6b9ffc8.md` |

## Tasks completed at this SHA

| Task | Status | Basis |
|---|---|---|
| ATH-AC-05 | COMPLETE | fresh THEMIS review + APOLLO verification bound to `6b9ffc8` |
| ATH-AC-24 | COMPLETE | `run --budget 1` → `RUN_DEADLINE_EXCEEDED`, never `COMPLETE` (APOLLO) |
| ATH-AC-35 | COMPLETE | deferral / no orphan row / `DISPATCH_FAILED` regression tests green at `6b9ffc8` |

`ATH-AC-25` remains BLOCKED on an owner decision about tracked-state policy. No new
evidence or changed condition appeared, so it was not retried.

## Owner decisions

`athena reconcile --pr 81` reports 10 decisions, 8 open: `OD-01, OD-03, OD-04, OD-05,
OD-06, OD-07, OD-08, OD-10`. OD-10 (merge authority) is OPEN — NOT ADOPTED.

## Authority status

OD-10 remains OPEN — not adopted. There is no standing merge authority. PR #81 stays a
draft and is not merged. Passing execution does not create authority.
