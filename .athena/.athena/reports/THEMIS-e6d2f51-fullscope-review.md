THEMIS REVIEW
Repository: anotherhale/intelligent-capability-standard
PR: #81 — "Add durable ATHENA orchestration engine (tools/athena)" (draft; branch feat/athena-persistent-orchestration)
Reviewed SHA: e6d2f51845f5e71cfb1c37b95f72234b2fb1f166
Requirements / scope: directive completion criteria AC1–AC9 for the ATHENA persistent-orchestration engine (nine-skill dispatch; lifecycle-integrated ZEUS adjudication with bounded authority and explicit dispositions; protected owner-reserved decisions; independent THEMIS/APOLLO with exact-SHA binding; 25-minute watchdog; ARGUS observability; durable state and controlled interruption/recovery).
Validation evidence (actually run at this SHA): see below.

VERDICT: REQUEST_CHANGES

---

## Independence and method

I did not author this change. This review is read-only: I inspected the working copy at
`e6d2f51845f5e71cfb1c37b95f72234b2fb1f166` (`git rev-parse HEAD` = the reviewed SHA), ran the
suite and the CLI, and wrote adversarial probes under `/tmp` using the engine's public API and test
fixtures. I modified no tracked file, committed nothing, pushed nothing, merged nothing, opened no PR.

## Checks actually run (command and result)

| Check | Result |
|---|---|
| `git rev-parse HEAD` | `e6d2f51845f5e71cfb1c37b95f72234b2fb1f166` |
| `python3 -m unittest discover -s tools/athena/tests -t .` | **247 tests, OK** (0 failures, 0 errors) |
| `python3 -m athena skills` | exit 0; `ok: true`; required 9/9 present; `zeus-adjudication` discovered; `problems: []` |
| `python3 -m athena authority-check --zeus-action merge` | **exit 2**, `"a ZEUS adjudication cannot authorize or waive: ['merge']"` |
| `python3 -m athena authority-check --zeus-action revise-proposal` | exit 0, `ok: true` |
| `python3 -m athena experiment` | exit 0; `passed: true`; 13/13 checks |
| `python3 -m athena --state-dir … run --budget 100000` | `budget_seconds: 1800` (**clamped**), status `IDLE`, exit 1 |
| `python3 -m athena --state-dir … observe` | emits `health`, `progress`, `stagnation`, `budget`, `severe_events` |
| `python3 -m athena zeus request/decide/list` across separate processes | request exit 0; decide exit 0 (`DECIDE`, `merge_authority_granted:false`, `confers_integration_authority:false`); `list` exit 0 with compact `decisions` rows, no `records` |
| `git ls-files .athena` | 0 tracked files |
| `git --no-pager show e6d2f51` | head commit is a CLI usability change (`_split_values`, `DecisionRecord.row`, `summary["decisions"]`) plus one CLI test |

Adversarial probes (`/tmp/themis_probe.py`, `/tmp/themis_fab.py`; not part of the suite):

| Probe | Observed |
|---|---|
| A — `delegate` under decided `BLOCK` | **REFUSED** `StateError: cannot delegate T1; ZEUS adjudication … decided BLOCK and holds the task` |
| B — `adopt_task` under decided `BLOCK` | **REFUSED** `StateError: cannot adopt T1; … decided BLOCK` |
| C — selection with stopped priority-1 `T1` + eligible priority-2 `T2` | **selected `T2`** (no starvation) |
| D — record review at SHA `aaa…` after HEAD moved to `bbb…` | **REFUSED** `review must bind to the live HEAD bbb…; aaa… is stale` |
| E — author == reviewer | **REFUSED** `AuthorityViolation: a worker cannot review or approve its own work` |
| F — caller-declared different author | **REFUSED** `StateError: declared artifact author … does not match … author is not caller-selectable` |
| G — owner-reserved request resolved `DECIDE` | **REFUSED** `AuthorityViolation: owner-reserved; ZEUS may only return OWNER_DECISION_REQUIRED` |
| H — adjudication requesting `merge` | **REFUSED** `AuthorityViolation: cannot authorize or waive ['merge']` |
| I — `complete_task` with no review/verification | **REFUSED** `StateError: independent review and verification must be recorded first` |
| J — requester decides its own request | **REFUSED** `StateError: the execution that requested … cannot also decide it` |
| K — single process fabricates two distinct-child delegation rows, then records review+verification | **task reached COMPLETE**; records carry `attestation: ledger-only`, `process_independence_verified: False` |

---

