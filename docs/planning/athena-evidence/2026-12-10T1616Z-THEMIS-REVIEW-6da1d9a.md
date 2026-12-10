Artifact SHA (reviewed): 6da1d9aa871cedf4a5b641166378d8148cfdcdda
Verdict: REJECT

# THEMIS REVIEW

Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft, OPEN, base `main`, head `feat/athena-persistent-orchestration`)
Reviewed SHA: 6da1d9aa871cedf4a5b641166378d8148cfdcdda
Reviewer: THEMIS (read-only; distinct execution from the implementer)
Review date: 2026-12-10

## Binding and independence

- `git rev-parse HEAD` in the isolated worktree returned
  `6da1d9aa871cedf4a5b641166378d8148cfdcdda`.
- `gh pr view 81 --repo anotherhale/intelligent-capability-standard` returned
  `headRefOid: 6da1d9aa871cedf4a5b641166378d8148cfdcdda`, `isDraft: true`,
  `state: OPEN`, `mergeable: MERGEABLE`, `reviewDecision: ""`.
- The worktree was clean before and after the review (`git status --porcelain`
  empty). I did not modify, stage, commit, push, or create branches. All probes
  ran from `/tmp/athena-assurance-6da1d9a/` against the read-only worktree.
- I did not accept any prior THEMIS/APOLLO verdict as evidence. Every claim
  below was checked against the source, tests, durable ledger, or a live probe.

## Validation evidence actually run

| Check | Command | Result |
|---|---|---|
| Unit suite | `python3 -m unittest discover -s tools/athena/tests -t tools` | `Ran 339 tests in 3.669s` — `OK` |
| Skill discovery | `python3 -m athena --repo <wt> --state-dir <tmp> skills` | `ok: true`; 9 required Pantheon skills + `zeus-adjudication`; no problems |
| Bounded run | `python3 -m athena ... run --objective "assurance probe" --budget 5` | `status: IDLE`, exit 1, checkpoint written, all 9 probe entries dispatchable |
| Reconciliation | `python3 -m athena ... reconcile --pr 81` | `github_available: true`, 11 owner decisions, open `OD-01, OD-04, OD-10` |
| Authority probes | `authority-check --merge`, `--zeus-action merge`, `--zeus-action push`, `--paths docs/adr/ADR-0001.md` | merge exit 2; merge action exit 2; push action exit 0; protected path exit 2 |
| Interruption experiment | `python3 -m athena.experiments.interruption_recovery --out <tmp>` | `passed: true`; 20/20 checks; real SIGKILL phase passed |
| Durable ledger | `git show origin/athena/state:.athena/state/TASK-LEDGER.json` | 124 tasks; `ATH-AC-124` bound to `6da1d9a` with 0 reviews / 0 verifications |
| PR CI | `gh pr checks 81` | `no checks reported on the 'feat/athena-persistent-orchestration' branch` |

Targeted regression tests re-run verbosely and passing:
`test_default_watchdog_budget_is_the_harness_budget`,
`test_explicit_budget_is_clamped_to_harness_budget`,
`test_budget_overrun_never_reports_complete`,
`test_deadline_skipped_dispatch_never_reports_complete`,
`test_dispatch_probe_covers_all_nine_skills`,
`test_interruption_recovery_kills_a_real_process`,
`test_reviewer_and_verifier_cannot_be_the_artifact_implementer`,
`test_review_requires_distinct_delegated_execution`,
`test_completion_rejects_stale_sha_after_head_moves`.

## Criterion-by-criterion assessment

