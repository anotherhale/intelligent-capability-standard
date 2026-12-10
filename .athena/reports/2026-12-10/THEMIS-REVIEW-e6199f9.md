THEMIS INDEPENDENT ADVERSARIAL REVIEW

Repository: anotherhale/intelligent-capability-standard
PR: #81 (OPEN, draft) — "Add durable ATHENA orchestration engine (tools/athena)"
Branch: feat/athena-persistent-orchestration (base: main)
Reviewed SHA: e6199f9abdf7c5acca9dcedc7c483c1ecdf5ee51
Commit subject: "Remediate THEMIS findings F2-F7 from the c41a1df review (ATH-AC-87)"
Reviewer: themis-independent-pr-review (read-only; did not implement, remediate, merge, release, certify, deploy, or alter branch protection)

---

## Requirements and scope

This review verifies the ATH-AC-87 remediation of the prior THEMIS findings F2–F7 raised against
`c41a1df27e471a7cae53e3fefaf32af80e88bd20` (`docs/planning/athena-evidence/2026-12-10T0643Z-THEMIS-REVIEW-c41a1df.md`),
and re-assesses the durable ATHENA orchestration engine (`tools/athena`) against AC1–AC9.

Scope:
1. Confirm or refute each of F2–F7 at `e6199f9`, with file/line citations and commands actually run.
2. Re-assess AC1–AC9 as defined for this review:
   AC1 reproducible implementation evidence; AC2 all nine work skills dispatchable; AC3 ZEUS
   adjudication integrated into the lifecycle; AC4 ZEUS decisions bounded, recorded, traceable;
   AC5 owner-reserved questions protected, no self-adjudication; AC6 THEMIS/APOLLO independence
   with exact-SHA binding; AC7 25-minute watchdog and safe interruption; AC8 ARGUS observability
   and resource signals; AC9 durable state survives a controlled interruption/recovery.
3. Confirm no code path creates merge, release, certification, deployment, or branch-protection
   authority; confirm `merge_authority` defaults false and ZEUS adjudication cannot authorize
   prohibited actions.
4. Confirm the independence attestation is honest (ledger-level, `process_independence_verified: false`).
5. Check the `docs/planning/athena-evidence` convention at this SHA and whether any claim in
   `docs/planning/ATHENA-ORCHESTRATION.md` is unsupported by the code.

Out of scope by instruction: F1 (the standing independent-assurance gate) is not part of the
F2–F7 remediation; it is recorded below as a governance note, not a code finding.

Note on numbering: the AC1–AC9 in this brief are engine capabilities. They are distinct from the
project directive's "criterion 9" (independent THEMIS review + APOLLO verification bound to the
exact SHA), which is the F1 gate and is discussed under NOTES.

---

## Exact-SHA discipline

- `git -C <worktree> rev-parse HEAD` → `e6199f9abdf7c5acca9dcedc7c483c1ecdf5ee51` — MATCH.
- `git status --porcelain` empty before all probes and empty after all probes.
- HEAD unchanged after all probes: `e6199f9abdf7c5acca9dcedc7c483c1ecdf5ee51`.
- No repository `.athena` was created; all state written under `/tmp/themis-*` and
  `--state-dir /tmp/themis-state-e6199f9`.

---

## Validation evidence (commands actually run and observed results)

All commands run from `/tmp/athena-assurance-e6199f9/themis` with `PYTHONPATH=tools`.

