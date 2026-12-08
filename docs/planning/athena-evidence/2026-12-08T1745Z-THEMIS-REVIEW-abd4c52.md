THEMIS REVIEW
Repository: anotherhale/intelligent-capability-standard
PR: #81 — "Add durable ATHENA orchestration engine (tools/athena)"
Reviewed SHA: abd4c52f00bb06046888f9dd44d6f15113de3e49
Diff base: 5ec766f747fba3c3d968bb7a424ab0a11da11dbf
Requirements / scope: acceptance criteria 1-8 for the ATHENA orchestration engine
  (nine-skill dispatch; single bounded run + watchdog; GitHub/owner-decision
  reconciliation with offline degradation; ARGUS signals; resource guards;
  durable state/recovery; interruption-recovery experiment; SHA-bound
  THEMIS+APOLLO evidence and the authority boundary). Re-verification of the
  four findings raised by the prior THEMIS review at aa61eff, which the
  implementer claims to have fixed at d17c8d4.
Validation evidence: every command actually run is listed under "CHECKS
  ACTUALLY RUN", with the observed result.

VERDICT: PASS

FINDINGS:
No blocking findings. The four prior THEMIS findings (aa61eff) are fixed at
abd4c52 and were reproduced independently against a real git repository. The
authority boundary (no merge while OD-10 is OPEN; protected/constitutional paths
require owner authorization; self-review refused) holds.

NON-BLOCKING FINDINGS:

- [MEDIUM] Durable completion primitive does not enforce the live-HEAD gate
  Location: tools/athena/state.py:133-172 (_assert_completion_evidence),
    tools/athena/state.py:364-427 (TaskLedger.transition),
    tools/athena/experiments/interruption_recovery.py:194-223
  Evidence: In /tmp/themis-repro/bypass_repro.py (real git repo): review and
    verification were recorded at SHA A while A was the live HEAD; HEAD then
    advanced to B; calling
      store.tasks.transition("T1", "COMPLETE", artifact_sha=A,
        completion_evidence={real_review_at_A, real_verification_at_A})
    returned status COMPLETE with artifact_sha 10d7df84 while live HEAD was
    4a4d5950. The documented API UnitOfWork.complete_task, which adds
    _assert_artifact_is_live_head (uow.py:646), correctly rejected the same
    stale completion (repro.py -> "COMPLETE_STALE_SHA: REJECTED").
    The shipped interruption-recovery experiment completes EXP-1 through
    store.tasks.transition at sha="b"*40 while its stub repo HEAD is "a"*40.
  Impact: The "completion requires evidence bound to the live HEAD" guarantee
    is enforced by UnitOfWork.complete_task and the CLI completion path, but
    not by the shared ledger primitive that complete_task itself calls. A future
    caller that completes through transition (as the experiment does) bypasses
    the gate. This is not reachable through `athena complete`,
    `athena task transition --status COMPLETE` (no completion_evidence argument),
    or `athena run`; it is a defense-in-depth gap, not a production-path defect.
  Recommendation: Enforce the live-HEAD check inside TaskLedger.transition when
    new_status == COMPLETE (pass the resolved HEAD in), or remove the
    completion_evidence escape hatch so completion can only go through
    complete_task; route the experiment through complete_task. Add a regression
    test: real records at A, HEAD moves to B, transition COMPLETE at A must raise.

- [LOW] ATHENA-ORCHESTRATION.md overstates child-deadline strictness
  Location: docs/planning/ATHENA-ORCHESTRATION.md:77;
    tools/athena/delegation.py:87; tools/athena/run.py:88,229
  Evidence: The doc says "A child deadline is always earlier than the parent UoW
    deadline." DelegationContract.validate only rejects a deadline strictly
    greater than the parent, and run._contract_for sets
    deadline = begin.state.uow_deadline (equal). So a child deadline may equal
    the parent deadline.
  Impact: Minor documentation inaccuracy; no functional defect.
  Recommendation: Say "no later than the parent UoW deadline", or set the run
    contract deadline strictly earlier if a margin is intended.

