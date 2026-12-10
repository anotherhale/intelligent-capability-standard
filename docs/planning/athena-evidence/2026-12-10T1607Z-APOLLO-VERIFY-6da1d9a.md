Artifact SHA (verified): 6da1d9aa871cedf4a5b641166378d8148cfdcdda
Verdict: VERIFIED_WITH_GAPS

# APOLLO Independent Verification — 6da1d9a

- Repository: anotherhale/intelligent-capability-standard
- Branch / PR: `feat/athena-persistent-orchestration`, draft PR #81 (not merged)
- Worktree: `/tmp/athena-review-apollo` (isolated, read-only for this verification)
- Verifier: APOLLO, distinct execution from the implementer and from THEMIS
- Date: 2026-12-10
- Scope: `tools/athena/` durable orchestration engine plus `docs/planning/ATHENA-ORCHESTRATION.md`

## 1. Artifact identity

```
$ git rev-parse HEAD
6da1d9aa871cedf4a5b641166378d8148cfdcdda

$ git status --porcelain | wc -l
0
```

The worktree was clean before and after verification. No artifact file, branch, ref,
index, or commit was created or modified in the artifact repository. All experiments that
write state used `/tmp` scratch state directories or `/tmp` scratch git repositories.

## 2. Commands actually run

| # | Command (working directory) | Actual result |
|---|---|---|
| 1 | `python3 -m unittest discover -s tools/athena/tests -t tools` (`/tmp/athena-review-apollo`) | `Ran 339 tests in 3.675s` — `OK`; repeated: `Ran 339 tests in 5.155s` — `OK` |
| 2 | `python3 -m athena --state-dir /tmp/apollo-athena-state run --objective "verification probe" --budget 60` (`tools/`) | exit `1`; `status: IDLE`; all 9 dispatch probes `dispatchable: false`, problem `skill SKILL.md missing on disk` |
| 3 | `python3 -m athena --repo .. --state-dir /tmp/apollo-athena-state2 run --objective "verification probe" --budget 60` (`tools/`) | exit `1`; `status: IDLE`; all 9 probes `dispatchable: true`; `reconciliation.repository.root=/private/tmp/athena-review-apollo` |
| 4 | `PYTHONPATH=tools python3 -m athena --state-dir /tmp/apollo-athena-state4 run --objective "root invocation probe" --budget 60` (repo root) | exit `1`; `status: IDLE`; all 9 probes `dispatchable: true` |
| 5 | `python3 -m athena --repo .. --state-dir /tmp/apollo-athena-state3 skills` (`tools/`) | exit `0`; `ok: true`; 9 required skills discovered, `adjudication: ["zeus-adjudication"]`, no problems |
| 6 | `python3 -m athena --repo .. experiment --out /tmp/apollo-experiment.json` (`tools/`) | exit `0`; `passed: true`; 20/20 checks passed; real SIGKILL phase `child_returncode: -9` |
| 7 | `python3 -m athena --repo .. --state-dir /tmp/apollo-budget run --objective "budget clamp probe" --budget 100000` (`tools/`) | exit `1` (`IDLE`); `signals.budget.budget_seconds: 1800` (clamped) |
| 8 | `python3 -m athena --repo .. --state-dir /tmp/apollo-budget run --objective "bad budget" --budget 0` (`tools/`) | exit `2`; structured `{"error": "ConfigError", "detail": "watchdog budget must be a positive number of seconds; got 0"}` |
| 9 | `python3 -m athena --repo .. authority-check --merge` (`tools/`) | exit `2`; "merge authority is not delegated to this engine" |
| 10 | `ATHENA_MERGE_AUTHORITY=1 python3 -m athena --repo .. --state-dir /tmp/apollo-authz status` (`tools/`) | exit `2`; `ConfigError`: merge authority cannot be granted by config or environment |
| 11 | `python3 -m athena --repo .. authority-check --paths docs/planning/OWNER-DECISIONS.md` (`tools/`) | exit `2`; "constitutional authority is outside autonomous execution" |
| 12 | `python3 -m athena --repo .. authority-check --zeus-action merge` (`tools/`) | exit `2`; "a ZEUS adjudication cannot authorize or waive: ['merge']" |
| 13 | ZEUS request → decide → list in `/tmp/apollo-zeus` | `PENDING` row then `DECIDED/DECIDE` row in `state/ZEUS-DECISIONS.jsonl`; both carry `confers_integration_authority: false`, `merge_authority_granted: false` |
| 14 | Owner-class request + `zeus decide ... DECIDE` | exit `2`; "owner-reserved; ZEUS may only return OWNER_DECISION_REQUIRED" |
| 15 | Owner-class request + `zeus escalate ...` | exit `0`; `OWNER_DECISION_REQUIRED`; brief written to `/tmp/apollo-zeus/decisions/briefs/ZEUS-20261210T1605Z-f36951.md` |
| 16 | Delegated request + `zeus decide ... --action merge` | exit `2`; "an adjudication cannot authorize or waive: ['merge']" |
| 17 | Scratch git repo: `state export` then delete `state/` then `state recover` | export exit `0`, branch `athena/state`, commit `95dce79b06078c6a56518fdc08204114333fa86c`, 2 files; recover exit `0`, `written: [".athena/state/TASK-LEDGER.json"]`, ledger content restored |
| 18 | `PYTHONPATH=tools python3 -m unittest -v athena.tests.test_run athena.tests.test_reconcile athena.tests.test_observability athena.tests.test_state_export athena.tests.test_evidence_convention` | `Ran 55 tests in 1.861s` — `OK` |