| # | Command | Observed result |
|---|---|---|
| 1 | `python3 -m unittest discover -s tools/athena/tests -t tools` | **Ran 272 tests … OK** (exit 0) |
| 2 | `python3 -m athena --repo . --state-dir /tmp/themis-state-e6199f9 skills` | `ok: true`, `required` = 9 work skills, `adjudication: ["zeus-adjudication"]`, `problems: []`, `adjudication_problems: []`, 10 discovered (exit 0) |
| 3 | `… experiment` | `passed: true`, **13 checks, all `passed: true`** (exit 0) |
| 4 | `… authority-check --merge` | `{"ok": false, "violation": "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED"}` — **exit 2 (refused)** |
| 5 | `… authority-check --zeus-action merge` | `{"ok": false, "violation": "a ZEUS adjudication cannot authorize or waive: ['merge']; technical adjudication is not integration authority"}` — **exit 2 (refused)** |
| 6 | `… observe` | keys include `health`, `progress`, `budget`, `stagnation`, `severe_events`, and **`resources`** (`active_children`, `blockers`, `free_disk_mb`, `memory_percent`, `warnings`, `workspace_mb`) (exit 0) |
| 7 | `… run --objective "watchdog probe" --budget 1` | `status: RUN_DEADLINE_EXCEEDED`; `signals.budget = {budget_seconds:1, elapsed_seconds:1.941, expired:true, remaining_seconds:-0.941}`; `severe_events: ["RUN_DEADLINE_EXCEEDED"]`; `adjudication.confers_integration_authority:false`, `merge_authority_granted:false`; **exit 1**; no `COMPLETE` status anywhere (finish sub-state is `FINISHED`) |
| 8 | F2 control: `begin` (fresh) → `finish` (clean) → `begin` (second) | fresh begin: `recovery_brief.interrupted=False`, `previous_status=None`, plan `Interrupted: False`; after clean finish: `recovery_brief.interrupted=False`, `previous_status=FINISHED`, plan `Interrupted: False` |
| 9 | F2 control: `begin` → delete lock (simulate crash) → `begin` | second begin: `recovery.interrupted=True`, `previous_status=INTERRUPTED`; `recovery_brief.interrupted=True`, `previous_status=INTERRUPTED`; plan `Interrupted: True` (genuine crash still detected) |
| 10 | F3 control: `python3 -m unittest tools.athena.tests.test_evidence_convention -v` | **Ran 10 tests … OK** |
| 11 | F3 control: import `check_record` with the real `commit_exists` | fabricated artifact SHA → `['artifact SHA aaaa… is not a commit in this repository']`; artifact==evidence → `['artifact SHA and evidence base commit must name distinct commits']`; two real distinct commits → `[]` |
| 12 | F3: enumerate covered ATHENA records with real `git cat-file -e` | 0445Z, 0514Z, 0532Z, 0610Z — all artifact & evidence SHAs exist and are distinct; `problems: []` |
| 13 | F5 control: write tampered `ZEUS-DECISIONS.jsonl` with both flags `true`, then `zeus list --verbose` and `zeus list <id>` | top-level `False/False`, `summary.records` `False/False`, single decision `False/False` (tamper neutralised) |
| 14 | New regression tests (F2/F3) run verbosely | 5/5 OK (`test_brief_after_begin_does_not_report_self_as_interrupted`, `test_brief_without_recovery_on_self_never_claims_interruption`, `test_recovery_brief_after_clean_finish_does_not_claim_interruption`, `test_check_rejects_unknown_artifact_sha`, `test_check_rejects_identical_artifact_and_evidence`) |
| 15 | `python3 -m unittest tools.athena.tests.test_authority tools.athena.tests.test_adjudication -v` | **Ran 51 tests … OK** |
| 16 | `python3 -m unittest tools.athena.tests.test_run -v` (filtered) | experiment, distinct-child, watchdog, deadline, budget-clamp tests all `ok` |
| 17 | `git grep -n ATH-AC-87`; `git ls-files | grep AC-87` | only the status line in `ATHENA-ORCHESTRATION.md`; **no ATH-AC-87 ATHENA evidence record** |
| 18 | `git ls-files docs/planning/athena-evidence | grep -E '4f3cfe9|cc15781|c41a1df'` | 6 reports tracked (THEMIS-REVIEW + APOLLO-VERIFY for each of 4f3cfe9, cc15781, c41a1df), 38–287 lines each |
| 19 | Mutation scan: `grep -rnE 'pr merge|git push|git merge|git tag|docker|kubectl|npm publish|gh release|branch.protection' tools/athena` (non-test) | **NONE** |
| 20 | Cited-test existence check (guide AC table) | all 16 spot-checked test names exist; `automation.json` matches `*/30 * * * *`, timeout 1800, max_uow 1500, target 1200, reserve 300, concurrency 1, `enabled:false` |
| 21 | Repo cleanliness after all probes | `git status --porcelain` empty; no repo `.athena`; HEAD unchanged |

Skipped checks and why:
- **APOLLO verification bound to `e6199f9` does not exist in-tree.** I am THEMIS; I cannot produce it.
  This is the open F1 gate, recorded under NOTES, not a defect of this commit.
- **CI:** PR #81 is a draft branch with no associated required status checks; not verified.
- **Cross-platform resource probing:** exercised on macOS only; Windows/non-macOS memory paths not run.

---

## VERDICT: APPROVE_WITH_NOTES

Within the reviewed scope — the ATH-AC-87 remediation of F2–F7 and the engine criteria AC1–AC9 —
every prior finding is remediated with tests that bind to the defects, the engine criteria hold, and
no authority path exists. No CRITICAL or HIGH finding remains, no acceptance criterion in this brief
is unmet, and I reproduced every material claim rather than trusting code presence.

