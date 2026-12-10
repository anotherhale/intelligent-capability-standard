# ATHENA remediation evidence — ATH-AC-58 / ATH-AC-59

- **Artifact SHA:** `2d7880722a8762d80132b0bef897a902a69054f5`
- **Branch:** `feat/athena-persistent-orchestration` (draft PR #81)
- **Scope:** remediate THEMIS/APOLLO findings at `efc17ac03c11fd7a25e063eeea1795d056c88e0f`
  for ATH-AC-58 (hold enforcement) and ATH-AC-59 (doc corrections + owner brief)
- **Author:** ATHENA (orchestration), implementing bounded HEPHAESTUS work
- **Nature:** implementation evidence only. This is **not** an independent
  THEMIS review or APOLLO verification, and it confers no integration authority.

## Findings addressed

THEMIS `2026-12-09T2017Z-THEMIS-REVIEW-efc17ac.md` and APOLLO
`2026-12-09T2018Z-APOLLO-VERIFY-efc17ac.md` reported:

1. **[HIGH] F1 / ATH-AC-53** — a decided stopping disposition did not gate
   selection/adoption/delegation; a stopped high-priority task was selected and
   starved other eligible work.
2. **[MEDIUM] adopt_task** — refused `PENDING` but not stopping decisions.
3. **[MEDIUM] checkpoint/report/recovery next_task** — computed without the hold.
4. **[MEDIUM] CLI `task select`** — bypassed the held-aware selection.
5. **[HIGH/MEDIUM] `delegate`** — could start work under a `PENDING` or stopping
   decision.
6. **[F2 / ATH-AC-54]** — guide falsely claimed `--budget` was clamped.
7. **[ATH-AC-59]** — guide claims did not match enforced behaviour; the OD-10
   owner-authority contradiction needed an owner decision brief.

## Changes at `2d78807`

- `tools/athena/adjudication.py` — added `stopping_task_ids()` and
  `held_task_ids()` (open request ∪ latest decided stopping disposition).
- `tools/athena/uow.py` — single `_assert_task_not_held()` gate used by
  `select_task`, `adopt_task`, `delegate`, checkpoint and finish; every
  `select_next` call now receives `held_task_ids()`.
- `tools/athena/run.py` — caller budget clamped to `harness_budget_seconds`;
  `adjudication_held` reports the full live hold set and `adjudication_blocked`
  reports the actual disposition (`PENDING` or the stopping disposition).
- `tools/athena/cli.py` — `task select` routes through `uow.select_task()`.
- `tools/athena/recovery.py` — recovery `next_task` excludes held work.
- `tools/athena/state.py` — hold docstrings corrected.
- `tools/athena/tests/test_adjudication.py` — new
  `DecidedStoppingDispositionGatesWorkTests` (6 tests): selection, non-starvation
  of other eligible work, adoption, delegation, completion, run reporting.
- `tools/athena/tests/test_run.py` — explicit budget clamp regression test.
- `docs/planning/ATHENA-ORCHESTRATION.md` — corrected budget/held sections and
  added requirement-to-code/test rows 26–27.
- `docs/planning/athena-evidence/2026-12-09T2050Z-OWNER-DECISION-BRIEF-OD10.md`
  — owner decision brief for the OD-10 contradiction (owner-reserved; not
  resolved by any agent).

## Checks actually run

```
cd tools && python3 -m unittest discover -s athena/tests -t .
Ran 241 tests in 1.530s
OK
```

241 = 234 prior + 6 stopping-disposition tests + 1 budget-clamp test.

Focused run of the new class:

```
python3 -m unittest athena.tests.test_adjudication.DecidedStoppingDispositionGatesWorkTests -v
6 tests ... ok
```

No other checks were run. No live multi-worker or destructive resource
experiment was performed for this remediation.

## Assurance status

- Prior THEMIS/APOLLO verdicts bound to `efc17ac` **do not transfer** to
  `2d78807`.
- A fresh independent THEMIS review and APOLLO verification of `2d78807` (or the
  final PR head) remain **required** before final assessment.
- OD-10 remains **OPEN — NOT ADOPTED**. No merge, release, certification,
  deployment, or governance authority is created by this change.
