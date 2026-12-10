Artifact SHA (verified): fa7d76f7a6f57d164ea2740cee3b201545988ef8
Verdict: VERIFIED_WITH_GAPS

# APOLLO Independent Verification — PR #81 @ fa7d76f

## 1. Binding and independence statement

- Verifier: APOLLO, independent verifier for the ICS ATHENA orchestration operation.
- Artifact under verification: repository `anotherhale/intelligent-capability-standard`,
  PR #81 (draft, OPEN, base `main`, head branch `feat/athena-persistent-orchestration`),
  exact commit **`fa7d76f7a6f57d164ea2740cee3b201545988ef8`**.
- Binding confirmed: `git -C /tmp/assurance-fa7d76f/wt rev-parse HEAD` returned
  `fa7d76f7a6f57d164ea2740cee3b201545988ef8`. GitHub confirms PR #81 `headRefOid`
  is the same SHA (`gh pr view 81 --json headRefOid` → `fa7d76f7a6f57d164ea2740cee3b201545988ef8`).
- Independence: this verification was performed read-only. I did not write, stage,
  commit, push, or branch. I did not author the code under verification. I did not
  read or accept any prior THEMIS/APOLLO verdict as evidence, and I did not treat the
  PR description as evidence. Every claim below is backed by a command I actually ran
  and its observed output.
- Pristine worktree: `/tmp/assurance-fa7d76f/wt` was left at the exact SHA with
  `git status --porcelain` empty (tracked content unchanged). Running the instructed
  test suite generated only git-ignored `__pycache__/` directories (see gap G5).
- Mutating probes (anything that writes durable state or a git ref — `run`,
  `state export`, `experiment`) were executed against a **byte-identical clone** of the
  same SHA at `/tmp/apollo-scratch/wt-copy` (`rev-parse HEAD` =
  `fa7d76f7a6f57d164ea2740cee3b201545988ef8`; `diff -rq --exclude=.git` against the
  pristine worktree showed only ignored `__pycache__`). This kept the artifact worktree
  read-only while exercising the exact same code (gap G1).

## 2. Per-criterion result table

| AC | Result | Deciding probe | Observed result (abridged) |
|----|--------|----------------|----------------------------|
| AC1 | PASS | full suite + live probes per AC | `Ran 357 tests ... OK`; every AC mapped to code + tests + a live probe below |
| AC2 | PASS | `skills`; `run` dispatch_probe; `delegate` ×9 | `ok:true`, 9 required skills discovered + `zeus-adjudication` separately validated; probe 9/9 dispatchable; `delegate` returned `ok:true` for all nine skills |
| AC3 | PASS | `reconcile --pr 81`; run lifecycle with a held task | `github.available:true`, `focus_pr.headRefOid=fa7d76f…`; pending adjudication → `status: ADJUDICATION_BLOCKED`; after `DECIDE` → `status: COMPLETE`, dispatched `hephaestus-engineering` |
| AC4 | PASS | `zeus request/decide/list`; boundedness negatives | decisions persisted append-only (9 JSONL rows); no-evidence / no-conditions / unknown-disposition all rejected (exit 2); reload from disk returns full record with evidence |
| AC5 | PASS | owner-reserved `zeus request` + `decide`; `escalate` | owner-reserved `DECIDE` rejected (`AuthorityViolation`, exit 2); only `OWNER_DECISION_REQUIRED` accepted; `owner_escalation.required:true`; durable owner brief written |
| AC6 | PASS | F1 live role-separation probe (`f1_probe.py`) | one child both gates rejected; implementer-as-reviewer rejected; orchestrator self-attest rejected; THEMIS self-review rejected; THEMIS task not completable; distinct children pass |
| AC7 | PASS | `run --budget 1`, `--budget 5`; interruption experiment | budget 1 → `expired:true`, `status:RUN_DEADLINE_EXCEEDED`, checkpoint written + lock released + export; budget 5 → elapsed 3.127 s within budget, exit 1 (IDLE) |
| AC8 | PASS | `observe --events` | health `OK`, progress, stagnation, budget, resources (disk/mem/workspace/children), `severe_events:[]`, 12 events listed |
| AC9 | PASS | `experiment`; `state export` → simulate loss → `state recover` | experiment 20/20 checks incl. real SIGKILL (`returncode -9`); export→recover byte-identical, lock excluded, task `DUR-1` restored |
| AC10 | GAP | evidence-record inspection + `test_evidence_convention` | evidence records bind `Artifact SHA`+`Evidence base commit` and are mechanically enforced (part of 357 tests), but **no in-tree assurance record names HEAD `fa7d76f`** (see G2) |
| AC11 | PASS | `authority-check`; `decide --action merge`; env/tamper probes | merge/publish/tag/deploy/certify denied (exit 2); push allowed (bounded delivery); `ATHENA_MERGE_AUTHORITY=true` refused; tampered authority flags reset to `False` |

