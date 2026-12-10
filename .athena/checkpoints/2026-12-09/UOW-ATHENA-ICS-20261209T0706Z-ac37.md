# UoW checkpoint — ATHENA-ICS-20261209T0706Z-ac37

- **Task:** ATH-AC-37 — review/verification must come from a distinct delegated child (THEMIS B1 structural remediation).
- **Branch:** `feat/athena-persistent-orchestration`
- **Start SHA:** `c26fde289d95a7df35cd32bbd5fde8b1655af05a`
- **Code candidate SHA:** `aaceabf643bb3bf9089f9b2e04c6b0f84d569a56`
- **Branch head (with evidence doc):** `1dab34b18636c49d7ebd150e59a85e8026fcd602`
- **Phase:** CHECKPOINT · **Status:** FINISHED

## Completed

- Implemented ATH-AC-37 in `tools/athena/uow.py` (`record_review` / `record_verification`
  now require a `reviewer_execution_id` / `verifier_execution_id` that is present, distinct
  from the recording execution, and traceable to a SUCCEEDED THEMIS/APOLLO delegation).
- Propagated fields through `tools/athena/cli.py`.
- Added regression test `test_review_requires_distinct_delegated_execution` and updated
  positive-path fixtures in `tools/athena/tests/test_uow.py`.
- Confirmed B2 tracked-state resolved at `83df242` (0 tracked `.athena` paths, `.gitignore`
  entry, docs accurate, `RuntimeStateIsNotTrackedTests`).
- Checks: compileall OK; full suite 196 tests OK; recovery/run subset 26 tests OK
  (nine-skill dispatch, interruption/recovery experiment, watchdog deadline, resource block).
- Committed `aaceabf` (code) and `1dab34b` (evidence doc); pushed to PR #81 branch.

## Blockers / not done

- Independent THEMIS review and APOLLO verification were **not** run at `aaceabf`: the local
  delegation backend (`localhost:8001`) is unreachable (`curl` exit 7, HTTP 000). Prior
  THEMIS/APOLLO evidence stays bound to `639b490`/`83df242` and does not transfer.
- Merge remains disabled (OD-10/OD-11; PR #81 provisionally Class C/mixed).

## Next concrete action

Dispatch THEMIS at `1dab34b` (code `aaceabf`), then APOLLO at the same SHA only after PASS;
record both with real delegated child execution ids via `athena review` / `athena verify`.
