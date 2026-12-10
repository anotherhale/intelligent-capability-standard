ATHENA ASSURANCE RECORD — THEMIS REVIEW + APOLLO VERIFICATION AT fa7d76f
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft, OPEN), branch feat/athena-persistent-orchestration
Subject: ATH-AC-138 (PR #81 artifact: F1 assurance-role separation, F2 bounded push authorization, F3 delegated-ZEUS scope screening) and ATH-AC-136 sub-criterion B (live negative probe of the implementer gate)
Author: ATHENA (orchestrator). This record reports orchestration actions and cites child verdicts; it is not a review and not a verification.
Authority: no merge, release, certification, deployment or integration authority is created or implied. OD-10 remains OPEN — NOT ADOPTED.

Artifact SHA (remediated/reviewed): fa7d76f7a6f57d164ea2740cee3b201545988ef8
Evidence base commit: fa7d76f7a6f57d164ea2740cee3b201545988ef8
THEMIS report: docs/planning/athena-evidence/2026-12-10T1732Z-THEMIS-REVIEW-fa7d76f.md
APOLLO report: docs/planning/athena-evidence/2026-12-10T1732Z-APOLLO-VERIFY-fa7d76f.md

## 1. Dispatch (approved orchestration path)

Both assurance children were started as delegated Agent Canvas conversations against the
local backend and recorded through `athena delegate` with distinct child execution ids, the
assurance skill, the exact artifact SHA as scope, deliverables, acceptance criterion and a
deadline inside the parent UoW.

| Skill | Child execution id | Workspace | Started | Finished |
|---|---|---|---|---|
| `themis-independent-pr-review` | `5f56d326-fe5c-443c-9da0-9cde6b75f3bb` | `/tmp/assurance-fa7d76f/ws-themis` | 17:03:29Z | 17:11:44Z |
| `apollo-verification` | `79e11d81-2c42-40ff-8011-41651301ade7` | `/tmp/assurance-fa7d76f/ws-apollo` | 17:03:29Z | 17:14:55Z |

Provenance note: both children were dispatched in UoW `ATHENA-ICS-20261210T1707Z-60b07f`
under task `ATH-AC-135` (an assurance-skill-assigned task). They reviewed the PR #81
implementation, which the ledger models as `ATH-AC-138`. The delegation rows were therefore
re-bound to `ATH-AC-138` under UoW `ATHENA-ICS-20261210T1732Z-ea60cd` with objectives that
state the original dispatch time, task and parent execution. The child execution ids are
unchanged and were not re-run.

Both children worked from an independent clone/worktree of the exact SHA
(`git rev-parse HEAD` = `fa7d76f7a6f57d164ea2740cee3b201545988ef8`). Neither modified,
staged, committed or pushed tracked content in the reviewed worktree.

## 2. Verdicts (as returned by the children)

| Child | Verdict | Scope |
|---|---|---|
| THEMIS | `APPROVE_WITH_NOTES` (0 HIGH, 1 MEDIUM, 6 LOW) | AC1–AC11, F1/F2/F3 remediation, authority boundary, evidence-table honesty, durable state, recovery |
| APOLLO | `VERIFIED_WITH_GAPS` (10 PASS, 0 FAIL, 1 GAP) | Criterion-by-criterion verification AC1–AC11 with reproduced commands |

Neither verdict authorizes integration. Both bind to `fa7d76f` only; any change to the
artifact invalidates them.

THEMIS explicitly closed F1 (one child could satisfy both the review and the verification
gate) and F3 (delegated ZEUS request scoping reserved actions), each with a passing head test
and a failing parent-commit counterfactual. F2 was assessed as PARTIALLY CLOSED.

## 3. Findings carried forward (not remediated in this record)

- **MEDIUM-1 (THEMIS, F2):** `_assert_push_scope` keys on the literal token `push` and
  inspects only `record.scope`, so `git push`, `push to main`, `git-push`, and a protected
  ref placed in `follow_up`/`conditions` are accepted by the adjudication service; the CLI
  probe `authority-check --zeus-action "push to main"` also returns `ok: true`. Impact is
  bounded: the engine holds no push capability and the record still reports
  `confers_integration_authority: False`. Tracked as a remediation task.
- **LOW-1/LOW-2 (THEMIS):** protected-ref detection is a hardcoded token list not tied to
  live branch protection; `authority-check` is a coarse vocabulary probe with no branch
  context. Tracked with MEDIUM-1.
- **LOW-3 (THEMIS) / GAP G2 (APOLLO):** AC10 for `fa7d76f` was open at assurance time because
  no in-tree record named that SHA. This record closes that specific gap for `fa7d76f`.
- **LOW-4 (THEMIS):** a healthy `IDLE` run exits non-zero. Tracked as a bounded defect.
- **LOW-5 (THEMIS):** legacy records without `*_execution_id` are skipped by the distinctness
  checks. Documented residual, pre-gate ledgers only.
- **G3 (APOLLO):** the watchdog is cooperative, not preemptive; `gh` subprocess calls are not
  interrupted mid-call.
- **G4 (APOLLO):** state export/recover tree prefix depends on a stable state root.

## 4. Evidence reproduced independently by the children

- `python3 -m unittest discover -s tools/athena/tests -t tools` → `Ran 357 tests ... OK`
  (THEMIS ran it twice; APOLLO ran it with `PYTHONDONTWRITEBYTECODE=1`).
- `skills` → `ok: true`, nine required skills discovered, `problems: []`.
- `run --budget 5` → dispatch probe 9/9 dispatchable; RECOVERY→PLANNING→EXECUTION→CHECKPOINT.
- `reconcile --pr 81` → `github.available: true`, `headRefOid fa7d76f…`, OD-10 register
  contradiction surfaced to the owner rather than silently resolved.
- `experiment` → interruption/recovery 20/20 checks pass, including a real `SIGKILL`
  (`returncode -9`) and lock reclaim.
- `state export` → simulated loss → `state recover` → byte-identical `TASK-LEDGER.json`.
- `authority-check --merge|--zeus-action merge|publish|tag|deploy|certify` → `ok: false`,
  exit 2. Tampered `confers_integration_authority`/`merge_authority_granted` flags reset to
  `False` on reload.

## 5. Live negative probe — ATH-AC-136 sub-criterion B (assurance skill cannot satisfy the implementer gate)

Run by ATHENA through the CLI in UoW `ATHENA-ICS-20261210T1732Z-ea60cd` at HEAD `fa7d76f`.
Each attempt is expected to be refused; all three were refused with exit 2.

```
### B1 complete a THEMIS-authored task (expect refusal)
{"detail": "cannot complete ATH-AC-135; themis-independent-pr-review is a read-only reviewer
 and cannot own completable implementation work", "error": "StateError", "ok": false}
exit=2

### B2 verify a THEMIS-authored task (expect refusal)
{"detail": "cannot verify ATH-AC-135; themis-independent-pr-review is a read-only reviewer
 and cannot own completable implementation work", "error": "StateError", "ok": false}
exit=2

### B3 THEMIS reviews its own authored task (expect refusal)
{"detail": "a worker cannot review or approve its own work; 'themis-independent-pr-review'
 is an author", "error": "AuthorityViolation", "ok": false}
exit=2
```

A fourth negative probe, run earlier in the same UoW, shows an assurance-skill delegation
cannot be created for a task with no started artifact:

```
{"detail": "themis-independent-pr-review is an assurance skill; task ATH-AC-138 has not
 started, so there is no artifact to review or verify", "error": "DelegationError"}
```

Positive control (same UoW): distinct children did satisfy the gates. `review` by
`5f56d326-…` (THEMIS) and `verify` by `79e11d81-…` (APOLLO) were both accepted for
`ATH-AC-138` at `fa7d76f`, and the same child was never cited for both roles.

## 6. State of the assurance gate

- Review and verification are recorded in the durable ledger against `fa7d76f` with the
  distinct child execution ids above.
- The engine's `VERIFY_PASS_VERDICTS` does not include `VERIFIED_WITH_GAPS` (ATH-AC-101), so
  `ATH-AC-138` is `IN_PROGRESS` with next action "address verification findings:
  VERIFIED_WITH_GAPS". It is not COMPLETE, and it is not claimed to be.
- Committing this record moves the branch head to a new commit. That new commit is not
  reviewed or verified. AC10 is closed for `fa7d76f`; the head that contains this record
  requires a fresh assurance cycle, and no completion claim is made for it.

## 7. Authority statement

This record reports orchestration actions and cites independent verdicts. It creates no
merge, release, certification, deployment or integration authority. Successful execution is
not authorization. THEMIS and APOLLO verdicts are theirs alone and were transcribed
unmodified; ATHENA did not edit either report.
