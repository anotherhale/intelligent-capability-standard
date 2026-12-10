# Assurance evidence — THEMIS review and APOLLO verification of PR #81 @ 17e736e

Repository: anotherhale/intelligent-capability-standard
Branch: feat/athena-persistent-orchestration (PR #81, draft)
Artifact SHA (remediated/reviewed): 17e736edec57a36000aa29fb23dcbe755a8d508f
Evidence base commit: 17e736edec57a36000aa29fb23dcbe755a8d508f
Recording authority: ATHENA orchestration only. This record is a transcription of two
independent child executions; it is not itself a review or a verification, and it
confers no merge, release, certification, deployment, or integration authority.

> One tree, by construction: both child executions ran in worktrees checked out at
> `17e736e`, so the reviewed artifact and the evidence base are the same commit. A
> transcript of verdicts bound to one SHA has no second tree, and
> `test_evidence_convention.py` permits the shared commit only for
> `-ATHENA-ASSURANCE-` records.

## 1. Independent executions

| Role | Skill | Child execution id | Status | Verdict | Artifact SHA |
| --- | --- | --- | --- | --- | --- |
| THEMIS | `themis-independent-pr-review` | `agent-canvas:5ebccfe2-15ee-4118-a8cb-1012c82a9782` | finished | `APPROVE_WITH_NOTES` | `17e736edec57a36000aa29fb23dcbe755a8d508f` |
| APOLLO | `apollo-verification` | `agent-canvas:1f1573d6-aa09-419d-bb8c-35f539256549` | finished | `VERIFIED_WITH_GAPS` | `17e736edec57a36000aa29fb23dcbe755a8d508f` |

Both children ran in their own read-only worktrees under
`/Users/andrewhale/workspace/reviews/athena-17e736e/` (`themis/`, `apollo/`), reported
`git rev-parse HEAD` = `17e736e…` and a clean `git status --porcelain` before and after,
and wrote all probe state outside the repository. Neither child modified, staged,
committed, pushed, or merged anything.

Reports:

- `THEMIS-REVIEW-17e736e.md` (17710 bytes)
- `APOLLO-VERIFY-17e736e.md` (19508 bytes)

The reports live outside version control because committing them moves the head and
therefore invalidates the SHA they are bound to. The verdicts are summarised here and
recorded in the durable ATHENA ledgers (`TASK-LEDGER.json`, `DELEGATION-LEDGER.json`,
`EXECUTION-HISTORY.jsonl`).

## 2. THEMIS — `APPROVE_WITH_NOTES` at `17e736e`

No BLOCKER or HIGH findings. Per-criterion result: AC1–AC8 PASS, AC9 GAP for this head
(no committed evidence record named `17e736e`, which is the standing
commit-moves-head gate).

Findings recorded as follow-ups:

| Id | Severity | Finding |
| --- | --- | --- |
| F1 | MEDIUM | Torn JSONL appends in the evidence logs are not quarantined (JSON ledgers are). |
| F2 | LOW | Documentation invocation uses `-m athena`, which fails from the repo root; the working form is `python3 -m tools.athena`. |
| F3 | LOW | A documented test count is stale (296, not the earlier figure). |
| F4 | LOW | Direct tampering with the durable ledger can defeat the review gate; the engine documents this honestly. |
| F5 | LOW | Pre-existing evidence records are grandfathered rather than re-validated. |

Controls THEMIS observed to hold: review/verify ordering, THEMIS-only reviewer,
APOLLO-only verifier, reviewer ≠ author, reviewer execution ≠ recording execution,
traceable SUCCEEDED child delegation, budget clamping (`--budget 999999` → 1800 s),
`--budget 0` refusal, `authority-check --merge` and every prohibited ZEUS action
refused, protected-path refusal, `reconcile` reporting OD-10 open with no standing
merge authority, `experiment` 13/13, 296/296 unit tests.

## 3. APOLLO — `VERIFIED_WITH_GAPS` at `17e736e`

All nine acceptance criteria reproduced: 296/296 unit tests OK (6.574 s), targeted
criterion subset 151 tests OK, bounded run expires with `RUN_DEADLINE_EXCEEDED` and
`budget.expired: true`, live GitHub/OD-10 reconciliation, owner-reserved ZEUS round trip
resolving only to `OWNER_DECISION_REQUIRED`, ARGUS signals and resource reports,
durable state across invocations, 13/13 interruption/recovery checks, and no
merge/release/certify/deploy code path.

Negative controls that were shown to be able to fail: premature `complete` refused,
`ATHENA_MIN_FREE_DISK_MB=999999999 observe` reports a blocker, empty skill registry
reports 9 missing skills, `run --budget 0` refused, owner-reserved `DECIDE` refused,
`--action merge` refused, self-adjudication refused, `authority-check --merge` refused.

Disclosed gaps (environmental/scope, not observed implementation failures):

- Live out-of-process dispatch was exercised for 4 of 9 skills; the other five were
  proven dispatchable through `dispatch_probe` contract validation.
- Independence is ledger-level (`distinct-delegated-ledger-row`, `attestation:
  ledger-only`); no OS process isolation is proven.
- Stagnation detection was unit-tested with a fake clock, not a real 600 s wait.
- macOS memory is a `sysctl`/`vm_stat` approximation.

## 4. Effect on the ledger

- `ATH-AC-85`: review `APPROVE_WITH_NOTES` and verification `VERIFIED_WITH_GAPS`
  recorded against `17e736e`. The engine's `PASS_VERDICTS` set is
  `{PASS, APPROVED, APPROVE_WITH_NOTES, VERIFIED}`, so `VERIFIED_WITH_GAPS` is treated
  as non-passing and the task moved to `IN_PROGRESS` with
  `next_action = "address verification findings: VERIFIED_WITH_GAPS"`. No completion was
  claimed.
- `ATH-AC-28` remains BLOCKED. Unattended integration remains disabled; OD-10 is treated
  as not adopted for merge purposes by the engine guard and by `reconcile`.

## 5. Authority statement

`authority-check --merge` refuses with "merge authority is not delegated: OD-10 is OPEN /
NOT ADOPTED". Neither verdict above creates merge, release, certification, deployment, or
integration authority. PR #81 remains a draft and was not merged by this UoW.
