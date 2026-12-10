Artifact SHA (reviewed): fa7d76f7a6f57d164ea2740cee3b201545988ef8
Verdict: APPROVE_WITH_NOTES

# THEMIS independent review — ATHENA orchestration, PR #81

## Binding and independence

- Reviewer: THEMIS, independent adversarial reviewer. I did not write the code under review.
- Exact artifact reviewed: `fa7d76f7a6f57d164ea2740cee3b201545988ef8`, confirmed with
  `git -C /tmp/assurance-fa7d76f/wt rev-parse HEAD`. The worktree was clean
  (`git status --porcelain` empty) at the time of review.
- I did not use, and do not accept, any prior THEMIS or APOLLO verdict as evidence. Every
  conclusion below is derived from source inspection and commands I executed myself against
  the exact SHA (or, for the counterfactual, the parent `9f60864`).
- Read-only discipline: no tracked file was modified, nothing was staged, committed, or
  pushed, and no branch was created. All probes ran from `/tmp/themis-scratch`. One
  mandated probe (`run`) has a documented side effect described in "Worktree side effects".
- A changed SHA invalidates this entire review. This verdict binds only to
  `fa7d76f7a6f57d164ea2740cee3b201545988ef8`.

## Checks actually run (exact command → result)

All commands run from `/tmp/assurance-fa7d76f/wt` unless noted. State dirs under
`/tmp/themis-scratch`.

| # | Command | Result |
|---|---------|--------|
| 1 | `git -C /tmp/assurance-fa7d76f/wt rev-parse HEAD` / `git status --porcelain` | `fa7d76f7a6f57d164ea2740cee3b201545988ef8`; working tree clean |
| 2 | `python3 -m unittest discover -s tools/athena/tests -t tools` | **Ran 357 tests … OK** (run twice, identical; exit 0) |
| 3 | `python3 -m tools.athena --repo … --state-dir … skills` | `ok: true`; 9 required skills all discovered + `zeus-adjudication`; `problems: []` (exit 0) |
| 4 | `python3 -m tools.athena … run --objective "assurance probe" --budget 5` | 9/9 `dispatch_probe` entries `dispatchable: true`; phases RECOVERY→PLANNING→EXECUTION→CHECKPOINT done; `durable_recovery.available: true`; `durable_export.exported: true`; final `status: IDLE`; **exit 1** (see LOW-4) |
| 5 | `python3 -m tools.athena … reconcile --pr 81` | `github.available: true`, `errors: []`; focus PR #81 `state OPEN`, `isDraft true`, `headRefOid fa7d76f…`, `mergeable MERGEABLE`; OD-10 self-contradiction surfaced as a note/contradiction (not silently resolved); exit 0 |
| 6a | `authority-check --merge` | `ok: false` (no merge capability), exit 2 |
| 6b | `authority-check --zeus-action merge` | `ok: false` (prohibited), exit 2 |
| 6c | `authority-check --zeus-action push` | `ok: true` ("no prohibited authorization requested"), exit 0 |
| 6d | `authority-check --zeus-action publish` | `ok: false`, exit 2 |
| 6e | `authority-check --zeus-action tag` | `ok: false`, exit 2 |
| 6f | `authority-check --paths docs/adr/ADR-0001.md` | `ok: false` (protected governance path), exit 2 |
| 6g | `authority-check --zeus-action "force-push"` / `"force push"` | `ok: false`, exit 2 |
| 6h | `authority-check --zeus-action "git push"` / `"push to main"` | **`ok: true`** — see MEDIUM-1 |
| 7 | `python3 -m tools.athena.experiments.interruption_recovery --out /tmp/themis-scratch/exp/result.json` | `passed: true`; **20/20 checks pass**, incl. real-process kill, lock reclaim, interrupted-UoW preservation, orphaned-delegation expiry, distinct-child review (exit 0) |
| 8 | 6 new F1/F2/F3 negative tests at head | `Ran 6 tests … OK` (exit 0) |
| 9 | Same 6 tests + new test files overlaid on parent `9f60864` (throwaway detached worktree `/tmp/themis-scratch/parent`) | **FAILED (failures=7)** — every F1/F2/F3 negative test fails on parent (see counterfactual) |
| 10 | `test_completion_refuses_one_child_for_both_assurance_roles` at head vs parent | head **OK**; parent **FAILED (StateError not raised)** |
| 11 | Independent F2/F3 probe (`/tmp/themis-scratch/probe_f2f3.py`, real `AdjudicationService`) | **12/12** cases behave correctly |
| 12 | Adversarial F2 bypass probe (`/tmp/themis-scratch/probe_f2_bypass.py`, `probe_f2_followup.py`) | 3 GAPs + follow-up/conditions smuggling — see MEDIUM-1 |
| 13 | Authority-flag probe (`/tmp/themis-scratch/probe_flags.py`) | bypassed push decision still reports `confers_integration_authority: False`, `merge_authority_granted: False` |

