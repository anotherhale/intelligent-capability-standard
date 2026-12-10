# ATHENA UoW Checkpoint

Durable handoff for the next scheduled invocation. The JSON ledgers under
`state/` are authoritative; this file is the human-readable hint.

## Execution

| Field | Value |
|---|---|
| Execution ID | `ATHENA-ICS-20261210T1732Z-ea60cd` |
| Status | FINISHED |
| Start | 2026-12-10T17:32:51.609864+00:00 |
| Deadline | 2026-12-10T17:57:51.609864+00:00 |
| Objective | Assurance cycle at fa7d76f: dispatch fresh independent THEMIS review and APOLLO verification via reachable Agent Canvas backend (127.0.0.1:18000), record evidence, complete ATH-AC-136 sub-criterion B, checkpoint and export state |
| Current task | `none` |
| Task status | none |
| Branch | `feat/athena-persistent-orchestration` |
| Start SHA | `fa7d76f7a6f57d164ea2740cee3b201545988ef8` |
| End SHA | `ab5f289` |
| Finish reason | budget_exceeded |

## Repository

- Root: `/Users/andrewhale/.openhands/agent-canvas/workspaces/automation-runs/daee8b07-071b-4fa4-b934-effbadd50750/intelligent-capability-standard`
- Branch: `feat/athena-persistent-orchestration`
- HEAD: `ab5f289ec408dc4f5e25fab8226714483bbda3c0`
- Working tree dirty: False

## Delegations this UoW

| Task | Skill | Result | Incorporated |
|---|---|---|---|
| ATH-AC-138 | themis-independent-pr-review | SUCCEEDED | False |
| ATH-AC-138 | apollo-verification | SUCCEEDED | False |

## Evidence recorded


- THEMIS+APOLLO verdicts recorded on ATH-AC-138 at fa7d76f via athena review/verify with distinct child execution ids
- live negative probes B1/B2/B3 refused with exit 2 (ATH-AC-136 sub-criterion B)
- remediation task ATH-AC-139 created READY for MEDIUM-1/LOW-1/2/4

## Unfinished work

- `ATH-AC-101` [IN_PROGRESS] P1 — ZEUS adjudication: PASS_VERDICTS treats APOLLO VERIFIED_WITH_GAPS as non-passing, so ATH-AC-85 cannot complete while gaps stay open; decide whether gap-bearing verdicts are passing-with-follow-ups or gaps must be closed first, and record the disposition
  - remaining: A ZEUS decision record fixes the verdict vocabulary and a regression test asserts the chosen behaviour
  - next: APOLLO verification
- `ATH-AC-107` [IN_PROGRESS] P1 — Independent adversarial THEMIS review of PR #81 head f028c5f0c0edfc9768b338f27792dffda84d2f73 covering ATH-AC-105 (identity independence) and ATH-AC-106 (adjudication scope screening + requester requirement)
  - remaining: THEMIS report names f028c5f0c0edfc9768b338f27792dffda84d2f73 and returns an explicit verdict
  - next: Independent THEMIS+APOLLO assurance obtained at a916fc1; complete ATH-AC-107 via complete_task (its author is THEMIS, so it needs a non-THEMIS review)
- `ATH-AC-111` [AWAITING_REVIEW] P1 — Re-assurance at the live docs-only head 9a62716 (supersedes assurance at 15f1c6b after the evidence-convention fix); THEMIS review + APOLLO verification bound to 9a62716
  - remaining: THEMIS verdict and APOLLO verdict recorded against 9a62716 with the 307-test suite green
- `ATH-AC-112` [AWAITING_REVIEW] P1 — ATH-AC-105 identity check must reject reviewer/verifier child == implementer child even when the implementer delegation is PENDING/FAILED/TIMED_OUT or carries no child id (THEMIS MEDIUM-1).
  - remaining: Non-SUCCEEDED implementer delegations are included in the implementer-child set; negative tests for PENDING/FAILED/no-child-id pass.
  - next: Harden _assert_reviewer_is_not_implementer in tools/athena/uow.py
- `ATH-AC-113` [AWAITING_REVIEW] P1 — ATH-AC-106 prose screen must cover conditions/rationale/dissent and inflected forms (merging/deployment), and persist screened actions (THEMIS MEDIUM-2, LOW-1).
  - remaining: Proceeding dispositions reject prohibited action prose in question/options/follow-ups/conditions/rationale/dissent, including inflections; tests pass.
  - next: Extend prohibited_action_vocabulary and screen fields in tools/athena/adjudication.py