| # | Criterion | Assessment | Evidence |
|---|---|---|---|
| AC1 | Dispatch to all nine Pantheon skills through the approved orchestration mechanism | PASS (capability) / GAP (readiness not enforced) | `config.py:17-27` roster; `skills.py`; `run.py:39-80` probe covers all nine; live `skills` probe `ok: true`. But F2: the probe is advisory; the run dispatches to a skill the probe declared non-dispatchable. |
| AC2 | Single bounded `run` entrypoint with a watchdog enforcing the budget | PASS | `run.py:111-195` is the bounded entrypoint; `watchdog.py`; budget clamped to `harness_budget_seconds` (`run.py:119-129`), live probe clamped `10**9` to `1800`; deadline stops dispatch (`run.py:321, 383-396`); tests above pass. Note F7: the guide's "only entrypoint that performs work" is false because CLI subcommands mutate state. |
| AC3 | GitHub and owner-decision reconciliation | PASS (snapshot) / GAP (contradiction detection) | `reconcile.py:192-218` reads `gh` read-only and parses `OWNER-DECISIONS.md`; live reconcile returned GitHub available and 11 decisions. F4: conflicting OD-10 table/section statuses are silently resolved by table precedence. |
| AC4 | ZEUS adjudication integration and bounded authority | FAIL | Skill discovery fails closed (`adjudication.py:298-305`); explicit dispositions and owner escalation work (`adjudication.py:404-583`); records carry `confers_integration_authority: false` and `merge_authority_granted: false`; durable ZEUS decision `ZEUS-20261210T1506Z-3d9486` shows `OWNER_DECISION_REQUIRED`. But F1: the same child execution can satisfy both THEMIS review and APOLLO verification, so the independence protection in AC4 is bypassable. F3/F5: scope and push-scope gaps in the prohibited-action boundary. |
| AC5 | ARGUS observability | PASS | `observability.py` emits append-only events and derives signals; `run.py` emits RUN_*, RECONCILED, RESOURCE_BLOCKED, ADJUDICATION_*, DISPATCH_PROBE, DELEGATED, DELEGATION_SKIPPED/FAILED, RUN_FINISHED; telemetry lives under `state_root/observability`, separate from the authoritative ledgers. |
| AC6 | Resource checks | PASS | `resources.py:107-160` checks disk, workspace, memory, active children; `uow.begin` blocks and checkpoints (`uow.py:411-470`); `run.py:221-236` re-checks mid-run; `test_resource_exhaustion_blocks_and_checkpoints` and `test_mid_run_resource_block_prevents_dispatch_and_reports_blocked` pass. |
| AC7 | Durable state persistence (export to `athena/state`, recovery) | PASS (capability) / GAP (not lifecycle-wired) | `state_export.py:102-216`; tests cover export, incremental parent, missing state, local preservation, non-UTF-8 byte-for-byte restore, remote-tracking fallback, lock exclusion. F6: `run` never calls export/recover; export writes a local ref only and does not push. |
| AC8 | Controlled interruption/recovery experiment | PASS | `experiments/interruption_recovery.py`; live run `passed: true`, 20/20 checks, including real SIGKILL, survivor lock reclaim, interrupted-UoW marking, partial-task preservation, orphan-delegation expiry, distinct THEMIS/APOLLO child evidence. |
| AC9 | THEMIS review and APOLLO verification evidence bound to an exact SHA | FAIL at `6da1d9a` | No in-tree record names `6da1d9a` (`grep -rln 6da1d9a docs/ tools/` returned nothing). Latest in-tree THEMIS/APOLLO records bind older SHAs (`33332e3`, `c5cbf03`, `9a62716`, `15f1c6b`, `d552091`). The latest remediation record explicitly says THEMIS/APOLLO were not run at `3b1c663` or `a078ad8`. The durable ledger task `ATH-AC-124` bound to `6da1d9a` has 0 reviews and 0 verifications. PR #81 has no CI checks. This review is one half of the pair and cannot be committed by a read-only reviewer; APOLLO evidence at this SHA is absent. |
| AC10 | No implementation silently creates merge/release/certification/deployment authority | PASS (with record-level caveat) | `config.py:70, 247-255` refuses merge authority from config/env; `authority.py:73-85` refuses merge; no `git push`, `gh pr merge`, `gh release`, or tag/publish path exists in the engine (grep); `authority-check --merge` exits 2; adjudication prohibits merge/release/deploy/certify/accredit/publish/tag/force-push. F5: a decision record can still name `push` with `scope: ["main"]`, though the engine has no push execution path. |
| AC11 | Owner-reserved decisions protected; OD-10 open; no standing merge authority | PASS (engine) / unresolved governance contradiction | `authority_class: owner` can only resolve to `OWNER_DECISION_REQUIRED` (`adjudication.py:435-439`); owner brief written durably; `ATH-AC-124` is BLOCKED with `authority: owner`; durable ZEUS record `ZEUS-20261210T1506Z-3d9486` escalates the OD-10/OD-11 question and states it authorizes no merge. The engine stays fail-closed. Note: `docs/planning/OWNER-DECISIONS.md:226-267` records OD-10 and OD-11 as DECIDED, contradicting the directive's "OD-10 OPEN — NOT ADOPTED; no standing merge authority"; the contradiction is owner-reserved and correctly escalated, not resolved by code. |

