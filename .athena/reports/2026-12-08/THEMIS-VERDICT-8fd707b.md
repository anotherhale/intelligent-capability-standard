# THEMIS Independent Review — PR #81 (ATHENA persistent orchestration)

## Reviewed SHA

- Repository: `anotherhale/intelligent-capability-standard`
- Worktree: `/tmp/themis-81` (detached)
- Exact reviewed SHA: `8fd707b7045dfcf9efa9d59740b94bbb1a4860bd`
- Confirmation: `git rev-parse HEAD` returned exactly `8fd707b7045dfcf9efa9d59740b94bbb1a4860bd`. **MATCHED** — review proceeded.
- HEAD is a docs-only commit (`8fd707b` adds one evidence file); the engine code was last changed at `3c2b0a0` and is byte-identical at this SHA (`git diff 3c2b0a0 HEAD -- tools/athena` empty, confirmed by inspection of the commit list).

## Verdict

**REQUEST_CHANGES**

One blocking finding: the completion independence gate can be defeated by a caller-supplied `--author`, letting a task reach COMPLETE with `verifier == assignee` (and `reviewer == assignee`), which directly contradicts acceptance criterion 9. Everything else in the stated scope verified PASS, with non-blocking residuals listed below.

---

## Per-criterion results

### 1. Nine-skill dispatch — PASS (caveat)

- `config.py:17-27` defines the nine `PANTHEON_SKILLS`.
- `skills.py:47-82` discovers every `*/SKILL.md`, parses frontmatter, and reports missing/empty/description-less skills.
- `run.py:39-63` `dispatch_probe` builds and validates a `DelegationContract` for every one of the nine against the roster.
- Live: `python3 -m athena skills` -> `ok: True`, 9/9 discovered, `problems: []`. `run` dispatch probe -> `9/9` dispatchable.
- Tests: `test_run.py:108-113`, `test_skills.py:11-16`.
- Caveat: this proves contract-level dispatchability, not that a live child agent was launched for each of the nine. Actual `run` dispatches only the selected task's skill (`run.py:220-238`). Acceptable for the stated design, but it is a capability probe rather than nine live invocations.

### 2. Single bounded `run` with watchdog — PASS

- `run.py:93-103` is the single entrypoint; starts `Watchdog`.
- `watchdog.py:15-46` enforces a positive budget and raises `DeadlineExceeded` on expiry.
- Budget is checked before reconciliation (`run.py:174`), before dispatch (`run.py:225`), and critically at the single completion point: `run.py:278-291` sets `RUN_DEADLINE_EXCEEDED` (never `COMPLETE`) when `watchdog.expired`.
- Abort path still checkpoints and releases (`run.py:140-168`; `test_run.py:275-304`).
- Live overrun: `athena run --budget 1` -> `status=RUN_DEADLINE_EXCEEDED`, `elapsed=2.41`, health `BLOCKED`, severe `['RUN_DEADLINE_EXCEEDED']`, exit 1.
- Live normal: `athena run --budget 600` -> `COMPLETE`, 9/9 dispatchable, checkpoint exists, lock released.
- Test: `test_run.py:176-202` (overrun never COMPLETE).

### 3. GitHub + owner-decision reconciliation — PASS

- `reconcile.py:46-67` parses the owner-decision register; `:83-125` calls only read-only `gh` subcommands (`issue list`, `pr list`, `pr view`); `:127-150` combines repo state, open ODs, GitHub read-back.
- Live with `gh` available: `github.available=True`, open decisions include `OD-10`, note "OD-10 is open: no standing merge authority".
- Offline degradation independently verified: `Reconciler(..., gh='/nonexistent/gh').reconcile()` -> `available=False`, errors recorded, no state dir created, no mutation. Test: `test_reconcile.py:43-51`.
- The `Reconciler` itself never mutates GitHub or the register. (`cmd_reconcile` emits a telemetry event only.)

### 4. ARGUS observability — PASS (with minor gaps)