- `ATH-AC-115` [AWAITING_REVIEW] P1 — APOLLO AC1 gap: the run dispatch probe must verify on-disk skill readiness, not only the delegation contract (deleted skill currently reports dispatchable).
  - remaining: A deleted/missing skill is reported non-dispatchable by the run dispatch probe; test added.
  - next: Harden dispatch_probe in tools/athena/run.py
- `ATH-AC-117` [AWAITING_REVIEW] P1 — APOLLO AC7 gap: implement durable state export to the athena/state branch (declared in automation.json) rather than local-only persistence.
  - remaining: State can be committed/exported to athena/state and recovered from it; documented and tested.
  - next: independent review of the state-export path at 554054d
- `ATH-AC-119` [AWAITING_REVIEW] P1 — Independent THEMIS adversarial review of the ATH-AC-112..118 remediation at 63e4bdff4f7fee08978e138ed63cf64b23dc0887
  - remaining: THEMIS verdict recorded against the exact SHA with findings by severity
  - next: dispatch THEMIS review of 554054d from a run with a reachable backend; record via athena review with a distinct reviewer execution id
- `ATH-AC-120` [AWAITING_REVIEW] P1 — Independent APOLLO verification of AC1-AC9 at 63e4bdff4f7fee08978e138ed63cf64b23dc0887 including fresh-clone state recovery
  - remaining: APOLLO per-criterion evidence and verdict recorded against the exact SHA
  - next: dispatch APOLLO verification of AC1-AC9 at 554054d from a run with a reachable backend
- `ATH-AC-122` [DISCOVERED] P1 — Serialize athena/state writes. On 2026-12-10T14:45-15:35Z two concurrent ATHENA runs pushed refs/heads/athena/state independently; the head flapped between 2fe292d and fb58c23 and repeated plain pushes were rejected as non-fast-forward. Content was preserved (fb58c23 descends from f8b1229) but a stale-clone force-push could discard another run's records. Implement compare-and-swap state push (--force-with-lease against the fetched head, re-export and re-parent on rejection) and report contention as an ARGUS signal.
  - remaining: State export push uses compare-and-swap semantics and re-parents plus retries on non-fast-forward rejection, Contention is reported as an ARGUS signal rather than failing silently, Regression test covers a rejected push followed by a successful retry
  - next: Implement lease-based state push in tools/athena and add the regression test
- `ATH-AC-124` [BLOCKED] P1 — Reconcile OD-11 (owner-approved bounded standing Class A/B integration delegation, 2026-12-08, gated on THEMIS and APOLLO ACCEPT at the exact SHA) with the orchestration directive's statements that no standing merge authority exists, that ATHENA must not merge PRs, and that unattended integration remains disabled. Determine which governs PR #81 disposition and record the authoritative reading.
  - remaining: An explicit authority determination exists, traceable to the owner decisions, stating whether PR #81 may be integrated under OD-11 or requires a fresh owner decision
  - next: Obtain owner clarification; keep PR #81 unmerged meanwhile
  - blocker: {'authority': 'owner', 'reason': 'Owner decision pending: which instrument governs PR #81 disposition (OD-11 delegation vs directive assertion)', 'zeus_decision': 'ZEUS-20261210T1506Z-3d9486'}
- `ATH-AC-125` [AWAITING_REVIEW] P1 — THEMIS MEDIUM finding: operator-facing authority narrative contradicts the owner-decision register. reconcile.py:202-203 note 'OD-10 is open: no standing merge authority', authority.py:76, config.py:253 error text, automation.json notes, docs/planning/ATHENA-ORCHESTRATION.md:163 all assert blanket 'no standing merge authority' while OD-11 is DECIDED. Restate as: the engine itself holds no integration capability; OD-11's bounded delegation is exercised by the operator/designated integration function, not by this code. Do not wire OD-11 into merge_authority.
  - next: ATH-AC-124 determination is not required for this restatement: it defers to the register rather than asserting integration scope, and the structural no-merge guarantee is unchanged. Reopen if ATH-AC-124 alters that guarantee. Awaiting fresh THEMIS/APOLLO at the new head.