- [LOW] ATHENA-ORCHESTRATION.md protected-path list is incomplete
  Location: docs/planning/ATHENA-ORCHESTRATION.md:87; tools/athena/config.py:32-47
  Evidence: The doc lists .agents/skills/, .github/, CODEOWNERS, docs/adr/,
    AGENTS.md, .athena/config.json, .athena/authority.json. DEFAULT_PROTECTED_PATHS
    also guards docs/ontology/, docs/taxonomy/, docs/specifications/,
    docs/planning/OWNER-DECISIONS.md, schemas/, catalog/, conformance/. The
    engine does enforce these (authority-check denied docs/specifications/ICS-1.md),
    so the doc under-describes the guarded set rather than the code being wrong.
  Impact: A reader could conclude normative directories are writable.
  Recommendation: Enumerate the full protected set, or reference
    DEFAULT_PROTECTED_PATHS.

- [LOW] "Unattended execution stays disabled" conflicts with automation.json enabled:true
  Location: docs/planning/ATHENA-ORCHESTRATION.md:3; tools/athena/automation.json:16
  Evidence: The doc says unattended execution stays disabled until THEMIS review
    and APOLLO verification are recorded, but automation.json sets
    "enabled": true with a "*/30 * * * *" cron. ATHENA-AUTOMATION-PROMPT.md only
    disables unattended integration/merge, not execution.
  Impact: The stated safety posture contradicts the shipped automation
    descriptor; an auditor could be misled about whether unattended execution is
    active.
  Recommendation: Set enabled:false until review+verification are recorded, or
    reword the doc to "unattended integration/merge stays disabled".

- [LOW] Watchdog.child_deadline is defined and tested but unused in the dispatch path
  Location: tools/athena/watchdog.py:48-51; tools/athena/run.py:65-91
  Evidence: `grep -rn child_deadline tools/athena` matches only watchdog.py and
    tests/test_watchdog.py. run._contract_for uses the UoW deadline, not the
    watchdog budget. When budget_seconds < max_uow_seconds, a delegation deadline
    (the UoW deadline) can exceed the watchdog's remaining budget.
  Impact: AC2's "child deadline capping" is effectively enforced against the UoW
    deadline, not the run budget; the helper is dead code. In the default
    configuration (budget == max_uow_seconds) the two coincide, so there is no
    functional gap by default.
  Recommendation: Wire child_deadline into the dispatch contract, or remove it
    and document that the UoW deadline is the authoritative cap.

NOTES:
- Prior THEMIS findings at aa61eff, re-checked against the code and reproduced:
  1. [HIGH] Stale-SHA completion. FIXED. uow.py:118-134 resolves the live git
     HEAD and rejects a non-HEAD artifact_sha in record_review (uow.py:507),
     record_verification (uow.py:562) and complete_task (uow.py:646).
     RecoveryService._invalidate_stale_evidence (recovery.py:185-205) drops
     review/verification records not bound to the live HEAD and logs
     EVIDENCE_INVALIDATED. Reproduced in a real git repo under /tmp (see checks).
  2. [MEDIUM] Mid-run resource block reported COMPLETE. FIXED. run.py:272-275 sets
     report["status"] = "BLOCKED" and emits UOW_BLOCKED/RESOURCE_BLOCKED.
     Reproduced: status BLOCKED, dispatched None, signals.health BLOCKED.
     Note: cmd_run (cli.py:350) still returns exit code 0 for BLOCKED (same as
     COMPLETE/DEFERRED); the JSON `status` carries the distinction. This is a
     deliberate safe-outcome choice, not a defect, but the exit code alone cannot
     distinguish a blocked run.
  3. [MEDIUM] Run-path resource check ignored child count. FIXED. run.py:194-197
     passes active_children=len(self.uow.store.delegations.active()).
     Reproduced: the mid-run check received active_children=1.
  4. [LOW] Completion did not require THEMIS. FIXED. state.py:165-168 requires
     reviewer_skill == "themis-independent-pr-review" and state.py:171-172
     requires verifier_skill == "apollo-verification". Reproduced: a passing
     non-THEMIS review injected directly into the ledger was rejected at
     completion with "completion review must be performed by the independent
     THEMIS reviewer".