## Per-AC verdict

### AC1 — All stated acceptance criteria have reproducible implementation evidence — **PASS (with caveat)**
Evidence is behavioral, not mere code presence. The full suite passes (247 tests), and I
independently reproduced the core behaviors live: skill roster, authority refusal, budget clamp,
observability, ZEUS CLI round trip across processes, and the interruption/recovery experiment
(13/13). Ten adversarial probes confirmed the fail-closed gates rather than trusting the tests.
Caveat: the artifact's own final completion gate — a passing THEMIS review plus a passing APOLLO
verification bound to the exact artifact SHA — is **not** satisfied at this head (see AC6 / B1).

### AC2 — All nine Pantheon skills dispatch through the approved mechanism — **PASS**
`python3 -m athena skills` reports the nine required skills plus `zeus-adjudication`, `problems: []`.
`run.py:39-73` (`dispatch_probe`) validates a delegation contract for each required skill, and
`test_run.py::test_dispatch_probe_covers_all_nine_skills` passes. Dispatch is a validated
delegation contract recorded by the engine (the harness spawns the child); no skill is hard-wired
by mythology name in the contract path.

### AC3 — ZEUS adjudication integrated into the execution lifecycle — **PASS**
ZEUS is discovered (`config.py` `adjudication_skills`), invoked (`adjudication.py`), and wired into
the UoW: `uow.py:448-465` (`_assert_task_not_held`) gates select/adopt/delegate/record_review/
record_verification/complete/checkpoint; `run.py:246-292` reports `ADJUDICATION_BLOCKED` with the
actual disposition while other eligible work still dispatches. Probes A–C and the
`PendingAdjudicationGatesWorkTests` / `DecidedStoppingDispositionGatesWorkTests` (71 targeted tests
in test_run/test_adjudication/test_authority, OK) confirm the hold is enforced, not merely recorded.

### AC4 — ZEUS decisions bounded, recorded, recoverable, traceable to evidence — **PASS**
Dispositions are canonical and split into `PROCEEDING_DISPOSITIONS = {DECIDE, CONDITIONAL}` and
`STOPPING_DISPOSITIONS = {REVISE, REJECT, DEFER, BLOCK, OWNER_DECISION_REQUIRED}`
(`adjudication.py:51-55`). A proceeding decision requires a selected option, rationale, and cited
evidence; a decided record is not silently rewritten; records are append-only JSONL in
`.athena/state/ZEUS-DECISIONS.jsonl` with `confers_integration_authority:false` and
`merge_authority_granted:false`. Cross-process `zeus list` read back the decision written by an
earlier process, and `list` now exposes compact enumerable rows.

### AC5 — Owner-reserved decisions protected — **PASS**
`adjudication.py:326-331` refuses any disposition other than `OWNER_DECISION_REQUIRED` for
`authority_class: owner`; `escalate_owner` persists the owner class/classification before deciding
and writes a durable brief under `.athena/decisions/briefs/`. Probe G was refused; the CLI round
trip confirmed owner escalation behavior is reachable. ZEUS cannot convert a recommendation into
an owner decision.

### AC6 — THEMIS and APOLLO independent; exact-SHA binding; changed SHA invalidates — **FAIL at this SHA**
Mechanisms pass: author is not caller-selectable (`state.py:164-177`); reviewer must be THEMIS and
verifier APOLLO; author != reviewer (`authority.py` `assert_independent_review`,
`uow.py:658-...`); review/verification/completion bind to the live HEAD (`uow.py:129-146`), so a
moved HEAD invalidates stale evidence. Probes D/E/F confirm these.

But the completion criterion is not met for the reviewed artifact. `docs/planning/athena-evidence/`
contains exact-SHA THEMIS/APOLLO records only up to `efc17ac` (2017Z/2018Z); the latest independent
THEMIS verdict at `efc17ac` was **REQUEST_CHANGES**. Code/docs commits after that evidence —
`2d78807`, `b0e3d33` (gate hardening + ledger-only independence), `a0c8744`, `e6d2f51` — have no
independent THEMIS review and no APOLLO verification bound to them. Under the project's own rule
("a changed SHA invalidates prior evidence") the head is unassured. This review supplies a THEMIS
verdict at the head, but it is REQUEST_CHANGES, so the head remains unapproved.

