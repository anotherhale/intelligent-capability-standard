# ATHENA Persistent Orchestration

Status: implementation complete at code/test level (run `python3 -m unittest discover -s tools/athena/tests -t tools` for the current count), with an **open assurance gate**: the independent THEMIS review of `c41a1df` returned **REQUEST_CHANGES** (F1 HIGH: no in-tree assurance evidence at that SHA; F2/F3 MEDIUM; F4/F5/F6/F7 LOW) and the paired APOLLO verification returned **NOT_VERIFIED** (the AC9 gap only). F2, F3, F4, F5, F6 and F7 are remediated by ATH-AC-87 at `e6199f9`. Assurance cycle 4 then returned independent THEMIS APPROVE_WITH_NOTES and APOLLO PASS, both bound to `e6199f9` (`docs/planning/athena-evidence/2026-12-10T0732Z-THEMIS-REVIEW-e6199f9.md`, `...-APOLLO-VERIFY-e6199f9.md`). Committing that evidence moves the head, so the standing gate requires fresh assurance at the new head; no approval is claimed here and no integration authority is created. Independent THEMIS review (APPROVE) and APOLLO verification (PASS) were recorded from distinct delegated children at `8b564f8`; the ATH-AC-48 fix was independently reviewed (THEMIS APPROVE) and verified (APOLLO PASS) at `fea32ee` (evidence: `docs/planning/athena-evidence/2026-12-09T1116Z-THEMIS-REVIEW-fea32ee.md` and `docs/planning/athena-evidence/2026-12-09T1116Z-APOLLO-VERIFY-fea32ee.md`), and the ATH-AC-49 residual-findings change was reviewed and verified at `9226c00` (durable ledger). Each review and verification is bound to the exact artifact SHA; a changed SHA invalidates it. Independence is a ledger-level guarantee: a distinct delegated child identity plus overlapping evidence. It is not a process-level attestation, and every review and verification record carries `independence_basis`, `attestation: ledger-only` and `process_independence_verified: false` (ZEUS-20261209T2131Z-db3023). No certification is claimed and unattended integration (merge/release/deploy) stays disabled: this engine holds no merge capability and performs no integration (owner decision brief: `docs/planning/athena-evidence/2026-12-09T2050Z-OWNER-DECISION-BRIEF-OD10.md`). Orchestration scheduling may run; it never merges or releases. Assurance cycle 5 recorded independent THEMIS APPROVE_WITH_NOTES and APOLLO PASS bound to `d552091` (`docs/planning/athena-evidence/2026-12-10T0810Z-THEMIS-REVIEW-d552091.md`, `...-APOLLO-VERIFY-d552091.md`). That cycle exposed a gate defect: `PASS_VERDICTS` omitted `APPROVE_WITH_NOTES`, the THEMIS canonical verdict for "no blocking findings, caveats recorded", so an approved-with-notes artifact could never be verified. `PASS_VERDICTS` now accepts it (with `REQUEST_CHANGES`/`REJECT`/`BLOCKED`/`NOT_VERIFIED` still rejected) and the review/verify/complete gate runs end to end. Assurance cycle 6 then fixed the remaining half of that defect: the `record_review` and `record_verification` transitions still compared against literal verdict tuples rather than `PASS_VERDICTS`, so an APPROVE_WITH_NOTES review could not reach verification; both transitions now use `PASS_VERDICTS`, with regression tests. Cycle 6 returned independent THEMIS APPROVE_WITH_NOTES and APOLLO VERIFIED, both bound to `dc953bd` (`docs/planning/athena-evidence/2026-12-10T0842Z-THEMIS-REVIEW-dc953bd.md`, `...-APOLLO-VERIFY-dc953bd.md`). ATH-AC-89 implements `ZEUS-20261210T0843Z-6cb22f`: `publish` and `tag` join `PROHIBITED_ACTIONS` because they are release-adjacent, while bounded `push` to a non-protected PR/feature branch stays permitted as execution rather than authorization; regression tests cover all three. A fresh assurance cycle 7 bound to the resulting head is required before ATH-AC-89 is complete. ATH-AC-92, ATH-AC-93 and ATH-AC-94 then closed the cycle-7 findings: `authority-check` accumulates every probe violation instead of keeping only the last, `DelegationContract` validates `artifact_sha` as 40 lowercase hex before a brief is built, and `force-push` joins `PROHIBITED_ACTIONS` under `ZEUS-20261210T0933Z-a9029c` while bounded non-protected `push` stays permitted. A fresh assurance cycle bound to the resulting head is required before those tasks are complete.