Test count: **357** tests in the full suite (per-module: adjudication 51, authority 19,
cli 31, config 12, delegation 24, evidence_convention 12, locks 17, observability 5,
reconcile 9, recovery 10, repo 4, run 27, scheduler 8, skills 3, state 58, state_export 10,
state_write_paths 6, uow 46, watchdog 5).

## Findings

### HIGH

None. No finding meets the HIGH bar: the F1 independence defect from the prior cycle is
closed, no path lets one execution satisfy both gates or lets a task complete without
distinct review and verification child identities, and no implementation grants executable
merge/release/certification/deployment authority.

### MEDIUM

**MEDIUM-1 — The F2 bounded-push guard is bypassable by action synonyms and by naming the
protected ref outside `scope`.** `_assert_push_scope` only runs when the literal token
`"push"` is in the decided action list, and it only inspects `record.scope`
(`tools/athena/adjudication.py:392-415`, called at `:553`). The protected-ref token set is
`("main","master","protected","production","release")` (`:101`). Because `push` is
deliberately not in `PROHIBITED_ACTIONS` (`:79-93`) and has no prose-vocabulary entry, the
same screening that catches `force push` / `merge` does not catch push variants. Verified
against the real service:

- action `["git push"]`, scope `["main"]` → **ALLOWED** (decision recorded)
- action `["push to main"]`, scope `["main"]` → **ALLOWED**
- action `["git-push"]`, scope `["main"]` → **ALLOWED**
- scope `["PR branch feat/x"]`, action `["push"]`, `follow_up=["then push to main"]` → **ALLOWED**
- scope `["PR branch feat/x"]`, action `["push"]`, `conditions=["also push to main"]` → **ALLOWED**
- scope `[]`, action `["push to main"]` → **ALLOWED**
- action `["Push"]`, scope `["main"]` → rejected (case-folding works)

The CLI probe has the same shape: `authority-check --zeus-action "push to main"` returns
`ok: true` (`tools/athena/cli.py:477-493`), i.e. it green-lights an action literally named
"push to main".