- `ATH-AC-126` [AWAITING_REVIEW] P1 — APOLLO AC9 Gap 1: run-originated delegation rows leave the structured artifact_sha field null although the SHA appears in objective/required_evidence. Set contract.artifact_sha on delegation rows created by run, and assert it in the evidence convention test.
  - next: Awaiting fresh independent THEMIS review and APOLLO verification bound to the artifact SHA.
- `ATH-AC-133` [AWAITING_REVIEW] P1 — Independent THEMIS adversarial review of PR #81 at live head 6da1d9a, bound to the exact 40-char SHA.
  - remaining: THEMIS verdict recorded against 6da1d9aa871cedf4a5b641166378d8148cfdcdda
  - next: Transcribe THEMIS verdict into evidence record
- `ATH-AC-134` [AWAITING_REVIEW] P1 — Independent APOLLO verification of PR #81 acceptance criteria AC1-AC11 at live head 6da1d9a, bound to the exact 40-char SHA.
  - remaining: APOLLO per-criterion verdict recorded against 6da1d9aa871cedf4a5b641166378d8148cfdcdda
  - next: Transcribe APOLLO verdict into evidence record
- `ATH-AC-135` [AWAITING_REVIEW] P1 — Obtain fresh independent THEMIS review and APOLLO verification bound to fa7d76f
  - remaining: Independent review and verification of the F1/F2/F3 remediation at the exact new head; AC3 GitHub success path (APOLLO gap) must be exercised.
  - next: Await THEMIS+APOLLO child completion (5f56d326/79e11d81) at fa7d76f, then record review/verify evidence
- `ATH-AC-136` [PARTIALLY_COMPLETE] P1 — Demonstrate the assurance-role separation gate with a live negative probe
  - remaining: Show one child id cannot serve both gates and that an assurance-skill delegation cannot satisfy the implementer gate, at the exact head.
  - next: Probe sub-criterion B: assurance-skill delegation cannot satisfy implementer gate
- `ATH-AC-137` [DISCOVERED] P1 — Prepare the owner decision brief for the OD-10/OD-11 integration-authority conflict
  - remaining: ZEUS-20261210T1506Z-3d9486 already escalates it; the brief must state the exact authorization requested and keep integration blocked meanwhile.
- `ATH-AC-138` [IN_PROGRESS] P1 — PR #81 artifact at fa7d76f: assurance-role separation (F1), bounded push authorization (F2), delegated-ZEUS scope screening (F3). Implementation task under independent THEMIS review and APOLLO verification.
  - remaining: AC1, AC6, AC11
  - next: address verification findings: VERIFIED_WITH_GAPS
- `ATH-AC-44` [BLOCKED] P1 — Independent APOLLO verification of ATHENA engine at 8b564f8
  - remaining: APOLLO verdict recorded at exact SHA 8b564f8
  - next: Dispatch-contract probe only; no child conversation was spawned in this UoW. ATH-AC-44 remains gated by ATH-AC-45 (owner+THEMIS independence rule).
  - blocker: {'attempts': 3, 'reason': 'Dispatch-contract probe only; no child conversation was spawned in this UoW. ATH-AC-44 remains gated by ATH-AC-45 (owner+THEMIS independence rule).', 'since': '2026-12-09T15:34:31.207387+00:00'}
- `ATH-AC-45` [BLOCKED] P1 — Define independent verification path for artifacts authored by apollo-verification
  - remaining: an apollo-authored artifact can reach COMPLETE through a distinct independent verifier or an explicitly reviewed review-only completion rule
  - next: Owner + THEMIS select an option (ATHENA recommends Option C); no retry without a decision
  - blocker: {'detail': 'assurance-artifact independence rule is undecided; gate change requires owner + THEMIS', 'id': 'ATH-AC-45', 'state': 'AWAITING_OWNER_AND_THEMIS', 'type': 'owner_decision'}
- `ATH-AC-59` [BLOCKED] P1 — Correct ATHENA-ORCHESTRATION.md claims (--budget clamp, held-task behaviour, adopt_task refusal) and raise OWNER_DECISION_REQUIRED for OD-10/OD-11/D-023/D-024 contradiction
  - remaining: doc statements match observed engine behaviour or engine implements clamp, OD-10 contradiction escalated as owner decision brief, engine stays fail-closed
  - next: independent THEMIS/APOLLO at PR #81 head covering this task's criteria - tracked by ATH-AC-65
  - blocker: {'blocked_scope': 'integration only; assurance work complete at 6bd2b4f', 'owner_question': 'ZEUS-20261209T2020Z-5570f3', 'reason': 'owner decision open: OD-10 register row says OPEN - NOT ADOPTED while docs/DECISIONS.md D-023/D-024 record an accepted bounded Class A/B integration delegation (Class C excluded); ATHENA takes no integration action until the owner clarifies'}