This document is informative. It describes how the `tools/athena` engine operates. It does not create, widen, or reinterpret ICS normative requirements or IEC constitutional authority.

## Full-scope assurance at `e6d2f51` (historical)

A full-scope review and verification against directive criteria AC1–AC9 was performed by distinct delegated children at `e6d2f51845f5e71cfb1c37b95f72234b2fb1f166`:

- THEMIS verdict **REQUEST_CHANGES** — AC1–AC5 and AC7–AC9 PASS; AC6 (independent assurance bound to the exact SHA) FAIL, with finding B1: no in-repo record of an exact-SHA full-scope assurance; N1: independence is ledger-only; N2: this document overstated the test count.
- APOLLO verdict **PASS** — 247 tests, 13/13 experiment checks, documented environmental gaps.

Evidence: `docs/planning/athena-evidence/2026-12-10T0138Z-THEMIS-REVIEW-e6d2f51.md` and `docs/planning/athena-evidence/2026-12-10T0138Z-APOLLO-VERIFY-e6d2f51.md`. Both are committed here to close B1; N2 is corrected in the status line above; N1 is an accepted, documented limitation (ZEUS-20261209T2131Z-db3023). Because the verdict was REQUEST_CHANGES, the engine returned the task to `IN_PROGRESS` and refused to record verification, which is the intended gate ordering. These records do not satisfy AC6 for this revision: a fresh independent review and verification must be bound to the SHA that contains them, and no such verdict is claimed here. No integration authority follows from any of this.

## Latest assurance at `7534197` — REJECT / NOT_VERIFIED, remediation applied

At `7534197061e26aaf1eff54fdbadfa944aaec342c` the independent review and verification converged on a single HIGH finding:

- THEMIS verdict **REJECT** — `delegation-result --sha` accepted the value at the CLI and persisted it only on the task row, never on the delegation row, and accepted non-40-hex input. Two MEDIUM findings: `UOW_FINISHED` history omitted evidence, and a second unannotated `14/14` experiment count contradicted the 13-check experiment.
- APOLLO verdict **NOT_VERIFIED** — the ATH-AC-72 acceptance criterion was unmet, so AC1 could not be verified.

Evidence: `docs/planning/athena-evidence/2026-12-10T0420Z-THEMIS-REVIEW-7534197.md` and `docs/planning/athena-evidence/2026-12-10T0420Z-APOLLO-VERIFY-7534197.md`.

Remediation, tracked as ATH-AC-77/78/79:

- **ATH-AC-77** — `DelegationService.record_result` now forwards `artifact_sha` to the delegation ledger and validates it there, so attribution survives the CLI → service → ledger path and malformed SHAs are rejected before any write (`validate_artifact_sha` is the single validator).
- **ATH-AC-78** — the `UOW_FINISHED` history record carries the rendered evidence list alongside the checkpoint and report.
- **ATH-AC-79** — the `14/14` counts in the `e6d2f51` APOLLO record are corrected to `13/13` with an errata block that preserves the original claim.

ATHENA evidence for this remediation is `docs/planning/athena-evidence/2026-12-10T0445Z-ATHENA-REMEDIATION-ATH-AC-77-78-79.md`. It records only what ATHENA ran; it is not a review and not a verification. The gate stays open until an independent review and an independent verification are bound to the head that contains the remediation.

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

