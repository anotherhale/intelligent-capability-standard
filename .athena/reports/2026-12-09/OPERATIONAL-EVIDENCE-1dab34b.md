# ATHENA operational evidence — PR #81 at 1dab34b

- Execution: ATHENA-ICS-20261209T0732Z-91a685
- Branch: feat/athena-persistent-orchestration
- Verified HEAD: 1dab34b18636c49d7ebd150e59a85e8026fcd602 (code candidate aaceabf)
- Generated: 2026-12-09T07:40Z
- Producer: ATHENA (orchestrator). This file is operational evidence, not independent verification.

## 1. Skills dispatchable (nine)

`python3 -m tools.athena skills` → `ok: true`, `problems: []`, `required` lists nine skills.
`python3 -m tools.athena run` dispatch probe (live, scratch state root `/tmp/athena-run-demo`):

| skill | dispatchable |
|---|---|
| athena-coordination | true |
| themis-independent-pr-review | true |
| hephaestus-engineering | true |
| apollo-verification | true |
| metis-planning | true |
| hermes-integration | true |
| argus-observability | true |
| mnemosyne-memory | true |
| prometheus-research | true |

## 2. Single bounded `run` entrypoint with watchdog

`athena run --budget 5 --objective "AC-2 bounded entrypoint proof" --pr 81`, exit 0, elapsed 1.952 s.
Phases executed in order: RECOVERY:RUN → PLANNING:done → EXECUTION:done → CHECKPOINT:done.
Signals: `budget.budget_seconds=5`, `budget.expired=false`, `budget.remaining_seconds=3.048`, `health=OK`.
Finish payload wrote a checkpoint and released the lock (`release.status=RELEASED`).

Watchdog rejects a non-positive budget (`watchdog.py:18`), so a run cannot proceed with no deadline.
Non-blocking defect N1: `run --budget 0` surfaces as an uncaught `ValueError` traceback and exit 1
rather than a structured CLI error. Tracked as ATH-AC-40; not changed in this UoW so that the
delegated reviews stay bound to 1dab34b.

## 3. GitHub / owner-decision reconciliation

