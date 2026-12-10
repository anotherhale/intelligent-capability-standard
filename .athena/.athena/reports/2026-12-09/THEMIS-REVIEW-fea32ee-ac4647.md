# THEMIS Independent Review — ATH-AC-46 and ATH-AC-47

- Reviewer: THEMIS (read-only, independent)
- Artifact SHA under review: `fea32ee5e7101ec7683cfd2c66f0f7c9c034b952`
- Worktree: `/private/tmp/athena-review-fea32ee5e7101ec7683cfd2c66f0f7c9c034b952` (detached at the artifact)
- Review date: 2026-12-09

## Worktree state

Before any command:

```
$ cd /private/tmp/athena-review-fea32ee5e7101ec7683cfd2c66f0f7c9c034b952 && git rev-parse HEAD && git status --porcelain
fea32ee5e7101ec7683cfd2c66f0f7c9c034b952
(no output = clean)
```

After all commands (including the full suite and manual probes):

```
$ git status --porcelain
(no output = clean)
$ git rev-parse HEAD
fea32ee5e7101ec7683cfd2c66f0f7c9c034b952
```

The worktree was clean before and after. No tracked file was modified. Adversarial mutation testing was done on a throwaway copy under `/tmp`, never in the worktree.

---

## ATH-AC-46 — verdict: PASS

Criterion: "uow gate requires matched delegation task_id and parent_execution_id and compares delegation evidence with the review record; regression test asserts a mismatch is refused".

### Code inspection

`tools/athena/uow.py`, `_require_independent_delegated_execution` (lines 136–200), called from `record_review` at lines 579–581 with `task_id=task_id, evidence=evidence`.

The gate enforces, in order:

1. A child execution id is required (lines 156–160).
2. The child must be distinct from the recording execution:
   ```python
   if child_execution_id == self.execution_id:
       raise StateError(... "self-attested evidence is not independent")
   ```
   (lines 161–165)
3. The child must trace to a `SUCCEEDED` delegation of the **exact** reviewer skill:
   ```python
   same_child = [
       d for d in self.store.delegations.load()
       if d.child_execution_id == child_execution_id
       and d.skill == skill
       and d.result_status == st.RESULT_SUCCEEDED
   ]
   if not same_child: raise StateError(...)
   ```
   (lines 166–177)
4. The delegation must match the current `parent_execution_id` **and** `task_id`:
   ```python
   match = next((d for d in same_child
                 if d.parent_execution_id == self.execution_id
                 and (task_id is None or d.task_id == task_id)), None)
   if match is None: raise StateError(...)
   ```
   (lines 178–192)
5. When both the delegation and the review record carry evidence, at least one item must overlap:
   ```python
   if evidence and match.evidence:
       overlap = set(evidence) & set(match.evidence)
       if not overlap: raise StateError(...)
   ```
   (lines 193–200)

All four required conditions are present.

### Regression tests run

```
$ PYTHONPATH=tools python3 -m unittest -v \
    athena.tests.test_uow.UnitOfWorkTests.test_review_requires_distinct_delegated_execution \
    athena.tests.test_uow.UnitOfWorkTests.test_review_rejects_delegation_bound_to_another_task \
    athena.tests.test_uow.UnitOfWorkTests.test_review_rejects_delegation_from_another_execution \
    athena.tests.test_uow.UnitOfWorkTests.test_review_rejects_evidence_absent_from_delegation_result
```

Result:

```
test_review_requires_distinct_delegated_execution ... ok
test_review_rejects_delegation_bound_to_another_task ... ok
test_review_rejects_delegation_from_another_execution ... ok
test_review_rejects_evidence_absent_from_delegation_result ... ok
----------------------------------------------------------------------
Ran 4 tests in 0.079s
OK
```

What each test asserts:

- `test_review_requires_distinct_delegated_execution` (`test_uow.py:295`): no child id is refused; the recording execution id is refused; an untraceable `ghost` child is refused; a distinct, delegation-backed child is accepted.
- `test_review_rejects_delegation_bound_to_another_task` (`test_uow.py:344`): a `SUCCEEDED` THEMIS delegation for task `T2` is refused when recording review for `T1`.
- `test_review_rejects_delegation_from_another_execution` (`test_uow.py:367`): a `SUCCEEDED` THEMIS delegation under `other-execution` is refused for the current execution.
- `test_review_rejects_evidence_absent_from_delegation_result` (`test_uow.py:390`): review evidence `"THEMIS: pass"` is refused when the delegation recorded `"THEMIS: returned finding F1"`; the matching evidence is accepted.

### Adversarial mutation check (proves tests are not vacuous)

On a copy at `/tmp/mutant-tools` (worktree untouched):

- Removed the `parent_execution_id`/`task_id` match (replaced with `if True`):
  ```
  test_review_rejects_delegation_bound_to_another_task ... FAIL
  AssertionError: StateError not raised
  test_review_rejects_delegation_from_another_execution ... FAIL
  AssertionError: StateError not raised
  ```
- Restored the copy and disabled only the evidence-overlap branch (`if False and evidence and match.evidence:`):
  ```
  test_review_rejects_evidence_absent_from_delegation_result ... FAIL
  AssertionError: StateError not raised
  ```

Both mismatch tests fail when their guard is removed, so the regression tests genuinely exercise the gate.

---

## ATH-AC-47 — verdict: PASS (with a LOW finding)

Criterion: "evidence table cites distinct-child experiment and structured budget error tests; run emits a non-productive status when nothing was dispatched".

### Evidence-table rows (`docs/planning/ATHENA-ORCHESTRATION.md`, lines 150–151)

Row 16 — distinct-child interruption/recovery experiment:

```
| 16 | Recovery records review/verification through a distinct delegated child | `experiments/interruption_recovery.py`, `uow.py` independence gate, `test_run.py::test_interruption_recovery_uses_distinct_child_evidence`, `test_uow.py` distinct-child gate regressions |
```

Row 17 — structured budget error:

```
| 17 | Invalid budget is rejected with a structured error | `run.py` `ConfigError`, `test_cli.py::test_run_rejects_non_positive_budget_with_structured_error`, `test_run.py::test_budget_overrun_never_reports_complete` |
```

Both rows are present. The rows are accurate as citations. Note (LOW): the structured-budget-error test cited in row 17 exercises only `--budget 0`, not a negative value (see findings).

### Code inspection (`tools/athena/run.py`)

The final status block (lines 299–326) never falls through to `COMPLETE` when nothing was dispatched:

```python
if self.watchdog.expired or dispatch_skipped:
    report["status"] = "RUN_DEADLINE_EXCEEDED"
elif blocked:
    report["status"] = "BLOCKED"
elif dispatch_failed:
    report["status"] = "DISPATCH_FAILED"
elif deferred_for_review and task is None:
    report["status"] = "AWAITING_REVIEW"
elif task is None:
    # A bounded run that selected and dispatched no work has not
    # produced anything: reporting COMPLETE would overstate the outcome.
    report["status"] = "IDLE"
else:
    report["status"] = "COMPLETE"
```

`IDLE` is emitted when no task was selected. `run()` also rejects non-positive budgets before any work (lines 100–105): `budget_seconds <= 0` raises `ConfigError`.

### Tests run

```
$ PYTHONPATH=tools python3 -m unittest -v \
    athena.tests.test_run.RunTests.test_run_with_no_eligible_work_reports_idle_not_complete \
    athena.tests.test_run.RunTests.test_interruption_recovery_uses_distinct_child_evidence \
    athena.tests.test_run.RunTests.test_budget_overrun_never_reports_complete \
    athena.tests.test_cli.CliTests.test_run_rejects_non_positive_budget_with_structured_error
```

Result:

```
test_run_with_no_eligible_work_reports_idle_not_complete ... ok
test_interruption_recovery_uses_distinct_child_evidence ... ok
test_budget_overrun_never_reports_complete ... ok
test_run_rejects_non_positive_budget_with_structured_error ... ok
----------------------------------------------------------------------
Ran 4 tests in 0.030s
OK
```