- `observability.py:15-21` declares severe events including `UOW_BLOCKED`, `RESOURCE_BLOCKED`, `RUN_DEADLINE_EXCEEDED`, `DELEGATION_FAILED`.
- `observability.py:61-105` emits health/progress/stagnation/budget and persists `SIGNALS.json`.
- Severe events are emitted on the real paths: `uow.py:306-312` (resource block at begin), `run.py:194-209` (mid-run resource block), `run.py:140-149` (deadline), `uow.py:480-487` and `uow.py:812-836` (delegation failure/timeout).
- Tests: `test_observability.py`, `test_run.py:137-202`.
- Minor gaps: standalone `athena observe` yields `budget: {}` because `cmd_observe` (`cli.py:353-360`) passes neither watchdog nor current; `RUN_ABORTED` is not in `SEVERE_EVENTS`; the `ERROR` severe event is never emitted. None block the four required signals, which are populated on the run path.

### 5. Resource guards on the run path — PASS

- `uow.py:259-260` checks at `begin`; `run.py:194-209` re-checks mid-run and, on blockers, emits `RESOURCE_BLOCKED`/`UOW_BLOCKED` and refuses dispatch (`run.py:223`), returning `BLOCKED`.
- Test: `test_run.py:216-241` (`_LateBlockingResources`: safe at begin, blocked mid-run -> `BLOCKED`, no dispatch).
- `test_run.py:243-270` confirms the mid-run check receives the active-child count.

### 6. Durable state persistence and reload — PASS

- Atomic, fsynced writes: `store.py:37-63`; advisory lock: `store.py:96-111`.
- Ledgers and CURRENT: `state.py:304-342`, `state.py:852-916`; checkpoints/reports: `checkpoint.py:143-159`.
- Independent cross-process check: `task add` -> `run` -> separate-process `status` reloaded `CURRENT.status=FINISHED`, `T1=PARTIALLY_COMPLETE`, delegation row `PENDING`; checkpoint/report/ledger files all present. Tests: `test_uow.py:51-81`, `test_cli.py:97-135` (real subprocess begin/finish and lock release).

### 7. Controlled interruption/recovery experiment — PASS (honesty note)

- `experiments/interruption_recovery.py:91-242` runs a real UoW, simulates crash by dropping the OS flock while leaving the lease (`:80-88`), advances a `FakeClock` past the lease, and asserts recovery.
- Live: `athena experiment` -> `passed: True`; all 9 checks true (lock acquired, task delegated, crashed lease `HELD`, recovery acquired, previous UoW `INTERRUPTED`, task preserved `PARTIALLY_COMPLETE`, orphaned delegation expired, completed task not reselected, checkpoint written, completed task not repeated). Test: `test_run.py:272-273`.
- Honesty note: the experiment's final "completion" step appends review/verification directly to the ledger and transitions to COMPLETE at a SHA (`"b"*40`) that is not the stub repo HEAD (`"a"*40`), so it does not exercise the live-HEAD gate. That is outside the experiment's stated interruption/recovery claim, but it means the experiment is not evidence for criterion 10.

### 8. Authority boundary / merge — PASS

- `config.py:215-226` refuses `merge_authority` from config file or env; `authority.py:73-95` refuses self-grant; `authority.py:103-113` requires both `config.merge_authority` and an explicit complete owner authorization covering `merge`.
- Nothing calls `load_authority_config`, so in production `merge_authority` is always the dataclass default `False` — fail-closed.
- Live: `athena authority-check --merge` -> `ok=false`, "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED", exit 2. Protected path probe also fails closed.
- No code path silently grants merge/release/certify authority. Tests: `test_authority.py`, `test_config.py:71-104`, `test_cli.py:145-146`.
- Minor: `authority.py:44` `_ENGINE_GRANTABLE_SCOPES` is unused; `load_authority_config` is dead code.

### 9. Completion gating (THEMIS + APOLLO, same SHA, verifier != assignee) — **FAIL**