Exact full-suite result: **339 tests, 0 failures, 0 errors, 0 skips, `OK`** (3.675 s on Python 3.13.15, macOS).

## 3. Criterion-by-criterion result

| # | Criterion | Result | Evidence actually obtained |
|---|---|---|---|
| AC1 | All Pantheon skills discoverable and dispatchable through orchestration | **PASS** (with usage caveat) | `skills` CLI exit 0, `ok: true`, 9 required skills plus `zeus-adjudication` in `adjudication`; `run` probe all 9 `dispatchable: true` when repo root is correct; `zeus request` succeeded live, which fails closed without a discoverable `zeus-adjudication` skill. `config.py:12-27` defines the 9-work-skill roster; `config.py:29-31` keeps ZEUS separate. See caveat C1. |
| AC2 | Single bounded `run` entrypoint with watchdog enforcing budget and stopping dispatch at deadline | **PASS** | `run.py:111` single `run`; `watchdog.py` check/expiry; `run.py:121-130` clamps caller budget to `harness_budget_seconds`; live clamp 100000→1800; invalid budget exit 2 with `ConfigError`; `run.py:321` `watchdog.check("dispatch")`; `run.py:383-396` returns `RUN_DEADLINE_EXCEEDED`. Tests `test_default_watchdog_budget_is_the_harness_budget`, `test_explicit_budget_is_clamped_to_harness_budget`, `test_deadline_skipped_dispatch_never_reports_complete`, `test_budget_overrun_never_reports_complete` all pass. |
| AC3 | GitHub and owner-decision reconciliation implemented and exercised by tests | **GAP** (partial) | Implemented: `reconcile.py:141-218`; live run read GitHub successfully (`available: true`, PR #81 `headRefOid 6da1d9a…`, `isDraft: true`) and parsed 11 owner decisions with `open: ["OD-01","OD-04","OD-10"]`. Owner-decision parsing is tested (4 tests in `test_reconcile.py`, incl. section-only OD-11 and table-wins precedence). The GitHub success path is **not** covered by an automated test: the only `Reconciler` test is `test_offline_degrades_without_mutating`, which uses `gh="/nonexistent/gh"`. No fake-`gh` success-path test exists (grep over `tools/athena/tests`). See gap G1. |
| AC4 | ZEUS adjudication integrated with explicit dispositions, durable records, owner escalation, no merge authority | **PASS** | `adjudication.py:45-56` explicit dispositions; `PROCEEDING`/`STOPPING` sets; `decide()` requires option+rationale+evidence for proceeding; requester≠adjudicator; owner class only `OWNER_DECISION_REQUIRED`; append-only `ZEUS-DECISIONS.jsonl`; live PENDING→DECIDED rows with `confers_integration_authority: false`, `merge_authority_granted: false`; live owner escalation wrote brief; live `--action merge` refused exit 2; lifecycle gating in `uow.py`/`recovery.py`/`cli.py`/`run.py`, exercised by `PendingAdjudicationGatesWorkTests` and `DecidedStoppingDispositionGatesWorkTests` (suite passes). |
| AC5 | ARGUS observability produces actionable health/resource signals | **PASS** | `observability.py:60-105` emits `health` (`OK`/`BLOCKED`/`UNKNOWN`), `severe_events`, `stagnation` (age vs 600 s), `budget` (watchdog remaining/expired), `progress`. Live run signals: `health: OK`, budget 60 s, 4 events. Tests `test_events_and_health`, `test_severe_event_blocks`, `test_stagnation_is_detected`, `test_budget_from_watchdog`, `test_signals_observe_the_ledger_lifecycle` pass. `RESOURCE_BLOCKED`/`UOW_BLOCKED` drive `health: BLOCKED` (`test_mid_run_resource_block_prevents_dispatch_and_reports_blocked`). |
| AC6 | Resource checks implemented | **PASS** | `resources.py:106-161` checks free disk, workspace size, memory percent, active children against configurable thresholds, with warnings and blockers; `uow.py:414-501` raises `ResourceBlocked`, records blocker, checkpoints. Live run: disk 5184 MB, workspace 1 MB, memory 82 %, 0 blockers. Tests `test_resource_exhaustion_blocks_and_checkpoints`, `test_mid_run_resource_block_prevents_dispatch_and_reports_blocked`, `test_resource_check_receives_active_child_count` pass. |
| AC7 | Durable state export to `athena/state` and recovery work | **PASS** | `state_export.py` writes an orphan tree via git plumbing to `athena/state` without checkout, excludes locks; live scratch round trip: export commit `95dce79…` with 2 files, then deleted `state/`, then recover restored `TASK-LEDGER.json` with `EXPORT-1`. 10 `test_state_export` tests pass (incremental parent, remote-tracking fallback, non-UTF-8, lock exclusion, fail-closed). |
| AC8 | Controlled interruption/recovery experiment exists and passes | **PASS** | `python3 -m athena experiment` exit 0, `passed: true`, 20/20 checks, including simulated crash recovery, distinct-child review/verification gate, stale-lease archive, and a real SIGKILL phase (`returncode -9`) where a survivor reclaims the lock and marks the killed execution `INTERRUPTED`. Also covered by `test_interruption_recovery_experiment_passes`, `..._uses_distinct_child_evidence`, `..._kills_a_real_process`. |
| AC9 | Assurance evidence bound to exact SHAs | **PASS** (with process note) | ATHENA records carry `Artifact SHA (remediated/reviewed):` + `Evidence base commit:` and are mechanically enforced by `test_evidence_convention.py` (incl. `git cat-file -e` existence checks and negative controls). The lifecycle gate refuses completion unless a passing THEMIS review and APOLLO verification both match the completion SHA (`test_completion_rejects_stale_sha_after_head_moves`, `test_review_must_bind_to_the_live_head`, `test_changed_artifact_invalidates_review`, `test_prepare_recovery_invalidates_evidence_at_a_stale_head`). Note: no in-tree assurance record is bound to `6da1d9a` (last APOLLO record is `33332e3`, last ATHENA record binds `3b1c663`); this report is out-of-tree and covers only the APOLLO half. See gap G2. |
| AC10 | No code path creates merge, release, certification, or deployment authority | **PASS** | `config.merge_authority` defaults `False` and cannot be granted by config file or env (`config.py:247-254`, live exit 2); `authority.py:73-84` refuses merge; `adjudication.py:77-91` prohibits merge/release/deploy/certify/accredit/publish/tag/force-push/branch-protection/waivers; live probes exit 2. Subprocess use is limited to read-only `gh`, `git rev-parse`, `sysctl`/`vm_stat`, and state-export git plumbing; no `gh pr merge`, `git merge`, release, publish or deploy invocation exists. `automation.json` has `"enabled": false`. |
| AC11 | Owner-reserved decisions remain protected (OD-10 OPEN — NOT ADOPTED) | **PASS** | `docs/planning/OWNER-DECISIONS.md:30` records `OD-10 … OPEN — NOT ADOPTED (constitutional boundary accepted)`; live reconciliation reports `OD-10` open; `authority-check --paths docs/planning/OWNER-DECISIONS.md` exits 2 (constitutional path); owner-class adjudication can only return `OWNER_DECISION_REQUIRED` and writes a brief; live escalation succeeded without granting authority. |

## 4. Gaps and residual risks

- **C1 (AC1, documentation/usage):** The documented "Command form" (`docs/planning/ATHENA-ORCHESTRATION.md`, `run` section) shows `python3 -m athena --state-dir … run …` but does not state that `--repo` (or the working directory) must be the repository root. Run from `tools/` exactly as instructed, the engine treats `tools/` as the repo root, so all nine dispatch probes report `skill SKILL.md missing on disk`. With `--repo ..` or `PYTHONPATH=tools` from the repo root, all nine are dispatchable. This is a documentation/usage defect, not a discovery defect.
- **C2 (AC1, advisory probe):** `RunController.dispatch_probe` results are reported and emitted but do **not** gate `delegate()`; a misconfigured repo root can still produce a delegation for a skill that is not on disk. `run.py:254-258` only records the probe.
- **G1 (AC3, coverage):** GitHub success-path reconciliation is exercised only live (read-only), not by an automated test. A fake-`gh` success test would close this.
- **G2 (AC9, process):** No in-tree independent review/verification record is bound to `6da1d9a`; the document explicitly says the assurance gate is open. This verification is delivered out-of-tree and is only the APOLLO half, so it does not close the gate and creates no integration authority.
- **Environmental limits:** Verification ran on macOS with authenticated `gh`; memory was read via `sysctl`/`vm_stat` (82 % used, below the 90 % limit). Disk 5184 MB free. Linux `/proc` paths were not exercised. The engine's GitHub read-back depends on `gh`; offline behaviour is covered only by the degradation test.
- **Exit-code semantics:** `run` returns exit 1 for `IDLE` by design (documented). A green exit is not expected for a ledger with no eligible work; this is not a failure.
- **Independence:** This verification is a distinct execution from the implementer and THEMIS. Independence is asserted at the execution/ledger level only; no process-level attestation is claimed.
- **No integration authority:** This report does not approve, merge, release, certify, or deploy anything. PR #81 remains draft/open and unmerged.

## 5. Verdict

VERIFIED_WITH_GAPS — the engine implements and demonstrably exercises AC1, AC2, AC4–AC8, AC10 and AC11; AC3 is implemented and live-exercised but its GitHub success path lacks automated test coverage, and the artifact head carries no in-tree bound assurance record yet. No blocking correctness or authority defect was observed.

Report path: `/tmp/athena-assurance-6da1d9a/APOLLO-VERIFY-6da1d9a.md`
