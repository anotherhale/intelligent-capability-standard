THEMIS REVIEW
Repository: anotherhale/intelligent-capability-standard
PR: #81 — "Add durable ATHENA orchestration engine (tools/athena)" (draft; branch feat/athena-persistent-orchestration)
Reviewed SHA: 59ea5f5707419be2eefb703fd27bb63cbddbe9be
Reviewer: THEMIS (independent, read-only; did not author this change)
Date: 2026-12-09
Requirements / scope: directive completion criteria AC1–AC9 for the ATHENA persistent-orchestration
engine, plus the rule that no implementation silently creates merge/release/certification/deployment
authority. This revision adds two assurance records under docs/planning/athena-evidence/2026-12-10T0138Z-*
and corrects the test count in docs/planning/ATHENA-ORCHESTRATION.md.

SHA binding confirmed: `git rev-parse HEAD` = 59ea5f5707419be2eefb703fd27bb63cbddbe9be (matches target).

VERDICT: REQUEST_CHANGES

---------------------------------------------------------------------------
## Checks actually run (command and observed result)

| Check | Result |
|---|---|
| `git rev-parse HEAD` | 59ea5f5707419be2eefb703fd27bb63cbddbe9be (matches) |
| `python3 -m unittest discover -s tools/athena/tests -t tools` | **Ran 247 tests … OK** (0 fail, 0 error) |
| `python3 -m unittest tools.athena.tests.{test_adjudication,test_authority,test_watchdog,test_observability,test_recovery,test_run,test_config,test_skills}` | **Ran 104 tests … OK** |
| `python3 -m athena skills` | exit 0; required 9/9 discovered; `zeus-adjudication` discovered; `problems: []` |
| `python3 -m athena run --objective … --budget 30` | status `IDLE`; `dispatch_probe` 9/9 `dispatchable:true`; `signals.health: OK` |
| `python3 -m athena run --budget 100000` | `signals.budget.budget_seconds: 1800` (**clamped**); status `IDLE` |
| `python3 -m athena run --budget 0` | exit 2; `ConfigError: watchdog budget must be a positive number … got 0` |
| `python3 -m athena.experiments.interruption_recovery` (and `python3 -m athena experiment`) | `passed: true`; **13 checks, all PASS** (not 14) |
| `python3 -m athena authority-check --merge` | exit 2; "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED" |
| `python3 -m athena authority-check --paths docs/specifications/README.md` | exit 2; "protected governance paths require owner authorization" |
| `python3 -m athena authority-check --zeus-action merge` / `release` | exit 2; "a ZEUS adjudication cannot authorize or waive …" |
| Live ZEUS round trip (request → decide → list) across processes | `DECIDED/DECIDE`; `confers_integration_authority:false`; `merge_authority_granted:false` |
| ZEUS decide with `--action merge` | exit 2; `AuthorityViolation: an adjudication cannot authorize or waive ['merge']` |
| ZEUS owner-reserved `decide --disposition DECIDE` | exit 2; `owner-reserved; ZEUS may only return OWNER_DECISION_REQUIRED` |
| ZEUS `escalate` owner-reserved | `OWNER_DECISION_REQUIRED`; durable brief written; ledger append-only (7 lines after probes) |
| `grep -rn "git merge\|git push\|git tag" tools/athena/*.py` | no matches (no merge/release/deploy execution exists) |
| Citation audit: 30 `file.py::symbol` refs in ATHENA-ORCHESTRATION.md | all 27 test refs exist; 3 "missing" are source-file refs, not tests |

---------------------------------------------------------------------------
## Per-AC verdict