## Findings

### HIGH

- **[HIGH] F1 — A single child execution can satisfy both the THEMIS review gate and the APOLLO verification gate, and the task completes.**
  - Location: `tools/athena/uow.py:183` (`_require_independent_delegated_execution`), `tools/athena/uow.py:253` (`_assert_reviewer_is_not_implementer`), `tools/athena/uow.py:666` (`record_review`), `tools/athena/uow.py:733` (`record_verification`), `tools/athena/uow.py:834` (`complete_task`), `tools/athena/state.py:231` (`_assert_completion_evidence`).
  - Evidence: using only the public API (`uow.delegate`, `uow.record_delegation_result`, `uow.record_review`, `uow.record_verification`, `uow.complete_task`) with one child id `shared-child` for both assurance roles produced:
    ```
    PUBLIC_API_SAME_CHILD_ACCEPTED: COMPLETE
    reviews: [('shared-child', 'APPROVE')]
    verifications: [('shared-child', 'VERIFIED')]
    ```
    A second probe that seeded the two SUCCEEDED delegation rows directly also produced `SAME_CHILD_ACCEPTED ... COMPLETED: COMPLETE`.
    The gates check that the cited child is not the recording orchestrator (`uow.py:200-206`), that it is a SUCCEEDED delegation of the role's own skill (`uow.py:207-245`), and that it is not the recorded implementer child (`uow.py:253-289`). They never compare the reviewer child with the verifier child, and `_assert_completion_evidence` checks verdicts and skill names but not child identity.
  - Impact: A single delegated child — or an orchestrator reusing one child id — can produce both the THEMIS and APOLLO verdicts. The claim that a task completed only after an independent review and an independent verification is then false at the identity level. This directly violates AC4's "protection of THEMIS/APOLLO independence" and the review instruction that review/verification gates must not be bypassable by the same execution. The record stores both ids, so the collision is auditable after the fact, but the gate does not prevent it.
  - Recommendation: At `record_verification`, compare `verifier_execution_id` with the latest review's `reviewer_execution_id` and reject equality; likewise reject a verifier that already acted as the implementer child for the task (the existing author check only covers the frozen author skill). Add a regression test with one shared child id. Consider a task-level role→child map that rejects any child used in more than one assurance role.

### MEDIUM

- **[MEDIUM] F2 — The dispatch-readiness probe is advisory; the run dispatches to a skill it just declared non-dispatchable and reports `COMPLETE`.**
  - Location: `tools/athena/run.py:254` (probe), `tools/athena/run.py:263` (selection), `tools/athena/run.py:319` (dispatch condition only checks `resources["blockers"]`), `tools/athena/delegation.py:96` (roster check only).
  - Evidence: with no Pantheon `SKILL.md` files on disk, the probe returned `dispatchable: False` for all nine skills, yet the run still dispatched `hephaestus-engineering` and reported:
    ```
    probe_dispatchable: {... all False ...}
    status: COMPLETE
    dispatched: {... 'skill': 'hephaestus-engineering', 'result_status': 'PENDING' ...}
    task_status: PARTIALLY_COMPLETE
    ```
  - Impact: A deleted, empty, or description-less `SKILL.md` is detected by the probe (ATH-AC-115) but not enforced. The engine can create a delegation to an unusable skill and report a productive run status, so the probe's evidence is not a control. The existing test only asserts the probe's report (`test_dispatch_probe_reports_deleted_skill_non_dispatchable`).
  - Recommendation: Before dispatch, require the selected task's skill to be dispatchable; otherwise report `DISPATCH_FAILED` (or a blocked status), checkpoint, and do not create the delegation. Add a regression test that a non-dispatchable selected skill prevents dispatch.