`run` is the only entrypoint that performs work. One invocation is one bounded UoW: it
recovers, plans, dispatches, evaluates and checkpoints under a single watchdog. `--budget`
is clamped to `harness_budget_seconds` (1800 s: a 1500 s UoW cap plus a 300 s checkpoint
reserve), so an explicit larger budget cannot disable the watchdog; no new worker starts inside the
checkpoint reserve; and an expired deadline stops further dispatch and exits as
`RUN_DEADLINE_EXCEEDED` with a checkpoint rather than a completion
(`test_run.py::test_default_watchdog_budget_is_the_harness_budget`,
`test_run.py::test_run_emits_deadline_signal_when_the_watchdog_expires`,
`test_run.py::test_budget_overrun_never_reports_complete`).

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

## Evidence records

Assurance and remediation records committed under `docs/planning/athena-evidence/` follow one
convention (`ZEUS-20261210T0308Z-ccb2b2`):

- The file name contains the reviewed 40-character SHA, and the body restates it.
- Every ATHENA-authored record carries two explicit header lines:
  - `Artifact SHA (remediated/reviewed): <40-character SHA>` — the artifact the record is about.
  - `Evidence base commit: <40-character SHA>` — the commit whose tree the record's tests and
    probes actually ran on.
  The two facts are kept separate because a record may be committed together with, or after,
  the artifact it describes; one field cannot honestly state both, and an auditor who trusts
  a single field can run the suite at the wrong commit. The evidence base must be a commit
  present in the repository history. One narrow exception: an `-ATHENA-ASSURANCE-` record
  transcribes independent verdicts that are all bound to one SHA, so it has no second tree
  and may name the same commit in both fields. Every other covered record must name two
  distinct commits.
- A record that supersedes another keeps the original claim visible in an errata block rather
  than rewriting it.
- A changed SHA invalidates the evidence bound to the previous SHA; the record states that a
  fresh review and verification are required at the new head.

`tools/athena/tests/test_evidence_convention.py` mechanically enforces both headers on the
records it covers and verifies with `git cat-file -e` that the evidence base is a real
commit, so the convention is checked rather than merely documented.

## Authority boundaries

- Constitutional authority stays outside autonomous execution. `authority.py` refuses writes to constitutional markers and to protected governance paths (`.agents/skills/`, `.github/`, `CODEOWNERS`, `docs/adr/`, `AGENTS.md`, `.athena/config.json`, `.athena/authority.json`) without an attributable owner authorization.
- This engine holds no merge capability: it merges nothing, grants itself no integration permission and does not alter branch protection. Integration authority is governed by the owner-decision register (OD-10 / D-023 and OD-11 / D-024, Class C excluded) and is not exercised by this code.
- Claim classes are kept separate: recommendation, research finding, implementation proposal, owner decision, verified implementation, authorized integration.
- A successful run creates no new authority.

## ZEUS adjudication

ZEUS adjudicates bounded technical questions; it does not schedule work or mutate ATHENA state. `adjudication.py` owns the append-only record of each request and disposition in `.athena/state/ZEUS-DECISIONS.jsonl` (owner briefs in `.athena/decisions/briefs/`), and `uow.py` wires it into the lifecycle.

Rules the engine enforces:

- A request requires a question, at least one option, evidence, a requester execution id, and a discoverable `zeus-adjudication` skill; without the skill the request fails closed.
- Dispositions are explicit: `DECIDE`, `CONDITIONAL`, `REVISE`, `REJECT`, `DEFER`, `BLOCK`, `OWNER_DECISION_REQUIRED`. `DECIDE` and `CONDITIONAL` permit work; `REVISE`, `REJECT`, `DEFER`, `BLOCK` and `OWNER_DECISION_REQUIRED` stop it (`adjudication.py` `PROCEEDING_DISPOSITIONS` / `STOPPING_DISPOSITIONS`).
- A proceeding disposition needs a chosen option, a rationale, and cited evidence. The requester cannot adjudicate its own request.
- `authority_class: owner` requests can only resolve to `OWNER_DECISION_REQUIRED`; the engine writes an owner decision brief to `.athena/decisions/briefs/` and records the escalation. ZEUS cannot convert its recommendation into an owner decision.
- Every record carries `confers_integration_authority: false` and `merge_authority_granted: false`. Any request to authorize merge, release, certification, deployment, or protected-governance change is rejected as out of scope.
- An open or stopping decision holds its task everywhere work can start. `select_task`/`TaskLedger.select_next` skip tasks with a `PENDING` or decided stopping disposition; `adopt_task`, `delegate`, `record_review`, `record_verification` and `complete_task` refuse them with the decision id and disposition; the CLI `task select` routes through the same held-aware selection; and checkpoint, report and recovery `next_task` exclude held work. A held task therefore cannot accumulate assurance evidence, and a disposition that stops work releases nothing. A run with nothing else eligible reports `ADJUDICATION_BLOCKED` with the actual disposition (`PENDING` or the stopping disposition) instead of `IDLE`, while other eligible tasks still run. Recording a proceeding disposition releases the task (`test_adjudication.py::PendingAdjudicationGatesWorkTests`, `test_adjudication.py::DecidedStoppingDispositionGatesWorkTests`).
- THEMIS and APOLLO keep their independent gates. A ZEUS disposition can direct remediation but cannot waive review or verification, and their verdicts are not subordinate to it.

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
python3 -m athena zeus request --question "..." --options a,b --evidence ADR-0001
python3 -m athena zeus decide <decision-id> --disposition DECIDE --adjudicator ZEUS-ADJ-1 \
  --option a --rationale "..." --evidence ADR-0001
python3 -m athena zeus escalate <decision-id> --adjudicator ZEUS-ADJ-1 \
  --rationale "owner-reserved" --recommendation "await owner authorization"
