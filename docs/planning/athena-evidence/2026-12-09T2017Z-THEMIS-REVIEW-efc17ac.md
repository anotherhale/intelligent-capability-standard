# THEMIS REVIEW

**Repository:** `anotherhale/intelligent-capability-standard`
**PR:** #81 — "Add durable ATHENA orchestration engine (tools/athena)" (draft; branch `feat/athena-persistent-orchestration`)
**Reviewed SHA:** `efc17ac03c11fd7a25e063eeea1795d056c88e0f`
**Requirements / scope:** Acceptance criteria AC1–9 (nine-skill dispatch; one bounded `run` entrypoint with watchdog; GitHub/owner-decision reconciliation; ZEUS adjudication integration with bounded authority and no implicit merge authority; ARGUS signals; resource checks; durable state; controlled interruption/recovery experiment; independent THEMIS/APOLLO evidence). This review focuses on remediations ATH-AC-53, ATH-AC-54 and ATH-AC-55 from `ZEUS-20261209T1914Z-2adfa8` (REVISE), while checking the surrounding engine.

**Validation evidence (actually run at this SHA):**

| Check | Result |
|---|---|
| `git rev-parse HEAD` | `efc17ac03c11fd7a25e063eeea1795d056c88e0f`; working tree clean |
| `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` | **234 tests, OK** (matches the doc's "234 tests") |
| `PYTHONPATH=tools python3 -m athena skills` | exit 0; 9/9 required Pantheon skills discovered and valid; `zeus-adjudication` also discovered; `ok: true` |
| `PYTHONPATH=tools python3 -m athena authority-check --zeus-action merge` | **exit 2**; violation: "a ZEUS adjudication cannot authorize or waive: ['merge']" |
| `PYTHONPATH=tools python3 -m athena authority-check --zeus-action revise-proposal` | **exit 0**; `ok: true` |
| `PYTHONPATH=tools python3 -m athena experiment` | exit 0; interruption/recovery experiment passed with distinct-child review/verification records |
| `PYTHONPATH=tools python3 -m athena observe` | exit 0; emitted ARGUS signals (empty state before any run) |
| `PYTHONPATH=tools python3 -m athena run --budget 20` | status `IDLE`, exit 1 (no task ledger in the checked-out repo; non-productive by design) |
| `PYTHONPATH=tools python3 -m athena run --budget 0` | structured `ConfigError`, exit 2: "watchdog budget must be a positive number of seconds; got 0" |
| `git ls-files .athena` | **0** tracked files (`.athena/` is gitignored) |
| `PendingAdjudicationGatesWorkTests` | 6/6 OK |
| Test-method count at `dfd863d` vs `efc17ac` | 228 vs 234 — matches APOLLO's "228 tests" at `dfd863d` and the doc's "234 tests" at this head |
| `git rev-parse dfd863d` | `dfd863d8840cfa9c35d43a71a817fa091713af49` — matches both evidence files |

I also ran ad-hoc adversarial probes (in `/tmp`, using the engine's public API and test fixtures; **not** part of the suite) to exercise gate paths the suite does not cover. Results are cited under the findings below. I did not modify any tracked file, commit, push, or open/merge any PR.

**VERDICT: REQUEST_CHANGES**

---

## FINDINGS

### [HIGH] The adjudication hold is not enforced at the delegation/dispatch primitive; the first-class CLI `delegate` can start work under a PENDING or stopping decision

- **Location:** `tools/athena/uow.py:497` (`UnitOfWork.delegate`), `tools/athena/delegation.py:159-166` (transition to `DELEGATED`), `tools/athena/cli.py:289-307` (`cmd_delegate`).
- **Evidence:** With an active UoW and a task `T1` in `READY`, I opened a PENDING adjudication on `T1` (and separately a DECIDED `BLOCK`). In both cases `uow.delegate(contract)` **succeeded** and `T1` became `DELEGATED`. `cmd_delegate` calls `uow.delegate` directly; `_uow()` (`cli.py:40-43`) only adopts the active execution and does not call `adopt_task` or consult the adjudication service.
- **Impact:** AC-53 requires eligibility/dispatch to be held by a PENDING or blocking adjudication. The automated `run` path happens to be safe (it calls `adopt_task` first for PENDING, and nulls a stopped task before dispatch), but the engine's own documented CLI can dispatch work that ZEUS has not decided or has explicitly blocked. This defeats the "an open decision holds its task" guarantee and the doc's claim that adjudication is "enforced in the lifecycle, not just recorded" (`docs/planning/ATHENA-ORCHESTRATION.md`, AC table row 24).
- **Recommendation:** Enforce the same gate inside `UnitOfWork.delegate` (or `DelegationLedger.delegate`): refuse when `pending_decision(task_id)` or `blocking_decision(task_id)` is set. Add a regression test that `delegate` is refused under both a PENDING and a stopping decision.

### [HIGH] DECIDED stopping dispositions are not considered by selection; a stopped high-priority task is selected and then starves all other eligible work

- **Location:** `tools/athena/uow.py:439-444` (`select_task` passes only `pending_task_ids()`), `tools/athena/state.py:297-313` (`Task.is_eligible`) and `:795-825` (`TaskLedger.select_next`), `tools/athena/run.py:251-265`.
- **Evidence:** With `T1` (priority 1) carrying a DECIDED `BLOCK` and `T2` (priority 2) `READY`, `uow.select_task()` returned **T1** (a stopped task). `RunController.run` then saw the blocking decision, set `task = None`, reported `ADJUDICATION_BLOCKED`, and **did not dispatch T2** (`T2` remained `READY`). By contrast, a PENDING hold on `T1` correctly selected and dispatched `T2` (status `COMPLETE`).
- **Impact:** A routine ZEUS outcome (`REVISE`/`BLOCK`/`DEFER` — `REVISE` is exactly what ZEUS returned for this PR) attached to the highest-ranked task makes every subsequent run report `ADJUDICATION_BLOCKED` and make no progress on unrelated eligible work. This directly contradicts `docs/planning/ATHENA-ORCHESTRATION.md:125` ("`TaskLedger.select_next` skips tasks with a `PENDING` or stopping decision … Other eligible tasks still run") and the commit message's "Other eligible tasks still run." Continuous progress — the engine's stated purpose — is lost.
- **Recommendation:** Include stopping decisions in the held set passed to `select_next` (or have `is_eligible` consult them), and have `run` reselect other eligible work after excluding a stopped task. Add a regression test with a stopped high-priority task plus another eligible task.

### [MEDIUM] `adopt_task` refuses PENDING but not stopping decisions

- **Location:** `tools/athena/uow.py:446-456`.
- **Evidence:** `uow.adopt_task("T1")` **succeeded** (`T1` → `IN_PROGRESS`) under a DECIDED `BLOCK`. `adopt_task` only checks `pending_decision`, not `blocking_decision`. The doc at `docs/planning/ATHENA-ORCHESTRATION.md:125` says "`adopt_task` refuses them" (PENDING **or** stopping).
- **Impact:** A caller that bypasses `run` can start a stopped task. The automated path is safe, but the lifecycle primitive is inconsistent with its documentation and with `complete_task`, which correctly checks both.
- **Recommendation:** Also check `blocking_decision` in `adopt_task`; add a regression test.

### [MEDIUM] CLI `task select` bypasses the held-task filter

- **Location:** `tools/athena/cli.py:266-271` (`store.tasks.select_next(_clock().now())` with no `held_task_ids`).
- **Evidence:** With a PENDING adjudication on `T1`, raw `store.tasks.select_next(now)` returned **T1**, while `uow.select_task()` returned `None`. `cmd_task_select` uses the raw call, so the CLI recommends a held task.
- **Impact:** An operator or agent following the CLI can select work that the engine's own gate would refuse, contradicting the documented selection rule.
- **Recommendation:** Route `cmd_task_select` through `uow.select_task()`, or pass pending and stopping decisions to `select_next`.

### [MEDIUM] New documentation claim that `--budget` is clamped is false; the stated bound is also wrong

- **Location:** `docs/planning/ATHENA-ORCHESTRATION.md:32`; `tools/athena/run.py:100-106`; `tools/athena/config.py:81-83`.
- **Evidence:** `python3 -m athena --state-dir … run --budget 100000` produced `signals.budget.budget_seconds = 100000` — **no clamp**. `RunController.run` only rejects `budget <= 0` and constructs `Watchdog(self.clock, budget_seconds)` directly. `harness_budget_seconds` is **1800** (1500 UoW + 300 reserve), not 1500 as the sentence states. The clamp sentence was introduced by this commit (absent at `dfd863d`).
- **Impact:** Operators may believe a run cannot exceed the harness/UoW bound when an explicit `--budget` disables the watchdog safety net; a hung reconciliation or resource phase could exceed the 1800 s harness timeout and be reclaimed without a checkpoint. The AC2 evidence in the guide is inaccurate.
- **Recommendation:** Either implement `budget_seconds = min(budget_seconds, config.harness_budget_seconds)` with a test, or correct the guide to describe the actual behaviour and the real 1800 s harness budget.

### [MEDIUM] Durable checkpoint, report and recovery brief compute "next task" without the adjudication hold

- **Location:** `tools/athena/uow.py:830` (`_write_checkpoint`), `tools/athena/uow.py:972-992` (`finish`), `tools/athena/recovery.py:143`.
- **Evidence:** Under a PENDING decision on `T1`, `report["finish"]["next_task"]` was **"T1"** with `next_reason` "newly discovered eligible work", while the same run reported `ADJUDICATION_BLOCKED` and selected nothing. The checkpoint/report and recovery brief are written from `select_next(now)` without `held_task_ids`.
- **Impact:** The durable artifacts recommend a held task as the next task, contradicting the authoritative selection. The doc calls a checkpoint "a recovery hint, not a source of truth", which limits but does not remove the risk that a human or external consumer acts on the recommendation.
- **Recommendation:** Pass pending and stopping decisions to every `select_next` used for checkpointing, reporting and recovery, or explicitly mark the recommended task as held.

### [MEDIUM] `OWNER-DECISIONS.md` contradicts itself on OD-10 and merge authority

- **Location:** `docs/planning/OWNER-DECISIONS.md:30` (register: `OD-10 … OPEN — NOT ADOPTED`) versus `:228` (`Status: DECIDED — OPTION B ADOPTED … 2026-12-08`) and `:251` (`OD-11 — Bounded standing delegation for ICS PR integration`).
- **Evidence:** The register table and the detailed OD-10/OD-11 sections disagree in the same file; `docs/DECISIONS.md` D-023/D-024 record adoption and a standing delegation. The reviewed change, `tools/athena/automation.json`, `config.py` and `authority.py` all assert "OD-10 OPEN / no merge authority", consistent with the register and this review's brief. This inconsistency predates `efc17ac` (introduced in `e2ce4eb`), but the change's governance premise depends on it.
- **Impact:** A reader/integrator could conclude a standing merge delegation exists (D-024) while the engine and register say no authority exists. Ambiguous authority is a governance risk. The engine itself remains fail-closed (verified: `authority-check --zeus-action merge` exits 2; config refuses `merge_authority`; no merge/release code exists), so this is not an engine defect, but it must be reconciled before any integration decision.
- **Recommendation:** Owner/governance reconciliation of OD-10/OD-11/D-023/D-024. Do not resolve it by weakening the engine's fail-closed guard.

### [LOW] `dfd863d` evidence is a secondary transcription; primary ledger and child transcripts are not in-repo

- **Location:** `docs/planning/athena-evidence/2026-12-09T1905Z-THEMIS-REVIEW-dfd863d.md`, `…-APOLLO-VERIFY-dfd863d.md`.
- **Evidence:** Both files bind the full SHA `dfd863d8840…` (confirmed with `git rev-parse`), record THEMIS `REQUEST_CHANGES` and APOLLO `PASS`, and the APOLLO "228 tests" figure matches the 228 test methods at `dfd863d`. However, the cited `.athena/state/DELEGATION-LEDGER.json` and child conversations are untracked/absent, so the verdicts cannot be independently audited in-repo. The engine's independence gate (`_require_independent_delegated_execution`, `test_uow.py::test_review_rejects_delegation_bound_to_another_task`) does enforce that a review/verification delegation belongs to the same task and parent execution, which is the right mechanism; the gap is evidence availability, not the gate.
- **Impact:** Provenance relies on the orchestrator's own transcription. A reader cannot verify the primary evidence from the repository.
- **Recommendation:** Publish the durable ledger/child transcript at a pinned SHA (e.g., the `athena/state` branch) and reference it, or include a hash of the ledger in the evidence file.

### [LOW] A torn JSONL append can make the ledger unreadable and block recovery

- **Location:** `tools/athena/store.py:64-83` (`append_jsonl` / `read_jsonl`).
- **Evidence:** `read_jsonl` raises `StateError` on any malformed line, including a trailing partial line left by a crash mid-append. The interruption experiment simulates a lock-lease crash, not a torn write. This is pre-existing, not introduced by `efc17ac`.
- **Impact:** A crash during a decision or delegation append could make the ledger unreadable and block recovery.
- **Recommendation:** Tolerate/skip a single trailing partial line (or use length-prefixed records), and add a torn-write experiment.

---

## NOTES

- **ATH-AC-53 (PENDING gating): real and tested for the `run` path.** `select_next` receives `pending_task_ids()`, `adopt_task` and `complete_task` refuse PENDING, and `PendingAdjudicationGatesWorkTests` (6 tests) proves a PENDING decision blocks selection, adoption, completion and dispatch, while other tasks still run. The gaps above concern stopping decisions, the `delegate` primitive, the CLI `task select` path, and the checkpoint/recovery `next_task` computation.
- **ATH-AC-54 (disposition documentation and test count): mostly correct.** The disposition text now matches `adjudication.py` (`PROCEEDING_DISPOSITIONS = {DECIDE, CONDITIONAL}`; `STOPPING_DISPOSITIONS = {REVISE, REJECT, DEFER, BLOCK, OWNER_DECISION_REQUIRED}`), and the "234 tests" figure matches the suite exactly. However, the same document contains the false `--budget` clamp claim and the false "skips … stopping decision / `adopt_task` refuses them / Other eligible tasks still run" claims described above.
- **ATH-AC-55 (exact-SHA evidence): substantially met, with a provenance caveat.** The two evidence files bind `dfd863d` by full SHA and record the correct verdicts; the engine's `record_review`/`record_verification` require the delegation to belong to the same task and parent execution. The primary ledger/transcripts are not in-repo (see LOW finding).
- **Engine fail-closed on merge: verified.** `authority-check --zeus-action merge` exits 2; `AthenaConfig` rejects `merge_authority` from config or environment (`config.py:245-252`); `authority.py` refuses merge without an explicit authorization; no code path performs a merge, release, certification or deployment. No implicit integration authority was found.
- **THEMIS/APOLLO independence and owner escalation: verified in code and tests.** A worker cannot review/verify its own work; the requester cannot adjudicate its own request; owner-reserved requests can only resolve to `OWNER_DECISION_REQUIRED` and write a durable brief; prohibited actions (`merge`, `release`, `deploy`, `certify`, `waive-review`, `waive-verification`, `grant-authority`, …) are rejected.
- **AC status at this head:** AC1 ✓; AC2 partial (watchdog enforces the supplied positive budget, but the documented clamp is absent and the stated bound is wrong); AC3 ✓ (read-only reconciliation; the owner-decision parser reads the register table only); AC4 ✓ in the `run` path, but the gate is bypassable via `delegate` and stopping decisions are not considered by selection; AC5 ✓; AC6 ✓; AC7 ✓; AC8 ✓ (the experiment is a controlled simulation and is honestly described as such); AC9 partial — evidence exists for `dfd863d`, but **no APOLLO verification of `efc17ac` exists yet**. Prior evidence is invalidated for this SHA, so AC9 is not satisfied at this head. That is expected mid-review-loop, but it must be completed before integration.
- **Environmental limits:** The `athena/state` branch was not present in this clone, so the durable delegation ledger could not be inspected. `gh` availability was not exercised (reconciliation degrades to `available: false`). No network access or external services were used.
- **Hygiene:** `git status` was clean before and after the checks; `git ls-files .athena` returned 0; the only file I added is this untracked report. No tracked source was modified.

---

## REVIEW VALIDITY

This verdict applies only to `efc17ac03c11fd7a25e063eeea1795d056c88e0f`. Any subsequent change — including remediation of the findings above — invalidates it and requires a fresh THEMIS review and a fresh APOLLO verification of the new exact SHA. This review grants no merge, release, certification or deployment authority.