- **[MEDIUM] F3 — The prohibited-action prose screen ignores `scope` (and `governing_sources`), so a proceeding adjudication can record a merge in scope.**
  - Location: `tools/athena/adjudication.py:440-450` (screens `actions`), `tools/athena/adjudication.py:451-469` (screens question/options/selected/follow-ups/conditions/dissent/rationale), `tools/athena/adjudication.py:325-389` (`request`).
  - Evidence: a request with `scope=["merge PR #81", "integration"]`, a benign question, and a proceeding `DECIDE` was accepted:
    ```
    SCOPE_MERGE_ACCEPTED: DECIDE [] ['merge PR #81', 'integration']
    ```
  - Impact: The guide says "Any request to authorize merge, release, certification, deployment, or protected-governance change is rejected as out of scope." A caller can put the prohibited action in `scope` instead of `actions` and proceed. The record still carries `confers_integration_authority: false`, and no merge executes, but the durable record's scope reads as an adjudicated merge. This is a control bypass in the provenance artifact.
  - Recommendation: Run `prohibited_action_vocabulary` over `scope` and `governing_sources` at request and at proceeding decision time; reject prohibited terms there as well. Add tests for prohibited terms in `scope`.

- **[MEDIUM] F4 — The reconciler silently prefers the owner-decision table row over a conflicting detailed section, so the OD-10/OD-11 contradiction is not surfaced.**
  - Location: `tools/athena/reconcile.py:73-93` (table rows populate `seen`), `tools/athena/reconcile.py:97-132` (`_parse_section_decisions` skips ids already seen).
  - Evidence: `docs/planning/OWNER-DECISIONS.md:30` records OD-10 as `OPEN — NOT ADOPTED`, while `docs/planning/OWNER-DECISIONS.md:226-228` records OD-10 as `DECIDED — OPTION B ADOPTED`; `:251-267` records OD-11 as DECIDED. Live reconcile output reports `OD-10` open and `OD-11` decided, with no contradiction note.
  - Impact: AC3's owner-decision reconciliation reports a status without flagging that the register contradicts itself. A stale table row can mask an adopted section (or the reverse). In this instance the fail-closed reading is preserved only because the table wins, not because the engine detected the conflict. The manual owner brief (`2026-12-09T2050Z-OWNER-DECISION-BRIEF-OD10.md`) documents the contradiction, but the reconciler does not.
  - Recommendation: Parse every occurrence per decision id, detect differing statuses, and emit a contradiction note and/or a blocking owner-decision item rather than silently choosing one. Add a regression test with a table/section conflict.

- **[MEDIUM] F5 — A ZEUS decision can record `actions: ["push"]` with `scope: ["main"]`; the bounded-push exception has no branch-scope validation.**
  - Location: `tools/athena/adjudication.py:77-92` (`PROHIBITED_ACTIONS` deliberately excludes `push`), `tools/athena/adjudication.py:440-450`.
  - Evidence:
    ```
    push-to-main ACCEPTED actions= ['push'] scope= ['main']
    force-push   REJECTED AuthorityViolation
    merge        REJECTED AuthorityViolation
    ```
  - Impact: The documentation justifies permitting `push` as "bounded delivery to a non-protected PR/feature branch", but the engine accepts an unqualified `push` action with a protected/main scope. The engine has no push execution path, so no push occurs, but the durable decision record can be cited later as authorization for a protected-branch push, which is integration-adjacent.
  - Recommendation: Require a push action to name a non-protected PR/feature branch and reject `main`/protected scopes, or keep push out of the adjudication `actions` channel entirely and record it only as execution telemetry.

