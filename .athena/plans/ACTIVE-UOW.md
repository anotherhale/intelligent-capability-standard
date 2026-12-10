# ACTIVE UoW

- Execution ID: `ATHENA-ICS-20261210T1433Z-74add5`
- Slot: `2026-12-10T14:30Z`
- Start: 2026-12-10T14:33:10.446520+00:00
- Deadline: 2026-12-10T14:58:10.446520+00:00
- Objective: Reconcile state from origin/athena/state in a fresh clone; reproduce the AC1-AC9 criterion probes at 63e4bdf; record that independent THEMIS/APOLLO assurance cannot be dispatched without a reachable Agent Canvas backend; checkpoint and export durable state
- Phase: RECOVERY

## Recovery brief

- Previous UoW status: FINISHED
- Interrupted: False
- Checkpoint: `/Users/andrewhale/.openhands/agent-canvas/workspaces/automation-runs/9aa8debd-15f1-49e6-a710-5227b98b72c0/intelligent-capability-standard/.athena/checkpoints/2026-12-10/UOW-ATHENA-ICS-20261210T1421Z-36b167.md`
- Needs reconciliation: False
- Recommended next task: `ATH-AC-87`

### Unfinished tasks
- `ATH-AC-101` [IN_PROGRESS] — ZEUS adjudication: PASS_VERDICTS treats APOLLO VERIFIED_WITH_GAPS as non-passing, so ATH-AC-85 cannot complete while gaps stay open; decide whether gap-bearing verdicts are passing-with-follow-ups or gaps must be closed first, and record the disposition
  - next: APOLLO verification
  - remaining: A ZEUS decision record fixes the verdict vocabulary and a regression test asserts the chosen behaviour
- `ATH-AC-102` [DISCOVERED] — Close APOLLO disclosed gaps at 17e736e: live out-of-process dispatch for all nine skills, stronger-than-ledger independence attestation or a documented limit, real-clock stagnation check, and non-macOS memory measurement; plus F1 torn-JSONL quarantine from THEMIS
  - next: plan bounded work per gap after ATH-AC-101 disposition
  - remaining: Each gap closed with reproducible evidence at an exact SHA or explicitly accepted by a ZEUS or owner decision
- `ATH-AC-105` [IN_PROGRESS] — The 'worker cannot approve own work' guarantee is identity-blind: independence is enforced on skill names + ledger traceability, not on reviewer child id != implementer child id. It currently fails closed only because record_result selects candidates[0]. Assert the identity-level invariant explicitly (reviewer/verifier child id != author child id for the task) and document it.
  - next: address verification findings: VERIFIED_WITH_GAPS
  - remaining: explicit identity check rejects reviewer child == implementer child; test asserts the invariant; docstring states it
- `ATH-AC-106` [IN_PROGRESS] — Adjudication scope check intersects PROHIBITED_ACTIONS with 'actions' only (adjudication.py:344-351); a merge-authorization request in question/options/follow_ups is accepted (record still cannot confer authority). Also requester/adjudicator separation only fires when requester_execution_id is set, and 'zeus request' makes it optional (adjudication.py:331-338). Screen question/options/follow_ups for prohibited vocabulary and require a requester id for task-bound requests.
  - next: address verification findings: VERIFIED_WITH_GAPS
  - remaining: prohibited action vocabulary in question/options/follow_ups is rejected; task-bound zeus request requires requester id; tests cover both
- `ATH-AC-107` [IN_PROGRESS] — Independent adversarial THEMIS review of PR #81 head f028c5f0c0edfc9768b338f27792dffda84d2f73 covering ATH-AC-105 (identity independence) and ATH-AC-106 (adjudication scope screening + requester requirement)
  - next: Independent THEMIS+APOLLO assurance obtained at a916fc1; complete ATH-AC-107 via complete_task (its author is THEMIS, so it needs a non-THEMIS review)
  - remaining: THEMIS report names f028c5f0c0edfc9768b338f27792dffda84d2f73 and returns an explicit verdict