- `ATH-AC-73` [AWAITING_REVIEW] P1 — PR #81 evidence citations point to docs/planning/athena-evidence files that exist only on athena/state
  - remaining: One documented convention for where assurance reports live relative to the reviewed SHA, with citations that resolve
  - next: independent THEMIS review and APOLLO verification at 7534197
- `ATH-AC-74` [AWAITING_REVIEW] P1 — athena finish accepts --evidence without action=append, so only the last --evidence value reaches the checkpoint and report
  - remaining: finish records every --evidence value in checkpoint, report and EXECUTION-HISTORY; a regression test asserts three supplied values are all persisted
  - next: independent THEMIS review and APOLLO verification at 7534197
- `ATH-AC-75` [AWAITING_REVIEW] P1 — Independent THEMIS adversarial review of PR #81 at exact SHA 7534197 by a delegated child execution
  - remaining: verdict bound to exact 40-char SHA and recorded as evidence
  - next: independent child execution; report /tmp/assurance-7534197/THEMIS-REVIEW-7534197.md
- `ATH-AC-76` [AWAITING_REVIEW] P1 — Independent APOLLO verification of PR #81 acceptance criteria AC1-AC9 at exact SHA 7534197 by a delegated child execution
  - remaining: criterion-by-criterion PASS/FAIL/GAP evidence at exact SHA
  - next: independent child execution; report /tmp/assurance-7534197/APOLLO-VERIFY-7534197.md
- `ATH-AC-77` [AWAITING_REVIEW] P1 — HIGH: DelegationService.record_result drops artifact_sha, so the CLI delegation-result --sha neither validates 40-hex nor persists the SHA on the delegation row; forward the value, validate at the service/CLI boundary, add end-to-end regression tests
  - remaining: athena delegation-result --sha <40hex> persists artifact_sha on the delegation row; --sha 6bd2b4f exits non-zero; tests drive the CLI/UoW path
  - next: independent THEMIS review and APOLLO verification of 3979984c265132eafe20b6ba2b55ba912e806bf1 (ATH-AC-80)
- `ATH-AC-83` [AWAITING_REVIEW] P1 — Independent assurance of PR #81 artifact at cc15781: THEMIS review and APOLLO verification of the durable ATHENA engine authored by HEPHAESTUS
  - remaining: AC1-AC9 independently reviewed and verified at cc15781 by distinct child executions
  - next: re-review and re-verify at the current HEAD; prior evidence was invalidated when the artifact changed
- `ATH-AC-84` [AWAITING_REVIEW] P1 — Remediate THEMIS LOW finding from cc15781: the remediation evidence report must carry an explicit Artifact SHA header; then obtain a fresh THEMIS review at the new SHA
  - remaining: Remediation report carries Artifact SHA header; fresh THEMIS review at new head is PASS/APPROVED
  - next: await the THEMIS cycle-3 verdict at c41a1df27e471a7cae53e3fefaf32af80e88bd20 (remediation tracked as ATH-AC-86)
- `ATH-AC-86` [AWAITING_REVIEW] P1 — Split evidence-record SHA field into 'Artifact remediated/reviewed' and 'Evidence base commit'; align ATHENA-ORCHESTRATION.md evidence convention text and test_evidence_convention.py to require both fields, with the evidence base verified to be an existing commit in history; fix 2026-12-10T0532Z-ATHENA-REMEDIATION-ATH-AC-84.md which names cc15781 although its 263-test evidence was produced at 4f3cfe9.
  - remaining: Evidence records carry both an artifact field and an evidence-base field naming an existing commit, test_evidence_convention.py fails when either field is missing or the evidence base is not a real commit (negative control reproduced), Fresh independent THEMIS review at the new head returns APPROVE (cycle 3 of 3; escalate if not)
  - next: re-review and re-verify at the current HEAD; prior evidence was invalidated when the artifact changed
- `ATH-AC-87` [AWAITING_REVIEW] P1 — Remediate THEMIS findings F2-F7 from the c41a1df review: recovery brief self-window, evidence-convention artifact-SHA validation, guide header accuracy, authority-flag normalisation, in-tree prior-cycle reports, dispatch-probe wording
  - remaining: F2-F7 each remediated with a test or an in-tree artifact
  - next: F2-F7 were implemented at e6199f9 and carried forward; the row was left PENDING by a superseded dispatch.