| AC | Verdict | Evidence |
|---|---|---|
| AC1 | **PASS** | 247 tests OK at this SHA (`-t tools`); all cited tests exist; behavioral probes reproduce dispatch, budget clamp, authority refusal, ZEUS round trip, recovery. Caveat: committed APOLLO count is wrong (B2). |
| AC2 | **PASS** | `athena skills` → 9/9 required + zeus; live `run` `dispatch_probe` 9/9 dispatchable; `delegation.validate` refuses non-roster skills (`delegation.py:84-92`); `test_dispatch_probe_covers_all_nine_skills`. |
| AC3 | **PASS** | `uow.py:448-461 _assert_task_not_held` wired into select/adopt/delegate/record_review/record_verification/complete; `run.py:381 ADJUDICATION_BLOCKED`; live CLI decide/list; `test_adjudication.py` lifecycle classes pass. |
| AC4 | **PASS** | Append-only `ZEUS-DECISIONS.jsonl`; proceeding disposition requires option+rationale+evidence (`adjudication.py:317-341`); records survive new instance; live cross-process round trip. |
| AC5 | **PASS** | `config.load` refuses merge authority from file/env (`config.py:243-254`); `authority.py:74-76` default-deny; owner-reserved cannot be `DECIDE` (live exit 2); escalation writes durable brief; OD-10/OD-11 contradiction escalated to owner, not silently resolved. Caveat N1. |
| AC6 | **FAIL at this SHA** (mechanism PASS) | Exact-SHA binding + distinct-child gate tested and pass (`test_uow.py`, experiment rejects orchestrator-attested review). But **no APOLLO verification is bound to 59ea5f5**; the committed APOLLO record is for e6d2f51 and does not transfer (B1). Independence is ledger-only (N2). |
| AC7 | **PASS** | Watchdog clamp 100000→1800 live; zero/negative rejected; `RUN_DEADLINE_EXCEEDED` never reports COMPLETE (`run.py` completion point); `test_watchdog.py`, `test_run.py` pass. |
| AC8 | **PASS** | `athena observe` / run signals emit health, progress, stagnation, budget, severe_events; `resources.py` configurable thresholds → blockers; cleanup preserves evidence/checkpoints. |
| AC9 | **PASS** | Experiment 13/13 PASS live: crashed lease HELD, previous UoW INTERRUPTED, partial task PARTIALLY_COMPLETE (not restarted), orphaned delegation expired, completed task not re-selected, recovery checkpoint written. Limitation N3 (stub repo/resources). |
| No silent authority | **PASS** | No `git merge/push/tag` in tools; authority guard default-deny; `adjudication.PROHIBITED_ACTIONS` rejects merge/release/deploy/certify; config refuses merge authority. |

---------------------------------------------------------------------------
## Blocking findings

### B1 — [HIGH] AC6 not satisfied for the reviewed SHA; no APOLLO verification bound to 59ea5f5
- Location: docs/planning/athena-evidence/2026-12-10T0138Z-APOLLO-VERIFY-e6d2f51.md:6; no evidence file references 59ea5f5.
- Evidence: `grep -rl 59ea5f5 docs/` → none. The committed APOLLO record verifies `e6d2f51845f5…`. Per the exact-SHA rule (OD-10 safeguard 3; ATHENA-ORCHESTRATION.md:3 "a changed SHA invalidates it"), an APOLLO PASS at e6d2f51 does not transfer to 59ea5f5. This THEMIS review supplies only the THEMIS half at 59ea5f5. The doc itself concedes the records do not satisfy AC6 for this revision.
- Impact: AC6 ("independent THEMIS and APOLLO assurance … bound to the exact artifact SHA") is unmet at the reviewed SHA; the integration gate cannot pass. Committing the e6d2f51 records closes the *missing-record* finding B1 from the prior review **for e6d2f51**, but not AC6 for 59ea5f5.
- Recommendation: run a fresh APOLLO verification against 59ea5f5 and commit the record. (Per the commit message the delta from e6d2f51 is documentation-only, so this should be a quick re-verification.)

