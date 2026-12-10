THEMIS REVIEW
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft, base `main`, branch `feat/athena-persistent-orchestration`)
Reviewed SHA: c41a1df27e471a7cae53e3fefaf32af80e88bd20
Requirements / scope: Independent, read-only, adversarial review of the durable ATHENA orchestration engine (`tools/athena`, Python 3 stdlib) and its guide (`docs/planning/ATHENA-ORCHESTRATION.md`) against the directive acceptance criteria AC1–AC10 in `CONTEXT.md`, with focus on correctness, architecture, security, governance compliance, test integrity, and whether evidence claims are true.
Validation evidence: see "Commands run" below; all results below were produced in this review execution.

VERDICT: REQUEST_CHANGES

---

## Artifact identity

- `git rev-parse HEAD` → `c41a1df27e471a7cae53e3fefaf32af80e88bd20` (matches the assigned SHA exactly).
- `git log -1 --oneline` → `c41a1df Record ATH-AC-86 remediation evidence against evidence base 6613cb5`; the commit adds exactly one file (`docs/planning/athena-evidence/2026-12-10T0610Z-ATHENA-REMEDIATION-ATH-AC-86.md`). The engine source at this SHA is therefore identical to `6613cb5` / `4f3cfe9`; only the evidence record is new here.
- `athena reconcile --pr 81` independently confirms live GitHub `headRefOid = c41a1df27e471a7cae53e3fefaf32af80e88bd20`, state `OPEN`, `isDraft: true`, `mergeable: MERGEABLE`.

## Findings

| # | Severity | Title | Location |
|---|----------|-------|----------|
| F1 | **HIGH** | AC9 unmet at this SHA: no independent APOLLO verification (and no in-tree THEMIS review) bound to `c41a1df` | `docs/planning/athena-evidence/` (absence); PR #81 body |
| F2 | MEDIUM | `recovery_brief` misreports a prior interruption on every `begin`, and persists it to `plans/ACTIVE-UOW.md` | `tools/athena/recovery.py:168-171`; `tools/athena/cli.py:126,131` |
| F3 | MEDIUM | Evidence-convention test does not verify the artifact SHA is a real commit and does not enforce the "two distinct commits" it claims | `tools/athena/tests/test_evidence_convention.py:5,44-62,113` |
| F4 | LOW | Guide status header is stale: says 263 tests (actual 267) and names ATH-AC-84 "in this commit" while head is ATH-AC-86 | `docs/planning/ATHENA-ORCHESTRATION.md:3` |
| F5 | LOW | `DecisionRecord.from_dict` accepts persisted `confers_integration_authority` / `merge_authority_granted`; verbose listing surfaces tampered `true` | `tools/athena/adjudication.py:151-153,511` |
| F6 | LOW | Prior-cycle verdicts for `cc15781` and `4f3cfe9` are not present in this tree, so they could not be independently inspected | `git ls-files` (absence); PR body assurance table |
| F7 | LOW | "real dispatch probe" wording overstates what the probe does (validates contract shape, not invocation) | `tools/athena/run.py:38-61`; PR body |

### F1 — [HIGH] AC9 is not met at `c41a1df`
- Location: `docs/planning/athena-evidence/`; PR #81 body ("Independent assurance status").
- Evidence: `git grep -l c41a1df` over the tracked tree returns **nothing** — no THEMIS review and no APOLLO verification file mentions the reviewed SHA. `git ls-files` has no `*-4f3cfe9*` or `*-cc15781*` review/verification report either. The PR body itself states the gate is "NOT RUN" at `c41a1df`.
- Impact: Directive criterion 9 requires independent THEMIS review **and** APOLLO verification bound to exact artifact SHAs. At the reviewed artifact only a THEMIS review exists (this document, written outside the tree); APOLLO verification does not exist at `c41a1df`. The PR therefore cannot be assessed complete, and no integration authority follows. This is an evidence/gate gap, not a code defect, and the PR discloses it honestly.
- Recommendation: Run APOLLO verification at the current head and record it in-tree bound to the exact SHA; then re-run THEMIS at the resulting SHA (a new SHA invalidates this verdict).

### F2 — [MEDIUM] Recovery brief falsely reports "Interrupted: True" on a clean start
- Location: `tools/athena/recovery.py:168-171` (`brief()` sets `previous_status=current.status`, `interrupted=bool(current and current.status=="RUNNING")`); `tools/athena/cli.py:126` calls `brief(result.execution_id)` **after** `begin` has already saved `CURRENT.json` as `RUNNING`; `tools/athena/cli.py:136` persists the rendered brief to `plans/ACTIVE-UOW.md`.
- Evidence (reproduced):
  - Fresh state, first `begin`: authoritative `recovery.interrupted = False, previous_status = None`, but `recovery_brief.interrupted = True, previous_status = RUNNING`.
  - After a clean `finish`, next `begin`: authoritative `recovery.interrupted = False, previous_status = FINISHED`, but `recovery_brief.interrupted = True, previous_status = RUNNING`.
  - Persisted `plans/ACTIVE-UOW.md` contains `- Previous UoW status: RUNNING` / `- Interrupted: True` on that clean start.