- `ATH-AC-88` [PARTIALLY_COMPLETE] P1 — Dispatch assurance cycle 4: independent THEMIS review and APOLLO verification bound to e6199f9, then commit both reports plus the ATH-AC-87 evidence record in-tree. Environment note: no Agent Canvas backend was reachable from this run (localhost:8001 answered 000), so no child execution could be spawned; a run with a reachable backend must perform the dispatch. ATHENA must not self-review or self-verify.
  - remaining: THEMIS report and APOLLO report exist in docs/planning/athena-evidence/ and name e6199f9 as the artifact SHA
  - next: run assurance dispatch from a run with a reachable Agent Canvas backend; gate ATH-AC-85/97 review at b0dd4d8
- `ATH-AC-98` [AWAITING_REVIEW] P1 — PR #81 was red at 4e09c2f: docs/planning/athena-evidence/2026-12-10T1015Z-ATHENA-UOW-ATH-AC-85.md used the label 'Artifact SHA (implementation under review)' and reused b0dd4d8 as the evidence base, so test_evidence_convention.py failed and the suite reported 1 failure at head
  - remaining: suite green at head; record carries 'Artifact SHA (remediated/reviewed)' and a distinct 'Evidence base commit'
  - next: independent THEMIS review and APOLLO verification at 17e736edec57a36000aa29fb23dcbe755a8d508f
- `ATH-AC-102` [DISCOVERED] P2 — Close APOLLO disclosed gaps at 17e736e: live out-of-process dispatch for all nine skills, stronger-than-ledger independence attestation or a documented limit, real-clock stagnation check, and non-macOS memory measurement; plus F1 torn-JSONL quarantine from THEMIS
  - remaining: Each gap closed with reproducible evidence at an exact SHA or explicitly accepted by a ZEUS or owner decision
  - next: plan bounded work per gap after ATH-AC-101 disposition
- `ATH-AC-105` [AWAITING_REVIEW] P2 — The 'worker cannot approve own work' guarantee is identity-blind: independence is enforced on skill names + ledger traceability, not on reviewer child id != implementer child id. It currently fails closed only because record_result selects candidates[0]. Assert the identity-level invariant explicitly (reviewer/verifier child id != author child id for the task) and document it.
  - remaining: explicit identity check rejects reviewer child == implementer child; test asserts the invariant; docstring states it
  - next: independent THEMIS re-review ATH-AC-119 and APOLLO re-verification ATH-AC-120 at 554054d; close only on a passing verdict naming that SHA
- `ATH-AC-106` [AWAITING_REVIEW] P2 — Adjudication scope check intersects PROHIBITED_ACTIONS with 'actions' only (adjudication.py:344-351); a merge-authorization request in question/options/follow_ups is accepted (record still cannot confer authority). Also requester/adjudicator separation only fires when requester_execution_id is set, and 'zeus request' makes it optional (adjudication.py:331-338). Screen question/options/follow_ups for prohibited vocabulary and require a requester id for task-bound requests.
  - remaining: prohibited action vocabulary in question/options/follow_ups is rejected; task-bound zeus request requires requester id; tests cover both
  - next: independent THEMIS re-review ATH-AC-119 and APOLLO re-verification ATH-AC-120 at 554054d; close only on a passing verdict naming that SHA
- `ATH-AC-114` [AWAITING_REVIEW] P2 — Add negative tests pinning residual ATH-AC-105/106 bypasses (THEMIS LOW-2).
  - remaining: Tests cover inflections, conditions/rationale, and non-SUCCEEDED implementer delegations.
  - next: Add tests in test_adjudication.py and test_uow.py
- `ATH-AC-116` [AWAITING_REVIEW] P2 — APOLLO AC3 gap: owner-decision reconciliation must parse section-only decisions such as OD-11, not only summary-table rows.
  - remaining: OD-11 and other section-only decisions are parsed and reported by reconcile.
  - next: Extend owner-decision parsing in tools/athena/reconcile.py
- `ATH-AC-118` [AWAITING_REVIEW] P2 — APOLLO AC8 gap: the interruption/recovery experiment should kill a real process rather than simulate the crash.
  - remaining: Experiment performs a real process kill and verifies recovery; passes.
  - next: Harden _simulate_crash/experiment in tools/athena/recovery.py