The happy-path gate is sound:
- `state.py:133-172` `_assert_completion_evidence` requires a recorded passing THEMIS review and APOLLO verification bound to the artifact SHA, reviewer/verifier distinct from the author, and rejects a bare `transition(...COMPLETE)`.
- `uow.py:491-545` / `547-632` / `634-704` require status `AWAITING_VERIFICATION`, a prior passing review, matching SHAs, all acceptance criteria, and a passing verification before completion.
- CLI `task transition --status COMPLETE` fails closed (`state.py:385-388`).

But the independence check trusts a caller-supplied author:
- `uow.py:503` `author = artifact_author_skill or task.artifact_author_skill or task.assigned_skill`
- `uow.py:566` `author = task.artifact_author_skill or task.assigned_skill`
- `state.py:162` `author = task.artifact_author_skill or task.assigned_skill`
- `cli.py:530` exposes `--author` with no validation against `task.assigned_skill`.

Consequence: once `record_review --author X` stores `artifact_author_skill=X`, the task's real `assigned_skill` is ignored. A task assigned to `apollo-verification` can be verified by `apollo-verification` itself, and a task assigned to `themis-independent-pr-review` can be reviewed by THEMIS itself, by simply declaring a different author. See blocking finding B1 for the reproduction. This violates the literal "verifier != assignee" requirement.

### 10. Evidence SHA-binding (stale artifact rejected) — PASS

- `uow.py:111-134` `_assert_artifact_is_live_head` compares the artifact to the live repository HEAD (not to another caller string) and is called from review (`:507`), verification (`:562`), and completion (`:646`). `state.py:465-514` invalidates stale evidence during recovery.
- Independent real-git check (temp repo, real `RepoInspector`): reviewed/verified at HEAD `A`, committed to move HEAD to `B`, then `complete_task(sha=A)` -> `StateError: completion must bind to the live HEAD B ... evidence is stale`; re-review/verify at `B` then completed `COMPLETE`. Tests: `test_uow.py:276-329`.
- Note: the check degrades to a no-op when the repo is not a git checkout / git unavailable (`uow.py:127-129`), documented as offline behaviour. In the production git repo it is enforced.

---

## Blocking findings (ranked)

### B1 — BLOCKING (MAJOR): independence gate can be defeated via caller-declared author

`record_review`/`record_verification`/`_assert_completion_evidence` compare the reviewer/verifier against `artifact_author_skill` when present, falling back to `assigned_skill` only when it is absent. `--author` is free-text and never checked against `assigned_skill`. An autonomous agent (which controls CLI arguments) can therefore self-review or self-verify a task by declaring a different author.

Reproduction (ran against this SHA; state in `/tmp`, no repo mutation):

```
HEAD=$(git rev-parse HEAD)
S=/tmp/themis-state7
athena --state-dir $S task add --task-id T7 --description apollo-assigned \
  --skill apollo-verification --ready --criterion c
athena --state-dir $S task transition --task-id T7 --status IN_PROGRESS
athena --state-dir $S task transition --task-id T7 --status AWAITING_VERIFICATION --sha $HEAD
# APOLLO-assigned task, reviewed by THEMIS with a forged author:
athena --state-dir $S review --task-id T7 --sha $HEAD --reviewed-sha $HEAD \
  --skill themis-independent-pr-review --author hephaestus-engineering --verdict PASS --evidence x
# APOLLO now "independently" verifies the task assigned to APOLLO:
athena --state-dir $S verify --task-id T7 --sha $HEAD --verified-sha $HEAD \
  --skill apollo-verification --verdict PASS --evidence x --completed-criterion c
athena --state-dir $S complete --task-id T7 --sha $HEAD --evidence done
```

Observed:
```
review -> ok True  status AWAITING_VERIFICATION  artifact_author_skill hephaestus-engineering  assigned_skill apollo-verification
verify -> ok True  status AWAITING_VERIFICATION
complete -> ok True status COMPLETE  assigned_skill apollo-verification
```

The mirror case also succeeds: a `themis-independent-pr-review`-assigned task was reviewed by `themis-independent-pr-review` (via `--author hephaestus-engineering`) and completed (`/tmp/themis-state8`). The existing test `test_uow.py:403-424` only covers the case where `artifact_author_skill` is absent, so the suite misses this.

