# ATHENA Persistent Orchestration

Status: implementation complete at code/test level (208 tests). Independent THEMIS review (APPROVE) and APOLLO verification (PASS) were recorded from distinct delegated children at `8b564f8`; the ATH-AC-48 fix was independently reviewed (THEMIS APPROVE) and verified (APOLLO PASS) at `fea32ee` (evidence: `docs/planning/athena-evidence/2026-12-09T1116Z-THEMIS-REVIEW-fea32ee.md` and `docs/planning/athena-evidence/2026-12-09T1116Z-APOLLO-VERIFY-fea32ee.md`), and the ATH-AC-49 residual-findings change was reviewed and verified at `9226c00` (durable ledger). Each review and verification is bound to the exact artifact SHA. No certification is claimed and unattended integration (merge/release/deploy) stays disabled: OD-10 is OPEN, so the engine holds no merge authority. Orchestration scheduling may run; it never merges or releases.

This document is informative. It describes how the `tools/athena` engine operates. It does not create, widen, or reinterpret ICS normative requirements or IEC constitutional authority.

## Purpose

ATHENA is one persistent, governed engineering operation composed of bounded, recoverable units of work (UoW). Each scheduled invocation continues an objective; it does not start an unrelated session.

The engine lives in `tools/athena` and is invoked by the OpenHands automation. The scheduler does not depend on an agent staying alive between invocations: every invocation begins with recovery and ends with a durable checkpoint.

## Invocation

| Parameter | Value |
|---|---|
| Schedule | `*/30 * * * *` (every 30 minutes) |
| Automation run budget | 1800 s per invocation |
| Maximum UoW | 1500 s (25 min), enforced by config validation |
| Target UoW | 1200 s (20 min) |
| Checkpoint reserve | 300 s (5 min), validated to stay within 180-300 s |
| Execution lock lease | 1800 s with 60 s stale grace |
| Concurrent ATHENA instances | 1 |
| Overlapping execution | refused; the skipped invocation is recorded |

The automation budget exceeds the UoW deadline so the engine can always checkpoint and exit before the harness reclaims the run. The UoW itself is capped at 1500 s; the remaining budget is headroom for recovery, report writing and lock release. Any work that does not fit is carried forward as `PARTIALLY_COMPLETE`.

### Command form

`--repo` and `--state-dir` are global options and must come **before** the subcommand:

```
python3 -m athena --state-dir /tmp/athena-state run --objective "…" --budget 60
```

Placing them after the subcommand (`run --objective … --state-dir …`) fails with
`unrecognized arguments` and exit code 2. `run` exits 0 only for
`COMPLETE`/`DEFERRED`/`BLOCKED`/`AWAITING_REVIEW`; a run with no eligible work reports
`IDLE` and exits 1 by design.

## Lifecycle phases

Phase windows are fractions of `max_uow_seconds`, which map to the required wall-clock windows for a 25-minute UoW.

| Phase | Window (1500 s UoW) | Required work |
|---|---|---|
| `RECOVERY` | 0-180 s | acquire lock, initialize observability, load checkpoint, reconcile against live repository state |
| `PLANNING` | 180-300 s | eligible work, dependencies, blockers, priority, bounded plan |
| `EXECUTION` | 300-1080 s | delegate to Pantheon skills under child deadlines |
| `EVALUATION` | 1080-1260 s | reconcile results, review and verify against the exact artifact SHA |
| `CHECKPOINT` | 1260-1500 s | persist work, partial state, blockers, SHAs, next action, release lock |

Checkpointing is never traded for another implementation step. `finish` writes the checkpoint even when the UoW produced no completed task.

## Durable state

```text
.athena/
├── state/
│   ├── CURRENT.json
│   ├── TASK-LEDGER.json
│   ├── EXECUTION-HISTORY.jsonl
│   └── DELEGATION-LEDGER.json
├── checkpoints/YYYY-MM-DD/UOW-<execution-id>.md
├── plans/ACTIVE-UOW.md
├── reports/YYYY-MM-DD/
└── locks/ATHENA.lock
```