- `ATH-AC-111` [AWAITING_REVIEW] — Re-assurance at the live docs-only head 9a62716 (supersedes assurance at 15f1c6b after the evidence-convention fix); THEMIS review + APOLLO verification bound to 9a62716
  - remaining: THEMIS verdict and APOLLO verdict recorded against 9a62716 with the 307-test suite green
- `ATH-AC-112` [AWAITING_REVIEW] — ATH-AC-105 identity check must reject reviewer/verifier child == implementer child even when the implementer delegation is PENDING/FAILED/TIMED_OUT or carries no child id (THEMIS MEDIUM-1).
  - next: Harden _assert_reviewer_is_not_implementer in tools/athena/uow.py
  - remaining: Non-SUCCEEDED implementer delegations are included in the implementer-child set; negative tests for PENDING/FAILED/no-child-id pass.
- `ATH-AC-113` [AWAITING_REVIEW] — ATH-AC-106 prose screen must cover conditions/rationale/dissent and inflected forms (merging/deployment), and persist screened actions (THEMIS MEDIUM-2, LOW-1).
  - next: Extend prohibited_action_vocabulary and screen fields in tools/athena/adjudication.py
  - remaining: Proceeding dispositions reject prohibited action prose in question/options/follow-ups/conditions/rationale/dissent, including inflections; tests pass.
- `ATH-AC-114` [AWAITING_REVIEW] — Add negative tests pinning residual ATH-AC-105/106 bypasses (THEMIS LOW-2).
  - next: Add tests in test_adjudication.py and test_uow.py
  - remaining: Tests cover inflections, conditions/rationale, and non-SUCCEEDED implementer delegations.
- `ATH-AC-115` [AWAITING_REVIEW] — APOLLO AC1 gap: the run dispatch probe must verify on-disk skill readiness, not only the delegation contract (deleted skill currently reports dispatchable).
  - next: Harden dispatch_probe in tools/athena/run.py
  - remaining: A deleted/missing skill is reported non-dispatchable by the run dispatch probe; test added.
- `ATH-AC-116` [AWAITING_REVIEW] — APOLLO AC3 gap: owner-decision reconciliation must parse section-only decisions such as OD-11, not only summary-table rows.
  - next: Extend owner-decision parsing in tools/athena/reconcile.py
  - remaining: OD-11 and other section-only decisions are parsed and reported by reconcile.
- `ATH-AC-117` [AWAITING_REVIEW] — APOLLO AC7 gap: implement durable state export to the athena/state branch (declared in automation.json) rather than local-only persistence.
  - next: Implement state export in tools/athena/checkpoints.py or a new module
  - remaining: State can be committed/exported to athena/state and recovered from it; documented and tested.
- `ATH-AC-118` [AWAITING_REVIEW] — APOLLO AC8 gap: the interruption/recovery experiment should kill a real process rather than simulate the crash.
  - next: Harden _simulate_crash/experiment in tools/athena/recovery.py
  - remaining: Experiment performs a real process kill and verifies recovery; passes.
- `ATH-AC-119` [IN_PROGRESS] — Independent THEMIS adversarial review of the ATH-AC-112..118 remediation at 63e4bdff4f7fee08978e138ed63cf64b23dc0887
  - next: await independent child report at 63e4bdff4f7fee08978e138ed63cf64b23dc0887
  - remaining: THEMIS verdict recorded against the exact SHA with findings by severity
- `ATH-AC-120` [IN_PROGRESS] — Independent APOLLO verification of AC1-AC9 at 63e4bdff4f7fee08978e138ed63cf64b23dc0887 including fresh-clone state recovery
  - next: await independent child report at 63e4bdff4f7fee08978e138ed63cf64b23dc0887
  - remaining: APOLLO per-criterion evidence and verdict recorded against the exact SHA
- `ATH-AC-28` [BLOCKED] — Unattended integration remains disabled (no standing merge authority, OD-10 OPEN)
  - next: Reconciled origin/main: OD-10 is DECIDED (Option B / D-023) and OD-11 / D-024 grants a bounded standing Class A/B integration delegation, but Class C is explicitly excluded. PR #81 (authority/delegation-enforcement scope) is provisionally Class C/mixed and requires independent THEMIS classification + exact-SHA review and APOLLO verification. Unattended integration therefore remains disabled; do not merge. ATHENA holds no merge authority.
