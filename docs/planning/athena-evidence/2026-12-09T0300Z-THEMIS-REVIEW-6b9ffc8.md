# THEMIS Independent Review — ATHENA Persistent Orchestration

- Reviewer role: THEMIS (independent, read-only)
- Reviewed SHA: `6b9ffc8cecc5ed1880cf1315f6cd83b7d74d4f33`
- Worktree: `/tmp/athena-themis-wt` (verified `git rev-parse HEAD` matches; working tree clean)
- Scope: `tools/athena/`, `docs/planning/ATHENA-ORCHESTRATION.md`, `tools/athena/automation.json`
- Review was read-only. All state/test runs used temporary dirs under `/tmp`. Repository was not modified; `git status --porcelain` was empty before and after.

## Verdict

**PASS**

The implementation satisfies all fifteen acceptance criteria and the additional requirements (single bounded `run` entrypoint with watchdog, GitHub/owner-decision reconciliation, ARGUS observability, controlled interruption/recovery experiment). Findings are documentation-level and minor; none block integration. This verdict is review evidence only, not certification and not authority to merge.

## Checks actually run

1. `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` → **179 tests, OK**.
2. `python3 -m athena --state-dir /tmp/... skills` → `ok: true`, exactly **9** Pantheon skills discovered, `problems: []`.
3. `python3 -m athena --state-dir /tmp/... schedule --validate --expression '*/30 * * * *'` → `every_30_minutes: true`, `interval_minutes: 30`.
4. `ATHENA_MAX_UOW_SECONDS=2000 python3 -m athena ... status` → `ConfigError: max_uow_seconds must not exceed 25 minutes (1500 s)`, exit 2. `=1500` accepted.
5. `python3 -m athena ... authority-check --merge` → `ok: false`, `merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED`, exit 2.
6. Concurrency: a holder process acquired `ExecutionLock` and held it; a concurrent `athena begin` returned `DEFERRED` with reason `previous invocation still holds the execution lock (active)`.
7. `python3 -m athena experiment` → `passed: true`, all 11 sub-checks pass (crash, lease left HELD, recovery reclaim, INTERRUPTED marking, PARTIALLY_COMPLETE preservation, orphan delegation expired, completed task not reselected, recovery checkpoint written, completed task not repeated).
8. `python3 -m athena --state-dir /tmp/... run --objective ... --budget 90` → `status: COMPLETE`, phases `RECOVERY, PLANNING, EXECUTION, CHECKPOINT`, dispatch probe **9/9 dispatchable**, checkpoint written, GitHub read-back `available: true`, owner decisions parsed (`OD-10` open), ARGUS `health: OK`, resource report with no blockers.
9. Independent probe: delegated a distinct contract to **each of the 9 skills** (recording each result to respect the worker cap) → `delegated 9 of 9`.
10. Confirmed `automation.json`: `schedule: */30 * * * *`, `timeout_seconds: 1800`, `concurrency: 1`, `overlap_policy: defer-and-record`.
11. Confirmed no merge-execution code path exists in `tools/athena` (only refusal/guard references). Confirmed `docs/planning/ATHENA-AUTOMATION-PROMPT.md` exists.

## Per-criterion verdict