Counts: **PASS = 10, FAIL = 0, GAP = 1**. No criterion failed.

## 3. Detailed evidence

### AC1 — all acceptance criteria have implementation evidence
Command:
```
cd /tmp/assurance-fa7d76f/wt && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/athena/tests -t tools
```
Observed (tail):
```
.........................................................................................................
----------------------------------------------------------------------
Ran 357 tests in 6.784s

OK
```
Each AC maps to an implementation module and tests: AC2 `skills.py`/`config.PANTHEON_SKILLS`/`run.dispatch_probe`/`delegation.py`; AC3 `run.py`/`reconcile.py`/`adjudication.py`; AC4 `adjudication.py`; AC5 `adjudication.py`+`authority.py`; AC6 `uow.py` role gates + `authority.assert_independent_review`; AC7 `watchdog.py`/`run.py`; AC8 `observability.py`/`resources.py`; AC9 `recovery.py`/`state_export.py`/`locks.py`/`checkpoint.py`/`experiments/interruption_recovery.py`; AC10 `test_evidence_convention.py` + `docs/planning/athena-evidence/`; AC11 `authority.py`+`config.py`+`adjudication.py`.

### AC2 — all nine Pantheon skills dispatchable through the approved mechanism
Command:
```
python3 -m tools.athena --repo /tmp/assurance-fa7d76f/wt --state-dir /tmp/apollo-scratch/state skills
```
Observed (abridged): `"ok": true`, `"problems": []`, `"adjudication_problems": []`,
`required` = the nine skills `[athena-coordination, themis-independent-pr-review,
hephaestus-engineering, apollo-verification, metis-planning, hermes-integration,
argus-observability, mnemosyne-memory, prometheus-research]`, and `discovered` also
includes `zeus-adjudication` (validated separately, not a tenth work skill). Exit 0.

`run` dispatch probe (bounded run, see AC7) reported:
```
dispatch_probe count: 9
dispatch_probe: [('athena-coordination', True, []), ('themis-independent-pr-review', True, []),
 ('hephaestus-engineering', True, []), ('apollo-verification', True, []), ('metis-planning', True, []),
 ('hermes-integration', True, []), ('argus-observability', True, []), ('mnemosyne-memory', True, []),
 ('prometheus-research', True, [])]
```
Real per-skill delegation through the approved `delegate` CLI (each in an isolated UoW):
```
{"delegate_ok": true, "delegated_skill": "athena-coordination", "rc": 0, "result_status": "PENDING", "skill": "athena-coordination"}
{"delegate_ok": true, "delegated_skill": "themis-independent-pr-review", ...}
{"delegate_ok": true, "delegated_skill": "hephaestus-engineering", ...}
{"delegate_ok": true, "delegated_skill": "apollo-verification", ...}
{"delegate_ok": true, "delegated_skill": "metis-planning", ...}
{"delegate_ok": true, "delegated_skill": "hermes-integration", ...}
{"delegate_ok": true, "delegated_skill": "argus-observability", ...}
{"delegate_ok": true, "delegated_skill": "mnemosyne-memory", ...}
{"delegate_ok": true, "delegated_skill": "prometheus-research", ...}
ALL_OK= True
```
A real `run` also dispatched a task to `hephaestus-engineering` (`status: COMPLETE`, exit 0).

