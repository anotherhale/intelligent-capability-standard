# UoW REPORT — ATHENA-ICS-20261208T2100Z-a1b2c3 — checkpoint (2026-12-08T20:11:34.594062+00:00)

## Scope
Close ATH-AC-05 (fresh independent review + verification evidence) and ATH-AC-24
(watchdog must never report COMPLETE when budget expired) for PR #81.

## Branch / SHAs
- Branch: feat/athena-persistent-orchestration
- Fix: 3c2b0a029b895b7cf667529dfbe43649fd1e3d39 (ATH-AC-24 code + regression test)
- Evidence commit: 2816700 (live HEAD, PR #81 head)
- State persisted to athena/state at this commit.

## Work completed
- Recovered state from athena/state; reconciled with live tree.
- Confirmed ATH-AC-24 code fix + regression test at 3c2b0a029b895b7cf667529dfbe43649fd1e3d39.
- Recorded THEMIS independent review: PASS_WITH_NITS (conv df0d1d2d-b9c6-45b5-90bc-7b28fd105be8);
  tools/ byte-identical between 3c2b0a029b895b7cf667529dfbe43649fd1e3d39 and HEAD 2816700ee1eed0fe8280f7659e0ef62beaa99662.
- APOLLO v1 (conv 3ac856f5-ae92-43ac-a7b9-5a406ef58d66) correctly REFUSED at precondition
  (HEAD 2816700ee1eed0fe8280f7659e0ef62beaa99662 != requested 3c2b0a029b895b7cf667529dfbe43649fd1e3d39). Re-dispatched APOLLO v2 (conv 869c7a9e-5ec2-446b-8440-18026b7e9e95)
  bound to exact live HEAD 2816700ee1eed0fe8280f7659e0ef62beaa99662: VERIFIED.
- ATH-AC-24 and ATH-AC-05 set COMPLETE with review+verification evidence.

## Evidence (actually obtained)
- Full suite: 165 tests OK (both THEMIS and APOLLO).
- Negative control: pre-fix run.py makes the new test FAIL ('COMPLETE'=='COMPLETE');
  restored run.py byte-identical to HEAD after.
- Runtime: `run --budget 1` => status RUN_DEADLINE_EXCEEDED, exit 1, budget expired.
- Capability smoke: skills ok; schedule --validate ok; authority-check --merge REFUSES (OD-10); experiment passed True.
- .athena isolated during APOLLO runtime test (/tmp/apollo2).

## Blockers / open
- OD-10 OPEN: no standing merge authority. Merge, release, certification disabled.
- Residual (reported, not a criterion failure): durable CURRENT.json status remains
  FINISHED while stdout verdict is RUN_DEADLINE_EXCEEDED; only stdout/SIGNALS/EVENTS show the breach.

## Next concrete action
- Owner review of PR #81. Do NOT merge. Optional: align durable CURRENT.status with
  RUN_DEADLINE_EXCEEDED in a future task (out of ATH-AC-24 stdout scope).

## Known tooling hazard
- Heredocs corrupt under the terminal buffer (recorded as ATH-AC-28). Use file_editor scripts.