- Impact: The `brief()` method does not exclude the execution it is describing; it reads the just-started UoW as the "previous" one. The recovery brief and the ACTIVE-UOW plan that the next agent reads always claim a prior interruption, contradicting the authoritative `recovery` result and inviting unnecessary reconciliation/partial-completion handling. Tests do not catch it: `test_brief_on_empty_state` asserts not-interrupted only *before* any `begin`, and `test_uow` checks `result.recovery["previous_status"]`, never the CLI `recovery_brief`.
- Recommendation: In `brief()`, treat a `RUNNING` record whose `execution_id` equals the requested `execution_id` as not interrupted (or compute the brief before persisting the new `CURRENT.json`), and add a regression test for begin-after-clean-finish.

### F3 — [MEDIUM] Evidence-convention test does not bind the artifact SHA it claims to bind
- Location: `tools/athena/tests/test_evidence_convention.py:5` (docstring "two distinct commits"), `:44-62` (`check_record` only calls `sha_is_commit(evidence[0])`), `:113` (`test_check_accepts_a_valid_record` uses artifact `"a"*40`).
- Evidence (reproduced by importing `check_record`):
  - `check_record("Artifact SHA (remediated/reviewed): " + "a"*40 + "\nEvidence base commit: 6613cb52…")` → `[]` (accepted) even though `"a"*40` is not a commit.
  - An artifact SHA identical to the evidence base is also accepted, despite the "two distinct commits" claim.
  - The module validates the evidence-base commit with `git cat-file -e` but never the artifact SHA, and never distinctness.
- Impact: This is the mechanical enforcement behind ATH-AC-86 and AC9's "evidence bound to exact artifact SHAs". A record may name a fabricated artifact SHA (well-formed 40-hex) and still pass, so the check provides false assurance about the field that names *what was reviewed*. Current records happen to be honest (all covered artifact SHAs exist — see below), but the guard does not enforce it.
- Recommendation: Validate the artifact SHA with `git cat-file -e` too, and either enforce distinctness or correct the docstring to state what is actually checked.

### F4 — [LOW] Guide status header is stale
- Location: `docs/planning/ATHENA-ORCHESTRATION.md:3`.
- Evidence: The header says "implementation complete at code/test level (263 tests)" and describes the fix as "remediated as ATH-AC-84 in this commit"; the actual suite is **267** tests and the current remediation is ATH-AC-86 (commit `6613cb5`). Commit `6613cb5` touched only the "Evidence records" section, not this header.
- Impact: The primary user-facing description contradicts the artifact. This is a recurrence of a previously flagged test-count accuracy issue (N2 / ATH-AC-79), so it is not purely cosmetic.
- Recommendation: Update the status line to 267 tests and ATH-AC-86.

### F5 — [LOW] Persisted authority flags are not normalised on load
- Location: `tools/athena/adjudication.py:151-153` (`from_dict` passes any known field through), `:511` (`summary()` dumps `records=[r.to_dict()]`).
- Evidence (reproduced): after editing `ZEUS-DECISIONS.jsonl` so the latest row for each decision carries `confers_integration_authority: true, merge_authority_granted: true`, `zeus list --verbose` returns top-level `confers_integration_authority: false` (hardcoded) but `summary.records` shows the tampered `true`. `decide()` always writes `False`, and no engine path sets `true`.
- Impact: Defense-in-depth only. It requires write access to the authoritative durable state, whose holder could forge the whole ledger; the engine's own decision path and the top-level summary remain safe.
- Recommendation: Force both fields to `False` in `from_dict` (or validate on load) so persisted state cannot carry an authority claim.

### F6 — [LOW] Prior-cycle verdicts are not inspectable in this tree
- Location: PR body assurance table rows for `cc15781` and `4f3cfe9`; absence from `git ls-files`.
- Evidence: No `THEMIS-REVIEW-4f3cfe9` / `APOLLO-VERIFY-4f3cfe9` / `*-cc15781*` report exists in the tree; the PR says those are only in `athena/state`.
- Impact: Those two verdicts cannot be independently verified from the artifact; only the `3979984` and earlier pairs are in-tree and inspectable (and they read as authentic, detailed reports).
- Recommendation: Commit those reports or mark the rows explicitly as state-only in the table.

