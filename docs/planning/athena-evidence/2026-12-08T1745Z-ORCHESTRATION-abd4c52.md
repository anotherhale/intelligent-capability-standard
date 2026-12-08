# ATHENA orchestration UoW — independent review and verification at `abd4c52`

- Execution ID: `ATHENA-ICS-20261208T1732Z-07a183` (slot `AC-FINAL`)
- Branch: `feat/athena-persistent-orchestration` (PR #81, DRAFT, base `main`)
- Artifact SHA under review/verification: `abd4c52f00bb06046888f9dd44d6f15113de3e49`
- Base for the PR diff: `5ec766f` (`main`)
- Produced by: ATHENA (orchestrator). The orchestration evidence below is first-hand;
  the review and verification verdicts were produced by independent child
  conversations (THEMIS and APOLLO) and are reproduced in their own files.

## Why this UoW exists

The previous UoW (`ATHENA-ICS-20261208T1712Z-442115`) landed the AC-21/22/23
remediation at `d17c8d4` but could not obtain independent evidence: the local
agent-server was unreachable, so no child conversation could be dispatched. Its
evidence file (`2026-12-08T1715Z-IMPLEMENTER-EVIDENCE-d17c8d4.md`) is explicitly
implementer self-evidence and is not assurance. `abd4c52` adds only that docs
file on top of `d17c8d4`, so the engine artifact under review is `d17c8d4`'s
`tools/athena` tree carried forward unchanged.

## Delegations issued

| Skill | Child execution | Deadline | Deliverable |
|---|---|---|---|
| `themis-independent-pr-review` | `ee0f0cdd-2e7a-4320-9f58-103e8ef3bb55` | `2026-12-08T17:52Z` | `/tmp/athena-evidence/THEMIS-REVIEW-abd4c52.md` |
| `apollo-verification` | `5ad9df18-154b-4faf-8f6a-42547a91de12` | `2026-12-08T17:52Z` | `/tmp/athena-evidence/APOLLO-VERIFY-abd4c52.md` |

Both children were started with a fresh workspace, their own detached clone of
the repository at `abd4c52`, and a read-only mandate over the target repository.
Neither is the implementer and neither reviewed the other's work.

## Orchestration evidence (first-hand, run by ATHENA at `abd4c52`)

All commands were run from the repository root with `PYTHONPATH=tools`.

| Criterion | Command | Observed result |
|---|---|---|
| Full test suite | `python3 -m unittest discover -s tools/athena/tests -t tools` | `Ran 164 tests in 1.383s` — **OK** |
| Six AC-21/22/23 regression tests | `python3 -m unittest -v …` (6 tests, see below) | all 6 **ok** |
| Nine-skill dispatch | `python3 -m athena skills` | `ok: true`, `problems: []`, 9 required == 9 discovered: apollo-verification, argus-observability, athena-coordination, hephaestus-engineering, hermes-integration, metis-planning, mnemosyne-memory, prometheus-research, themis-independent-pr-review |
| Schedule validation | `python3 -m athena schedule --expression '*/30 * * * *' --validate` | `every_30_minutes: true`, `interval_minutes: 30` |
| Bounded `run` entrypoint | `python3 -m athena --state-dir /tmp/athena-uow2 run --objective … --slot PROBE --budget 20 --pr 81` | `status: COMPLETE`, `elapsed_seconds: 2.58`, phases PLANNING/EXECUTION/CHECKPOINT `done` (RECOVERY is the begin phase, `RUN`), `dispatch_probe` 9/9 `dispatchable: true`, `resources.blockers: []`, `signals.health: OK`, `finish.checkpoint` + `finish.report` written, `finish.release.status: RELEASED` |
| GitHub / owner-decision reconciliation | `python3 -m athena reconcile --pr 81` | `github.available: true`, `focus_pr.headRefOid = abd4c52…`, `state: OPEN`, `isDraft: true`, `mergeable: MERGEABLE`; `owner_decisions.open` = OD-01, OD-03, OD-04, OD-05, OD-06, OD-07, OD-08, **OD-10**; note `OD-10 is open: no standing merge authority` |
| ARGUS observability | `python3 -m athena observe` | `health: BLOCKED`, `severe_events: [DELEGATION_FAILED, RESOURCE_BLOCKED, UOW_BLOCKED]`, `progress.events: 132`, `stagnant: false` |
| Resource checks | `resources.check` via the run probe | `active_children: 0`, `free_disk_mb: 8931`, `memory_percent: 80`, `workspace_mb: 0`, `blockers: []` |
| Durable state persistence | files created in the fresh state dir `/tmp/athena-uow2` | `state/CURRENT.json`, `state/EXECUTION-HISTORY.jsonl`, `plans/ACTIVE-UOW.md`, `observability/EVENTS.jsonl`, `observability/SIGNALS.json`, `checkpoints/2026-12-08/UOW-…md`, `reports/2026-12-08/UOW-…md`, `locks/ATHENA.lock` (RELEASED). **Note:** `state/TASK-LEDGER.json` and `state/DELEGATION-LEDGER.json` were **not** created — only their `.lock` files — because the probe added no tasks and the store writes a ledger on first mutation. The repository's own `.athena/state/` holds both ledgers (23 tasks, 6 delegations). |
| Controlled interruption/recovery experiment | `python3 -m athena experiment --out .athena/reports/2026-12-08/interruption-recovery-abd4c52.json` | `passed: true`, 10/10 checks pass |
| Authority: merge | `python3 -m athena authority-check --merge` | `ok: false`, exit 2, `merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED` |
| Authority: protected path | `python3 -m athena authority-check --paths docs/specifications/ICS-0001.md` | `ok: false`, exit 2, `protected governance paths require owner authorization` |

### Regression tests actually run (6/6 ok at `abd4c52`)

```
tools.athena.tests.test_uow.UnitOfWorkTests.test_completion_rejects_stale_sha_after_head_moves
tools.athena.tests.test_recovery.RecoveryTests.test_prepare_recovery_invalidates_evidence_at_a_stale_head
tools.athena.tests.test_run.RunTests.test_mid_run_resource_block_prevents_dispatch_and_reports_blocked
tools.athena.tests.test_run.RunTests.test_resource_check_receives_active_child_count
tools.athena.tests.test_run.RunTests.test_dispatch_contract_binds_artifact_sha
tools.athena.tests.test_state.TaskTransitionTests.test_completion_requires_themis_reviewer
```

### Negative (discrimination) check against the pre-fix tree

The same six test files were copied into a detached worktree at `d17c8d4^`
(`a0abb49`) and the same six tests were run there:

| Test | At `a0abb49` (pre-fix) | At `abd4c52` (post-fix) |
|---|---|---|
| `test_completion_rejects_stale_sha_after_head_moves` | FAIL | ok |
| `test_prepare_recovery_invalidates_evidence_at_a_stale_head` | ERROR | ok |
| `test_mid_run_resource_block_prevents_dispatch_and_reports_blocked` | FAIL | ok |
| `test_resource_check_receives_active_child_count` | FAIL | ok |
| `test_dispatch_contract_binds_artifact_sha` | ok | ok |
| `test_completion_requires_themis_reviewer` | ok | ok |

Four of the six tests discriminate the fix. **Two do not**: they pass against the
pre-fix tree, so their power to prevent regression of the AC-21/22/23 behaviour
is unproven. Recorded as an observation for the next UoW; not treated as a
blocker here because the behaviour they assert is separately covered by the
`FAIL`/`ERROR` rows above.

## New observations raised by this UoW

1. **Budget overrun still reports `COMPLETE`/`OK`.** A probe with
   `--budget 1` elapsed 2.384 s and produced `signals.budget.expired: true`
   together with `status: COMPLETE`, `signals.health: OK`, and no
   `RUN_DEADLINE_EXCEEDED` event. `RUN_DEADLINE_EXCEEDED` is only emitted when
   `watchdog.check()` raises mid-phase; a run that overruns its budget between
   checkpoints is not surfaced as a deadline event or a degraded health state.
   Candidate task for the next UoW (proposed `ATH-AC-24`).
2. **`observe` aggregates severe events across all executions.** `health:
   BLOCKED` is currently sticky: any historical `UOW_BLOCKED` /
   `RESOURCE_BLOCKED` / `DELEGATION_FAILED` keeps the repository health at
   `BLOCKED` forever, because `observe` reports over the whole event log with
   `execution_id: null`. This satisfies the AC-19 requirement that a blocked UoW
   is not reported healthy, but it cannot distinguish "blocked now" from
   "blocked at some point in history". Candidate task for the next UoW.

## Verdicts

Both verdicts were requested at `abd4c52f00bb06046888f9dd44d6f15113de3e49`.

| Skill | Child execution | Outcome | Evidence |
|---|---|---|---|
| APOLLO (apollo-verification) | `5ad9df18-154b-4faf-8f6a-42547a91de12` | **VERIFIED** — 12/12 acceptance criteria PASS, `Ran 164 tests` / `OK`, recorded as `SUCCEEDED` | `2026-12-08T1745Z-APOLLO-VERIFY-abd4c52.md` |
| THEMIS (themis-independent-pr-review) | `ee0f0cdd-2e7a-4320-9f58-103e8ef3bb55` | **PASS** — no blocking findings; 3 non-blocking; delivered `18:07Z`, after the `17:52Z` soft deadline, recorded `TIMED_OUT` then corrected to `SUCCEEDED` on delivery | `2026-12-08T1745Z-THEMIS-REVIEW-abd4c52.md` |

APOLLO's two observations, both of which corroborate the observations above:
(A) `run.py` passes the UoW deadline to the dispatch contract while
`Watchdog.child_deadline()` caps at the remaining budget, so the child deadline
wiring is not fully exercised by the `run` entrypoint; (B) stale review and
verification evidence is invalidated by the next UoW `begin`, not by `recover`.

THEMIS's blocking-finding position: the four findings raised at `aa61eff` are
fixed at `abd4c52`, reproduced independently against a real git repository, and
the authority boundary holds. Its highest-severity remaining finding is
**non-blocking [MEDIUM]**: `TaskLedger.transition` does not itself enforce the
live-HEAD gate on `COMPLETE` (only `UnitOfWork.complete_task` does), and the
shipped interruption-recovery experiment completes through `transition`. Not
reachable through `athena complete`, `athena task transition`, or `athena run`.

**Ledger outcome.** Both gates were recorded against
`abd4c52f00bb06046888f9dd44d6f15113de3e49` for `ATH-AC-21`, `ATH-AC-22` and
`ATH-AC-23`, each acceptance criterion was marked completed through
`verify --completed-criterion`, and all three tasks transitioned to `COMPLETE`.
Note the ordering the engine enforces: `record_verification` refuses a task that
is not already `AWAITING_VERIFICATION`, so a verification cannot be entered
before its review.

## Follow-ups raised (not implemented in this UoW)

1. `ATH-AC-24` (proposed): surface budget overrun as `RUN_DEADLINE_EXCEEDED` /
   degraded health instead of `COMPLETE` + `OK`.
2. Non-blocking THEMIS [MEDIUM]: enforce the live-HEAD check inside
   `TaskLedger.transition` on `COMPLETE`, or close the `completion_evidence`
   escape hatch; make the interruption-recovery experiment complete through the
   gated path.
3. `observe` cannot distinguish "blocked now" from "blocked at some point in
   history"; scope severe-event aggregation to the current execution.
4. Two of the six AC-21/22/23 regression tests pass against the pre-fix tree.

## Authority status

OD-10 remains **OPEN — NOT ADOPTED**. Nothing in this UoW grants merge,
release, certification, or branch-protection authority. PR #81 stays DRAFT and
unmerged. A successful review and verification are evidence, not authorization.