- `ATH-AC-123` [AWAITING_REVIEW] P2 — Static guard test for ATH-AC-121: assert every .athena state write path uses store.atomic_* (no in-place open of state files) and that a checkpoint round-trips UTF-8 byte-for-byte; add a read-time integrity check that refuses to export a state file that does not decode as UTF-8.
  - remaining: A test fails if any state file is opened for in-place write, and a non-UTF-8 state file is refused at export
  - next: independent THEMIS review + APOLLO verification at a078ad8
- `ATH-AC-139` [READY] P2 — Harden ZEUS push-scope screening (THEMIS MEDIUM-1, LOW-1, LOW-2) and IDLE exit code (LOW-4). From THEMIS review of fa7d76f: _assert_push_scope keys on the literal token 'push' and inspects only record.scope, so 'git push', 'push to main', 'git-push' and a protected ref placed in follow_up/conditions are accepted; authority-check --zeus-action 'push to main' returns ok:true. Protected-ref detection is a hardcoded token list not tied to live branch protection; authority-check is a coarse vocabulary probe with no branch context. A healthy IDLE run exits non-zero. Remediation must keep confers_integration_authority False and must not create push or merge authority.
  - remaining: AC1
  - next: Implement token-normalised push detection, protect follow_up/conditions, fix IDLE exit code, add failing-first tests
- `ATH-AC-28` [BLOCKED] P2 — Unattended integration remains disabled (no standing merge authority, OD-10 OPEN)
  - next: Reconciled origin/main: OD-10 is DECIDED (Option B / D-023) and OD-11 / D-024 grants a bounded standing Class A/B integration delegation, but Class C is explicitly excluded. PR #81 (authority/delegation-enforcement scope) is provisionally Class C/mixed and requires independent THEMIS classification + exact-SHA review and APOLLO verification. Unattended integration therefore remains disabled; do not merge. ATHENA holds no merge authority.
  - blocker: {'detail': 'origin/main records OD-10 Option B (D-023) and OD-11 (D-024) bounded Class A/B delegation; Class C is excluded and PR #81 is Class C/mixed pending independent classification, so unattended integration stays disabled', 'id': 'OD-10/OD-11', 'state': 'DECIDED_ON_MAIN_BUT_CLASS_C_EXCLUDED', 'type': 'owner_decision'}
- `ATH-AC-71` [AWAITING_REVIEW] P2 — adjudication summary reports superseded and probe decisions as permanently blocking
  - remaining: athena status blocking list excludes probe records (no task_id) and superseded stopping dispositions
  - next: independent THEMIS review and APOLLO verification at 7534197
- `ATH-AC-72` [AWAITING_REVIEW] P2 — delegation-result --sha raises TypeError because state.record_result does not accept artifact_sha
  - remaining: delegation-result --sha records the SHA or is rejected with a clear validation error, covered by a test
  - next: independent THEMIS review and APOLLO verification at 7534197
- `ATH-AC-78` [AWAITING_REVIEW] P2 — MEDIUM: finish --evidence values are rendered to checkpoint and report but not persisted to EXECUTION-HISTORY UOW_FINISHED; add them and extend the regression test
  - remaining: every --evidence value appears in EXECUTION-HISTORY.jsonl UOW_FINISHED record
  - next: independent THEMIS review and APOLLO verification of 3979984c265132eafe20b6ba2b55ba912e806bf1 (ATH-AC-80)
- `ATH-AC-79` [AWAITING_REVIEW] P2 — MEDIUM: docs/planning/athena-evidence/2026-12-10-ASSURANCE-APOLLO-VERIFY-e6d2f51-fullscope.md states 14/14 checks in 3 places but athena experiment emits 13; correct to 13/13 with an errata block preserving provenance
  - remaining: no unannotated experiment count contradicts a reproducible run
  - next: independent THEMIS review and APOLLO verification of 3979984c265132eafe20b6ba2b55ba912e806bf1 (ATH-AC-80)
- `ATH-AC-121` [AWAITING_REVIEW] P3 — Investigate how .athena/checkpoints/2026-12-09/UOW-ATHENA-ICS-20261209T0231Z-9b94db.md came to hold spliced fragments of other content plus a truncated UTF-8 sequence (evidence of an interleaved or non-atomic write); confirm every checkpoint/report/ledger write path is atomic and add a guard test
  - remaining: Root cause identified for the corrupt 2026-12-09 checkpoint; every state write path shown to be atomic, or the non-atomic path fixed, with a regression test
  - next: independent THEMIS review + APOLLO verification at a078ad8