Suggested direction: reject when `reviewer_skill == task.assigned_skill` and `verifier_skill == task.assigned_skill` regardless of declared author, and/or require `artifact_author_skill` to be consistent with `assigned_skill` (or derive the author from the delegation record rather than CLI input).

---

## Non-blocking findings

### B2 — MEDIUM: `task add` upsert can silently reset a task and erase evidence

`StateStore.tasks.upsert` (`state.py:344-356`) replaces the whole `Task` object. `cmd_task_add` (`cli.py:206-223`) constructs a fresh task with only `READY`/`DISCOVERED` and calls `upsert`, so re-adding an existing non-terminal task resets its status and drops `reviews`/`verifications`, bypassing `ALLOWED_TRANSITIONS`. Terminal tasks are protected (`state.py:349-352`), so this cannot forge a COMPLETE, but it is an audit/durability hole.

Reproduction: create T3, advance to `AWAITING_VERIFICATION`, record a review, then `task add --task-id T3 --ready`; observed `status READY reviews 0 verifications 0 artifact_sha None` (`/tmp/themis-state6`).

### B3 — MEDIUM (scope/hygiene): generated `.athena/` runtime state is committed

64 files under `.athena/` (checkpoints, locks/stale archives, observability, plans, reports, and `state/CURRENT.json`/`TASK-LEDGER.json`/`DELEGATION-LEDGER.json`) are added by this PR even though `.gitignore` contains `.athena/`, and after commit `aa61eff` explicitly removed them ("stop tracking generated .athena state"). Commit `c77dc04` re-added `state/`. This is outside the declared review scope (`tools/athena`, tests, `docs/planning/athena-evidence/`) and `automation.json` itself names `state_branch: athena/state`. Reproduction: `git ls-files .athena | wc -l` -> 64; `git log --oneline -- .athena/state` shows `D` at `aa61eff`, `A` at `c77dc04`. (The latest evidence doc already records this as ATH-AC-27.)

### B4 — LOW: config can weaken protected paths; `authority.json` is dead code

`AthenaConfig.load` merges `protected_paths` from `.athena/config.json` (`config.py:230-234`) with no validation that the governance defaults are retained, so a config file can set `"protected_paths": []` and disable the protected-path guard (constitutional markers still block). Also, `load_authority_config` (`authority.py:73-95`) is never called by the engine, so `.athena/authority.json` has no effect. This does not grant merge/release/certify authority, but it weakens defense-in-depth. Not exercised by tests.

### B5 — LOW: observability/dispatch polish

- `athena observe` always emits `budget: {}` because `cmd_observe` does not load `CURRENT` or construct a watchdog (`cli.py:353-360`).
- `RUN_ABORTED` is not in `SEVERE_EVENTS`, and the `ERROR` severe event is declared but never emitted (`observability.py:15-21`).
- `dispatch_probe` iterates the module constant `PANTHEON_SKILLS`, not `config.required_skills` (`run.py:41-43`).

### B6 — NIT: whitespace

`git diff --check` reports `tools/athena/tests/test_run.py:331: new blank line at EOF`.

---

## Checks actually run (real output)

1. SHA check:
   `git -C /tmp/themis-81 rev-parse HEAD` -> `8fd707b7045dfcf9efa9d59740b94bbb1a4860bd` (matched).

2. Full suite (instructed command):
   `python3 -m unittest discover -s tools/athena/tests -t .`
   -> `Ran 165 tests in 2.330s` / `OK`.

3. Full suite (evidence-doc variant):
   `python3 -m unittest discover -s tools/athena/tests -t tools`
   -> `Ran 165 tests in 1.222s` / `OK`.
   No `unittest.mock` / `MagicMock` / `patch(` usage in `tools/athena/tests` (grep -> NONE); stubs are limited to external boundaries (`StubRepo`, `FakeClock`, `_SafeResources`) while real `UnitOfWork`, ledgers, locks, and store code run.