python3 -m athena zeus list [decision-id]   # summary + per-decision rows (--verbose for full records)
python3 -m athena authority-check --zeus-action merge   # exits 2: outside delegated authority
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
| 11 | Exact artifact SHAs recorded | `uow.py` review/verification binding refuses completion unless a passing THEMIS review and a passing APOLLO verification both match the completion SHA; a moved head invalidates them (`test_uow.py::test_completion_rejects_stale_sha_after_head_moves`, `test_uow.py::test_review_must_bind_to_the_live_head`, `test_uow.py::test_changed_artifact_invalidates_review`, `test_recovery.py::test_prepare_recovery_invalidates_evidence_at_a_stale_head`) |
| 12 | Authority boundaries enforced | `authority.py`, `test_authority.py` |
| 13 | No PR merge without authorization | `authority.py` merge refusal, `test_authority.py` |
| 14 | Resource exhaustion safe stop | `resources.py`, `test_uow.py::test_resource_exhaustion_blocks_and_checkpoints` |
| 15 | Crash then recovery restores state | `experiments/interruption_recovery.py`, `test_run.py::test_interruption_recovery_experiment_passes` |
| 16 | Recovery records review/verification through a distinct delegated child | `experiments/interruption_recovery.py`, `uow.py` independence gate, `test_run.py::test_interruption_recovery_uses_distinct_child_evidence`, `test_uow.py` distinct-child gate regressions |
| 17 | Invalid budget is rejected with a structured error | `run.py` `ConfigError`, `test_cli.py::test_run_rejects_non_positive_budget_with_structured_error`, `test_run.py::test_budget_overrun_never_reports_complete` |
| 18 | A run that dispatches no work never reports a productive status | `run.py` (`IDLE` / `AWAITING_REVIEW` / `DISPATCH_FAILED` / `RUN_DEADLINE_EXCEEDED`), `test_run.py::test_run_with_no_eligible_work_reports_idle_not_complete`, `test_run.py::test_review_only_ledger_defers_instead_of_redelegating`, `test_run.py::test_deadline_skipped_dispatch_never_reports_complete` |
| 19 | A review or verification delegation attaches to a started task without relabelling its frozen author | `delegation.py` (`ASSURANCE_SKILLS`), `test_delegation.py::test_assurance_delegation_on_awaiting_review_task_keeps_author_and_status`, `test_delegation.py::test_assurance_delegation_on_started_task_does_not_trip_frozen_author` |
| 20 | ZEUS is discovered and invoked through the orchestration mechanism | `config.py` (`adjudication_skills`), `adjudication.py`, `test_cli.py::test_skills_reports_adjudication_roster`, `test_adjudication.py::test_missing_skill_fails_closed` |
| 21 | Adjudication authority is bounded and dispositions are explicit | `adjudication.py` disposition sets, `test_adjudication.py::test_proceeding_decision_requires_option_evidence_and_rationale`, `::test_prohibited_authorization_is_rejected` |
| 22 | Decisions are durable, traceable, and recoverable | `.athena/state/ZEUS-DECISIONS.jsonl`, `test_adjudication.py::test_records_survive_a_new_service_instance`, `test_cli.py::test_zeus_request_decide_list_round_trip` |
| 23 | Owner-reserved questions escalate and stay protected | `adjudication.py` owner escalation + brief, `test_adjudication.py::test_owner_reserved_request_cannot_be_decided_by_zeus`, `::test_owner_escalation_writes_durable_brief` |
| 24 | Adjudication is enforced in the lifecycle, not just recorded | `adjudication.py` (`held_task_ids`), `uow.py` (`_assert_task_not_held` in select/adopt/delegate/record_review/record_verification/checkpoint/finish), `recovery.py`, `cli.py`, `run.py` (`ADJUDICATION_BLOCKED`), `test_adjudication.py::PendingAdjudicationGatesWorkTests` (incl. `::test_pending_adjudication_blocks_review_and_verification_records`), `::DecidedStoppingDispositionGatesWorkTests`, `::test_completion_is_refused_while_zeus_holds_the_task`, `::test_run_reports_adjudication_blocked_and_records_it` |
| 25 | Adjudication never creates merge or integration authority | `adjudication.py` (`PROHIBITED_ACTIONS`, record flags), `cli.py` `authority-check` probe, `test_cli.py::test_authority_check_rejects_zeus_authorized_merge` |
| 26 | ATH-AC-58: an open or stopping adjudication holds work at every entry point | `adjudication.py::stopping_task_ids/held_task_ids`, `uow.py::_assert_task_not_held`, `recovery.py`, `cli.py::cmd_task_select`, `test_adjudication.py::DecidedStoppingDispositionGatesWorkTests`, `::test_stopping_decision_holds_task_out_of_selection` |
| 27 | ATH-AC-59: documentation matches enforced behaviour; owner-authority contradiction escalated, not silently resolved | corrected budget/held sections above; `docs/planning/athena-evidence/2026-12-09T2050Z-OWNER-DECISION-BRIEF-OD10.md` |

The rows above are test-level evidence that the engine behaves as described. They are not certification. Independent review and verification exist from distinct delegated children at `8b564f8` (THEMIS APPROVE, APOLLO PASS); the ATH-AC-48 fix (row 19) was independently reviewed (THEMIS APPROVE) and verified (APOLLO PASS) at `fea32ee`, and the ATH-AC-49 residual-findings change was reviewed and verified at `9226c00`. Each verdict is bound to its exact artifact SHA in the durable ledger; a changed SHA invalidates it. Independence is ledger-level (a distinct delegated child identity plus overlapping evidence), not an attested process separation. Unattended integration stays disabled under OD-10.