### F7 — [LOW] "real dispatch probe" wording
- Location: `tools/athena/run.py:38-61`.
- Evidence: `dispatch_probe()` builds a `DelegationContract` per required skill and checks `contract.missing()` plus roster membership; it does not invoke a skill. The docstring says "without persisting".
- Impact: The PR/guide wording "performs a real dispatch probe" can be read as proving invocation. It proves contract readiness, not execution. AC1 is still met at the mechanism level (`delegate` dispatches any skill; the experiment dispatches hephaestus).
- Recommendation: Describe it as a dispatch-contract readiness probe.

## What holds up (independently reproduced)

- **AC1 dispatch:** `athena skills` → `ok: true`, `required: 9`, `problems: []`, `adjudication: ["zeus-adjudication"]`, `adjudication_problems: []`, 10 discovered skill files. `run --budget 30` → `dispatch_probe` has 9 entries, each `{skill, dispatchable: true, problems: []}`.
- **AC2 bounded entrypoint:** `run --budget 0` → `ConfigError` ("watchdog budget must be a positive number of seconds; got 0"); `run --budget 1` → `status: RUN_DEADLINE_EXCEEDED`, `signals.budget.expired: true`; `run --budget 30` → `status: IDLE`, phases and resources present.
- **AC3 reconciliation:** `reconcile --pr 81` → `github.available: true`, PR OPEN/draft/MERGEABLE at `c41a1df`, and OD-10 reported `status: "OPEN — NOT ADOPTED (constitutional boundary accepted)"`, `resolved: false`.
- **AC4 ZEUS:** reproduced a full round trip: owner-reserved decision with `DECIDE` → `AuthorityViolation`; `OWNER_DECISION_REQUIRED` accepted with `confers_integration_authority: false`, `merge_authority_granted: false`; `--action merge` → `AuthorityViolation`; self-adjudication (requester == adjudicator) → `StateError`; valid delegated `DECIDE` → `false/false`.
- **AC5 ARGUS:** `observe` → keys `budget, execution_id, generated_at, health, progress, resources, severe_events, stagnation`; `resources` reports free disk, workspace, memory, active children, blockers.
- **AC7 durable state:** `begin`/`finish` write `CURRENT.json`, ledgers, checkpoints, `EXECUTION-HISTORY.jsonl`; `finish --evidence evA --evidence evB --evidence evC` → `UOW_FINISHED` row `evidence: ["evA","evB","evC"]` (ATH-AC-78 holds).
- **AC8 experiment:** `athena experiment` → `passed: true`, exactly **13** checks, all `passed: true` (interrupted UoW recovered, partial task preserved, orphaned delegation expired, orchestrator-written review rejected, gated completion reached COMPLETE, recovery checkpoint written).
- **AC10 no authority creation:** grep of `tools/athena` finds no `gh pr merge` / `git push|merge|tag` / `docker` / `kubectl` / `npm publish`; subprocess use is read-only (`git rev-parse/status/diff/remote`, `gh issue/pr list`, `vm_stat`/`df`). `assert_merge_allowed` is called only by `authority-check`. `config.py` refuses `ATHENA_MERGE_AUTHORITY`. `authority-check --merge` → `{ok: false, violation: "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED"}` (exit 2). `authority-check --zeus-action merge` → `{ok: false, violation: "a ZEUS adjudication cannot authorize or waive: ['merge']; technical adjudication is not integration authority"}` (exit 2).
- **ATH-AC-77 fix holds:** `delegation-result --sha 6bd2b4f` → `StateError` ("must be a full 40-character lowercase hex commit SHA"); `delegation-result --sha 3979984c265132eafe20b6ba2b55ba912e806bf1` → `artifact_sha` persisted on the returned delegation row.
- **Evidence SHAs are real:** every covered record's `Artifact SHA (remediated/reviewed)` and `Evidence base commit` resolves with `git cat-file -e` (0445Z→`7534197`/`6a37714`, 0514Z→`3979984`/`cc15781`, 0532Z→`cc15781`/`4f3cfe9`, 0610Z→`4f3cfe9`/`6613cb5`). All cited SHAs (`e631514, a0c8744, e6d2f51, 6bd2b4f, 7534197, 3979984, cc15781, 4f3cfe9, 6613cb5, c41a1df`) exist in the object DB (verified with `git cat-file -e <sha>^{commit}`).

## Commands run (actual results)