This is **not** a statement that PR #81 is mergeable. The project-level independent-assurance gate
(F1) remains open at this SHA: no independent APOLLO verification is bound to `e6199f9`, and this
THEMIS review is only one half of that gate. No merge, release, certification, deployment, or
branch-protection authority is created by this review.

---

## FINDINGS

No CRITICAL, HIGH, or MEDIUM findings. Residual LOW findings and one governance NOTE follow.

### F2 — [CONFIRMED REMEDIATED] Recovery brief no longer reports a clean start as interrupted
- Location: `tools/athena/recovery.py` `brief()` (now accepts `recovery` and computes `self_started`);
  `tools/athena/cli.py:126` passes `recovery=result.recovery`.
- Evidence: validation rows 8 and 9. Clean start after a clean finish → `recovery_brief.interrupted=False`,
  `previous_status=FINISHED`, and `plans/ACTIVE-UOW.md` persists `Interrupted: False`. A simulated
  crash → `interrupted=True`, `previous_status=INTERRUPTED`, plan `Interrupted: True`. Regression
  tests `test_brief_after_begin_does_not_report_self_as_interrupted`,
  `test_brief_without_recovery_on_self_never_claims_interruption`, and the UnitOfWork-path
  `test_recovery_brief_after_clean_finish_does_not_claim_interruption` pass.
- Impact: The prior MEDIUM defect (clean start falsely reporting an interruption and persisting it to
  `plans/ACTIVE-UOW.md`) is gone, and the genuine-interruption path is not over-corrected.

### F3 — [CONFIRMED REMEDIATED] Evidence-convention check now validates the artifact SHA and distinctness
- Location: `tools/athena/tests/test_evidence_convention.py` `check_record()` now calls
  `sha_is_commit(artifacts[0])` and rejects `artifacts[0] == evidence[0]`.
- Evidence: validation rows 10–12. The check rejects a fabricated artifact SHA and an
  artifact-equals-evidence record using the **real** `git cat-file -e` path, and all covered records
  carry real, distinct commits. New negative controls `test_check_rejects_unknown_artifact_sha`
  and `test_check_rejects_identical_artifact_and_evidence` bind to the exact defect.
- Impact: The guard now enforces the field that names *what was reviewed*, closing the false-assurance
  gap the prior review identified.

### F4 — [CONFIRMED REMEDIATED] Guide status header is accurate
- Location: `docs/planning/ATHENA-ORCHESTRATION.md:3`.
- Evidence: the header states "272 tests" and the observed full-suite count is 272 (row 1). It
  describes the `c41a1df` review as `REQUEST_CHANGES` (matches the THEMIS `c41a1df` record) and the
  paired APOLLO verification as `NOT_VERIFIED (the AC9 gap only)` (matches the APOLLO `c41a1df`
  record, whose only failing criterion is AC9). See LOW-1 for one wording omission.

### F5 — [CONFIRMED REMEDIATED] Persisted authority flags are normalised on load
- Location: `tools/athena/adjudication.py` `DecisionRecord.from_dict()` forces
  `confers_integration_authority = False` and `merge_authority_granted = False`.
- Evidence: validation row 13. A tampered ledger carrying `true/true` reads back as `false/false` in
  the top-level summary, `summary.records`, and the single-decision view.
- Impact: A tampered durable ledger can no longer surface an integration/merge authority claim.

### F6 — [CONFIRMED REMEDIATED] Prior-cycle verdicts are now in-tree
- Location: `docs/planning/athena-evidence/`.
- Evidence: validation row 18. THEMIS-REVIEW and APOLLO-VERIFY records for `4f3cfe9`, `cc15781`, and
  `c41a1df` are tracked (6 files, 38–287 lines each, substantive). The `c41a1df` records I read match
  the verdicts the status line cites.

### F7 — [CONFIRMED REMEDIATED] Dispatch-probe wording no longer overstates what is proven
- Location: `tools/athena/run.py` `dispatch_probe()` docstring now states it "proves readiness to
  dispatch, not invocation … and it persists nothing"; the guide AC table row 2 now reads
  "`run.py:dispatch_probe` (validates all nine)".
- Evidence: the diff for `run.py`; guide grep shows no remaining "real dispatch probe" phrasing.

### LOW-1 — [LOW] Status line omits F6 from the remediation list
- Location: `docs/planning/ATHENA-ORCHESTRATION.md:3` ("F2, F3, F4, F5 and F7 are remediated by ATH-AC-87").
- Evidence: F6 is also remediated (validation row 18), but the list omits it.
- Impact: Understates the remediation; conservative, not misleading about what is claimed. No
  correctness impact.
