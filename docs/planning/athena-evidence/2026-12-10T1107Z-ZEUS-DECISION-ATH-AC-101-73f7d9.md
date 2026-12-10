# ZEUS decision — ATH-AC-101 gap-bearing verification vocabulary

- Decision ID: `ZEUS-20261210T1105Z-73f7d9`
- Timestamp: 2026-12-10T11:05Z
- Repository: anotherhale/intelligent-capability-standard
- Task: ATH-AC-101
- PR: #81 (`feat/athena-persistent-orchestration`, draft)
- Artifact SHA under discussion: `17e736edec57a36000aa29fb23dcbe755a8d508f`
- Disposition: `CONDITIONAL` (requested as DECIDED_WITH_CONDITIONS; the engine records
  its canonical disposition, option A subject to the conditions below)
- Authority class: delegated decision (not an owner decision)
- Merge authority granted: no

## Question

Should a gap-bearing verification verdict (`VERIFIED_WITH_GAPS`) permit task
completion, or must disclosed verification gaps block completion until closed?

## Governing sources

1. `AGENTS.md` — a declaration is not proof; evidence, verification and conformance
   are distinct; passing tests are not automatically certification.
2. Orchestration directive §6 — a missing independent verification remains an
   unresolved gate.
3. Orchestration directive §11 — completion requires demonstrated behaviour, not code
   presence.
4. `ZEUS-20261210T0308Z-ccb2b2` — evidence records bind to exact SHAs.
5. `ZEUS-20261210T0517Z-fbd4c1` — a notes-bearing review verdict is not a clean pass
   for gate purposes.

## Options considered

| Option | Meaning | Outcome |
|---|---|---|
| A | Keep `VERIFIED_WITH_GAPS` outside `PASS_VERDICTS`; close the gaps, or narrow the criteria and re-verify. | Selected |
| B | Admit `VERIFIED_WITH_GAPS` to `PASS_VERDICTS`; completion carries recorded follow-ups. | Rejected |
| C | Structured per-criterion gaps; block only on the task's own acceptance criteria. | Deferred as follow-up |

## Evidence examined

- `docs/planning/athena-evidence/2026-12-10T1058Z-ATHENA-ASSURANCE-ATH-AC-85.md` —
  APOLLO returned `VERIFIED_WITH_GAPS` at `17e736e`, with the unverified item being
  ATH-AC-85 AC9 (the artefact resolves 29/30 acceptance criteria; AC9 needs evidence
  the harness cannot produce in this environment).
- `tools/athena/state.py` — `PASS_VERDICTS = {"PASS", "APPROVED", "APPROVE_WITH_NOTES", "VERIFIED"}`;
  `record_verification` and `complete_task` both consult it.
- The suite at `17e736e`: 299 tests, all passing.

## Rationale

A review verdict and a verification verdict do not mean the same thing.
`APPROVE_WITH_NOTES` is a reviewer's judgement that nothing blocks the artefact, so
the gate admits it. `VERIFIED_WITH_GAPS` is APOLLO stating that some acceptance
criteria were not demonstrated. Admitting it would let a disclosed gap count as a
pass and skip remediation, which governing sources 1–3 forbid. Option C is the better
long-term design but needs a structured per-criterion gap model that does not exist
yet; a half-built version would be weaker than the current fail-closed rule. Option B
is rejected because it converts an incomplete verification into a completion signal.

## Conditions

1. `PASS_VERDICTS` stays unchanged, and a regression test pins that
   `VERIFIED_WITH_GAPS` is not admitted.
2. A gap that cannot be closed in the current environment is recorded as a tracked
   task, and where it narrows acceptance the narrowed criteria are re-verified. No
   verdict is relabelled.
3. ATH-AC-85 stays in `AWAITING_VERIFICATION` until a fresh verification bound to the
   new head returns `VERIFIED`.

## Dissent recorded

Option C would remove the deadlock for environmental gaps without weakening
criterion-bearing gaps, but it is not implementable inside this unit of work.

## ATHENA next action

Record the disposition, keep ATH-AC-85 at `AWAITING_VERIFICATION`, dispatch a fresh
APOLLO verification at the post-checkpoint head, and keep ATH-AC-101 open until the
option C gap model is designed and adjudicated.

## Boundaries observed

This decision interprets existing assurance policy for the orchestration engine. It
does not change normative ICS requirements, schemas, conformance semantics, accepted
ADRs, or owner decisions, and it confers no merge, release, certification or
deployment authority.