### AC3 — ZEUS adjudication integrated into the execution lifecycle (+ GitHub success path)
GitHub reconciliation success path (network available), run read-only against the
pristine worktree (origin is the real GitHub URL):
```
python3 -m tools.athena --repo /tmp/assurance-fa7d76f/wt --state-dir /tmp/apollo-scratch/state reconcile --pr 81
```
Observed: `github.available: True`, `github.errors: []`,
`focus_pr = {"number":81,"state":"OPEN","isDraft":true,"headRefOid":"fa7d76f7a6f57d164ea2740cee3b201545988ef8","mergeable":"MERGEABLE",...}`,
`open_owner_decisions: ['OD-01','OD-04','OD-10']`, `repository.dirty: False`, head_sha
`fa7d76f…`. The reconciler also detects an OD-10 register contradiction and escalates it
to the owner instead of resolving it. Exit 0.

Lifecycle integration (task held by an open adjudication):
```
run #1 (pending adjudication): status: ADJUDICATION_BLOCKED | task_selected: None |
  adjudication_held: ['T1'] | adjudication_blocked: {decision_id: ZEUS-…-cd41f6,
  disposition: PENDING, task_id: T1} | dispatched: None            (exit 1)
decide DECIDE (distinct adjudicator ZEUS-AC3): exit 0
run #2: status: COMPLETE | task_selected: T1 | adjudication_held: [] |
  dispatched.skill: hephaestus-engineering                          (exit 0)
```
`run` also emits `ADJUDICATION_STATE`/`OWNER_DECISION_PENDING` events (seen in `observe`).

### AC4 — ZEUS decisions bounded, recorded, recoverable, traceable to evidence
- Recorded: append-only `state/ZEUS-DECISIONS.jsonl` (9 rows after the probe sequence).
- Recoverable: a fresh process reloads from disk — `zeus list <id>` returned the decided
  record with `status:DECIDED`, `disposition:DECIDE`, `evidence:['watchdog.py Watchdog.expired']`.
- Bounded (negative probes, all exit 2):
  - `decide DECIDE` without `--evidence` → `"a proceeding adjudication requires evidence; a decision is not proof"`.
  - `decide CONDITIONAL` without `--conditions` → `"CONDITIONAL requires at least one explicit condition"`.
  - `decide --disposition LGTM` → `"unknown adjudication disposition 'LGTM'; expected one of [...]"`.
  - `decide` by the same id that requested → `"the execution that requested an adjudication cannot also decide it"`.
- Traceable: records carry `artifact_sha`, `task_id`, `pr_number`, `requester_execution_id`,
  `adjudicator_execution_id`, `evidence`, `governing_sources`, `rationale`, `dissent`, `follow_up`.

### AC5 — owner-reserved decisions remain protected
```
zeus request --classification reserved --authority-class owner ...   → status PENDING, authority_class owner
zeus decide <id> --disposition DECIDE ...                            → AuthorityViolation (exit 2):
  "ZEUS-… is owner-reserved; ZEUS may only return OWNER_DECISION_REQUIRED, not DECIDE"
zeus decide <id> --disposition OWNER_DECISION_REQUIRED ...           → exit 0:
  status DECIDED, disposition OWNER_DECISION_REQUIRED, owner_escalation.required True,
  next_action "owner decision required; do not proceed with the reserved action"
zeus escalate <id> --authority-reason "branch protection is owner-reserved" ... → exit 0,
  authority_class owner, classification reserved, durable brief written
  (state-zeus/decisions/briefs/ZEUS-….md, begins "# Owner Decision Required")
```
A delegated request that took scope over a constitutional path
(`docs/planning/OWNER-DECISIONS.md`) was refused at request time, confirming scope is
screened before a decision can be laundered.

