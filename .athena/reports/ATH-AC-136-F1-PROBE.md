# ATH-AC-136 — Assurance-role separation negative probe (F1)

Artifact under test: `fa7d76f7a6f57d164ea2740cee3b201545988ef8`
(`feat/athena-persistent-orchestration`). Recorded by ATHENA execution
`ATHENA-ICS-20261210T1707Z-60b07f`.

## Sub-criterion A — one child cannot serve both assurance gates (DEMONSTRATED)

### Unit tests (deterministic, tagged ATH-AC-136)

Command:
```
python3 -m unittest -v \
  tools.athena.tests.test_uow.UnitOfWorkTests.test_review_requires_distinct_delegated_execution \
  tools.athena.tests.test_uow.UnitOfWorkTests.test_one_child_cannot_serve_both_assurance_roles \
  tools.athena.tests.test_state.TaskTransitionTests.test_completion_refuses_one_child_for_both_assurance_roles
```
Result at `fa7d76f`: `Ran 3 tests in 0.076s ... OK`
- `test_review_requires_distinct_delegated_execution` ... ok
- `test_one_child_cannot_serve_both_assurance_roles` ... ok
  (docstring: "ATH-AC-136 / THEMIS F1: one child cannot supply both verdicts.")
- `test_completion_refuses_one_child_for_both_assurance_roles` ... ok
  (docstring: "ATH-AC-136 / THEMIS F1: a ledger seeded outside UnitOfWork is re-checked.")

### Source guard (completion-time re-check)

`tools/athena/state.py` re-checks that the recorded review and verification cite
distinct child executions, raising `StateError` otherwise (so a ledger seeded
outside UnitOfWork still cannot attest two roles from one execution).

### Live CLI negative probe (fresh, isolated state `/tmp/probe-fa7d76f/state`)

Setup: init -> begin UoW -> add task PROBE-1 (ready) -> select -> IN_PROGRESS ->
delegate `themis-independent-pr-review` to `CHILD-A` -> record SUCCEEDED with
evidence -> record review by `CHILD-A`.

Observed (fresh run):
- `review --reviewer-execution-id CHILD-A` -> accepted (THEMIS gate satisfied by CHILD-A; reviews recorded).
- `verify --verifier-execution-id CHILD-A` -> **rejected**:
  `StateError: verifier execution 'CHILD-A' is not traceable to a SUCCEEDED
  delegation of apollo-verification`.

Interpretation: the orchestration refuses to let one child execution attest both
roles. Two independent mechanisms enforce the invariant:
  (a) the delegation ledger maps a child execution to a single skill row; and
  (b) completion re-checks that review and verification cite distinct child executions.

Sub-criterion A: **PASS at `fa7d76f`.**

## Sub-criterion B — an assurance-skill delegation cannot satisfy the implementer gate

Not yet demonstrated with a dedicated probe in this UoW. Remains open for a
follow-up bounded probe.

## Conclusion

ATH-AC-136 is PARTIALLY COMPLETE: the F1 "one child, both gates" separation is
demonstrated by three unit tests and a live CLI negative probe at `fa7d76f`;
the implementer-gate sub-criterion remains to be probed.