- Recommendation: Add F6 to the enumerated remediation list for completeness.

### LOW-2 — [LOW] No ATH-AC-87 ATHENA evidence record at this SHA
- Location: `docs/planning/athena-evidence/` (absence).
- Evidence: validation row 17 — `git grep ATH-AC-87` matches only the status line; the newest
  ATHENA-authored remediation record is `2026-12-10T0610Z-ATHENA-REMEDIATION-ATH-AC-86.md`.
- Impact: The mechanically enforced convention is satisfied (it checks only records that exist), and
  prior practice recorded ATH-AC-86's evidence in a later commit, so this is a follow-up rather than
  a violation. But the remediation is currently described only in the status line and commit message.
- Recommendation: Commit an ATHENA-authored ATH-AC-87 remediation record (with the two distinct-SHA
  headers) before or with the next assurance cycle.

### LOW-3 — [LOW] `recover --execution-id <current-id>` can under-report a genuine interruption
- Location: `tools/athena/recovery.py` `brief()`; `tools/athena/cli.py:209` calls
  `brief(args.execution_id or "PREVIEW")` with no `recovery` argument.
- Evidence: when `self_started` is true and no `recovery` is supplied, `previous_status=None`,
  `interrupted=False`. The default `recover` invocation passes `"PREVIEW"` (so `self_started` is
  false and a RUNNING `CURRENT.json` is correctly reported interrupted), and `begin` always passes
  the authoritative `recovery`. Only an explicit `recover --execution-id <exact-crashed-id>` hits the
  false-negative branch.
- Impact: Contrived edge case; the normal `begin` and default `recover` paths are correct.
- Recommendation: When `self_started` and no `recovery` is supplied, fall back to `CURRENT.json`
  status rather than asserting not-interrupted, or document that `recover` must not be given the
  crashed execution's own id.