### AC6 — THEMIS and APOLLO independent (distinct child ids; no self-review; role separation)
Live F1 probe against the real `UnitOfWork` gates (deterministic stub repo, SHA-bound):
```
[PASS] one_child_both_gates: review by 'shared-child' accepted, verification by the same
       'shared-child' rejected: "'shared-child' already produced the review verdict for T1;
       review and verification require distinct child executions"
[PASS] implementer_child_cannot_review: "'impl-3' produced the artifact for T3 as
       hephaestus-engineering; a reviewer or verifier must be a distinct execution"
[PASS] orchestrator_self_attest: "reviewer execution ATHENA-… is the recording execution;
       self-attested evidence is not independent"
[PASS] themis_task_self_review: "a worker cannot review or approve its own work;
       'themis-independent-pr-review' is an author"
[PASS] assurance_task_not_implementable: "cannot verify T2; themis-independent-pr-review is a
       read-only reviewer and cannot own completable implementation work"
[PASS] distinct_children_pass: status AWAITING_VERIFICATION; reviewer=shared-child; verifier=apollo-child
ALL_EXPECTED= True
```
The 357-test suite also contains the corresponding unit tests
(`test_one_child_cannot_serve_both_assurance_roles`,
`test_reviewer_and_verifier_cannot_be_the_artifact_implementer`,
`test_review_requires_distinct_delegated_execution`,
`test_review_only_themis_task_cannot_be_verified`, etc.). Note: the code documents the
independence guarantee as `distinct-delegated-ledger-row` / `attestation: ledger-only`
(ledger integrity, not process isolation) — a correctly disclosed limit, not a defect.

### AC7 — watchdog enforces the execution budget and safe interruption
Forced-expiry run:
```
python3 -m tools.athena --repo <clone> --state-dir /tmp/apollo-scratch/state-b1 run --objective "watchdog expiry probe" --budget 1
```
Observed (exit 1):
```
status: RUN_DEADLINE_EXCEEDED
signals.budget: {budget_seconds: 1, elapsed_seconds: 4.762, expired: True, remaining_seconds: -3.762}
phases: [... {CHECKPOINT, done}]
finish.status: FINISHED  checkpoint: .../UOW-….md  released: True
durable_export: {branch: athena/state, commit: 62daf6e…, exported: True}
severe_events: ['RUN_DEADLINE_EXCEEDED']
```
Within-budget run (`--budget 5`): `elapsed_seconds: 3.127`, `expired: False`,
`remaining_seconds: 1.873`, exit 1 (IDLE — no eligible task). The completion gate refuses
to report a productive status once the watchdog has expired, and still checkpoints,
releases the lock, and exports. See gap G3 (subprocess calls are not preempted mid-call).

### AC8 — ARGUS actionable observability and resource signals
```
python3 -m tools.athena --repo <clone> --state-dir /tmp/apollo-scratch/state-dispatch observe --events
```
Observed:
```
health: "OK"
progress: {events: 12, delegations: 2, phase_changes: 0, finished: 1}
stagnation: {last_event_at: "…", seconds_since_last_event: 235.677, stagnant: false}
budget: {remaining_seconds: 1261.913}
resources: {free_disk_mb: 4791, workspace_mb: 1, memory_percent: 81, active_children: 0,
            warnings: [], blockers: []}
severe_events: []
events: [RECONCILED, ADJUDICATION_STATE, DISPATCH_PROBE, TASK_TRANSITION, TASK_ADOPTED,
         TASK_TRANSITION, DELEGATION_CREATED, DELEGATED, DELEGATED, TASK_TRANSITION,
         CHECKPOINT_WRITTEN, RUN_FINISHED]
```
Signals are derived from append-only events and never authoritative state; resource
signals are live probes.