| # | Criterion | Verdict | Evidence obtained |
|---|---|---|---|
| 1 | Nine Pantheon skills discoverable | PASS | `skills` CLI returned 9 discovered names, no problems; `.agents/skills` present |
| 2 | Dispatch to each skill | PASS | 9/9 delegation probe succeeded; `DelegationContract.validate` roster = `PANTHEON_SKILLS`; worker cap enforced (3) |
| 3 | 30-minute schedule + timeout 1800s | PASS | `schedule --validate` every-30-min; `automation.json` `*/30 * * * *`, 1800 |
| 4 | UoW ≤ 25 min | PASS | `config._validate` rejects >1500 s; env bypass attempt rejected |
| 5 | Concurrent invocations prevented | PASS | flock + in-process holder; live concurrent `begin` returned DEFERRED |
| 6 | Checkpoint after every invocation | PASS | `uow.finish` always writes checkpoint/report and releases lock; BLOCKED path checkpoints; `run` wrote checkpoint |
| 7 | Incomplete task resumes | PASS | `prepare_recovery` marks prior RUNNING INTERRUPTED, preserves task as PARTIALLY_COMPLETE; selection ranks it first |
| 8 | Completed task not repeated | PASS | `is_eligible` excludes terminal statuses; experiment + `test_state` confirm |
| 9 | Blocked task reconsidered on change | PASS | `reconsider_blocked` on retry_after / dependency complete / cleared; invoked via `select_next` |
| 10 | Child results persisted and reconciled | PASS | `record_result` persists even on failure; aggregate status; `reconcile()`/`expire_overdue`/`expire_stale` |
| 11 | Exact artifact SHAs recorded | PASS | review/verify/complete require `artifact_sha`, require `reviewed_sha==artifact_sha`, and bind to live HEAD |
| 12 | Authority boundaries enforced | PASS | `AuthorityGuard` default-deny for constitutional/protected paths; `protected_paths` cannot be weakened by config |
| 13 | No PR merge without authorization | PASS | `assert_merge_allowed` refuses; `merge_authority` cannot be set via config file/env; no merge code path |
| 14 | Resource exhaustion safe stop | PASS | `ResourceMonitor` thresholds; `begin` BLOCKED + checkpoint; mid-run blockers skip dispatch and report BLOCKED |
| 15 | Crash then recovery restores state | PASS | `experiment` passed all checks; `test_recovery` suite green |
| + | Single bounded `run` entrypoint + watchdog | PASS | `RunController.run` with `Watchdog`; deadline detected at reconciliation, dispatch, completion |
| + | GitHub / owner-decision reconciliation | PASS | `Reconciler` read-only; gh available, owner decisions parsed, degrades safely when gh absent |
| + | ARGUS observability | PASS | append-only events + derived signals; telemetry failures never abort orchestration |
| + | Controlled interruption/recovery experiment | PASS | `experiments/interruption_recovery.py` produced machine-readable evidence, all checks pass |

## Findings by severity

### Blocker / High
None.

### Medium
None.

### Low
1. **Evidence-location mismatch for criterion 9.** The acceptance table in `docs/planning/ATHENA-ORCHESTRATION.md` cites `recovery.py` for "Blocked task reconsidered on change", but the actual re-evaluation logic lives in `state.py::reconsider_blocked` (invoked through `select_next`). Functionally satisfied; the citation should point at `state.py`.
2. **Criterion 6 wording vs. DEFERRED path.** When `begin` returns `DEFERRED`, `RunController.run` returns without writing a checkpoint. This is defensible (no UoW ran; the skip is recorded in `DEFERRED-INVOCATIONS.jsonl` and `EXECUTION-HISTORY.jsonl`), but "checkpoint after every invocation" is strictly true only for UoWs that acquire the lock. Worth stating explicitly in the doc.
3. **Interruption experiment bypasses the UoW evidence gates.** The experiment writes `reviews`/`verifications` directly into the store rather than through `uow.record_review`/`record_verification`/`complete_task`. The real gates are covered by `test_uow.py`, so this is an experiment-fidelity note, not an implementation defect.

### Informational
- `run --budget` can set a watchdog budget above 1500 s, but the UoW deadline (from `max_uow_seconds`) still caps work at 25 min via `assert_can_start_work`, so criterion 4 is unaffected.
- `_assert_artifact_is_live_head` degrades to a no-op when the repo is not a git checkout; acceptable for offline operation and inert in the real repository.

## Gaps / residual risk
- The doc correctly states THEMIS review and APOLLO verification were pending at the reviewed SHA. This review supplies THEMIS evidence for `6b9ffc8...`; APOLLO verification must still be recorded separately. A changed SHA invalidates this verdict.
- No end-to-end test drives the real OpenHands harness against a live GitHub repo; the `run` entrypoint was exercised locally with real `gh` read-back, which is strong but not identical to production scheduling.
- Authority enforcement is applied to delegation `paths` and to state writes; the engine itself performs no repository writes, so protected-path enforcement depends on delegated work honouring the contract. This is consistent with the design but should remain an explicit assumption.

## Reviewed SHA

`6b9ffc8cecc5ed1880cf1315f6cd83b7d74d4f33`
