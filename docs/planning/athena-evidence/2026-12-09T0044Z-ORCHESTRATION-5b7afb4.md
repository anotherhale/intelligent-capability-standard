# ATHENA orchestration UoW — B1/B2/B4/B5/B6 remediation at `5b7afb4`

- Branch: `feat/athena-persistent-orchestration` (PR #81, DRAFT, base `main`)
- Artifact SHA under review/verification: `5b7afb4162870e34f633b11dba09dfade2853b6a`
- Prior reviewed SHA: `8fd707b` (THEMIS verdict that raised B1, B2, B4, B5, B6)
- Produced by: ATHENA (orchestrator). Everything in the "Orchestration evidence"
  section was run first-hand at `5b7afb4`. Review and verification verdicts are
  delegated to independent child conversations; until they return, no
  independent assurance exists for this SHA.

## Scope of this UoW

Remediation only. No new capability, no authority change.

| Finding | Change |
|---|---|
| B1 independence bypass | `review`/`verify`/`complete` derive the author from the task's `assigned_skill`; a caller-supplied author or an author equal to the recording skill is rejected. `verify` requires an independent verifier. |
| B2 ledger data loss | `task add` on an existing id preserves status, artifact SHA, reviews, verifications and completed criteria instead of resetting the record. |
| B4 protected-path weakening | `AthenaConfig.load` rejects a config whose `protected_paths` omits any `DEFAULT_PROTECTED_PATHS` entry; adding paths stays allowed. Dead authority code removed. |
| B5 observability gaps | `observe` reports a populated budget block, `RUN_ABORTED` is severe, the dispatch probe uses `config.required_skills` rather than a hardcoded list. |
| B6 test hygiene | Whitespace-only defect in the test file removed. |

## Orchestration evidence (first-hand, run by ATHENA at `5b7afb4`)

All commands run from the repository root with `PYTHONPATH=tools`.

| Criterion | Command | Observed result |
|---|---|---|
| Full test suite | `python3 -m unittest discover -s tools/athena/tests -t tools` | `Ran 170 tests in 1.162s` — **OK** |
| Lint (undefined names/imports) | `ruff check --select F tools/athena` | `All checks passed!` |
| Nine-skill dispatch | `python3 -m athena skills` | `ok: true`, `required: 9`, `discovered: 9`, `problems: []` |
| Bounded `run` entrypoint with watchdog | `python3 -m athena --state-dir /tmp/athena-uow3 run --objective … --slot PROBE --budget 20 --pr 81` | `status: COMPLETE`, `elapsed_seconds: 1.86`, `budget.expired: false`, `health: OK`, `severe_events: []`, `resources.blockers: []`, `free_disk_mb: 6737`, `memory_percent: 75`, `active_children: 0` |
| GitHub / owner-decision reconciliation | `python3 -m athena reconcile --pr 81` | `github.available: true`, `focus_pr.headRefOid = 5b7afb4…`, `state: OPEN`, `isDraft: true`, `mergeable: MERGEABLE` |
| ARGUS observability | `python3 -m athena observe` | `health: BLOCKED`, `severe_events: [DELEGATION_FAILED, RESOURCE_BLOCKED, UOW_BLOCKED]`, `progress.events: 182`, `stagnant: false`, `budget.remaining_seconds: 1433` |
| Controlled interruption/recovery | `python3 -m athena experiment` | `recovery.interrupted: true`, `previous_status: INTERRUPTED`, `expired_delegations: [EXP-1]`, task `EXP-1` preserved at `PARTIALLY_COMPLETE` with `attempts: 2` |

`observe` reporting `health: BLOCKED` at repository level is expected: the
durable history still contains the earlier `DELEGATION_FAILED` and
`RESOURCE_BLOCKED` events from the UoW where the agent-server was unreachable.
It is a history summary, not a statement about the probe run, whose own signals
are `OK`.

## Delegations issued

| Skill | Child execution | Workspace | Deadline | Deliverable |
|---|---|---|---|---|
| `themis-independent-pr-review` | `5a648c13-c1ee-43a2-a46f-0086afdf5294` | `~/workspace/delegated/themis-81-5b7afb4` | `2026-12-09T01:05Z` | `THEMIS-VERDICT-5b7afb4.md` |
| `apollo-verification` | `7ebd7fe9-c266-48a1-a0b6-08a3f31da783` | `~/workspace/delegated/apollo-81-5b7afb4` | `2026-12-09T01:05Z` | `APOLLO-EVIDENCE-5b7afb4.md` |

Both children run in separate workspaces with their own clone of the repository
at `5b7afb4`, are read-only over the target repository, and are neither the
implementer nor each other.

## Status at checkpoint

The delegation records are in `.athena/state/DELEGATION-LEDGER.json` with result
`PENDING`. No THEMIS verdict and no APOLLO verification exist for `5b7afb4` yet.
`ATH-AC-34` therefore remains `DELEGATED`, not `AWAITING_REVIEW`, and nothing in
this UoW constitutes independent assurance, merge authority, or a claim that the
five findings are closed.

Next concrete action: collect both child deliverables, record them with
`athena review` and `athena verify` bound to `5b7afb4`, then transition
`ATH-AC-34` to `AWAITING_REVIEW`/`AWAITING_VERIFICATION` or back to
`IN_PROGRESS` if either child reports a finding still open.