The state root is configurable, so a runtime with its own durable state mechanism can relocate it without changing engine semantics. `.athena/` is runtime state and is not tracked on the feature branch. Its canonical durable home is the `athena/state` branch or an exported bundle, and `.gitignore` excludes it. `tools/athena/tests/test_repo.py::RuntimeStateIsNotTrackedTests` asserts that no `.athena/` path is tracked (THEMIS B2 remediation).

`locks/ATHENA.lock` is a `flock` target, not just a marker file. Stale-lock recovery copies the expired lease metadata into `locks/stale/` and leaves the lock path in place: unlinking or replacing it would let the next invocation lock a fresh inode while the previous holder still owns the old one, which is the overlap the lock exists to prevent. A stale lease is therefore reclaimed only through the file lock itself, never by removing the path.

Task statuses: `DISCOVERED`, `READY`, `IN_PROGRESS`, `DELEGATED`, `PARTIALLY_COMPLETE`, `BLOCKED`, `AWAITING_REVIEW`, `AWAITING_VERIFICATION`, `COMPLETE`, `CANCELLED`.

## Recovery semantics

A checkpoint is a recovery hint, not a source of truth. Every invocation:

1. Loads the latest checkpoint and `CURRENT.json`.
2. Inspects the actual repository branch and HEAD SHA.
3. Compares the recorded artifact SHA with the live artifact; a changed SHA invalidates prior review and verification evidence for that task.
4. Re-checks blockers for changed conditions, so a blocked task is not retried without new evidence.
5. Resumes from the last verified state, or selects a different eligible task and preserves the interrupted one.

Selection priority: resume interrupted eligible work, clear blockers for higher-priority work, continue approved work, take newly eligible work, then prepare research or decision briefs where implementation is blocked.

## Delegation

Each delegation records: assigned skill, objective, scope, inputs and dependencies, deliverables, acceptance criteria, deadline, required evidence and reporting format. A child deadline is always earlier than the parent UoW deadline.

Rules the engine enforces:

- A worker cannot approve its own work; review and verification are separate delegations bound to the artifact SHA.
- Partial results are recorded even when a child fails, and one failed child does not discard another child's completed work.
- Workers are capped by `max_concurrent_workers` (default 3, hard cap 4) and no new worker starts inside the checkpoint reserve.

## Authority boundaries

- Constitutional authority stays outside autonomous execution. `authority.py` refuses writes to constitutional markers and to protected governance paths (`.agents/skills/`, `.github/`, `CODEOWNERS`, `docs/adr/`, `AGENTS.md`, `.athena/config.json`, `.athena/authority.json`) without an attributable owner authorization.
- OD-10 remains open and not adopted. The engine holds no standing merge authority, merges nothing, grants itself no integration permission and does not alter branch protection.
- Claim classes are kept separate: recommendation, research finding, implementation proposal, owner decision, verified implementation, authorized integration.
- A successful run creates no new authority.

## Resource guards

Thresholds are configuration, not machine assumptions: free disk (`min_free_disk_mb`), workspace size (`max_workspace_mb`), memory percent (`max_memory_percent`), active children (`max_active_children`). Exceeding a threshold stops new workers and persists a resource blocker so the next invocation resumes safely.

Cleanup never removes uncommitted work, evidence, or checkpoints.

## Usage

```bash
python3 -m athena init --write-config      # create durable state directories
python3 -m athena skills                   # discover and validate Pantheon skills
python3 -m athena schedule --validate      # validate the cron expression
python3 -m athena begin --slot 2026-12-07T23:45Z
python3 -m athena recover --markdown       # recovery brief for this invocation
python3 -m athena status
python3 -m athena finish --reason "UoW complete" --next-action "review PR #81"
```

`begin` acquires the lock or records a deferred invocation; `finish` writes the checkpoint, appends to `EXECUTION-HISTORY.jsonl`, releases the lock and renders the UoW report.