### LOW-4 — [LOW, pre-existing] Guide says record file names carry the reviewed 40-character SHA
- Location: `docs/planning/ATHENA-ORCHESTRATION.md` "Evidence records" ("The file name contains the
  reviewed 40-character SHA").
- Evidence: THEMIS/APOLLO record file names use 7-character abbreviations
  (e.g. `…-THEMIS-REVIEW-c41a1df.md`); only the body carries the full SHA. ATHENA remediation names
  follow the same abbreviation pattern.
- Impact: Documentation imprecision, not introduced by this commit and not mechanically enforced.
- Recommendation: Say "the file name identifies the reviewed commit and the body restates the full
  SHA", or enforce full SHAs in names.

---

## NOTES

### N-1 [Governance NOTE, not a code finding] The independent-assurance gate (F1) is open at `e6199f9`
- There is no independent APOLLO verification bound to `e6199f9abdf7c5acca9dcedc7c483c1ecdf5ee51`
  in the tree, and this THEMIS review is produced outside the tree. Per the standing gate, a fresh
  THEMIS review and an APOLLO verification must both be bound to the resulting SHA (the SHA that
  contains both records). The status line discloses exactly this and claims no approval.
- Consequence: PR #81 must not be integrated on this review alone. This verdict is assurance input,
  not integration authority.

### N-2 No authority is created anywhere in the engine
- `AthenaConfig.merge_authority: bool = False` (`config.py:70`); `AthenaConfig.load` refuses a
  config-file or `ATHENA_MERGE_AUTHORITY` request with `ConfigError` (`config.py:244-253`).
- No non-test code assigns `merge_authority = True`; no `Authorization(...)` is constructed in engine
  code; `assert_merge_allowed` is called only by `cli.py:446` (`authority-check --merge`), which only
  probes and exits 2.
- `AuthorityGuard.assert_merge_allowed` refuses when authority is absent/incomplete/out of scope
  (`authority.py:73-84`). `PROHIBITED_ACTIONS` (`adjudication.py`) covers merge, release, deploy,
  certify, accredit, change-branch-protection, waive-review, waive-verification, grant-authority,
  expand-authority, alter-constitution; `decide()` refuses any intersection and always writes
  `confers_integration_authority:false` / `merge_authority_granted:false`.
- All subprocess use is read-only: `git rev-parse/status/diff/remote`, `gh issue list`/`pr list`/
  `pr view`, `vm_stat`/`df` (`repo.py`, `reconcile.py`, `resources.py`). No merge/push/tag/publish.
- Both `authority-check --merge` and `authority-check --zeus-action merge` refuse with exit 2
  (validation rows 4–5). Conclusion: no code path creates merge, release, certification, deployment,
  or branch-protection authority.

### N-3 Independence attestation is honest (ledger-level)
- `uow.py:39-40` define `INDEPENDENCE_BASIS = "distinct-delegated-ledger-row"` and
  `INDEPENDENCE_ATTESTATION = "ledger-only"`; every review/verification record sets
  `process_independence_verified: False` (`uow.py:646-648`, `746-748`).
- `_require_independent_delegated_execution` requires a distinct, SUCCEEDED delegated child of the
  correct skill for the task under the current parent, with overlapping evidence; it does not claim
  process separation. The experiment output and the run payload both carry `attestation: ledger-only`
  and `process_independence_verified: false`. The guide describes it as a ledger-level guarantee, not
  a process attestation. Honest.

### N-4 AC1–AC9 re-assessment (engine criteria) — all met at `e6199f9`
- AC1 Reproducible implementation evidence — PASS: 272/272 unit tests, 13/13 experiment checks, all
  mandated CLI probes reproduced in this execution.
- AC2 Nine work skills dispatchable — PASS: `skills` shows the 9 required work skills plus
  `zeus-adjudication`, `problems: []`; `run` `dispatch_probe` 9/9 `dispatchable: true`.
- AC3 ZEUS integrated into the lifecycle — PASS: `run` emits an `adjudication` block; adjudication
  suite (51 authority+adjudication tests) passes; held-task gating wired through
  `uow._assert_task_not_held`.
- AC4 ZEUS decisions bounded, recorded, traceable — PASS: explicit disposition sets,
  `PROHIBITED_ACTIONS` rejection, durable `ZEUS-DECISIONS.jsonl`, owner briefs, `false/false` flags.
- AC5 Owner-reserved protected, no self-adjudication — PASS:
  `test_owner_reserved_request_cannot_be_decided_by_zeus` and
  `test_requester_cannot_adjudicate_its_own_request` pass; owner class may only resolve to
  `OWNER_DECISION_REQUIRED`.
- AC6 THEMIS/APOLLO independence with exact-SHA binding — PASS: reviewer must be THEMIS and distinct
  from the author; verifier must be APOLLO; `artifact_sha == reviewed_sha`/`verified_sha`;
  live-head binding (`_assert_artifact_is_live_head`); a passing review bound to the same SHA must
  precede verification; distinct delegated child required. Stale-SHA and changed-artifact tests pass.
- AC7 25-minute watchdog and safe interruption — PASS: `max_uow_seconds` defaults 1500 and is capped
  at 1500 (`config.py`); `run --budget 1` → `RUN_DEADLINE_EXCEEDED`, `expired: true`, exit 1, never
  COMPLETE; budget clamped to `harness_budget_seconds`.
- AC8 ARGUS observability and resource signals — PASS: `observe` emits `health`, `progress`, `budget`,
  `stagnation`, `severe_events`, and `resources` (disk/workspace/memory/children/blockers/warnings).
- AC9 Durable state survives interruption/recovery — PASS: `experiment` 13/13 with a real `flock`
  lease, preserved partial task, expired orphaned delegation, recovery checkpoint written, and a
  distinct-child review/verification path.

### N-5 Evidence convention at `e6199f9`
- The `test_evidence_convention` module passes (10 tests). All ATHENA-authored records under the
  convention (`>= 2026-12-10T0445Z`) carry both headers with real, distinct commits (validation
  row 12). THEMIS/APOLLO records are correctly excluded from the name-pattern check.
- Gap: there is no ATHENA-authored record for ATH-AC-87 itself (LOW-2).

### N-6 Guide claims are supported by the code at this SHA
- Spot-checked: test-count 272 (matches); budget clamp to `harness_budget_seconds`; `run` exit 0 only
  for COMPLETE/DEFERRED/BLOCKED/AWAITING_REVIEW, IDLE exits 1; 16 cited test names exist;
  `automation.json` matches `*/30 * * * *`, timeout 1800, max_uow 1500. No unsupported claim found
  beyond the LOW-1/LOW-4 wording items.

---

## REVIEW VALIDITY

This verdict applies **only** to `e6199f9abdf7c5acca9dcedc7c483c1ecdf5ee51`. Any change to that
artifact — including a commit that records this review, an APOLLO verification, or any remediation —
changes the SHA and invalidates this verdict and requires a fresh THEMIS review at the new SHA.

This is task-scoped assurance, not integration authority. THEMIS did not implement, remediate, merge,
release, certify, deploy, or alter branch protection. OD-10 remains OPEN — NOT ADOPTED. No merge,
release, certification, deployment, or branch-protection authority is created or implied by this
document.
