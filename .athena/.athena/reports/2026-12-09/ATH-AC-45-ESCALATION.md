# ATH-AC-45 — escalation: decision-ready, NOT decided

Raised by: ATHENA (execution ATHENA-ICS-20261209T1403Z-64cddf)
Date: 2026-12-09T14:10Z
Artifact under discussion: `e0aff53818945c4fcd21cb977e9662bd2224b645` (PR #81 head, unchanged)
Decision brief (existing): `docs/planning/athena-evidence/2026-12-09T1015Z-ATH-AC-45-brief.md`

This note escalates the existing brief. It is a **recommendation**, not a decision.
Only the repository owner and THEMIS can select an option. ATHENA cannot adopt it,
and this note changes no code, no gate and no SHA.

## What is blocked

`UnitOfWork.complete_task` (`tools/athena/state.py:_assert_completion_evidence`)
refuses completion when the verification author equals the task author:

    if verification.get("verifier_skill") == author:
        raise StateError("the verifier must be independent of the artifact author")

A task whose deliverable is an APOLLO verification report therefore cannot be
completed by APOLLO, and cannot be verified by anyone else. The same shape blocks a
THEMIS-authored review artifact.

Affected ledger rows, both `PARTIALLY_COMPLETE` with the work actually done:

| Task | Deliverable | Why it cannot close |
|---|---|---|
| ATH-AC-44 | APOLLO verification report at `8b564f8` | author = `apollo-verification` = only permitted verifier |
| ATH-AC-43 | THEMIS review report at `8b564f8` | author = `themis-independent-pr-review`, a read-only reviewer skill |

This does **not** affect PR #81's acceptance criteria. Every implementation task
(ATH-AC-46 through ATH-AC-50) completed normally: each was authored by
`hephaestus-engineering` and closed on an independent THEMIS review plus an
independent APOLLO verification. The deadlock is confined to tasks whose
deliverable is itself an assurance report.

## ATHENA recommendation: Option C

Treat assurance artifacts as **evidence attached to the implementation task**, not as
standalone completable tasks.

Why this over A, B or D:

- **No gate change.** The independence rule is the protected asset; Option C leaves
  `_assert_completion_evidence` untouched, so implementation work still requires a
  distinct THEMIS review and a distinct APOLLO verification.
- **It matches how the engine already worked in practice.** ATH-AC-49 and ATH-AC-50
  completed correctly because their review and verification reports were recorded as
  evidence on the implementation task. ATH-AC-43/44 are the anomaly: an earlier UoW
  modelled the reports as standalone tasks. This is a modelling error, not a missing gate.
- **Option A** weakens the claim from skill independence to execution independence, and
  needs the ledger to prove a second APOLLO child did not author the artifact — extra
  machinery for a weaker guarantee.
- **Option B** removes verification from a class of tasks. It is defensible but it
  invites scope creep: the rule must never be reachable by implementation work, and
  enforcing that boundary costs more than removing the class.
- **Option D** adds a tenth skill and a new required roster entry for a narrow case.

Risk of Option C, and its mitigation: a genuinely standalone audit would have no
implementation task to attach to. Mitigation — model a standalone audit as an
implementation task whose deliverable is the audit report, authored by a non-assurance
skill or a designated owner role. Independence is preserved because the report is then
reviewed and verified by THEMIS and APOLLO, neither of which authored it.

## What the owner must decide

1. Accept or reject Option C (or select A, B or D).
2. Confirm the meaning of "independent": independent execution, independent skill, or both.
3. If Option C is adopted, authorise reconciling ATH-AC-43 and ATH-AC-44: supersede
   both rows with a rationale that points to the review and verification records already
   held on the assessed implementation tasks.

## What happens if no decision is taken

Nothing regresses. ATH-AC-43 and ATH-AC-44 stay `PARTIALLY_COMPLETE` with this blocker
recorded; ATH-AC-45 stays `BLOCKED`. PR #81's implementation and its acceptance
criteria are unaffected. No retry is scheduled: a blocked task is not retried without
new evidence or a changed condition, and this note is neither.

## Not asserted here

- This is not an owner decision.
- This is not a THEMIS verdict.
- This is not a merge authorisation. OD-10 remains OPEN / NOT ADOPTED.
