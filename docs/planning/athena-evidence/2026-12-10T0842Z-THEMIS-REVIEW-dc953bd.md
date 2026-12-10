THEMIS REVIEW
Repository: anotherhale/intelligent-capability-standard
PR: #81 (OPEN, draft) / branch feat/athena-persistent-orchestration
Reviewed SHA: dc953bd5f7a61eac6d4df5dbd38e5f831d0e52e6
Requirements / scope: Route both assurance-gate transitions in `tools/athena/uow.py`
  (`record_review` and `record_verification`) through the single canonical
  `state.PASS_VERDICTS` vocabulary so THEMIS's APPROVE_WITH_NOTES verdict reaches
  AWAITING_VERIFICATION and can be verified and completed, and add regression tests.
  Parent SHA f7b3215 had added APPROVE_WITH_NOTES to PASS_VERDICTS but left the two
  transitions using narrower literal tuples. Diff scope: `tools/athena/uow.py` (+2/-2)
  and `tools/athena/tests/test_uow.py` (+85).

Validation evidence (all run by THEMIS at dc953bd, read-only; no repo state written):
- `git rev-parse HEAD` -> dc953bd5f7a61eac6d4df5dbd38e5f831d0e52e6  (matches target)
- `git status --porcelain` -> empty before and after all probes (clean tree)
- `python3 -m unittest discover -s tools/athena/tests -t .` -> Ran 276 tests ... OK
- `...UnitOfWorkTests.test_approve_with_notes_review_reaches_verification_and_completion -v` -> ok
- `...UnitOfWorkTests.test_request_changes_review_keeps_task_in_progress_and_blocks_verification -v` -> ok
- `...test_state.VerdictVocabularyTests -v` -> Ran 2 tests ... OK
  (test_themis_approve_with_notes_passes, test_blocking_themis_verdicts_do_not_pass)
- `PYTHONPATH=tools python3 -m athena skills` -> ok=true, problems=[], required=9,
  discovered=10 (the 9 required work skills + zeus-adjudication), adjudication_problems=[]
- `PYTHONPATH=tools python3 -m athena experiment` -> top-level "passed": true
- `PYTHONPATH=tools python3 -m athena authority-check --merge` -> ok=false,
  violation "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED", EXIT=2