- `ATH-AC-43` [BLOCKED] — Independent THEMIS review of ATHENA engine at 8b564f8
  - next: Bounded verification run recorded a dispatch contract only; no child conversation was spawned. ATH-AC-43 remains gated by ATH-AC-45 (owner+THEMIS independence rule); not retried.
- `ATH-AC-44` [BLOCKED] — Independent APOLLO verification of ATHENA engine at 8b564f8
  - next: Dispatch-contract probe only; no child conversation was spawned in this UoW. ATH-AC-44 remains gated by ATH-AC-45 (owner+THEMIS independence rule).
  - remaining: APOLLO verdict recorded at exact SHA 8b564f8
- `ATH-AC-45` [BLOCKED] — Define independent verification path for artifacts authored by apollo-verification
  - next: Owner + THEMIS select an option (ATHENA recommends Option C); no retry without a decision
  - remaining: an apollo-authored artifact can reach COMPLETE through a distinct independent verifier or an explicitly reviewed review-only completion rule
- `ATH-AC-59` [BLOCKED] — Correct ATHENA-ORCHESTRATION.md claims (--budget clamp, held-task behaviour, adopt_task refusal) and raise OWNER_DECISION_REQUIRED for OD-10/OD-11/D-023/D-024 contradiction
  - next: independent THEMIS/APOLLO at PR #81 head covering this task's criteria - tracked by ATH-AC-65
  - remaining: doc statements match observed engine behaviour or engine implements clamp, OD-10 contradiction escalated as owner decision brief, engine stays fail-closed
- `ATH-AC-71` [AWAITING_REVIEW] — adjudication summary reports superseded and probe decisions as permanently blocking
  - next: independent THEMIS review and APOLLO verification at 7534197
  - remaining: athena status blocking list excludes probe records (no task_id) and superseded stopping dispositions
- `ATH-AC-72` [AWAITING_REVIEW] — delegation-result --sha raises TypeError because state.record_result does not accept artifact_sha
  - next: independent THEMIS review and APOLLO verification at 7534197
  - remaining: delegation-result --sha records the SHA or is rejected with a clear validation error, covered by a test
- `ATH-AC-73` [AWAITING_REVIEW] — PR #81 evidence citations point to docs/planning/athena-evidence files that exist only on athena/state
  - next: independent THEMIS review and APOLLO verification at 7534197
  - remaining: One documented convention for where assurance reports live relative to the reviewed SHA, with citations that resolve
- `ATH-AC-74` [AWAITING_REVIEW] — athena finish accepts --evidence without action=append, so only the last --evidence value reaches the checkpoint and report
  - next: independent THEMIS review and APOLLO verification at 7534197
  - remaining: finish records every --evidence value in checkpoint, report and EXECUTION-HISTORY; a regression test asserts three supplied values are all persisted
- `ATH-AC-75` [AWAITING_REVIEW] — Independent THEMIS adversarial review of PR #81 at exact SHA 7534197 by a delegated child execution
  - next: independent child execution; report /tmp/assurance-7534197/THEMIS-REVIEW-7534197.md
  - remaining: verdict bound to exact 40-char SHA and recorded as evidence
- `ATH-AC-76` [AWAITING_REVIEW] — Independent APOLLO verification of PR #81 acceptance criteria AC1-AC9 at exact SHA 7534197 by a delegated child execution
  - next: independent child execution; report /tmp/assurance-7534197/APOLLO-VERIFY-7534197.md
  - remaining: criterion-by-criterion PASS/FAIL/GAP evidence at exact SHA
- `ATH-AC-77` [AWAITING_REVIEW] — HIGH: DelegationService.record_result drops artifact_sha, so the CLI delegation-result --sha neither validates 40-hex nor persists the SHA on the delegation row; forward the value, validate at the service/CLI boundary, add end-to-end regression tests
  - next: independent THEMIS review and APOLLO verification of 3979984c265132eafe20b6ba2b55ba912e806bf1 (ATH-AC-80)
  - remaining: athena delegation-result --sha <40hex> persists artifact_sha on the delegation row; --sha 6bd2b4f exits non-zero; tests drive the CLI/UoW path
