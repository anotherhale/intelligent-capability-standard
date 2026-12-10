THEMIS REVIEW
Repository: anotherhale/intelligent-capability-standard (local checkout /tmp/athena-themis-ws)
PR: #81 — "Add durable ATHENA orchestration engine (tools/athena)"
Reviewed SHA: aa61effd541af116ea61c1c063ef4549109f225c
Diff base: 5ec766f747fba3c3d968bb7a424ab0a11da11dbf
Requirements / scope: acceptance criteria 1-8 for the ATHENA orchestration engine
  (nine-skill dispatch; single bounded run + watchdog; GitHub/owner-decision
  reconciliation with offline degradation; ARGUS signals; resource guards;
  durable state/recovery; interruption-recovery experiment; SHA-bound
  THEMIS+APOLLO evidence and authority boundary).
Validation evidence: checks actually run are listed under "Checks actually run".

VERDICT: REQUEST CHANGES

FINDINGS:

- [HIGH] No review/verification evidence is bound to the reviewed SHA
  Location: docs/planning/athena-evidence/ (all files); docs/planning/ATHENA-ORCHESTRATION.md:140
  Evidence: `grep -rn "aa61eff" docs/ tools/` returns no matches. Every evidence
    document is bound to an earlier commit: 3d25c75 (latest), 3684f9f, 1091b0c,
    50cde43, ec1b1a75, 562fa9a. `git log` shows aa61eff is 3 commits after the last
    evidence commit e196fbf and 5 commits after the last reviewed SHA 3d25c75
    (f17f4ab, 6e663a0, aa61eff all post-date the evidence). The document itself
    states: "THEMIS independent review and APOLLO verification are pending for the
    implementing commit." Prior THEMIS verdicts were REQUEST CHANGES (3d25c75,
    50cde43, 3684f9f), so nothing carries forward as an approval.
  Impact: Acceptance criterion 8 is unmet. The PR has no independent THEMIS review
    or APOLLO verification bound to the exact artifact it proposes to integrate.
    Integration on this SHA would violate the repository's SHA-binding rule.
  Recommendation: Run fresh, independent THEMIS and APOLLO passes against
    aa61eff (or a later head), record both verdicts in the evidence directory with
    the full SHA, and re-review.

- [HIGH] Completion accepts stale review/verification evidence after the artifact SHA changes
  Location: tools/athena/uow.py:466-519 (record_review), :521-605 (record_verification),
    :607-677 (complete_task); tools/athena/recovery.py:147-160;
    docs/planning/ATHENA-ORCHESTRATION.md:69
  Evidence: `record_review` and `record_verification` only compare two
    caller-supplied strings (`artifact_sha == reviewed_sha`, `artifact_sha ==
    verified_sha`); neither resolves the SHA against git HEAD or checks that the
    object exists. `complete_task` never compares `artifact_sha` to the live HEAD.
    `recovery.prepare_recovery` detects `current.start_sha/end_sha !=
    repo_state.head_sha` but only appends a note and sets `needs_reconciliation`;
    it does not invalidate any task's `reviews`/`verifications` or `artifact_sha`.
    The documentation claims: "a changed SHA invalidates prior review and
    verification evidence for that task" — no code implements this.
    Reproduced in a scratch git repo: review+verify at SHA A, commit B (new HEAD),
    then `athena complete --task-id T --sha A --evidence stale` returned exit 0 and
    the task became `COMPLETE` with `artifact_sha=A` while live HEAD was B.
    `athena recover` reported only a note, no invalidation.
  Impact: The SHA binding the engine advertises is declarative, not enforced. A
    task reviewed against an older artifact can be marked COMPLETE after the code
    changed, defeating the "verdicts require SHA binding" and "changed SHA
    invalidates prior evidence" guarantees. This is the core assurance property
    of the completion gate.
  Recommendation: On completion (and on review/verify ingestion) require the
    supplied SHA to equal the live `repo.head_sha` (or explicitly recorded
    artifact SHA), and invalidate/expire task review and verification records when
    recovery observes a HEAD change. Add regression tests for both.

NON-BLOCKING FINDINGS:

- [MEDIUM] A mid-run resource block is reported as a successful COMPLETE run
  Location: tools/athena/run.py:194-214, :262
  Evidence: `_execute` checks resources, emits `RESOURCE_BLOCKED`, but still calls
    `uow.finish(...)` and sets `report["status"] = "COMPLETE"` when
    `resources["blockers"]` is non-empty (dispatch is skipped). `cmd_run` then
    exits 0. The pre-dispatch `begin` path does block correctly
    (uow.py:214-290), so this only affects a resource change detected mid-run.
  Impact: A run that deliberately skipped all work for resource reasons reports
    success; automation and operators reading `status` can mistake a blocked run
    for a productive one (the ARGUS signal says BLOCKED, contradicting the
    report).
  Recommendation: Propagate a BLOCKED status/exit code when blockers are present
    instead of COMPLETE.