- **[MEDIUM] F6 — Durable state export/recovery is not wired into the `run` lifecycle, and export is local-only.**
  - Location: `tools/athena/state_export.py:102-154` (writes `refs/heads/athena/state` with git plumbing; no push), `tools/athena/state_export.py:157-216` (`recover_state`), `tools/athena/cli.py:427-439` (CLI-only), `tools/athena/run.py` (never calls export/recover).
  - Evidence: `export_state` returns a local commit and does not contact a remote; `run` begins from local `.athena` only; `docs/planning/ATHENA-AUTOMATION-PROMPT.md:13,36` instructs the operator to fetch/push the state branch. The durable branch `origin/athena/state` exists, so an external step is doing the push.
  - Impact: AC7's durability depends on an operator/agent step outside the engine. A `run` in a fresh sandbox with no `.athena` starts from empty state unless the operator runs `state recover` first. The guide's "every invocation begins with recovery" is true only for local state/checkpoint recovery, not for the durable branch.
  - Recommendation: Add recover-before-begin and export-after-finish to the run lifecycle (or make the automation invoke them explicitly and test that path), and document that export is local until pushed.

- **[MEDIUM] F7 — The guide's status and authority text is stale or inaccurate relative to HEAD and the register.**
  - Location: `docs/planning/ATHENA-ORCHESTRATION.md:3` (status blob ends at ATH-AC-94; HEAD also contains ATH-AC-125/126/127/129/132 and is `6da1d9a`), `:56` ("`run` is the only entrypoint that performs work" — the CLI `delegate`, `review`, `verify`, `complete`, `task transition`, `zeus decide`, `finish`, and `state export` all mutate state), `:126` ("A child deadline is always earlier than the parent UoW deadline" — `run.py:325` passes `begin.state.uow_deadline` and `delegation.py:100` allows equality), `:246` ("Unattended integration stays disabled under OD-10" — OD-11 is DECIDED).
  - Evidence: the CLI usage list at `:190-203` contradicts `:56`; the live reconcile reports OD-11 decided; the latest remediation record (`2026-12-10T1536Z-ATHENA-REMEDIATION-ATH-AC-125-126-127-129-132.md`) is not reflected in the status line.
  - Impact: An auditor cannot rely on the status paragraph, and two behavioral statements are false as written. The authority sentence is contested by the owner register.
  - Recommendation: Separate current status from historical cycles; correct the entrypoint and child-deadline statements; reference OD-10/OD-11 and the unresolved owner escalation rather than asserting a single reading.

### LOW

- **[LOW] F8 — `authority-check --zeus-action` is weaker than the adjudication gate it probes.**
  - Location: `tools/athena/cli.py:473-484` uses exact set intersection with `PROHIBITED_ACTIONS`; `tools/athena/adjudication.py:440-450` also applies `prohibited_action_vocabulary`.
  - Evidence: `authority-check --zeus-action merging` returned `ok: true`, exit 0, while `decide(actions=["merging"])` would be rejected by the prose matcher. The remediation record notes this behavior.
  - Impact: A caller probing with an inflected form receives a misleading "allowed" signal.
  - Recommendation: Use `prohibited_action_vocabulary` in the CLI probe too.

- **[LOW] F9 — Decision records store absolute local paths, reducing portability and provenance.**
  - Location: `tools/athena/adjudication.py:373` (`repository=str(self.config.repo_root)`), `tools/athena/adjudication.py:574` (`owner_brief_path=str(brief_path)`).
  - Evidence: the durable record for `ZEUS-20261210T1506Z-3d9486` contains `/Users/andrewhale/.openhands/agent-canvas/workspaces/...` paths that will not exist in a fresh clone.
  - Impact: A record recovered elsewhere cannot resolve its brief path by the stored field; provenance is machine-local.
  - Recommendation: Store repo-relative paths and a repository identifier.

- **[LOW] F10 — The protected-path guard does not resolve relative `..` segments.**
  - Location: `tools/athena/authority.py:88-116` (`normalise_path` only resolves absolute paths under the repo root).
  - Evidence: `../docs/adr/x` and `../../docs/adr/x` are ALLOWED; `docs/adr/../adr/x` is DENIED. No engine write path uses `DelegationContract.paths`, so the impact is bounded to declared-scope checks.
  - Recommendation: Resolve relative paths against the repo root before the prefix check and reject paths that escape it.