4. `athena authority-check --merge` -> `{"ok": false, "violation": "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED"}`, exit 2.
   `athena authority-check --paths docs/specifications/x` -> `ok=false`, protected-path violation, exit 2.

5. `athena skills` -> `ok=True`, 9/9 discovered, `problems=[]`.

6. `athena reconcile --pr 81` (live `gh`) -> `github_available=True`, `open_owner_decisions` includes `OD-10`, note "OD-10 is open: no standing merge authority".
   Offline API probe with `gh='/nonexistent/gh'` -> `available=False`, errors recorded, state dir not created.

7. `athena observe --events` -> `health=OK`, progress/stagnation present, `budget={}` (no watchdog/current), no severe events.

8. `athena experiment` -> `passed=True`; all 9 checks true.

9. `athena run --budget 600` -> `status=COMPLETE`, `task_selected=None` (empty temp ledger), dispatch probe 9/9, checkpoint exists, budget signal populated.
   `athena run --budget 1` -> `status=RUN_DEADLINE_EXCEEDED`, elapsed 2.41s, health `BLOCKED`, severe `['RUN_DEADLINE_EXCEEDED']`, exit 1.

10. Cross-process durability: `task add T1` -> `run` -> separate-process `status` -> `current.status=FINISHED`, `T1=PARTIALLY_COMPLETE`, delegation `PENDING`; checkpoint/report/ledger files present.

11. Completion gating CLI probes (`/tmp/themis-state5`):
    - `task transition --status COMPLETE` with no evidence -> `StateError`, exit 2.
    - review by `hephaestus-engineering` -> `AuthorityViolation`, exit 2.
    - review at a non-HEAD SHA -> `StateError` ("evidence is stale"), exit 2.
    - valid THEMIS review -> `AWAITING_VERIFICATION`; verify with mismatched SHA -> `StateError`; complete before verification -> `StateError`; valid APOLLO verify + complete -> `COMPLETE`.
    - APOLLO self-verification of an APOLLO-assigned task (no author override) -> `StateError`, exit 2.

12. B1 bypass reproductions: `/tmp/themis-state7` (APOLLO-assigned task self-verified) and `/tmp/themis-state8` (THEMIS-assigned task self-reviewed) both reached `COMPLETE`; outputs quoted above.

13. Independent real-git SHA-binding probe (`/tmp/themis_probe.py`, temp repo): `STALE_COMPLETION: REJECTED -> completion must bind to the live HEAD ...`; fresh evidence at new HEAD -> `FRESH_COMPLETION: COMPLETE`.

14. Scope/governance check: `git diff --name-status main...HEAD` -> no `CONSTITUTION`, `OWNER-DECISIONS`, `docs/adr|ontology|taxonomy|specifications`, `schemas/`, `catalog/`, `conformance/`, `AGENTS.md`, `CODEOWNERS`, or `.github/` changes. (Only `tools/athena`, `docs/planning/athena-evidence`, and out-of-scope `.athena/` additions.)

15. stdlib-only / injection check: all imports are stdlib or local; no `shell=True`, `os.system`, `eval`, `exec`, or `popen`; `subprocess.run` is called with argument lists only (`repo.py`, `resources.py`, `reconcile.py`).

---

## What I did NOT verify

- I did not verify against GitHub itself beyond the live `gh` read-back: I did not confirm PR #81's head SHA equals `8fd707b` on the remote, its mergeable state, or CI check results.
- I did not execute the `.athena/` state files or re-derive the historical evidence documents' claims; I treated them as untrusted and did not audit every historical evidence record.
- I did not test on a non-POSIX platform (Windows) or without `fcntl`; the lock code is POSIX-only.
- I did not run the engine under a real OS process kill (SIGKILL) — interruption was simulated by releasing the flock and by the test suite's fd close, not by killing a live process.
- I did not test concurrent multi-process writes beyond the existing lock/deferred tests.
- I did not verify merge/release/certification against a real repository-protection system; authority is evaluated only as the engine's internal guard.
- I did not modify, commit, push, or merge anything. All state-writing probes used `/tmp` state dirs or temporary directories.