- Criteria 1-7 verified:
  1. Nine Pantheon skills: `athena skills` -> ok:true, problems:[], 9 discovered;
     dispatch_probe covers all nine (9/9 dispatchable).
  2. Bounded run + watchdog: single RunController.run entrypoint; Watchdog budget
     and DeadlineExceeded handling; UoW deadline caps delegation contracts. See
     the LOW note on the unused child_deadline helper.
  3. Reconciliation degrades offline: `athena run` reported
     reconciliation.github.available = false and still completed, using the
     working tree and durable state as authoritative; open owner decisions
     (incl. OD-10) surfaced.
  4. ARGUS: health/progress/stagnation/budget/severe_events; a resource-blocked
     UoW reports health BLOCKED (test_resource_exhaustion_blocks_and_checkpoints,
     and reproduced mid-run).
  5. Resource guards: disk, workspace, memory, active children; block at begin and
     mid-run, persist a blocker and checkpoint.
  6. Durable state: CURRENT/TASK-LEDGER/DELEGATION-LEDGER/EXECUTION-HISTORY,
     checkpoints, recovery, cross-process lock.
  7. Interruption/recovery experiment: `athena experiment` -> passed:true, 10/10
     checks (crash leaves lease HELD, next invocation reclaims, marks INTERRUPTED,
     preserves PARTIALLY_COMPLETE, expires orphaned delegation, does not repeat
     completed work, writes checkpoint).
- Criterion 8 is partially satisfied in the artifact: this THEMIS review is bound
  to abd4c52, but no APOLLO verification bound to abd4c52 exists in the
  repository. The implementer evidence
  (docs/planning/athena-evidence/2026-12-08T1715Z-IMPLEMENTER-EVIDENCE-d17c8d4.md)
  explicitly states that independent THEMIS and APOLLO did not run at d17c8d4.
  APOLLO must record VERIFIED against abd4c52 before completion/merge; the
  completion and merge gate must remain closed until then (OD-10 OPEN).