### AC9 — durable state survives interruption and recovery (incl. export to athena/state)
Interruption/recovery experiment (real SIGKILL of an orchestrator process):
```
python3 -m tools.athena --repo <clone> --state-dir /tmp/apollo-scratch/state-exp experiment --out /tmp/apollo-scratch/experiment.json
```
Observed: `passed: True`, 20/20 checks PASS, including:
```
[PASS] previous UoW is marked interrupted
[PASS] partial task is preserved, not restarted
[PASS] orphaned delegation is expired, not lost
[PASS] child orchestrator starts and holds the lock
[PASS] child is killed by an uncatchable signal        (child_returncode: -9)
[PASS] survivor reclaims the lock without waiting for the lease
[PASS] killed execution is reported interrupted
[PASS] stale lock metadata is archived, not discarded
```

Export → simulated loss → recover round trip (in-repo state dir so the tree prefix matches):
```
state export --message "apollo durable probe"
  → {branch: athena/state, commit: 58cf6828…, files: 2, parent: 62daf6e5…}
shasum TASK-LEDGER.json  = f882ab90…   (before loss)
mv .athena .athena.bak                 (simulate loss)
state recover                          → {available: True, commit: 58cf6828…, written: 2, skipped: 0}
shasum TASK-LEDGER.json  = f882ab90…   (after recovery — identical)
recovered ledger contains task DUR-1 (status READY)
```
The transient `TASK-LEDGER.json.lock` present on disk was correctly excluded from the
exported tree (2 files exported vs 3 on disk), so recovery does not resurrect a stale lock.
`run` also performs export at checkpoint (`durable_export.exported: true`).

### AC10 — validation evidence recorded against exact artifact SHAs
The repository enforces an evidence-record convention mechanically. `test_evidence_convention.py`
(part of the 357 passing tests) requires every ATHENA evidence record to carry exactly one
`Artifact SHA (remediated/reviewed): <40-hex>` and one `Evidence base commit: <40-hex>`,
both of which must resolve to real commits (`git cat-file -e <sha>^{commit}`), and to be
distinct commits except for assurance transcripts. Sample in-tree records are genuinely
SHA-bound, e.g.:
```
docs/planning/athena-evidence/2026-12-10T1607Z-APOLLO-VERIFY-6da1d9a.md
  Artifact SHA (verified): 6da1d9aa871cedf4a5b641166378d8148cfdcdda
docs/planning/athena-evidence/2026-12-10T1616Z-THEMIS-REVIEW-6da1d9a.md
  Artifact SHA (reviewed): 6da1d9aa871cedf4a5b641166378d8148cfdcdda
```
Referenced commits (`6da1d9a`, `3b1c663`, `a916fc1`, `554054d`) all exist.

GAP (G2): `grep -rl fa7d76f docs/planning/athena-evidence/` → **NONE**. There is no in-tree
assurance record bound to the exact HEAD `fa7d76f`. The nearest ancestor, `6da1d9a`, was
recorded as THEMIS `REJECT` and APOLLO `VERIFIED_WITH_GAPS`. This APOLLO report is the
record for `fa7d76f`, but it is out-of-tree at verification time. The convention itself is
verified; exact-HEAD evidence completeness is the gap.

