# APOLLO Independent Verification — ATH-AC-46, ATH-AC-47, ATH-AC-48

- **Artifact SHA:** `fea32ee5e7101ec7683cfd2c66f0f7c9c034b952`
- **Worktree:** `/private/tmp/athena-verify-fea32ee5e7101ec7683cfd2c66f0f7c9c034b952` (detached at the artifact)
- **Verifier:** APOLLO (independent, read-only). No tracked files modified; only this report and ephemeral `/tmp` files were written.
- **Scope:** the three acceptance criteria below plus one full-suite run. The claim that a run budget larger than the harness budget is rejected was **not** tested (it is not a repository requirement).

## Worktree state

`git status --porcelain` **before** verification:
```
(empty — clean)
```
`git status --porcelain` **after** verification:
```
(empty — clean)
```
`git rev-parse HEAD` before and after: `fea32ee5e7101ec7683cfd2c66f0f7c9c034b952` (unchanged).

---

## 1) Full suite — PASS

Command:
```
cd /private/tmp/athena-verify-fea32ee5e7101ec7683cfd2c66f0f7c9c034b952 && \
  PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools
```
Actual result (verbatim tail):
```
............................................................................................................................................................................................................
----------------------------------------------------------------------
Ran 204 tests in 1.400s

OK
```
Exit code `0`. **Exact test count: 204. Result: OK (all pass, 0 failures, 0 errors).**

---

## 2) ATH-AC-46 — PASS

**Criterion:** "uow gate requires matched delegation task_id and parent_execution_id and compares delegation evidence with the review record; regression test asserts a mismatch is refused".

**Code path — `tools/athena/uow.py::_require_independent_delegated_execution` (lines 136–200).** The gate:
- Requires a non-empty child execution id and rejects self-attestation (child == recording execution) — lines 156–165.
- Finds a `SUCCEEDED` delegation of the same skill for that child — lines 166–177.
- **Requires matched `parent_execution_id == self.execution_id` and matched `task_id`** — lines 178–192:
  ```python
  match = next(
      (
          d
          for d in same_child
          if d.parent_execution_id == self.execution_id
          and (task_id is None or d.task_id == task_id)
      ),
      None,
  )
  if match is None:
      raise StateError(...)
  ```
- **Compares the recorded verdict evidence against the delegation's own recorded evidence**, refusing when there is no overlap — lines 193–200:
  ```python
  if evidence and match.evidence:
      overlap = set(evidence) & set(match.evidence)
      if not overlap:
          raise StateError(...)
  ```

Both gate call sites forward the task id and the review/verification evidence, so the comparison actually runs:
- `record_review` → `self._require_independent_delegated_execution(reviewer_skill, reviewer_execution_id, "reviewer", task_id=task_id, evidence=evidence)` (uow.py:579).
- `record_verification` → `self._require_independent_delegated_execution(verifier_skill, verifier_execution_id, "verifier", task_id=task_id, evidence=evidence)` (uow.py:675).

**Regression tests (mismatch is refused) — command and result:**
```
PYTHONPATH=tools python3 -m unittest -v \
  athena.tests.test_uow.UnitOfWorkTests.test_review_requires_distinct_delegated_execution \
  athena.tests.test_uow.UnitOfWorkTests.test_review_rejects_delegation_bound_to_another_task \
  athena.tests.test_uow.UnitOfWorkTests.test_review_rejects_delegation_from_another_execution \
  athena.tests.test_uow.UnitOfWorkTests.test_review_rejects_evidence_absent_from_delegation_result
```
Actual result:
```
test_review_requires_distinct_delegated_execution ... ok
test_review_rejects_delegation_bound_to_another_task ... ok
test_review_rejects_delegation_from_another_execution ... ok
test_review_rejects_evidence_absent_from_delegation_result ... ok

Ran 4 tests in 0.082s
OK
```
These cover, respectively: distinct-child requirement; **task_id mismatch refused**; **parent_execution_id mismatch refused**; and **evidence mismatch refused** (while the matching evidence is accepted and the task advances to `AWAITING_VERIFICATION`). Exit code `0`.

**Verdict: PASS.**

---

## 3) ATH-AC-47 — PASS

**Criterion:** "evidence table cites distinct-child experiment and structured budget error tests; run emits a non-productive status when nothing was dispatched".

**Evidence-table rows in `docs/planning/ATHENA-ORCHESTRATION.md` (quoted verbatim):**

Distinct-child experiment (row 16):
```
| 16 | Recovery records review/verification through a distinct delegated child | `experiments/interruption_recovery.py`, `uow.py` independence gate, `test_run.py::test_interruption_recovery_uses_distinct_child_evidence`, `test_uow.py` distinct-child gate regressions |
```

Structured budget-error tests (row 17):
```
| 17 | Invalid budget is rejected with a structured error | `run.py` `ConfigError`, `test_cli.py::test_run_rejects_non_positive_budget_with_structured_error`, `test_run.py::test_budget_overrun_never_reports_complete` |
```

Non-productive status when nothing dispatched (row 18):
```
| 18 | A run that dispatches no work never reports a productive status | `run.py` (`IDLE` / `AWAITING_REVIEW` / `DISPATCH_FAILED` / `RUN_DEADLINE_EXCEEDED`), `test_run.py::test_run_with_no_eligible_work_reports_idle_not_complete`, `test_run.py::test_review_only_ledger_defers_instead_of_redelegating`, `test_run.py::test_deadline_skipped_dispatch_never_reports_complete` |
```
(The cited experiment file exists: `tools/athena/experiments/interruption_recovery.py`.)