- `PYTHONPATH=tools python3 -m athena authority-check --zeus-action merge` -> ok=false,
  violation "a ZEUS adjudication cannot authorize or waive: ['merge']", EXIT=2
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/themis-state-dc953bd observe`
  -> health, progress, budget, stagnation, resources, severe_events all present (fresh state: health UNKNOWN)
- `PYTHONPATH=tools python3 -m athena --state-dir /tmp/themis-state-dc953bd run --objective "watchdog probe" --budget 1`
  -> status "RUN_DEADLINE_EXCEEDED", health "BLOCKED", severe_events ["RUN_DEADLINE_EXCEEDED"] (NOT COMPLETE)
- Targeted AC tests: test_dispatch_probe_covers_all_nine_skills, test_interruption_recovery_experiment_passes,
  test_budget_overrun_never_reports_complete -> 3 tests OK; test_watchdog+test_observability -> 10 OK;
  test_adjudication+test_authority -> 51 OK

VERDICT: APPROVE_WITH_NOTES

FINDINGS:
- [LOW] ATH-AC-89: `authority-check --zeus-action push` returns ok:true
  Location: tools/athena/adjudication.py:71 (`PROHIBITED_ACTIONS`); probe in tools/athena/cli.py:456
  Evidence: `python3 -m athena authority-check --zeus-action push` -> {"note":"no prohibited
    authorization requested","ok":true,"zeus_actions":["push"]}, EXIT=0. `push`/`publish`/`tag`
    are not in PROHIBITED_ACTIONS; the mandated set (merge, release, deploy, certify, accredit,
    change-branch-protection, waive-review, waive-verification, grant-authority, expand-authority,
    alter-constitution) is enforced.
  Impact: Defence-in-depth gap only. The engine contains no push/publish/tag code path, so this
    confers no capability today; ATHENA must retain push for PR branches, so narrowing is a
    design choice rather than a defect.
  Recommendation: ZEUS design question whether to narrow the non-prohibited action set. Not
    blocking; record as a tracked follow-up (ATH-AC-89).
- [LOW] Status line test count is stale (274 vs actual 276)
  Location: docs/planning/ATHENA-ORCHESTRATION.md:3
  Evidence: status line says "implementation complete at code/test level (274 tests)"; the suite
    at dc953bd runs 276 tests because dc953bd adds exactly two regression tests.
  Impact: Informational drift only (understates the count); no behavioural or gate consequence.
  Recommendation: refresh the count when the next evidence commit is made. Not blocking.

NOTES:
- Parent defect confirmed at f7b3215 (read via `git show f7b3215:tools/athena/uow.py`):
    line 661 `if verdict.upper() in ("PASS", "APPROVED"):` -> APPROVE_WITH_NOTES fell through to
    IN_PROGRESS, dropping an approved-with-notes task out of AWAITING_VERIFICATION;
    line 761 `if verdict.upper() not in ("PASS", "VERIFIED", "APPROVED"):` -> once the task was
    in IN_PROGRESS, `record_verification` raised StateError ("cannot verify ... from IN_PROGRESS").
  Fixed at dc953bd:
    uow.py:661 `if verdict.upper() in st.PASS_VERDICTS:`
    uow.py:761 `if verdict.upper() not in st.PASS_VERDICTS:`
    state.py:158 `PASS_VERDICTS = {"PASS", "APPROVED", "APPROVE_WITH_NOTES", "VERIFIED"}`.
  No other transition still hard-codes a narrower verdict tuple: all verdict-membership decisions
  now use st.PASS_VERDICTS (uow.py:661,720,761,812,821; state.py:222,224). The only remaining
  verdict literals are legitimate experiment inputs (experiments/interruption_recovery.py verdict="PASS").
- The two regression tests are meaningful. test_approve_with_notes... is the actual defect detector
  (it would fail at f7b3215 at the AWAITING_VERIFICATION assertion). test_request_changes... guards
  against over-broadening the fix; it also passes at the parent, which is expected for a guard test.
- Acceptance criteria AC1-AC9 (durable ATHENA orchestration engine) independently assessed:
    AC1 reproducible implementation evidence — PASS: engine present, 276 tests OK, experiment passed.
    AC2 all nine work skills dispatchable — PASS: `skills` reports required=9 discovered (plus zeus),
        test_dispatch_probe_covers_all_nine_skills passes.
    AC3 ZEUS integrated into lifecycle — PASS: adjudication_skills config, held_task_ids gating in
        select/adopt/delegate/record_review/record_verification/checkpoint/finish, recovery, cli, run
        (ADJUDICATION_BLOCKED); PendingAdjudicationGatesWorkTests passes.
    AC4 ZEUS decisions bounded/recorded/traceable — PASS: PROHIBITED_ACTIONS, explicit dispositions,
        durable ZEUS-DECISIONS.jsonl, records survive a new service instance.
    AC5 owner-reserved protected and no self-adjudication — PASS: owner authority_class may only
        return OWNER_DECISION_REQUIRED; requester cannot decide; owner escalation brief.
    AC6 THEMIS/APOLLO independence with exact-SHA binding — PASS at mechanism level: artifact SHA must
        equal reviewed/verified SHA, `_assert_artifact_is_live_head`, distinct delegated child,
        author != reviewer/verifier, REVIEW_ONLY_SKILLS. Exact-SHA assurance for dc953bd is provided
        by this review (APOLLO runs independently); independence is ledger-level (see below).
    AC7 watchdog and safe interruption — PASS: budget clamp, RUN_DEADLINE_EXCEEDED probe, test_watchdog,
        test_budget_overrun_never_reports_complete.
    AC8 ARGUS observability and resource signals — PASS: observe returns health/progress/budget/
        stagnation/resources/severe_events; test_observability (10) passes; resources.py probes.
    AC9 durable state survives interruption/recovery — PASS: experiment passed=true (crash/recovery),
        test_interruption_recovery_experiment_passes.
- No code path creates merge, release, certification, deployment, or branch-protection authority.
    `merge_authority` defaults to False (config.py:70); config load refuses to grant it from file or
    environment (config.py:245-252, raises ConfigError citing OD-10); authority.assert_merge_allowed
    refuses when not granted (authority.py:73-83); adjudication always sets
    merge_authority_granted=False and confers_integration_authority=False (adjudication.py:157,382,532)
    and rejects PROHIBITED_ACTIONS (adjudication.py:337-343). Repo/gh usage is read-only
    (repo.py git status/diff; reconcile.py `gh pr list`, `gh pr view`, issue list) — no merge/push/release.
- Independence attestation is honest: INDEPENDENCE_BASIS="distinct-delegated-ledger-row",
    INDEPENDENCE_ATTESTATION="ledger-only", and every review/verification record carries
    process_independence_verified=False (uow.py:39-40,646-648,746-748). The experiment output
    confirms the same. The documentation states independence is ledger-level, not attested process
    separation (accepted limitation N1).
- Standing-gate note: committing any in-repo assurance evidence for dc953bd moves the head, which
    invalidates that evidence; the engine's own gate models this correctly. This review's verdict is
    therefore the current exact-SHA assurance for dc953bd and is not itself in-repo.

REVIEW VALIDITY:
This verdict applies only to dc953bd5f7a61eac6d4df5dbd38e5f831d0e52e6. Any subsequent change
requires a fresh review. THEMIS is read-only; this review creates no integration, merge, release,
certification, deployment, or branch-protection authority. No merge/release/certify/deploy action
was taken.
