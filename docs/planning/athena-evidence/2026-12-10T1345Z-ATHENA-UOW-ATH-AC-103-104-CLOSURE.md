# ATHENA UoW record — ATH-AC-103 / ATH-AC-104 assurance closure

Repository: anotherhale/intelligent-capability-standard
Branch: feat/athena-persistent-orchestration (PR #81, draft)
Artifact SHA (remediated/reviewed): 15f1c6bb7a5b131e114873f3b0814a3bfed6e512
Evidence base commit: 37f555db98df07e4c53a5fe33371b1d37d3ca78d
Execution: ATHENA-ICS-20261210T1305Z-154655 (start 9a62716, end 37f555d)
Assurance binding SHA: 9a627168d5ac8c7cb03355b41ff3d69b63426c9a

Recording authority: ATHENA orchestration only. This record reports what was
observed. It confers no merge, release, certification, deployment, or
integration authority. OD-10 remains OPEN — NOT ADOPTED; unattended integration
stays disabled.

## What this UoW closed

ATH-AC-103 (canonical THEMIS verdict) and ATH-AC-104 (fail-closed exact-SHA
gate) were remediated in code at 15f1c6b and the remediation was previously
reviewed and verified at that SHA. Both tasks were blocked on a single
structural problem: independent evidence named a SHA that was no longer the
branch head, because each assurance round produced a commit that moved the head
again. The engine's own fail-closed rule then refused the binding — correctly.

The UoW resolved that by re-binding assurance to the live head rather than
re-reviewing the code:

1. Two child executions, spawned before the re-bind, returned independent
   verdicts bound to the live head `9a62716`:
   - THEMIS (`agent-canvas:e49286bc`): APPROVE_WITH_NOTES at `9a62716`, with the
     delta `15f1c6b..9a62716` confirmed confined to `docs/planning/athena-evidence/`.
   - APOLLO (`agent-canvas:631a6481`): PASS at `9a62716`, full suite green, tree
     clean, delta documentation-only.
2. ATHENA registered the delegations against ATH-AC-103 and ATH-AC-104, recorded
   the child results with the evidence each child returned, then recorded the
   review and verification in the ledger bound to `9a62716`.
3. Each task's acceptance criterion was verified individually through
   `athena verify --completed-criterion`, then completed through
   `athena complete`. Both tasks now read COMPLETE in `TASK-LEDGER.json`.
4. The two closing reports were transcribed verbatim in-tree as
   `2026-12-10T1340Z-ATHENA-ASSURANCE-THEMIS-REVIEW-9a62716.md` and
   `2026-12-10T1340Z-ATHENA-ASSURANCE-APOLLO-VERIFY-9a62716.md`.

## Engine behaviour observed (fail-closed, not bypassed)

The following refusals occurred during the UoW and were resolved by supplying
real evidence, never by weakening the check:

| Attempt | Engine response |
|---|---|
| Delegate assurance before the task started | `assurance skill; task has not started, so there is no artifact to review` |
| Delegation result without evidence | `an assurance delegation must record the evidence its child returned` |
| Review naming the implementer skill | `a worker cannot review or approve its own work` |
| Verify with `--verified-sha` differing from the reviewed SHA | `verified SHA does not match the artifact SHA` |
| Verify before any review at the same SHA | `an independent review bound to the same SHA must be recorded first` |
| Complete with an unverified criterion | `cannot complete ... acceptance criteria unmet` |
| Transition directly to COMPLETE | `COMPLETE must be recorded through UnitOfWork.complete_task` |

That sequence is the ATH-AC-104 gate working end to end on live state, not a
description of it.

## Head movement during the UoW

The push of the docs commit was rejected because `origin` had advanced to
`f028c5f` ("Harden independence and adjudication scope checks"), which adds code
to `adjudication.py`, `uow.py`, `cli.py` and two test modules for ATH-AC-105 and
ATH-AC-106. The docs commit was rebased onto it and pushed as `37f555d`.

Consequence, stated plainly: the assurance binding above covers
`15f1c6b..9a62716` and does not cover the code in `f028c5f`. The PR head now
carries code that no independent reviewer has examined. A fresh THEMIS and
APOLLO cycle at `37f555d` is the required next step; it is recorded as the UoW
next action and remains an open gate.

## Verification actually run this UoW

- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools`
  at `9a62716`: 307 tests, OK.
- Same command at the rebased head `37f555d`: 312 tests, OK.

No other checks were run. Nothing in this record claims a check that was not
executed.

## State after the UoW

- ATH-AC-103: COMPLETE (review APPROVE_WITH_NOTES and verify PASS bound to `9a62716`).
- ATH-AC-104: COMPLETE (review APPROVE_WITH_NOTES and verify PASS bound to `9a62716`).
- ATH-AC-111: AWAITING_REVIEW. Its evidence was absorbed into ATH-AC-103 and
  ATH-AC-104, which are the tasks that own the work; an assurance-skill task
  cannot own completable implementation and the engine refuses to complete it.
- ATH-AC-105 and ATH-AC-106 remain READY in the ledger although `f028c5f`
  appears to implement them; they need verification before any status change.
- Durable state is on branch `athena/state`; this file and the two transcriptions
  are on the PR branch.

## Next concrete action

Dispatch independent THEMIS review and APOLLO verification at `37f555d`, covering
the code delta `f028c5f` plus the documentation commits, then re-run the
exact-SHA gate at that head. Do not merge: ATHENA holds no merge authority.