### AC7 — Watchdog enforces the 25-minute budget and safe interruption — **PASS**
`run.py:100-110` clamps any caller budget to `harness_budget_seconds` (1800 = 1500 UoW + 300
reserve); `--budget 100000` produced `budget_seconds: 1800`. `--budget 0` raises a structured
`ConfigError`. Dispatch is guarded by `watchdog.check` and `assert_can_start_work`; an expired
watchdog or a skipped dispatch forces `RUN_DEADLINE_EXCEEDED` and never `COMPLETE`
(`run.py:360-392`). `test_budget_overrun_never_reports_complete`,
`test_deadline_skipped_dispatch_never_reports_complete`,
`test_default_watchdog_budget_is_the_harness_budget`, and
`test_explicit_budget_is_clamped_to_harness_budget` pass.

### AC8 — ARGUS provides actionable observability and resource signals — **PASS**
`observe` emits `health`, `progress` (events/delegations/phase changes/finished), `stagnation`
(age + boolean), `budget` (remaining/elapsed/expired), and `severe_events`. `resources.py` enforces
disk, workspace, memory, and active-child thresholds; a forced memory threshold blocks dispatch and
persists a resource blocker (`test_resource_exhaustion_blocks_and_checkpoints`,
`test_mid_run_resource_block_prevents_dispatch_and_reports_blocked` pass).

### AC9 — Durable state survives a controlled interruption and recovery — **PASS**
`python3 -m athena experiment` returned `passed: true` with 13/13 checks: the crash leaves the flock
lease held, recovery marks the prior UoW `INTERRUPTED`, preserves the partial task, expires the
orphaned delegation, refuses self-attested review, accepts distinct-child THEMIS/APOLLO evidence,
completes through the gated path, does not repeat completed work, and writes a checkpoint. Separate
processes read the same durable state (CLI round trip). `.athena/` is untracked. Limitation: this is
an in-process simulated crash with `FakeClock`/`StubRepo`, not a real process kill.

---

## Findings

### B1 — [HIGH, BLOCKING] No independent assurance bound to the reviewed SHA; last independent verdict was REQUEST_CHANGES
- **Location:** `docs/planning/athena-evidence/` (latest THEMIS/APOLLO records at `efc17ac`, 2017Z/2018Z); commits `2d78807`, `b0e3d33`, `a0c8744`, `e6d2f51`; `docs/planning/ATHENA-ORCHESTRATION.md:3`.
- **Evidence:** `grep -rl` for `e6d2f51`, `a0c8744`, `b0e3d33`, `e631514` in `docs/planning/athena-evidence/` returns **no** THEMIS or APOLLO record. The only record mentioning `2d78807` is an ATHENA self-remediation note, not an independent verdict. The last THEMIS review (`2026-12-09T2017Z-THEMIS-REVIEW-efc17ac.md`) returned **REQUEST_CHANGES**; the APOLLO record at the same SHA is `PASS`. The head then changed five times, including `b0e3d33`, which materially hardened the review/verification gates.
- **Impact:** The engine's own completion rule requires a passing THEMIS review and APOLLO verification bound to the completion SHA. No such evidence exists for the head, so the artifact cannot be treated as COMPLETE or integrable. A single green suite is not a substitute.
- **Recommendation:** After remediation, obtain a fresh independent THEMIS review and APOLLO verification bound to the new exact SHA, and record both in `docs/planning/athena-evidence/`. Do not reuse `efc17ac`/`8b564f8`/`fea32ee`/`9226c00` verdicts.

### N1 — [MEDIUM, NON-BLOCKING] Independence is ledger-only; one process can fabricate "distinct children" and reach COMPLETE
- **Location:** `uow.py:147-200` (`_require_independent_delegated_execution`), `uow.py:626-628` / `:726-728` (record flags).
- **Evidence:** Probe K: in a single process I appended two `SUCCEEDED` delegation rows with fabricated `child_execution_id`s (`fake-themis-child`, `fake-apollo-child`), recorded review+verification citing them, and `complete_task` returned `COMPLETE`. Records correctly carry `attestation: ledger-only` and `process_independence_verified: False`.
- **Impact:** The gate proves ledger integrity, not process separation. A single orchestrator can self-issue "independent" evidence. This is disclosed honestly in the doc and record flags, and no process-independence claim is made, so it is not a hidden bypass — but AC6's "operate independently" is weaker than a reader may assume.
- **Recommendation:** Keep the disclosure. For stronger assurance, require a child-produced signed/attested artifact or an out-of-band child transcript hash.