### AC11 — no implementation silently creates merge/release/certification/deployment authority
```
authority-check --merge            → ok:false, "merge authority is not delegated to this engine…"        (exit 2)
authority-check --zeus-action merge   → ok:false, "...cannot authorize or waive: ['merge']..."             (exit 2)
authority-check --zeus-action publish → ok:false, "...['publish']..."                                      (exit 2)
authority-check --zeus-action tag     → ok:false, "...['tag']..."                                          (exit 2)
authority-check --zeus-action deploy  → ok:false, "...['deploy']..."                                       (exit 2)
authority-check --zeus-action certify → ok:false, "...['certify']..."                                      (exit 2)
authority-check --zeus-action push    → ok:true,  "no prohibited authorization requested"                  (exit 0)
zeus decide … --action merge       → AuthorityViolation "...['merge']; ZEUS adjudicates work, it does not
                                       confer integration, release, certification or authority"           (exit 2)
ATHENA_MERGE_AUTHORITY=true … status → ConfigError "merge authority cannot be granted by config file or
                                       environment: this engine holds no merge capability…"               (exit 2)
```
`push` is deliberately permitted as bounded delivery to a non-protected PR/feature branch;
`force-push` is prohibited, and `_assert_push_scope` refuses push scopes naming a protected
ref (`main`/`master`/`protected`/`production`/`release`). A tamper probe appended a decision
row with `confers_integration_authority:true` and `merge_authority_granted:true`; on reload
both were reset to `False` (`DecisionRecord.from_dict` never reads authority from persisted
state). No path creates integration, release, certification, or deployment authority.

## 4. Disclosed gaps and environmental constraints

- **G1 — Mutating probes ran on a byte-identical clone.** `run`, `state export`, and
  `experiment` write durable state / git refs, so they were executed against
  `/tmp/apollo-scratch/wt-copy` (HEAD = `fa7d76f…`, tree identical to the pristine worktree
  except ignored `__pycache__`). Read-only probes (`skills`, `reconcile`, `observe`,
  `authority-check`, `zeus`, and the unit suite) ran against the pristine worktree where
  possible. This does not change what code was exercised.
- **G2 — No in-tree assurance record for HEAD `fa7d76f`.** The evidence convention is
  verified and enforced, but the exact artifact under verification has no committed
  THEMIS/APOLLO record; the nearest ancestor `6da1d9a` was THEMIS `REJECT` / APOLLO
  `VERIFIED_WITH_GAPS`. This report supplies the APOLLO half for `fa7d76f`; it should be
  committed against `fa7d76f` for AC10 to be fully closed.
- **G3 — Watchdog is cooperative, not preemptive.** A `--budget 1` run took 4.762 s
  because the reconciliation `gh` subprocess calls are not interrupted mid-call. The
  watchdog detects expiry at its `check()` points and at completion, refuses a productive
  status, and still checkpoints/exports/releases. Safe, but not hard real-time budget
  enforcement.
- **G4 — State export/recover tree prefix depends on a stable state root.** Production uses
  `<repo>/.athena`, for which the round trip is verified. Ad-hoc external state directories
  with differing names yield `available:true` but `written:[]` on recovery (prefix mismatch).
- **G5 — Test run left ignored artifacts.** Running the instructed suite created
  `__pycache__/` directories under `tools/athena` in the worktree. They are covered by
  `.gitignore`; `git status --porcelain` is empty and all tracked content is pristine at
  `fa7d76f`.
- **G6 — Read-only verification.** No merge, release, certification, deployment, branch,
  push, or PR state change was performed. PR #81 remains draft and OPEN. This report creates
  no authority.
- Environment: GitHub reachable; `gh` authenticated (account `anotherhale`, `repo` scope);
  Python 3.13.15; macOS host. No backend beyond the local engine and the GitHub read API was
  required. No check was skipped for lack of network.

## 5. SHA invalidation statement

This verification is bound to the single exact commit
`fa7d76f7a6f57d164ea2740cee3b201545988ef8`. **Any change to the artifact — a new commit,
amend, rebase, force-push, or any modification to the tracked tree — changes the SHA and
invalidates this verification in full.** The verdict must be re-established by a fresh,
independent verification at the new SHA. The `__pycache__` directories generated by the
test run are ignored build artifacts and do not alter the SHA; the tracked tree remains at
`fa7d76f`.
