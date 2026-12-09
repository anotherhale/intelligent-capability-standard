# ATHENA UoW handoff checkpoint

Durable handoff for the next scheduled invocation. JSON ledgers under `state/`
are authoritative; this file is the human-readable hint.

## Execution

| Field | Value |
|---|---|
| Execution ID | `ATHENA-ICS-20261209T0204Z-fde241` (+ manual coordination to 02:20Z) |
| Status | FINISHED |
| Branch | `feat/athena-persistent-orchestration` |
| Start SHA | `b9d0bd709b71184e9b84a601d0f196115e326b62` |
| End SHA | `b9d0bd709b71184e9b84a601d0f196115e326b62` |
| PR | #81 OPEN, draft, MERGEABLE |
| Lock | RELEASED |

## What was done this UoW

- Restored `.athena` durable state from `athena/state` (fresh clone had only main).
- Re-ran the full mechanical suite at `b9d0bd7`: compileall exit 0; 176 tests OK;
  skills 9/9; schedule `*/30` valid; authority-check ok; interruption/recovery
  experiment 10/10; bounded `run` COMPLETE with 9/9 dispatch probe and live
  GitHub reconciliation; lock released.
- Obtained and recorded an ATHENA-performed (NOT independent) APOLLO verification
  and THEMIS review: `docs/planning/athena-evidence/2026-12-09T0205Z-ATHENA-UOW-b9d0bd7.md`.
- Found and recorded a new blocker `ATH-AC-35`: the bounded `run` re-delegates a
  task selected in `AWAITING_REVIEW`, the transition is refused, yet the run
  reports `COMPLETE` while ARGUS health is `BLOCKED`.

## Blockers

- `ATH-AC-35` [READY][P1] — RunController must not attempt to delegate
  `AWAITING_REVIEW`/`AWAITING_VERIFICATION` tasks, and a failed dispatch must not
  yield run status `COMPLETE`. Repro in the ledger entry and evidence doc.
- Independent THEMIS review and APOLLO verification bound to an exact SHA are
  still outstanding. This UoW's review/verification were ATHENA-performed.

## Open task snapshot

- IN_PROGRESS: `ATH-AC-08`, `ATH-AC-15`
- AWAITING_REVIEW: `ATH-AC-05`, `ATH-AC-11`, `ATH-AC-14`, `ATH-AC-16`,
  `ATH-AC-17`, `ATH-AC-19`, `ATH-AC-20`, `ATH-AC-29`
- READY: `ATH-AC-35`

## Next recommended action

1. Fix `ATH-AC-35`: in `RunController._execute`, do not delegate tasks in
   `AWAITING_REVIEW`/`AWAITING_VERIFICATION` (emit a review/verify-needed signal);
   make the completion verdict non-`COMPLETE` when the sole dispatch failed; and
   avoid persisting a delegation row for a refused transition. Add a regression
   test whose ledger holds only an `AWAITING_REVIEW` task.
2. Re-run the full suite and the interruption/recovery experiment at the new SHA.
3. Obtain a genuinely independent THEMIS review and APOLLO verification bound to
   the new SHA (separate reviewer, not the coordinator).

Recovery rule: reconcile this checkpoint against the repository and GitHub before
acting. Do not restart interrupted work from scratch. Unattended integration and
merge remain DISABLED (OD-10 OPEN).