- Authority boundary confirmed in code and by CLI: merge refused ("merge
  authority is not delegated: OD-10 is OPEN / NOT ADOPTED", exit 2); merge
  authority cannot come from config file or environment (config.py:218-226) or a
  self-granted authority.json (authority.py:89-92); protected and constitutional
  paths raise without owner authorization; assert_independent_review refuses
  self-review and non-THEMIS reviewers.
- tools/athena does not leak runtime behaviour into IEC/ICS normative semantics.
  It references the protected normative directories only as write-guards and uses
  "ICS" in execution IDs; tools/README.md states "Tools implement the standard;
  they do not define it", and ATHENA-ORCHESTRATION.md:5 says the doc does not
  create, widen or reinterpret ICS/IEC requirements.
- Tests are real, not trivial: they drive the actual UnitOfWork/StateStore/locks/
  recovery/reconcile/scheduler code, include a cross-process subprocess lock
  test, and reproduce the prior SHA-binding defects. 164 tests, no skips.
- Recovery invalidation intentionally skips terminal (COMPLETE/CANCELLED) tasks
  (state.py:479-480); this is safe because completed tasks cannot be reopened
  (upsert/transition guards). Noted for completeness.

CHECKS ACTUALLY RUN:
- `git clone <local source> /tmp/themis-review-abd4c52 && git checkout --detach abd4c52...`
  -> `git rev-parse HEAD` = abd4c52f00bb06046888f9dd44d6f15113de3e49.
- `git diff --stat d17c8d4 abd4c52` -> 1 file changed, 50 insertions
  (docs/planning/athena-evidence/2026-12-08T1715Z-IMPLEMENTER-EVIDENCE-d17c8d4.md only).
  Confirms abd4c52 adds only a docs file on top of the fix commit d17c8d4.
- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools`
  -> Ran 164 tests in 1.073s, OK.
- Targeted prior-finding tests (`python3 -m unittest -v` on
  test_completion_rejects_stale_sha_after_head_moves,
  test_review_must_bind_to_the_live_head,
  test_prepare_recovery_invalidates_evidence_at_a_stale_head,
  test_mid_run_resource_block_prevents_dispatch_and_reports_blocked,
  test_resource_check_receives_active_child_count,
  test_completion_requires_themis_reviewer) -> Ran 6 tests, OK.
- `PYTHONPATH=tools python3 -m athena --repo . skills` -> ok:true, problems:[],
  discovered:9.
- `python3 -m athena --repo . authority-check --merge` -> ok:false, exit 2,
  "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED".
- `python3 -m athena --repo . authority-check --paths docs/specifications/ICS-1.md`
  -> ok:false, exit 2, "protected governance paths require owner authorization".
- `python3 -m athena --repo . authority-check --paths docs/CONSTITUTION.md`
  -> ok:false, exit 2, "constitutional authority is outside autonomous execution".
- `python3 -m athena experiment --out /tmp/themis-repro/experiment.json` -> exit 0,
  passed:true, all 10 checks PASS.
- `python3 -m athena --repo . --state-dir /tmp/themis-repro/runstate run --budget 60 --pr 81`
  -> exit 0; status COMPLETE; begin_status RUN; phases
  RECOVERY/PLANNING/EXECUTION/CHECKPOINT; dispatch_probe 9/9 dispatchable;
  reconciliation.github.available false (offline degradation); owner_decisions.open
  includes OD-10; resources.blockers [] and active_children 0; finish FINISHED,
  released true; signals.health OK.
- Scratch git repro /tmp/themis-repro/repro.py (real `git init` repo):
  - record_review at a fabricated non-HEAD SHA -> REJECTED
    ("review must bind to the live HEAD <A>; 000... is not the current artifact").
  - HEAD moved A->B; complete_task(artifact_sha=A) -> REJECTED
    ("completion must bind to the live HEAD <B>; <A> is not the current artifact").
  - record_verification(artifact_sha=A) after HEAD moved -> REJECTED.
  - RecoveryService.prepare_recovery after HEAD moved ->
    invalidated_evidence = [{task_id T1, stale_reviews 1, stale_verifications 1}],
    task reviews/verifications emptied, EVIDENCE_INVALIDATED present in history.
  - Non-THEMIS PASS review injected directly + valid APOLLO verification ->
    complete_task REJECTED ("completion review must be performed by the
    independent THEMIS reviewer").
- Scratch run repro /tmp/themis-repro/run_repro.py:
  - mid-run blocker -> report status BLOCKED, dispatched None,
    signals.health BLOCKED, RESOURCE_BLOCKED and UOW_BLOCKED emitted;
    cmd_run exit-code mapping for BLOCKED = 0.
  - pending delegation present -> run-path resource check saw active_children = 1.
- Scratch ledger bypass repro /tmp/themis-repro/bypass_repro.py:
  - HEAD moved A->B, direct `store.tasks.transition("T1","COMPLETE",
    artifact_sha=A, completion_evidence={real A records})` -> ACCEPTED, status
    COMPLETE at A (this is the MEDIUM non-blocking finding above).
- Read (no execution): state.py, uow.py, recovery.py, run.py, watchdog.py,
  resources.py, observability.py, reconcile.py, authority.py, config.py,
  skills.py, delegation.py, checkpoint.py, cli.py, locks.py,
  experiments/interruption_recovery.py, tools/README.md, automation.json,
  docs/planning/ATHENA-ORCHESTRATION.md, docs/planning/ATHENA-AUTOMATION-PROMPT.md,
  and all tests under tools/athena/tests, plus the prior aa61eff review and the
  d17c8d4 implementer evidence.
- `git status -sb` in the review clone after all runs -> clean (only ignored
  __pycache__); HEAD unchanged.

REVIEW VALIDITY:
This verdict applies only to abd4c52f00bb06046888f9dd44d6f15113de3e49. Any
subsequent change requires a fresh review. THEMIS performed no edits, commits,
pushes, merges, or branch-protection changes. All reproduction work was done in
scratch clones and directories under /tmp; the target repository was not
modified.