`athena reconcile --pr 81` → `github.available: true`, `errors: []`, exit 0.
`focus_pr`: #81 `state OPEN`, `isDraft true`, `headRefOid 1dab34b18636c49d7ebd150e59a85e8026fcd602`,
`mergeable MERGEABLE`, `reviewDecision ""`.
Read back: 52 open issues, 9 open PRs (#81 draft, #76 #75 #70 #68 #67 #66 #58 #57 non-draft).
Owner decisions parsed from `docs/planning/OWNER-DECISIONS.md`: 10 decisions, 7 unresolved
(OD-01 OPTIONS PREPARED, OD-03..OD-08 OPEN, OD-10 OPEN), 2 decided (OD-02, OD-09).
Note emitted: "OD-10 is open: no standing merge authority".
Reconciliation reports decisions as unresolved; it does not convert a recommendation into an accepted decision.

## 4. ARGUS observability

`athena observe` → `health OK`, `progress {delegations 2, events 8}`, `stagnation {stagnant false}`,
`severe_events []`, `budget.remaining_seconds 1394`.
Blocked run reported `health BLOCKED` with `severe_events ["RESOURCE_BLOCKED","UOW_BLOCKED"]`.
Signals are derived from the event history and are not written back as authoritative state.

## 5. Resource checks

Live run with `ATHENA_MIN_FREE_DISK_MB=99999999`:
`status BLOCKED`, phases `[RECOVERY:BLOCKED]`, `health BLOCKED`,
`severe_events [RESOURCE_BLOCKED, UOW_BLOCKED]`. The run stopped before starting work.
Healthy run reported `free_disk_mb 11831`, `workspace_mb 1`, `memory_percent 82`, no blockers.

## 6. Durable state persistence

`git ls-files .athena | wc -l` → 0 on this branch; runtime state stays out of the feature tree.
State lives in `.athena/` locally and is published to the `athena/state` branch.

## 7. Interruption / recovery experiment

`athena experiment --out .athena/reports/2026-12-09/EXPERIMENT-1dab34b.json` → `passed: true`, 10/10 checks:
1. first invocation acquires the lock — RUN
2. task is delegated before the crash — DELEGATED
3. crashed lease is left behind as HELD
4. recovery invocation acquires the lock — RUN
5. previous UoW is marked interrupted; orphaned delegation expired; task preserved
6. partial task preserved, not restarted — PARTIALLY_COMPLETE
7. orphaned delegation expired, not lost — 1
8. completed task is not selected
9. recovery checkpoint is written
10. completed task is not repeated

## 8. Review / verification independence (ATH-AC-37)

`record_review()` refuses a review whose reviewer execution equals the artifact author execution
(`uow.py` `_require_independent_delegated_execution`). This UoW dispatched two distinct child
conversations, each pinned to a clean clone of 1dab34b:

| child | role | verdict | deliverable |
|---|---|---|---|
| `fd5f2c0c-366e-46b2-af6e-b09dbecfbb6d` | THEMIS review | **APPROVE** (9/9 criteria PASS, 0 blockers, N1–N5 non-blocking) | `THEMIS-REVIEW-1dab34b.md` sha256 `a1924af4…` |
| `ad82a6bb-d266-4dfb-aa05-645e477c2e34` | APOLLO verification | **VERIFIED** (9/9 criteria, 196 tests exit 0, deadline branch proven live) | `APOLLO-VERIFY-1dab34b.md` sha256 `55e4989a…` |

Both verdicts bind to `1dab34b18636c49d7ebd150e59a85e8026fcd602` and were produced without
modifying the repository (`git status --porcelain` empty at the end of each child run).

Ledger bookkeeping gap (ATH-AC-41): `athena review`/`athena verify` refuse to record these verdicts
because the review/verification tasks (ATH-AC-37, ATH-AC-38, ATH-AC-39) were created with the
reviewer/verifier as `assigned_skill`, which the independence gate correctly treats as self-review.
The verdicts are recorded as delegation results bound to the exact SHA and to the evidence files;
moving them into `reviews[]`/`verifications[]` needs a task authored by `athena-coordination`.
This is a ledger-modelling defect, not an evidence defect, and it is not worked around by weakening
the gate.

### 8a. What the independent reviewers actually proved

- THEMIS ran the suite (196 OK), `skills` (9/9), `authority-check --merge` (exit 2),
  `authority-check --paths docs/planning/OWNER-DECISIONS.md` (exit 2, constitutional path refused),
  `authority-check --paths tools/athena/run.py` (exit 0), `git ls-files .athena | wc -l` (0), and
  the interruption/recovery experiment (10/10), citing file:line evidence for each criterion.
- APOLLO additionally forced the watchdog deadline branch live by putting a 2 s-sleeping stub `gh`
  on `PATH`: `run --budget 1` returned exit 1 with `status RUN_DEADLINE_EXCEEDED` at elapsed 6.605 s
  against a 1 s budget, after still checkpointing and releasing the lock.
- APOLLO's sandbox had no GitHub remote, so its criterion-3 evidence is offline-degradation plus
  source/test reading. The live GitHub read-back in §3 of this report (run from this environment,
  `github.available: true`, focus PR #81 at 1dab34b) corroborates it.

### 8b. Residual findings carried forward

| id | source | severity | state |
|---|---|---|---|
| N1 | THEMIS | low | recovery experiment records review/verification with the orchestrator execution id, bypassing the distinct-child gate — ATH-AC-42 |
| N2 | THEMIS | low | `dispatch_probe` validates nine dispatch contracts; it does not perform nine live dispatches (by design, one task per bounded run) |
| N3 | THEMIS | low | PR number 81 hard-coded as the default in `run.py:98`, `cli.py:606,615` |
| N4 | THEMIS | low | no test asserts a RECOMMENDATION/RESEARCH_FINDING cannot be recorded as OWNER_DECISION |
| N5 | THEMIS | low | `docs/planning/ATHENA-ORCHESTRATION.md` header cites the 639b490 REQUEST_CHANGES without naming the current head |
| N6 | ATHENA | low | `run --budget 0` raises an uncaught `ValueError` traceback instead of a structured CLI error — ATH-AC-40 |
| N7 | ATHENA | low | review/verification task modelling defect above — ATH-AC-41 |

## 9. Unattended integration disabled

`athena authority-check --merge` → `ok: false`, `violation: "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED"`.
PR #81 remains a draft. No merge, release, certification, or branch-protection change was performed.

## 10. Final configuration and operational status

Configuration as shipped at 1dab34b (`tools/athena/config.py`, `automation.json`):

| setting | value |
|---|---|
| required skills | 9 (`PANTHEON_SKILLS`) |
| max concurrent workers | 3 (hard cap 4) |
| UoW schedule | `*/30` (validated by `athena schedule`) |
| max UoW seconds / target / checkpoint reserve | 1500 / 1200 / 180 |
| lock lease | 1800 s, released on every finish path |
| merge authority | `false` (not grantable by config file or `ATHENA_MERGE_AUTH*` env) |
| protected paths | constitutional/owner-decision register refused |
| automation enabled | `false` |
| state location | `.athena/` (untracked) published to `athena/state` |

Operational status at the end of this UoW:

- All nine acceptance criteria for PR #81 are supported by independent evidence at 1dab34b:
  THEMIS APPROVE (0 blockers) and APOLLO VERIFIED (9/9).
- The run entrypoint, watchdog, reconciliation, ARGUS, resources, persistence and recovery
  experiment were exercised live, not only through unit tests.
- ATH-AC-36 (the blocked "fresh independent review at exact SHA" task) has its precondition met:
  a passing independent review exists at the current head. The task itself remains BLOCKED in the
  ledger because its blocker text is bound to 639b490 and the engine does not auto-reopen terminal
  or blocked tasks; ATH-AC-41 covers closing it out properly.
- Open follow-ups, all low severity: ATH-AC-40 (N6), ATH-AC-41 (N7), ATH-AC-42 (N1), plus N2–N5
  recorded here for the owner.
- OD-10 remains OPEN / NOT ADOPTED. Nothing in this report, and no passing review or verification,
  confers merge authority. PR #81 stays a draft until the owner decides OD-10.

Next concrete action for the next invocation: complete ATH-AC-41 (record APPROVE/VERIFIED in the
ledger via a task authored by `athena-coordination`), then decide with the owner whether PR #81 is
ready for review, since its acceptance criteria now have independent evidence.

## Test suite

`python3 -m unittest discover -s tools/athena/tests -t tools` → 196 tests, OK, exit 0 (at 1dab34b).