- `ATH-AC-78` [AWAITING_REVIEW] — MEDIUM: finish --evidence values are rendered to checkpoint and report but not persisted to EXECUTION-HISTORY UOW_FINISHED; add them and extend the regression test
  - next: independent THEMIS review and APOLLO verification of 3979984c265132eafe20b6ba2b55ba912e806bf1 (ATH-AC-80)
  - remaining: every --evidence value appears in EXECUTION-HISTORY.jsonl UOW_FINISHED record
- `ATH-AC-79` [AWAITING_REVIEW] — MEDIUM: docs/planning/athena-evidence/2026-12-10-ASSURANCE-APOLLO-VERIFY-e6d2f51-fullscope.md states 14/14 checks in 3 places but athena experiment emits 13; correct to 13/13 with an errata block preserving provenance
  - next: independent THEMIS review and APOLLO verification of 3979984c265132eafe20b6ba2b55ba912e806bf1 (ATH-AC-80)
  - remaining: no unannotated experiment count contradicts a reproducible run
- `ATH-AC-83` [AWAITING_REVIEW] — Independent assurance of PR #81 artifact at cc15781: THEMIS review and APOLLO verification of the durable ATHENA engine authored by HEPHAESTUS
  - next: re-review and re-verify at the current HEAD; prior evidence was invalidated when the artifact changed
  - remaining: AC1-AC9 independently reviewed and verified at cc15781 by distinct child executions
- `ATH-AC-84` [AWAITING_REVIEW] — Remediate THEMIS LOW finding from cc15781: the remediation evidence report must carry an explicit Artifact SHA header; then obtain a fresh THEMIS review at the new SHA
  - next: await the THEMIS cycle-3 verdict at c41a1df27e471a7cae53e3fefaf32af80e88bd20 (remediation tracked as ATH-AC-86)
  - remaining: Remediation report carries Artifact SHA header; fresh THEMIS review at new head is PASS/APPROVED
- `ATH-AC-85` [IN_PROGRESS] — Harden the task state machine so a non-passing review verdict cannot leave a task in AWAITING_REVIEW: assert on every transition into AWAITING_VERIFICATION or COMPLETE that a passing review bound to the task artifact_sha exists, and cover it with a test.
  - next: address verification findings: VERIFIED_WITH_GAPS
- `ATH-AC-86` [AWAITING_REVIEW] — Split evidence-record SHA field into 'Artifact remediated/reviewed' and 'Evidence base commit'; align ATHENA-ORCHESTRATION.md evidence convention text and test_evidence_convention.py to require both fields, with the evidence base verified to be an existing commit in history; fix 2026-12-10T0532Z-ATHENA-REMEDIATION-ATH-AC-84.md which names cc15781 although its 263-test evidence was produced at 4f3cfe9.
  - next: re-review and re-verify at the current HEAD; prior evidence was invalidated when the artifact changed
  - remaining: Evidence records carry both an artifact field and an evidence-base field naming an existing commit, test_evidence_convention.py fails when either field is missing or the evidence base is not a real commit (negative control reproduced), Fresh independent THEMIS review at the new head returns APPROVE (cycle 3 of 3; escalate if not)
- `ATH-AC-87` [PARTIALLY_COMPLETE] — Remediate THEMIS findings F2-F7 from the c41a1df review: recovery brief self-window, evidence-convention artifact-SHA validation, guide header accuracy, authority-flag normalisation, in-tree prior-cycle reports, dispatch-probe wording
  - next: await result from hephaestus-engineering
  - remaining: F2-F7 each remediated with a test or an in-tree artifact
- `ATH-AC-88` [PARTIALLY_COMPLETE] — Dispatch assurance cycle 4: independent THEMIS review and APOLLO verification bound to e6199f9, then commit both reports plus the ATH-AC-87 evidence record in-tree. Environment note: no Agent Canvas backend was reachable from this run (localhost:8001 answered 000), so no child execution could be spawned; a run with a reachable backend must perform the dispatch. ATHENA must not self-review or self-verify.
  - next: run assurance dispatch from a run with a reachable Agent Canvas backend; gate ATH-AC-85/97 review at b0dd4d8
  - remaining: THEMIS report and APOLLO report exist in docs/planning/athena-evidence/ and name e6199f9 as the artifact SHA