## Tests

```bash
python3 -m unittest discover -s tools/athena/tests -t tools
```

## Acceptance criteria and evidence

| # | Criterion | Evidence |
|---|---|---|
| 1 | Nine Pantheon skills discoverable | `skills.py`, `test_skills.py` |
| 2 | ATHENA can dispatch to each skill | `uow.py` delegation, `run.py:dispatch_probe` (validates all nine), `test_uow.py`, `test_delegation.py`, `test_run.py::test_dispatch_probe_covers_all_nine_skills` |
| 3 | 30-minute schedule configured | `scheduler.py`, `test_scheduler.py`; live automation `*/30 * * * *`, timeout 1800 s (see `tools/athena/automation.json`) |
| 4 | UoW cannot exceed 25 minutes | `config.py` validation and `harness_budget_seconds`, `run.py` watchdog default, `test_config.py`, `test_run.py::test_default_watchdog_budget_is_the_harness_budget` |
| 5 | Concurrent invocations prevented | `locks.py`, `test_locks.py` |
| 6 | Checkpoint after every invocation | `checkpoint.py`, `uow.finish`, `test_cli.py` |
| 7 | Incomplete task resumes | `recovery.py`, `test_recovery.py` |
| 8 | Completed task not repeated | `state.py` selection, `test_state.py` |
| 9 | Blocked task reconsidered on change | `state.py:TaskLedger.reconsider_blocked`, `test_state.py` |
| 10 | Child results persisted and reconciled | `delegation.py`, `test_delegation.py` |
| 11 | Exact artifact SHAs recorded | `uow.py` review/verification binding |
| 12 | Authority boundaries enforced | `authority.py`, `test_authority.py` |
| 13 | No PR merge without authorization | `authority.py` merge refusal, `test_authority.py` |
| 14 | Resource exhaustion safe stop | `resources.py`, `test_uow.py::test_resource_exhaustion_blocks_and_checkpoints` |
| 15 | Crash then recovery restores state | `experiments/interruption_recovery.py`, `test_run.py::test_interruption_recovery_experiment_passes` |
| 16 | Recovery records review/verification through a distinct delegated child | `experiments/interruption_recovery.py`, `uow.py` independence gate, `test_run.py::test_interruption_recovery_uses_distinct_child_evidence`, `test_uow.py` distinct-child gate regressions |
| 17 | Invalid budget is rejected with a structured error | `run.py` `ConfigError`, `test_cli.py::test_run_rejects_non_positive_budget_with_structured_error`, `test_run.py::test_budget_overrun_never_reports_complete` |
| 18 | A run that dispatches no work never reports a productive status | `run.py` (`IDLE` / `AWAITING_REVIEW` / `DISPATCH_FAILED` / `RUN_DEADLINE_EXCEEDED`), `test_run.py::test_run_with_no_eligible_work_reports_idle_not_complete`, `test_run.py::test_review_only_ledger_defers_instead_of_redelegating`, `test_run.py::test_deadline_skipped_dispatch_never_reports_complete` |
| 19 | A review or verification delegation attaches to a started task without relabelling its frozen author | `delegation.py` (`ASSURANCE_SKILLS`), `test_delegation.py::test_assurance_delegation_on_awaiting_review_task_keeps_author_and_status`, `test_delegation.py::test_assurance_delegation_on_started_task_does_not_trip_frozen_author` |

The rows above are test-level evidence that the engine behaves as described. They are not certification. Independent review and verification exist from distinct delegated children at `8b564f8` (THEMIS APPROVE, APOLLO PASS); the ATH-AC-48 fix (row 19) was independently reviewed (THEMIS APPROVE) and verified (APOLLO PASS) at `fea32ee`, and the ATH-AC-49 residual-findings change was reviewed and verified at `9226c00`. Each verdict is bound to its exact artifact SHA in the durable ledger; a changed SHA invalidates it. Unattended integration stays disabled under OD-10.