- [MEDIUM] The run-path resource check does not evaluate child count
  Location: tools/athena/run.py:194; tools/athena/uow.py:234-235
  Evidence: `run._execute` calls `self.uow.resources.check(self.config.repo_root)`
    without `active_children`, so it always sees 0 children. The children cap is
    only enforced inside `begin` (which passes
    `len(self.store.delegations.active())`). The acceptance criterion names
    children explicitly.
  Impact: A second, redundant check gives a false sense of safety and never
    exercises the children guard; the guard is real only at begin time.
  Recommendation: Pass the active delegation count in the run-path check, or
    remove the redundant check and document that begin is authoritative.

- [LOW] Completion evidence does not require the reviewer to be THEMIS
  Location: tools/athena/state.py:162-165
  Evidence: `_assert_completion_evidence` rejects a reviewer equal to the author
    and requires the verifier to be `apollo-verification`, but does not require
    `reviewer_skill == "themis-independent-pr-review"`. The public
    `record_review` path enforces THEMIS (uow.py:479 via
    `AuthorityGuard.assert_independent_review`), but a record appended through
    `TaskLedger.append_review` could satisfy the gate with another skill.
  Impact: Defense-in-depth gap; the durable gate is weaker than the ingestion
    path.
  Recommendation: Require THEMIS in the completion evidence assertion.

- [LOW] Part of the evidence chain is self-produced, not independent
  Location: docs/planning/athena-evidence/2026-12-08T1103Z-APOLLO-THEMIS-562fa9a.md,
    2026-12-08T1250Z-remediation-B1-B2-B3.md
  Evidence: These files explicitly state the review/verification was produced
    inside the ATHENA orchestration conversation and was "NOT independent", or
    that THEMIS/APOLLO had not run against the SHA. They are historical, but they
    show the evidence chain contains non-independent entries that must not be
    counted toward AC-8.
  Impact: Risk of overstating assurance if these are aggregated as passing
    evidence.
  Recommendation: Keep independence status explicit in the final evidence record.

NOTES:
- Criteria 1-7 are substantially implemented and were exercised:
  1. Nine-skill roster: `athena skills` -> `ok:true`, `problems:[]`,
     `required == discovered == 9`.
  2. Single bounded `run` entrypoint with `Watchdog` (parent budget, child
     deadline capping).
  3. `Reconciler` degrades to `available:false` with recorded errors when `gh` is
     absent/failing, and surfaces open owner decisions incl. OD-10.
  4. `Observability.signals` exposes health, progress, stagnation, budget and
     severe events; telemetry is append-only and regenerable.
  5. Resource guards block at `begin` and persist a blocker/checkpoint.
  6. Durable state: CURRENT/TASK/DELEGATION ledgers, checkpoints, recovery.
  7. `interruption_recovery` experiment returned `passed: true` (crash leaves
     lease, next invocation reclaims, marks previous INTERRUPTED, preserves task,
     expires orphaned delegation).
- Authority boundary is enforced in code: merge authority cannot come from config
  or env (`config.py`), `load_authority_config` refuses self-grant while OD-10 is
  open, protected/constitutional paths raise without authorization, and
  `assert_independent_review` refuses self-review. No merge path exists.
- I did not verify the PR description or live GitHub state (no remote configured
  in this checkout); findings are against the checked-out artifact only.

CHECKS ACTUALLY RUN:
- `git rev-parse HEAD` -> aa61effd541af116ea61c1c063ef4549109f225c; clean status.
- `git diff --stat 5ec766f..aa61eff -- tools/athena docs/planning/ATHENA-ORCHESTRATION.md`
  -> 43 files, 8409 insertions.
- `git merge-base --is-ancestor` for every evidence SHA -> all ancestors, but none
  equals HEAD; `git log --oneline 5ec766f..aa61eff` inspected.
- `grep -rn "aa61eff" docs/ tools/` -> no matches.
- `python -m unittest discover -s tools/athena/tests -t .` -> Ran 158 tests, OK.
- `PYTHONPATH=tools python -m athena skills` -> 9/9 required discovered, no problems.
- `PYTHONPATH=tools python -m athena.experiments.interruption_recovery --out ...`
  -> `passed: true`, recovery checks all passed.
- `athena run --budget 5` smoke -> status COMPLETE, health OK, resources reported.
- Stale-SHA reproduction in a scratch git repo (review/verify at A, HEAD moved to
  B, `complete --sha A`) -> exit 0, task COMPLETE at A. Read-only w.r.t. the
  repository; scratch dirs under /tmp only.
- Read: run.py, watchdog.py, observability.py, reconcile.py, resources.py,
  authority.py, config.py, skills.py, state.py, uow.py, recovery.py, cli.py,
  experiments/interruption_recovery.py, ATHENA-ORCHESTRATION.md, all evidence docs.

REVIEW VALIDITY:
This verdict applies only to aa61effd541af116ea61c1c063ef4549109f225c. Any
subsequent change requires a fresh review. THEMIS performed no edits, commits,
pushes, merges, or branch-protection changes.