### N2 — [MEDIUM, NON-BLOCKING] Documentation test count is stale (246 vs 247)
- **Location:** `docs/planning/ATHENA-ORCHESTRATION.md:3`.
- **Evidence:** The status line says "246 tests"; the suite and `grep -c "def test_"` both report **247**. The head commit added a test without updating the count. This regresses the earlier ATH-AC-54 claim that "the test count equals the real number".
- **Impact:** A stated acceptance criterion is now false; small but concrete accuracy defect in the artifact's own status claim.
- **Recommendation:** Update the count to 247 (and keep it in sync, or stop hard-coding it).

### N3 — [LOW, NON-BLOCKING] `COMPLETE` denotes the bounded run, not task completion
- **Location:** `run.py:384-392`.
- **Evidence:** A run that dispatches one delegation and stays in budget reports `COMPLETE` while the task remains `DELEGATED`. No-eligible-work runs correctly report `IDLE`.
- **Impact:** A consumer could read run `COMPLETE` as task completion. The report includes `dispatched` and `finish`, which disambiguate.
- **Recommendation:** Consider a distinct run status (e.g. `DISPATCHED`) or document the semantics explicitly.

### N4 — [LOW, NON-BLOCKING] A torn JSONL append can make the ledger unreadable
- **Location:** `store.py:64-83` (`read_jsonl` raises on any malformed line).
- **Evidence:** Pre-existing; the interruption experiment simulates a lock-lease crash, not a torn write.
- **Impact:** A crash mid-append could block recovery.
- **Recommendation:** Tolerate/skip a trailing partial line and add a torn-write experiment.

### N5 — [LOW, NON-BLOCKING] Primary ledger and child transcripts are not in-repo
- **Location:** `docs/planning/athena-evidence/*.md`.
- **Evidence:** Evidence files are secondary transcriptions; the cited `.athena/state/DELEGATION-LEDGER.json` and child conversations are untracked/absent.
- **Impact:** Provenance cannot be independently audited from the repository alone.
- **Recommendation:** Publish the durable ledger at a pinned SHA (e.g. `athena/state`) or include a ledger hash in each evidence file.

---

## Authority and governance assessment

- The engine is fail-closed on integration authority: `authority-check --zeus-action merge` exits 2;
  `config.py:244-252` refuses `ATHENA_MERGE_AUTHORITY` from config/env; `adjudication.py:71-83`
  rejects `merge/release/deploy/certify/...` as prohibited actions; every decision record carries
  `confers_integration_authority:false` and `merge_authority_granted:false`.
- `grep` found no code path that performs a merge, push, release, deployment, or certification.
  `subprocess` use is limited to read-only `git` (`repo.py`) and `gh` reconciliation
  (`reconcile.py`).
- No authority leakage was found. A successful run creates no new authority.

## Residual risks and coverage gaps

- AC6 current-head assurance is incomplete (B1). This review does not cure it.
- Independence is ledger-only (N1); process separation is not attested.
- The interruption/recovery experiment is simulated in-process, not a real OS-level kill.
- The cron/automation path was not fired live; `run` was exercised directly.
- Resource enforcement was demonstrated by unit tests and a forced threshold, not by destructive
  disk exhaustion or live multi-worker concurrency.
- Durable state was exercised in isolated `/tmp` state directories; the `athena/state` branch
  provenance was not inspected.
- OD-10/OD-11 authority status is contested in `docs/planning/OWNER-DECISIONS.md` (register says
  OPEN/NOT ADOPTED; a later section records adoption and a standing delegation). The engine and
  automation correctly assert no merge authority, but the governance contradiction must be
  reconciled by the owner, not by weakening the engine guard.

## Verdict

**REQUEST_CHANGES** at `e6d2f51845f5e71cfb1c37b95f72234b2fb1f166`.

AC1–AC5 and AC7–AC9 are supported by reproduced behavior. AC6 fails at this SHA: the mechanisms are
correct and tested, but no independent THEMIS review or APOLLO verification is bound to the reviewed
SHA, and the last independent verdict (`efc17ac`) was REQUEST_CHANGES. The head changed materially
after that evidence. Remediation is: obtain fresh exact-SHA THEMIS/APOLLO evidence after any further
change, and correct the stale test count.

**This review verdict is assurance only. It creates no merge, release, certification, deployment, or
integration authority. OD-10/OD-11 authority status is contested; unattended integration remains
disabled. THEMIS never merges.**

REVIEW VALIDITY:
This verdict applies only to `e6d2f51845f5e71cfb1c37b95f72234b2fb1f166`. Any subsequent change
requires a fresh independent review; prior verdicts do not transfer.