- `ATH-AC-97` [AWAITING_REVIEW] — PR #81 tracked 276 .athena/ runtime-state files although .gitignore ignores .athena/ and test_no_athena_state_file_is_tracked requires none; remove tracked state from the branch and keep durable state on athena/state
  - next: dispatch distinct child THEMIS review of PR #81 head 17e736e (covers ATH-AC-85, ATH-AC-97, ATH-AC-98) from a run with a reachable Agent Canvas backend
- `ATH-AC-98` [AWAITING_REVIEW] — PR #81 was red at 4e09c2f: docs/planning/athena-evidence/2026-12-10T1015Z-ATHENA-UOW-ATH-AC-85.md used the label 'Artifact SHA (implementation under review)' and reused b0dd4d8 as the evidence base, so test_evidence_convention.py failed and the suite reported 1 failure at head
  - next: independent THEMIS review and APOLLO verification at 17e736edec57a36000aa29fb23dcbe755a8d508f
  - remaining: suite green at head; record carries 'Artifact SHA (remediated/reviewed)' and a distinct 'Evidence base commit'

### Blocked tasks
- `ATH-AC-28` — {'detail': 'origin/main records OD-10 Option B (D-023) and OD-11 (D-024) bounded Class A/B delegation; Class C is excluded and PR #81 is Class C/mixed pending independent classification, so unattended integration stays disabled', 'id': 'OD-10/OD-11', 'state': 'DECIDED_ON_MAIN_BUT_CLASS_C_EXCLUDED', 'type': 'owner_decision'}
- `ATH-AC-43` — {'attempts': 2, 'reason': 'Bounded verification run recorded a dispatch contract only; no child conversation was spawned. ATH-AC-43 remains gated by ATH-AC-45 (owner+THEMIS independence rule); not retried.', 'since': '2026-12-09T16:03:29.537460+00:00'}
- `ATH-AC-44` — {'attempts': 3, 'reason': 'Dispatch-contract probe only; no child conversation was spawned in this UoW. ATH-AC-44 remains gated by ATH-AC-45 (owner+THEMIS independence rule).', 'since': '2026-12-09T15:34:31.207387+00:00'}
- `ATH-AC-45` — {'detail': 'assurance-artifact independence rule is undecided; gate change requires owner + THEMIS', 'id': 'ATH-AC-45', 'state': 'AWAITING_OWNER_AND_THEMIS', 'type': 'owner_decision'}
- `ATH-AC-59` — {'blocked_scope': 'integration only; assurance work complete at 6bd2b4f', 'owner_question': 'ZEUS-20261209T2020Z-5570f3', 'reason': 'owner decision open: OD-10 register row says OPEN - NOT ADOPTED while docs/DECISIONS.md D-023/D-024 record an accepted bounded Class A/B integration delegation (Class C excluded); ATHENA takes no integration action until the owner clarifies'}

### Active delegations
- `ATH-AC-87` -> hephaestus-engineering (deadline 2026-12-10T14:44:23.692123+00:00)
- `ATH-AC-119` -> themis-independent-pr-review (deadline 2026-12-10T14:45:00+00:00)
- `ATH-AC-120` -> apollo-verification (deadline 2026-12-10T14:45:00+00:00)

Reconcile this against GitHub issues, PRs and the working tree before selecting work. Do not blindly repeat the previous prompt.

## Lifecycle

1. RECOVERY (0-3 min): acquire lock, recover checkpoint, reconcile repo/GitHub.
2. PLANNING (3-5 min): METIS selects eligible work and bounds the plan.
3. EXECUTION (5-18 min): delegate to specialists within the deadline.
4. EVALUATION (18-21 min): THEMIS and APOLLO bind evidence to the artifact SHA.
5. CHECKPOINT (21-25 min): persist state and release the lock. Mandatory.