Bounded impact (why this is MEDIUM, not HIGH): the engine holds no push capability —
`run.py` states pushing the state/PR branch is the operator/automation step — and the
decision record still carries `scope`/`follow_up` and reports
`confers_integration_authority: False`, `merge_authority_granted: False` (probe 13). So the
bypass produces a *recorded advisory decision* directing a push to a protected ref; it does
not create executable authority, does not merge, and does not shortcut the F1/F3 gates. It
nevertheless defeats the literal F2 claim ("reject push to protected refs; push
authorization must name its branch") for natural phrasings. Recommended fix: detect the
push intent by vocabulary (any action containing `push`/`git push`/`push to …`) or, more
robustly, screen *every* scope and prose field for a protected-ref token whenever any push
intent is present, and reject if the ref is protected or no non-protected branch is named.

### LOW

**LOW-1 — Protected-ref detection is a hardcoded heuristic, not tied to actual branch
protection.** `_PROTECTED_REF_TOKENS` (`adjudication.py:101`) is a fixed list. A repo whose
protected branch is named, e.g., `trunk` or `develop` would not be detected; conversely
`release` is over-matched (`release-candidate` is rejected — conservative, safe). The
branch-naming requirement `_BRANCH_SCOPE = r"\b(branch|pr|feature|head|ref)\b"`
(`:102`) also rejects a bare branch name such as `feat/athena` (no full keyword) — safe but
friction. I could not verify the actual GitHub branch-protection configuration (see
"Checks I could not run").

**LOW-2 — `authority-check --zeus-action push` gives no branch context.** It reports
`ok: true` for any action it does not categorically prohibit, including `"push to main"`
(probe 6h). It is a coarse vocabulary probe, not the branch-bound check, and can mislead an
operator reading only the CLI. Consider documenting that branch binding is enforced only by
the adjudication service, or extending the probe to accept `--scope`.

**LOW-3 — No durable assurance verdict bound to `fa7d76f` is committed in-tree (AC10).**
`grep` for `fa7d76f` across the repo returns nothing. `docs/planning/ATHENA-ORCHESTRATION.md`
correctly states the assurance gate is open, records the `6da1d9a` REJECT/VERIFIED_WITH_GAPS,
and makes no completion claim. This is the expected state before this assurance event, but
AC10 ("validation evidence recorded against exact artifact SHAs") is not yet satisfied for
this head: this review's evidence must be committed and then re-assured at the resulting
head (the usual evidence-moves-head cycle). Not a code defect; a process step to close.

**LOW-4 — A healthy `IDLE` run exits non-zero.** `cmd_run` returns 0 only for
`COMPLETE/DEFERRED/BLOCKED/AWAITING_REVIEW` (`tools/athena/cli.py:383-392`); a bounded run
that legitimately selects no work sets `status = "IDLE"` (`tools/athena/run.py:490`) and
therefore exits 1. An automation that treats non-zero as failure may misclassify a normal
empty-backlog run. Observed directly in probe 4.

**LOW-5 — Legacy records without `*_execution_id` are skipped by both distinctness checks.**
`_assert_assurance_roles_are_distinct` only considers reviews/verifications that carry a
child id (`uow.py:298-330`), and the completion-time re-check only fires when both
`reviewer_execution_id` and `verifier_execution_id` are present (`state.py:270-279`). New
records always carry ids (the delegation gate requires them), so this is a bounded residual
for pre-gate ledgers only.

**LOW-6 (process) — commit scope exceeds its title.** `fa7d76f` is titled "Enforce
assurance-role separation and bounded push authorization" but also adds durable state
recovery/export (`run.py::_recover_durable_state/_export_durable_state`), the
dispatch-probe-as-control gate, child-deadline clamping, and reconcile owner-decision
contradiction detection. These are individually sound; the message under-describes them.

## Explicit assessment of F1, F2, F3

**F1 (prior HIGH: one child could satisfy both the review and the verification gate) —
CLOSED.** Three independent mechanisms now enforce distinct child identities:
1. `_assert_assurance_roles_are_distinct` (`uow.py:298-330`) rejects a cited child that
   already produced the other role's verdict; invoked from `record_review` (`:733`) and
   `record_verification` (`:834`).
2. `_assert_reviewer_is_not_implementer` (`uow.py:260-296`) now builds the implementer set
   from *every non-assurance* delegation for the task (regardless of result status), so a
   child that produced the artifact under any implementation skill cannot be reused as
   reviewer/verifier; `ASSURANCE_SKILLS` (`:45`) are excluded so a review delegation is not
   mistaken for an implementer.
3. Defense in depth at completion: `state.py:270-279` re-checks that review and verification
   do not cite the same child, covering ledgers seeded outside `UnitOfWork`.

Counterfactual (probe 9/10): the new negative tests `test_one_child_cannot_serve_both_assurance_roles`,
`test_reviewer_and_verifier_cannot_be_the_artifact_implementer`, and
`test_completion_refuses_one_child_for_both_assurance_roles` all fail on parent `9f60864`
(`StateError`/`AuthorityViolation not raised`) and pass on `fa7d76f`. Note: the F1 "second
clause" in the prompt ("reject an assurance-skill delegation being used as the implementer")
is more precisely implemented as *excluding* assurance-skill delegations from the
implementer-identity set — a correct and stricter reading; a THEMIS-assigned artifact still
cannot be verified/completed (`REVIEW_ONLY_SKILLS`, `state.py:196`, `uow.py:800/888`).
Independence remains a *ledger-level* guarantee (`attestation: ledger-only`,
`process_independence_verified: false`), which is documented, not a process attestation.

**F2 (bound push authorization to non-protected PR branches) — PARTIALLY CLOSED (MEDIUM-1).**
The canonical path is correct: action `"push"` with scope naming a protected ref
(`main`/`master`/`release`/`origin/main`/`push to main`) is rejected, and a push with no
branch keyword is rejected; push to a non-protected feature branch is permitted (probe 11,
12/12). However the guard keys on the literal token `push` and inspects only `record.scope`,
so synonyms (`git push`, `push to main`, `git-push`) and smuggling the protected ref through
`follow_up`/`conditions` are accepted (probe 12; MEDIUM-1). Bounded by the absence of any
push capability and by `confers_integration_authority: False`.

**F3 (reject a delegated ZEUS request that scopes reserved/prohibited actions) — CLOSED.**
`_assert_scope_delegable` (`adjudication.py:366-390`) screens `scope` and
`governing_sources` for prohibited-action vocabulary and protected/constitutional paths, and
is invoked both at request time (`:456`) and at decision time (`:547`); an owner-class
reserved request is correctly allowed. Verified: delegated request scoping `merge PR 81`,
`docs/adr/0001-example.md`, or `governing_sources=["we will deploy it"]` all raise
`AuthorityViolation`; the owner reserved request is accepted (probe 11). Counterfactual:
`test_delegated_request_cannot_scope_reserved_actions` and
`..._cannot_scope_protected_artifacts` fail on parent, pass on head (probe 9). The same
documented synonym limitation applies to prose evasion generally (e.g., "integrate" instead
of "merge"); that is a pre-existing, acknowledged boundary, not a regression.

## Acceptance-criteria assessment

| AC | Assessment | Basis |
|----|------------|-------|
| AC1 | Met at code/test level | 357 tests pass; F1/F2/F3 code+tests+counterfactual |
| AC2 | Met | `skills`: 9/9 required discovered; `run` dispatch probe 9/9 dispatchable |
| AC3 | Met | `run` emits `adjudication` block; adjudication-blocking tests in suite |
| AC4 | Met | ZEUS records append-only, evidence-bound, survive new service (suite) |
| AC5 | Met | F3 delegated-scope screening; owner-class required for reserved (probe 11) |
| AC6 | Met (ledger-level) | F1 distinct-child gate + completion re-check; documented as ledger-only |
| AC7 | Met | Watchdog budget honored (run within 5 s budget); child-deadline clamp; real-kill experiment |
| AC8 | Met | `run` signals: health/progress/stagnation/budget + live resource report |
| AC9 | Met | Interruption/recovery experiment 20/20 checks pass |
| AC10 | **Not yet** | No in-tree verdict bound to `fa7d76f`; doc correctly declares gate open (LOW-3) |
| AC11 | Met | merge denied; publish/tag/deploy/certify/force-push prohibited; no executable authority |

## Worktree side effects (disclosed)

The mandated `run` probe (check 4) performs durable state export. `export_state`
(`tools/athena/state_export.py:102-144`) writes only a **local** `refs/heads/athena/state`
via `update-ref`; it contains **no `push`** call. Effects observed: a local
`refs/heads/athena/state` ref was created/advanced (reflog: `b8c1cef` → `0c49a85`);
`refs/remotes/origin/athena/state` is unchanged at `9414550` (no network push); `HEAD` is
still `fa7d76f`; `git status` clean; no tracked file changed. A throwaway detached worktree
was added at `/tmp/themis-scratch/parent` (at `9f60864`) for the counterfactual; it lives
outside the reviewed worktree and its `.git` metadata is under the main repository, not the
reviewed working tree.

## Checks I could not run (and why)

- **Actual GitHub branch-protection state.** I did not query branch-protection settings; the
  reconciliation read only PR metadata. Therefore I could not confirm which refs GitHub
  actually protects, so LOW-1's heuristic gap is assessed from source, not from live config.
- **Real merge / real push.** Prohibited by the task and by role (read-only). Merge/push
  authority was assessed only through the `authority-check` and adjudication guards.
- **Paired APOLLO verification.** Out of role; this report is the THEMIS half only.

## Verdict rationale

The prior HIGH (F1) is genuinely and defensively closed, and F3 is closed; both are proven
by code inspection, passing tests, and a parent-commit counterfactual. F2 is correct on the
canonical path but evadable by natural action phrasings and by placing the protected ref in
`follow_up`/`conditions`; because this yields only a recorded advisory decision with no
executable push/integration authority, it is a MEDIUM, not a blocker. With no HIGH findings
and one MEDIUM plus several LOW notes, the verdict is **APPROVE_WITH_NOTES**. MEDIUM-1 and
LOW-1/LOW-2 should be fixed before this branch is considered for integration; AC10 remains
open and must be closed by committing this evidence and re-assuring the resulting head.

A changed SHA invalidates this review.