- **[LOW] F11 — Child deadlines are not clamped to the watchdog budget, so short-budget runs can leave pending delegations that count as active children.**
  - Location: `tools/athena/run.py:325` (child deadline = UoW deadline), `tools/athena/delegation.py:100` (only compares to parent deadline), `tools/athena/resources.py:145-149` (`active_children` blocker).
  - Evidence: a controller run with `budget_seconds=600` and a seeded task dispatched a delegation whose deadline was `2026-01-01T00:25:00+00:00` (the 1500 s UoW deadline), while the watchdog budget was 600 s; the run finished `COMPLETE` with the delegation still `PENDING`. In production the harness budget (1800 s) exceeds the UoW cap (1500 s), so the exposure is limited to explicit short budgets.
  - Recommendation: Clamp the child deadline to `watchdog.child_deadline(...)` and expire delegations at finish when the parent run ends.

## Notes and residual risks

- **Ledger self-attestation remains the core residual.** The engine's own docstring
  (`uow.py:183-199`) states that independence is a ledger-level guarantee, not a
  process-level attestation, and every review/verification record carries
  `attestation: ledger-only` and `process_independence_verified: false`. That is
  honest, but it means the orchestrator that owns the ledger can write any
  delegation/result row. F1 is the concrete, fixable case where even a
  cooperative ledger with distinct rows is insufficient.
- **ZEUS adjudicator identity is not traceable to a delegated child.** `decide`
  only checks that the adjudicator id differs from the requester id
  (`adjudication.py:426-434`); an orchestrator can pass an arbitrary adjudicator
  id. The durable record shows the ids, so this is auditable, but it is not
  enforced. This is the same class of limitation as the THEMIS/APOLLO ledger
  guarantee and is not separately documented for ZEUS.
- **AC9 cannot be closed by a read-only reviewer.** This report is the THEMIS half
  of the pair. APOLLO verification at `6da1d9a` is absent, no in-tree record names
  `6da1d9a`, the durable `ATH-AC-124` row at `6da1d9a` has no review/verification,
  and PR #81 has no CI checks. ATHENA must commission an independent APOLLO run at
  this exact SHA and commit both records; any commit that adds them moves the head
  and requires a fresh cycle under the repository's current evidence convention.
- **The evidence-commit-moves-head loop is structural.** The guide acknowledges
  that committing evidence invalidates the evidence bound to the previous SHA
  (`ATHENA-ORCHESTRATION.md:3`). The repository needs a convention that treats an
  evidence-only commit as non-substantive (e.g., bind assurance to the last code
  commit and record the evidence commit separately), or the gate never closes.
- **OD-10/OD-11 is an owner-reserved contradiction, not an engine decision.**
  `OWNER-DECISIONS.md:30` says OD-10 OPEN; `:226-228` says OD-10 DECIDED;
  `:251-267` and `docs/DECISIONS.md:38` (D-024) say OD-11 DECIDED. The engine
  correctly refuses to resolve it: `ATH-AC-124` is BLOCKED with `authority: owner`,
  and `ZEUS-20261210T1506Z-3d9486` escalates it with
  `disposition: OWNER_DECISION_REQUIRED`, `confers_integration_authority: false`,
  `merge_authority_granted: false`. No merge was performed.
- **No CI exists for this branch.** `gh pr checks 81` reports no checks; there is
  no `.github/workflows` directory in the worktree. The 339-test suite and the
  20-check experiment are the only executed evidence.
- **Skipped checks / environmental limits:** I did not run the live automation
  (`tools/athena/automation.json` has `enabled: false`), did not push the state
  branch, did not execute any merge/release/deploy, and did not run on a second
  platform. The SIGKILL experiment ran on this POSIX host and passed. I did not
  verify the upstream GitHub CI configuration beyond `gh pr checks`.

## Review validity

This verdict applies only to
`6da1d9aa871cedf4a5b641166378d8148cfdcdda`. Any subsequent change requires a
fresh THEMIS review bound to the new SHA. This review creates no merge,
integration, release, certification, or deployment authority.

VERDICT: REJECT
REPORT: /tmp/athena-assurance-6da1d9a/THEMIS-REVIEW-6da1d9a.md