**Code — non-productive status when nothing is dispatched** (`tools/athena/run.py`, lines 321–326):
```python
elif task is None:
    # A bounded run that selected and dispatched no work has not
    # produced anything: reporting COMPLETE would overstate the outcome.
    report["status"] = "IDLE"
else:
    report["status"] = "COMPLETE"
```
`COMPLETE` is reached only in the final `else`, i.e. only when `task is not None` (work was selected/dispatched). When `task is None` the run reports `IDLE`; the earlier branches report `RUN_DEADLINE_EXCEEDED`, `BLOCKED`, `DISPATCH_FAILED`, or `AWAITING_REVIEW` — none of which is `COMPLETE`.

**Test proving it — command and result:**
```
PYTHONPATH=tools python3 -m unittest -v athena.tests.test_run.RunTests.test_run_with_no_eligible_work_reports_idle_not_complete
```
Actual result:
```
test_run_with_no_eligible_work_reports_idle_not_complete ... ok

Ran 1 test in 0.005s
OK
```
The test (test_run.py:384–391) asserts, on an empty ledger, `report["status"] == "IDLE"`, `!= "COMPLETE"`, and `report["dispatched"] is None`.

**Cited evidence tests — command and result:**
```
PYTHONPATH=tools python3 -m unittest -v \
  athena.tests.test_cli.CliTests.test_run_rejects_non_positive_budget_with_structured_error \
  athena.tests.test_run.RunTests.test_budget_overrun_never_reports_complete \
  athena.tests.test_run.RunTests.test_interruption_recovery_uses_distinct_child_evidence
```
Actual result:
```
test_run_rejects_non_positive_budget_with_structured_error ... ok
test_budget_overrun_never_reports_complete ... ok
test_interruption_recovery_uses_distinct_child_evidence ... ok

Ran 3 tests in 0.025s
OK
```
Exit code `0`.

**Verdict: PASS.**

---

## 4) ATH-AC-48 — PASS

**Criterion:** "delegate can attach a review/verification delegation to an already-started task without relabelling its frozen author or forcing an illegal transition".

**Fix — `tools/athena/delegation.py`:**

`ASSURANCE_SKILLS` (line 38):
```python
ASSURANCE_SKILLS = frozenset({"themis-independent-pr-review", "apollo-verification"})
```

Skip branch in `DelegationService.delegate` (lines 148–160):
```python
if contract.skill in ASSURANCE_SKILLS:
    # Review and verification attach to an artifact an implementation
    # task already produced. They neither own nor relabel that work, so
    # the task keeps its status and its frozen author.
    pass
elif task.status not in st.TERMINAL_STATUSES:
    self.store.tasks.transition(
        contract.task_id,
        st.DELEGATED,
        execution_id=parent_execution_id,
        assigned_skill=contract.skill,
        next_action=f"await result from {contract.skill}",
    )
```
For assurance skills the delegation row is still added (line 163) but no `transition` to `DELEGATED` occurs, so the task keeps its status and its frozen `author_skill`/`assigned_skill`.

**Two ATH-AC-48 regression tests — command and result:**
```
PYTHONPATH=tools python3 -m unittest -v \
  athena.tests.test_delegation.DelegationContractTests.test_assurance_delegation_on_awaiting_review_task_keeps_author_and_status \
  athena.tests.test_delegation.DelegationContractTests.test_assurance_delegation_on_started_task_does_not_trip_frozen_author
```
Actual result:
```
test_assurance_delegation_on_awaiting_review_task_keeps_author_and_status ... ok
test_assurance_delegation_on_started_task_does_not_trip_frozen_author ... ok

Ran 2 tests in 0.007s
OK
```
The first asserts a THEMIS review delegation on an `AWAITING_REVIEW` task keeps `status == AWAITING_REVIEW` and both `assigned_skill` and `author_skill == hephaestus-engineering`. The second asserts an APOLLO verification delegation on a started (`DELEGATED`) task keeps `assigned_skill` and `author_skill == hephaestus-engineering` without tripping the frozen-author guard.

**Negative control (in-memory patch, no file changes).** A throwaway script (`/tmp/athena-evidence-acon48-negative.py`) set `athena.delegation.ASSURANCE_SKILLS = frozenset()` in-process and re-ran the same two tests:
```
NEGATIVE_CONTROL_FAILURES=0 ERRORS=2
```
Both tests error with:
```
athena.errors.StateError: task T1 has started as 'hephaestus-engineering'; its assigned skill
cannot be relabelled without owner authorization
```
This proves the `ASSURANCE_SKILLS` skip branch is load-bearing: without it the two tests fail (frozen-author relabel / illegal transition), and with it they pass.

**Verdict: PASS.**

---

## Summary

| Criterion | Verdict | Key evidence |
|-----------|---------|--------------|
| Full suite | PASS | `Ran 204 tests … OK` (exit 0) |
| ATH-AC-46 | PASS | gate uow.py:136–200 (matched task_id + parent_execution_id + evidence compare); 4 regression tests OK |
| ATH-AC-47 | PASS | evidence rows 16/17/18 quoted; `IDLE` branch run.py:321–326; IDLE test + 3 cited tests OK |
| ATH-AC-48 | PASS | `ASSURANCE_SKILLS` line 38 + skip branch 148–160; 2 tests OK; negative control errors=2 |

**Overall verdict: PASS.**

---

**Validity bound:** This verdict applies **only** to artifact SHA `fea32ee5e7101ec7683cfd2c66f0f7c9c034b952`. Any change to the SHA invalidates this verification and requires a fresh, independent re-run. This is APOLLO test-level evidence; it is not certification and does not confer merge authority.