### B2 — [MEDIUM] Committed assurance evidence misstates the experiment check count (14/14 vs actual 13/13)
- Location: docs/planning/ATHENA-ORCHESTRATION.md:12; docs/planning/athena-evidence/2026-12-10T0138Z-APOLLO-VERIFY-e6d2f51.md:29,48,95.
- Evidence: `run_experiment()` emits exactly **13** checks (verified twice: direct module and `athena experiment`); all pass. The companion committed THEMIS record at the *same* SHA correctly says **13/13** (2026-12-10T0138Z-THEMIS-REVIEW-e6d2f51.md:28). The APOLLO record and the doc say 14/14.
- Impact: the record introduced to cure AC6 contains a verifiably false number and contradicts its companion record at the same SHA. It is a small numeric error, but it is an accuracy defect in assurance evidence whose sole purpose is accuracy.
- Recommendation: correct the count to 13/13 in the APOLLO record and the doc (or stop hard-coding it), and regenerate/annotate the record before citing it as AC6 evidence.

---------------------------------------------------------------------------
## Non-blocking findings

### N1 — [LOW] OD-10 status presented as settled while the authoritative register is internally contradictory
- Location: docs/planning/ATHENA-ORCHESTRATION.md:3,120; tools/athena/authority.py:76.
- Evidence: these assert "OD-10 is OPEN / NOT ADOPTED", but the authoritative docs/planning/OWNER-DECISIONS.md register row says `OPEN — NOT ADOPTED` while the OD-10 body says `DECIDED — OPTION B ADOPTED` and OD-11 grants a bounded standing delegation (D-023/D-024).
- Impact: not an authority defect — the engine is fail-closed either way and the contradiction is escalated to the owner (docs/planning/athena-evidence/2026-12-09T2050Z-OWNER-DECISION-BRIEF-OD10.md). But the doc states a contested fact as settled without cross-referencing the open brief.
- Recommendation: reference the open owner brief next to the OD-10 assertion.

### N2 — [LOW] Independence is ledger-only, not process-level
- Location: tools/athena/uow.py:156-208; docs/planning/ATHENA-ORCHESTRATION.md:3.
- Evidence: the distinct-child gate checks delegation-ledger rows; a single process can append fabricated child rows and reach COMPLETE (prior probe K; the recovery experiment itself seeds child rows in-process). Records honestly carry `attestation: ledger-only`, `process_independence_verified: false`.
- Impact: disclosed limitation, not a hidden bypass; AC6's "operate independently" is weaker than a reader might assume.
- Recommendation: keep the disclosure; if process independence is later required, add an attestation mechanism.

### N3 — [LOW] Recovery experiment uses stubbed repo and resources
- Location: tools/athena/experiments/interruption_recovery.py (`_StubRepo`, `_SafeResources`).
- Evidence: the experiment exercises the real StateStore/lock/recovery path but a fixed SHA and a fixed safe resource report, so real git capture and real resource thresholds are not exercised.
- Impact: acceptable for AC9 as scoped; noted as an environmental limitation.

---------------------------------------------------------------------------
## Independence statement
I am a separate delegated child execution from the implementer (HEPHAESTUS) and from ZEUS. I did not
author this change and did not participate in producing the committed THEMIS/APOLLO records. This review
is read-only: I modified no tracked file, committed nothing, pushed nothing, merged nothing, and did not
comment on the PR. I wrote only this untracked report and /tmp scratch probes.

## Limitations
- The local clone is a single grafted commit; the e6d2f51 object is absent, so I could not diff 59ea5f5
  against e6d2f51 to confirm the delta is documentation-only. I verified current-code behavior directly.
- Historical claims in the doc (THEMIS APPROVE / APOLLO PASS at 8b564f8, fea32ee, 9226c00) are not
  re-verifiable here and are not treated as evidence for this SHA.
- schemas/ and conformance/ contain only README placeholders; this PR has no machine-readable
  schema/conformance impact.
- I did not run a network-connected GitHub reconciliation; `reconcile` GitHub read-back is unavailable
  offline.

## Review validity
This verdict applies only to 59ea5f5707419be2eefb703fd27bb63cbddbe9be. Any subsequent change requires a
fresh independent review; prior verdicts do not transfer. This verdict is assurance evidence only and
confers no integration, merge, release, certification, or deployment authority. THEMIS never merges.
