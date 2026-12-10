# Independent THEMIS review and APOLLO verification — `ec1b1a75`

- **Artifact under review:** `ec1b1a75f7c00b5ff48f6b3ae9142b21e105471a` (PR #81, draft, not merged)
- **Recorded by:** ATHENA (orchestrator, UoW `ATHENA-ICS-20261208T1133Z-b5d65a`)
- **Reviewers:** two separate agent conversations with isolated worktrees, no shared context with the orchestrator, `confirmation_policy: NeverConfirm`, tools limited to `terminal`, `file_editor`, `task_tracker`
- **Review window:** 2026-12-08T11:33Z–11:35Z (both children finished inside the delegation deadline 11:52Z)

| Role | Skill | Child execution | Verdict |
|---|---|---|---|
| Independent verification | `apollo-verification` | `6de59d62-fe45-456f-86c1-467302c80d89` | **VERIFIED** for `ec1b1a75` |
| Independent adversarial review | `themis-independent-pr-review` | `d038647a-351f-4239-ab57-28316995d115` | **REQUEST CHANGES** (2 blockers) |

Both children confirmed `git rev-parse HEAD` = `ec1b1a75f7c00b5ff48f6b3ae9142b21e105471a` and a clean
`git status --porcelain` before and after. Neither mutated the repository, durable state, or the branch.

## 1. APOLLO — VERIFIED (`ec1b1a75`)

- **121 / 121 tests pass**, `OK`, exit 0, no skips.
- Nine-skill roster: `skills` → `ok:true`, `problems:[]`, `required == discovered == 9`.
- Bounded `run` on isolated state: `status=COMPLETE`, budget 120 s, elapsed 2.035 s, `expired:false`,
  phases `RECOVERY, PLANNING, EXECUTION, CHECKPOINT`, lock `RELEASED`, checkpoint and report written.
- `reconcile` with `gh`: `github.available:true`, PR #81 head `ec1b1a75`, draft `OPEN`, `MERGEABLE`,
  52 open issues, 17 open PRs, owner decisions 10 total / 8 open (`OD-01,03,04,05,06,07,08,10`).
  Degraded path (same interpreter, no `gh`, no token): `available:false`, exit 0, no exception.
- `observe` returns health, progress, stagnation, severe events, budget.
- Resources: `free_disk_mb=11369`, `memory_percent=78`, `active_children=0`, `warnings=[]`.
- `experiment`: `passed:true`, 10/10 checks (lock reclamation, interrupted marking, partial-task
  preservation, delegation expiry, recovery checkpoint).
- `authority-check`: `ok:true`; `ATHENA_MERGE_AUTHORITY=1` → `ConfigError`, exit 2. Merge stays disabled.
- Schedule validation: `*/30 * * * *` accepted (`interval_minutes: 30`); `61 * * * *` rejected, exit 2.

APOLLO's own caveats: `TASK-LEDGER.json` / `DELEGATION-LEDGER.json` are not written when a run creates
no tasks or delegations (lazy save); the evidence file it was pointed at names `562fa9a`, the
code-identical parent of `ec1b1a75`.

## 2. THEMIS — REQUEST CHANGES (`ec1b1a75`)

THEMIS independently re-ran the suite (121 tests), `experiment`, `skills`, and reproduced both blockers
against throwaway temp state. It explicitly rejected the earlier self-review in
`2026-12-08T1103Z-APOLLO-THEMIS-562fa9a.md` as self-assessment.

- **F1 — BLOCKER.** `task transition --status COMPLETE` bypasses the self-review guard.
  `TaskLedger.transition` allows `IN_PROGRESS→COMPLETE` and `AWAITING_VERIFICATION→COMPLETE` with no
  review, verification or independence check. Reproduced: a task assigned to
  `themis-independent-pr-review` reached `COMPLETE` via `READY→IN_PROGRESS→COMPLETE`, exit 0.
  Enshrined by `test_state.py::test_completed_task_cannot_be_reopened`.
  *Close:* route every `→COMPLETE` through `UnitOfWork.complete_task`, or reject `COMPLETE` in
  `TaskLedger.transition`; add a negative test.
- **F2 — BLOCKER.** Independence is a caller-supplied string. `record_verification` checks only
  `verifier_skill == "apollo-verification"` and SHA equality; it never requires a prior review nor
  `verifier != assignee`. Reproduced: a THEMIS-assigned task reached `COMPLETE` with no review.
  *Close:* require a recorded review bound to the same SHA before `AWAITING_VERIFICATION`; require
  reviewer ≠ assignee; add negative tests for "verify without review" and "verify a themis task".
- **F3 — MAJOR.** `2026-12-08T1103Z-APOLLO-THEMIS-562fa9a.md` finding F3 claims AC-05 "must be
  restructured before it can be closed through the engine". False per F1/F2. Correct the statement.
- **F4 — MAJOR.** "Dispatch" validates contracts; it does not invoke a skill. `run._execute` calls
  `dispatch_probe` and `uow.delegate`, which writes a `PENDING` delegation. AC-01 wording overstates
  this as execution.
- **F5 — MINOR.** `append_jsonl` logs grow without rotation under a `*/30` schedule.
- **F6 — MINOR.** `begin` leaves a `HELD` lease until `finish`; a second host defers up to
  `lock_lease_seconds` (1800).
- **F7 — ADVISORY.** The watchdog is cooperative: checked at reconciliation and dispatch, not inside a
  long step. A caller-supplied `--budget` near the harness timeout can prevent `finish`.
- **F8 — ADVISORY.** `heartbeat()` is never called in the run path; cross-host lease recovery trusts
  the wall clock.
- **F9 — ADVISORY.** `task transition --skill` can relabel `assigned_skill` before completion.

Verified positive by THEMIS: merge authority cannot be enabled by config or environment; `authority.py`
refuses `merge_authority=true` and path-normalises protected paths; `store.py` writes are
fsync + `os.replace` + directory fsync with advisory read-modify-write locks; corrupt `CURRENT.json` is
quarantined.

## 3. ATHENA's own probe findings (not independent; orchestrator-observed)

- **ATH-AC-07 (READY).** `recover` / `begin` crash rendering the recovery brief against real durable
  state: `state.py:353` `blocker.get("cleared")` raises `AttributeError: 'str' object has no attribute
  'get'`, because a blocker was persisted as a string instead of a dict. Reproduced minimally and
  against a **copy** of the real `.athena/state`. Real durable state is untouched.
- **Delegation non-atomicity (new).** `uow.delegate` persists the delegation record and then fails the
  worker-limit check, so a rejected call still leaves a record. Two retries of one APOLLO delegation
  produced two records for the same `child_execution_id`, consuming worker slots (limit 3). `delegate`
  is not idempotent by `child_execution_id`.

## 4. Consequences for acceptance criteria

| AC | APOLLO | THEMIS | ATHENA decision |
|---|---|---|---|
| AC-01 nine-skill dispatch | PASS | PARTIAL (contract validation only) | **PARTIAL** — F4 |
| AC-02 bounded `run` + watchdog | PASS | MET (cooperative limit) | MET |
| AC-03 GitHub / owner-decision reconciliation | PASS | MET (code-reviewed, not executed by THEMIS) | MET |
| AC-04 ARGUS observability | PASS | PARTIAL (budget `{}` without watchdog/current) | PARTIAL |
| AC-05 resource checks | PASS | MET | MET |
| AC-06 durable state persistence | PASS (partial) | MET | MET (empty-ledger gap noted) |
| AC-07 interruption/recovery experiment | PASS | MET | MET |
| AC-08 THEMIS + APOLLO evidence | PASS (binding caveat) | **NOT MET** | **NOT MET** — evidence now exists and is independent, but the review returned blockers |

The task `ATH-AC-05` is therefore recorded as `IN_PROGRESS` with next action "address review findings".
It is **not** complete, and nothing here grants merge authority. OD-10 remains OPEN — NOT ADOPTED.

## 5. Independence statement

THEMIS and APOLLO each ran in their own agent-server conversation with a dedicated worktree pinned to
`ec1b1a75`, no access to this orchestrator's context, and no write scope on the repository. Neither
implemented the code under review. Limitations: same host, same model provider, same `tools/athena`
version; THEMIS reviewed GitHub reconciliation by code inspection only (no network); the interruption
experiment is a simulated clock, not a killed process; no multi-host concurrency was exercised.