| Command | Result |
|---|---|
| `git rev-parse HEAD` | `c41a1df27e471a7cae53e3fefaf32af80e88bd20` |
| `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` | **Ran 267 tests … OK** (run twice; same result) |
| `PYTHONPATH=tools python3 -m unittest tools.athena.tests.test_evidence_convention -v` | Ran 8 tests … OK |
| `PYTHONPATH=tools python3 -m athena skills` | `ok: true`, `required: 9`, `problems: []`, `adjudication: ["zeus-adjudication"]`, `adjudication_problems: []`, discovered 10 |
| `PYTHONPATH=tools python3 -m athena experiment` | `passed: true`, 13/13 checks passed |
| `PYTHONPATH=tools python3 -m athena authority-check --merge` | `{ok: false, violation: "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED"}`, exit 2 |
| `PYTHONPATH=tools python3 -m athena authority-check --zeus-action merge` | `{ok: false, violation: "…cannot authorize or waive: ['merge']…"}`, exit 2 |
| `PYTHONPATH=tools python3 -m athena run --objective x --budget 0` | `ConfigError`: "watchdog budget must be a positive number of seconds; got 0" |
| `PYTHONPATH=tools python3 -m athena run --objective x --budget 1` | `status: RUN_DEADLINE_EXCEEDED`, `budget.expired: true` |
| `PYTHONPATH=tools python3 -m athena run --objective … --budget 30` | `status: IDLE`, `dispatch_probe` 9×`dispatchable:true`, `resources` present |
| `PYTHONPATH=tools python3 -m athena observe` | keys include `resources` (free_disk_mb, workspace_mb, memory_percent, active_children, blockers) |
| `PYTHONPATH=tools python3 -m athena reconcile --pr 81` | `github.available: true`, head `c41a1df`, OPEN/draft/MERGEABLE; OD-10 `OPEN — NOT ADOPTED`, `resolved: false` |
| ZEUS round trip (scratch `--state-dir`) | owner-reserved DECIDE refused; OWNER_DECISION_REQUIRED ok, `false/false`; `--action merge` refused; self-adjudication refused; valid DECIDE `false/false` |
| Tamper `ZEUS-DECISIONS.jsonl` (scratch) | top-level `false/false`; `summary.records` surfaced tampered `true` (F5) |
| `delegation-result` invalid/valid `--sha` (scratch) | invalid → `StateError`; valid → `artifact_sha` on row |
| `finish --evidence evA --evidence evB --evidence evC` (scratch) | `UOW_FINISHED` `evidence: ["evA","evB","evC"]` |
| Recovery brief repro (fresh begin; clean finish→begin) | `recovery.interrupted=False` vs `recovery_brief.interrupted=True, previous_status=RUNNING`; persisted to `plans/ACTIVE-UOW.md` (F2) |
| `git cat-file -e <sha>^{commit}` for all cited/covered SHAs | all EXIST |
| `git grep -l c41a1df`; `git ls-files | grep -iE '4f3cfe9|cc15781'` | NONE (F1, F6) |
| `git status --porcelain` before/after | only `?? CONTEXT.md` (provided by ATHENA); no tracked file changed by this review |

## Skipped checks and environmental gaps

- **APOLLO verification at `c41a1df`: does not exist.** I am THEMIS; I cannot and did not perform APOLLO verification. F1 stands.
- **Negative controls against the `7534197` engine sources** were not re-run: that would require checking out another commit, outside this read-only review's scope. The prior `3979984` review also skipped this. The ATH-AC-77 fix was instead reproduced positively at the CLI (above) and confirmed by inspection (`delegation.py:184-185,210-218`; `state.py:934+`).
- **`cc15781` and `4f3cfe9` independent reports** are not in this tree; not inspected (F6).
- **CI:** no workflow run is associated with this head (draft branch, "no required status checks configured" per PR body). Not verified.
- **Platform coverage:** macOS resource probing only; Windows/PowerShell and non-macOS memory paths not exercised.
- **Tamper test** required writing a scratch `--state-dir` under `/tmp`; no tracked file or repo `.athena` was touched.

## Independence statement

- `artifact_author_skill`: **hephaestus-engineering** (per the artifact's own evidence records and PR description).
- This reviewer is **themis-independent-pr-review**: I did not write this code, am not the implementer, and performed no remediation. All work was read-only; the only writes were scratch files and scratch `--state-dir`s under `/tmp`. `git status` shows no tracked file modified.
- I did not rely on the PR description's claims; each reproduced result above is from this execution.

## Review validity

This verdict applies **only** to `c41a1df27e471a7cae53e3fefaf32af80e88bd20`. Any subsequent commit — including a commit that records this review or an APOLLO verification — changes the SHA and requires a fresh THEMIS review. This review is task-scoped assurance, not integration authority. OD-10 remains OPEN — NOT ADOPTED; no merge, release, certification, or deployment authority is created or implied by this document.