`test_run_with_no_eligible_work_reports_idle_not_complete` asserts `status == "IDLE"`, `status != "COMPLETE"`, `task_selected is None`, and `dispatched is None` on an empty ledger.

### Direct experiment output

```
$ PYTHONPATH=tools python3 -c "from athena.experiments.interruption_recovery import run_experiment; ..."
passed= True
PASS - first invocation acquires the lock
PASS - task is delegated before the crash
PASS - crashed lease is left behind as HELD
PASS - recovery invocation acquires the lock
PASS - previous UoW is marked interrupted
PASS - partial task is preserved, not restarted
PASS - orphaned delegation is expired, not lost
PASS - completed task is not selected
PASS - review with orchestrator execution id is rejected by the independence gate
PASS - review is recorded from a distinct THEMIS child
PASS - task completes through the gated evidence path
PASS - completed task is not repeated
PASS - recovery checkpoint is written
reviewer_execution_id= themis-child-0001
recovered_execution_id= ATHENA-ICS-20260101T0016Z-78f87d
verifier_execution_id= apollo-child-0001
```

The reviewer and verifier child ids are distinct from the recovered execution id.

### Negative-budget probe (not covered by a test)

```
$ PYTHONPATH=tools python3 -m athena --state-dir /tmp/ac47-state --repo . run --objective probe --budget -5
{
  "detail": "watchdog budget must be a positive number of seconds; got -5",
  "error": "ConfigError",
  "ok": false
}
```

The behavior is correct (structured `ConfigError`), but no regression test asserts a negative value.

---

## Full suite

```
$ cd /private/tmp/athena-review-fea32ee5e7101ec7683cfd2c66f0f7c9c034b952 && PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools
............................................................................................................................................................................................................
----------------------------------------------------------------------
Ran 204 tests in 1.426s

OK
```

204 tests pass, matching the "204 tests" claim in the document header.

---

## Findings

### LOW — Negative budget has no regression test
- Location: `tools/athena/tests/test_cli.py:119-123`; cited by `docs/planning/ATHENA-ORCHESTRATION.md:151`.
- Evidence: `test_run_rejects_non_positive_budget_with_structured_error` calls only `self.run_cli("run", "--budget", "0")`. `grep` found no test passing a negative budget.
- Impact: behavior is correct (`run.py:100-105` rejects `<= 0`; manual probe returns `ConfigError` for `-5`), but the negative case is not locked by a test. A future change that special-cases `0` would not be caught.

### LOW — Evidence-overlap binding is conditional on the delegation having evidence
- Location: `tools/athena/uow.py:193-200`.
- Evidence: the overlap check is guarded by `if evidence and match.evidence:`. `DelegationLedger.record_result` (`tools/athena/delegation.py:166-177`) treats `evidence` as optional, so a `SUCCEEDED` delegation recorded with empty evidence passes any review evidence.
- Impact: the "compares delegation evidence with the review record" property holds only when the child recorded evidence. This is documented in the gate docstring, but it is a residual weakening worth noting; it does not affect the mismatch regression tests, which supply delegation evidence.

### INFO — Row 17 cites one structured-error test plus one overrun test
- Location: `docs/planning/ATHENA-ORCHESTRATION.md:151`.
- Evidence: `test_run.py::test_budget_overrun_never_reports_complete` is an overrun/deadline test, not a structured-budget-error test. The plural "tests" in the criterion is therefore only partly structured-error coverage (the `--budget 0` case).

No blocking correctness or security defect was found in either criterion.

---

## Overall verdict: APPROVE

Both criteria are substantiated by code and by passing, non-vacuous regression tests. The findings above are LOW/INFO and do not block.

This verdict applies **only** to `fea32ee5e7101ec7683cfd2c66f0f7c9c034b952`. Any change to the SHA invalidates it and requires fresh independent review.