- `ATH-AC-127` [AWAITING_REVIEW] P3 — THEMIS LOW: docs/planning/ATHENA-ORCHESTRATION.md:3 states 299 tests; the suite runs 332 at 1cc84d5. Update to the measured value or make it non-specific.
  - next: Awaiting fresh independent THEMIS review and APOLLO verification bound to the artifact SHA.
- `ATH-AC-128` [DISCOVERED] P3 — THEMIS LOW: identity independence only binds when the implementer row records a child id. Require --child-execution-id on the implementation delegation-result path so the implementer identity set is always populated.
  - remaining: Implementation delegation-result without a child id is rejected or the row is marked non-verifiable and completion refuses it
  - next: Backlog; after ATH-AC-125/126
- `ATH-AC-129` [AWAITING_REVIEW] P3 — THEMIS LOW: prohibited-action prose screen is a denylist; paraphrases ('land it', 'ship it', 'integrate it', 'approve the pull request') evade it. Document the limitation and rely on the structural no-authority guarantee as the primary control.
  - next: Awaiting fresh independent THEMIS review and APOLLO verification bound to the artifact SHA.
- `ATH-AC-130` [DISCOVERED] P3 — THEMIS LOW: implementer-child set is filtered by author skill (uow.py:277-283). Collect implementer children by task id regardless of skill for assurance skills.
  - remaining: Assurance gate collects implementer children by task id and a cross-skill self-review is rejected by test
  - next: Backlog
- `ATH-AC-131` [DISCOVERED] P3 — THEMIS LOW: state export is implemented but not wired into the run lifecycle; cross-sandbox durability depends on the orchestration prompt. Document that explicitly or add an opt-in export at checkpoint.
  - remaining: The export responsibility is stated in the run documentation or an opt-in export exists at checkpoint
  - next: Backlog
- `ATH-AC-132` [AWAITING_REVIEW] P3 — THEMIS LOW: prohibited-action matcher boundary does not exclude '_', so 'merge_authority' matches 'merge' and a legitimate rationale saying 'does not confer merge authority' is rejected (fail-closed over-blocking). Exclude '_' from the boundary class.
  - next: Awaiting fresh independent THEMIS review and APOLLO verification bound to the artifact SHA.
- `ATH-AC-43` [BLOCKED] P3 — Independent THEMIS review of ATHENA engine at 8b564f8
  - next: Bounded verification run recorded a dispatch contract only; no child conversation was spawned. ATH-AC-43 remains gated by ATH-AC-45 (owner+THEMIS independence rule); not retried.
  - blocker: {'attempts': 2, 'reason': 'Bounded verification run recorded a dispatch contract only; no child conversation was spawned. ATH-AC-43 remains gated by ATH-AC-45 (owner+THEMIS independence rule); not retried.', 'since': '2026-12-09T16:03:29.537460+00:00'}
- `ATH-AC-85` [IN_PROGRESS] P3 — Harden the task state machine so a non-passing review verdict cannot leave a task in AWAITING_REVIEW: assert on every transition into AWAITING_VERIFICATION or COMPLETE that a passing review bound to the task artifact_sha exists, and cover it with a test.
  - next: address verification findings: VERIFIED_WITH_GAPS
- `ATH-AC-97` [AWAITING_REVIEW] P3 — PR #81 tracked 276 .athena/ runtime-state files although .gitignore ignores .athena/ and test_no_athena_state_file_is_tracked requires none; remove tracked state from the branch and keep durable state on athena/state
  - next: dispatch distinct child THEMIS review of PR #81 head 17e736e (covers ATH-AC-85, ATH-AC-97, ATH-AC-98) from a run with a reachable Agent Canvas backend

## Resource state

```json
{'free_disk_mb': 29983, 'workspace_mb': 4, 'memory_percent': 80, 'active_children': 0, 'warnings': [], 'blockers': []}
```

## Next recommended action

- Task `ATH-AC-136`: Demonstrate the assurance-role separation gate with a live negative probe
- Reason: resume interrupted work before starting new work

Recovery rule: reconcile this checkpoint against the repository and GitHub before acting. Do not restart interrupted work from scratch.
