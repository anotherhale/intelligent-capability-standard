# THEMIS Verdict — PR #81 @ 5b7afb4162870e34f633b11dba09dfade2853b6a

**Reviewer:** THEMIS (independent adversarial review)
**Repository:** anotherhale/intelligent-capability-standard
**Branch:** `feat/athena-persistent-orchestration` (detached HEAD)
**Reviewed SHA:** `5b7afb4162870e34f633b11dba09dfade2853b6a`
**Commit under review:** "Close THEMIS B4: protected paths cannot be weakened; drop dead authority code"
**Date:** 2026-12-08 (UTC)
**Mode:** read-only. I did not commit, push, merge, or modify any tracked file in the repository.

---

## 1. Setup confirmation

```
$ git clone https://github.com/anotherhale/intelligent-capability-standard.git repo
$ cd repo
$ git fetch origin feat/athena-persistent-orchestration
$ git checkout 5b7afb4162870e34f633b11dba09dfade2853b6a
$ git rev-parse HEAD
5b7afb4162870e34f633b11dba09dfade2853b6a
```

`git status --porcelain=v1` is empty. The only files created by this review inside the clone are
git-ignored `__pycache__/` and `.ruff_cache/` directories (removed after the review); no tracked file
was touched.

The earlier verdict file named `THEMIS-VERDICT-8fd707b.md` is **not present** in this SHA (searched
with `find` and repo-wide `grep` for `8fd707b`; no match). I therefore worked from the finding
descriptions supplied in the task, the base→head diff (`git diff 8fd707b 5b7afb4`), and the prior
evidence documents under `docs/planning/athena-evidence/`.

Environment: Python 3.13.15, ruff 0.17.6.

---

## 2. Required checks (commands and real output)

### 2.1 Full suite

```
$ python3 -m unittest discover -s tools/athena/tests -t tools
..........................................................................................................................................................................
----------------------------------------------------------------------
Ran 170 tests in 1.205s

OK
```

No `@skip`/`expectedFailure` markers exist in `tools/athena/tests`.

### 2.2 Lint

```
$ ruff --version
ruff 0.17.6
$ ruff check --select F tools/athena
All checks passed!
```

(exit 0)

### 2.3 Whitespace

```
$ git diff --check 8fd707b 5b7afb4
(no output, exit 0)
$ git diff --check
(no output, exit 0)
```

### 2.4 B6 — trailing blank line in `test_run.py`

```
last 40 bytes: b'vent in self.store.history()]\n        )\n'
ends with double newline: False
```

**B6: CLOSED.**

---

## 3. Finding-by-finding determination

| Finding | Status | Basis |
|---|---|---|
| **B1** — independence bypass via caller-declared `--author` | **OPEN (narrow `--author` vector CLOSED)** | The literal forged-`--author` and mirror reproductions are rejected, but the author is still caller-selectable through `assigned_skill`; a full self-verification-to-`COMPLETE` still succeeds. See N1. |
| **B2** — `task add` upsert reset status / erased reviews & verifications | **CLOSED** (for the named fields) | Status, `artifact_sha`, `reviews`, `verifications` survive a live re-add. Residual field loss remains; see N2. |
| **B4** — config could weaken `protected_paths`; dead authority code | **CLOSED** | Weakened config refused; extension accepted; `load_authority_config` and `_ENGINE_GRANTABLE_SCOPES` absent. |
| **B5** — observe budget, `SEVERE_EVENTS`, `dispatch_probe` | **CLOSED** | Budget populated from `CURRENT.json`; `RUN_ABORTED` present and `ERROR` absent; probe enumerates `config.required_skills`. |
| **B6** — trailing blank line in `test_run.py` | **CLOSED** | File ends in a single `\n`; `git diff --check` clean. |

### B1 — detailed evidence

**Direct forged `--author` (the exact required reproduction) is rejected.**

Setup: task `T-APOLLO` genuinely assigned to `apollo-verification`, moved `READY → IN_PROGRESS`.

```
$ python3 -m athena --repo <tmp>/repo --state-dir <tmp>/state \
    review --task-id T-APOLLO --sha aaaa... --reviewed-sha aaaa... \
    --skill themis-independent-pr-review --author hephaestus-engineering \
    --verdict PASS --evidence forged
{
  "detail": "declared artifact author 'hephaestus-engineering' does not match the task's assigned skill 'apollo-verification'; the author is not caller-selectable",
  "error": "StateError",
  "ok": false
}
```

Post-state (read from `state/TASK-LEDGER.json`):

```
{"status": "IN_PROGRESS", "artifact_sha": null, "reviews": []}
```

Subsequent `verify --skill apollo-verification` → `StateError: apollo-verification cannot verify its own artifact`,
and `complete` → `StateError: cannot complete T-APOLLO from IN_PROGRESS`. The forged review was not
persisted.

**Mirror case is rejected.**

- THEMIS-assigned task + forged `--author hephaestus-engineering`:
  `StateError: declared artifact author 'hephaestus-engineering' does not match the task's assigned skill 'themis-independent-pr-review'`.
- THEMIS-assigned task + reviewer THEMIS with no `--author`:
  `AuthorityViolation: a worker cannot review or approve its own work; 'themis-independent-pr-review' is an author`.

**However, the author is still caller-selectable through `assigned_skill`, so the security property is not closed.**
See N1 for an end-to-end reproduction that reaches `COMPLETE` with the original assignee acting as
verifier.

### B2 — detailed evidence

Before re-add (task advanced to `AWAITING_VERIFICATION` with review and verification):

```
status=AWAITING_VERIFICATION artifact_sha=9999... reviews=1 verifications=1 evidence=['r','v']
```

After `task add` for the same id (description edited):

```
status=AWAITING_VERIFICATION artifact_sha=9999... reviews=1 verifications=1 evidence=[] next_action=None
```

The named B2 fields survive. But `evidence` and `next_action` are still discarded (N2).

### B4 — detailed evidence

Weakened config (`.athena/config.json` = `{"protected_paths": []}`):

```
$ python3 -m athena --repo <tmp>/weakened --state-dir <tmp>/s1 skills
{
  "detail": "config may not weaken protected_paths; missing governance defaults: ['.agents/skills/', '.github/', 'CODEOWNERS', ... '.athena/authority.json']",
  "error": "ConfigError",
  "ok": false
}
exit=2
```

Extension (all 14 defaults + `custom/`):

```
loaded ok
defaults all present: True
custom/ present: True
count: 15 defaults: 14
```

Dead-code references:

```
$ grep -rn "load_authority_config\|_ENGINE_GRANTABLE_SCOPES" tools/athena --include=*.py
grep exit=1   # no matches
```

`.athena/authority.json` is now inert (not read); a `{"merge_authority": true}` file does not grant
merge:

```
$ python3 -m athena ... authority-check --merge
{"ok": false, "violation": "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED"}
```

### B5 — detailed evidence

Standalone `observe` with `state/state/CURRENT.json` (deadline = now + 1234 s):

```
$ python3 -m athena --repo <tmp>/repo --state-dir <tmp>/state observe
{
  "budget": { "remaining_seconds": 1233.965 },
  ...
}
```

Severe-event set:

```
SEVERE_EVENTS = ['DELEGATION_FAILED', 'RESOURCE_BLOCKED', 'RUN_ABORTED', 'RUN_DEADLINE_EXCEEDED', 'UOW_BLOCKED']
RUN_ABORTED present: True
ERROR present: False
```

`dispatch_probe` with `config.required_skills = ["themis-independent-pr-review", "apollo-verification"]`:

```
config.required_skills = ['themis-independent-pr-review', 'apollo-verification']
probe skills = ['themis-independent-pr-review', 'apollo-verification']
probe count = 2
```

Default config probe count is 9. The probe follows config, not the module constant.

---

## 4. New / residual findings (ranked)

### N1 — BLOCKING (pre-existing, not introduced by this remediation): independence is still bypassable by mutating `assigned_skill`

`state.authoritative_author()` makes the *declared* author equal to `task.assigned_skill`, but
`assigned_skill` is caller-writable on a live task and is never validated against the Pantheon roster.
The remediation therefore relocates the B1 forge from `review --author` to `task transition --skill`
(or `task add --skill`). The same actor can still satisfy the independence gate for itself.

Reproduction A — APOLLO-assigned task relabeled, then verified by APOLLO, reaching `COMPLETE`:

```
task add T --skill apollo-verification --ready
task transition T --status IN_PROGRESS
task transition T --status IN_PROGRESS --skill hephaestus-engineering   # relabel author
review  T --skill themis-independent-pr-review --verdict PASS           # accepted
verify  T --skill apollo-verification --verdict PASS                    # original assignee verifies
complete T                                                              # exit 0
FINAL COMPLETE assigned=hephaestus-engineering author=hephaestus-engineering verifier=apollo-verification
```

Reproduction B — same result via the upsert path:

```
task add U --skill apollo-verification --ready
task transition U --status IN_PROGRESS
task add U --skill hephaestus-engineering --ready   # relabel via upsert
review/verify/complete                             # exit 0
FINAL COMPLETE assigned=hephaestus-engineering author=hephaestus-engineering verifier=apollo-verification
```

Reproduction C — mirror: a THEMIS-authored task relabeled to `hephaestus-engineering` is then
reviewed by THEMIS and completed:

```
FINAL COMPLETE assigned=hephaestus-engineering reviewer=themis-independent-pr-review author_recorded=hephaestus-engineering
```

Reproduction D — `assigned_skill` is not validated against `required_skills` at all; an arbitrary
name satisfies the gate:

```
task add F --skill not-a-real-skill --ready
review/verify/complete
task add ok: True assigned: not-a-real-skill
complete ok: True status: COMPLETE
```

This is the same class as prior advisory F9 ("`task transition --skill` can relabel `assigned_skill`
before completion") and the residual risk noted in earlier evidence, so the remediation did **not**
introduce it. But b27f9c2 claims to "make the artifact author non-caller-selectable", which is
demonstrably false: the author remains caller-selectable via `assigned_skill`, and the independence
gate remains metadata-only.

Suggested closure (one of):
- Record an immutable `author_skill` when work first starts (transition to `IN_PROGRESS`/`DELEGATED`)
  and derive independence from it; refuse later changes without attributable owner authorization.
- Refuse `--skill` on a task that has left `READY`/`DISCOVERED` (or require owner authorization).
- Validate `assigned_skill` against `config.required_skills` and bind review/verification to the
  delegation's recorded skill rather than a mutable task field.

### N2 — LOW (residual of B2): live re-add still discards append-only `evidence` and `next_action`

`TaskLedger.upsert` preserves status, `artifact_sha`, `artifact_author_skill`, `reviews`,
`verifications`, `completed_criteria`, `attempts`, `last_execution_id`, and `blocker`, but not
`evidence` or `next_action`. The inline comment says it keeps "append-only evidence", which is
inaccurate for the `evidence` list.

Observed: `evidence=['r','v']` → `evidence=[]` and `next_action='record completion with evidence'` →
`next_action=None` after a re-add. This is audit-trail loss, not a completion bypass. It predates the
remediation; the fix simply did not include this field.

### N3 — LOW (coverage): the new `Iterable` path of `assert_independent_review` has no test

The signature changed from `implementer_skill: str` to `str | Iterable[str]`, but all call sites and
tests pass a string. I exercised it manually:

```
iterable-own: rejected -> a worker cannot review or approve its own work; ...
iterable-independent: accepted
generator input: accepted
```

The behavior is correct and `uow.py` callers pass a string, so there is no functional break; only a
small coverage gap.

### N4 — LOW / migration note: legitimate `--author` differing from `assigned_skill` is now rejected

The previous design explicitly allowed "a task assigned to ATHENA while HEPHAESTUS authored the
artifact" (prior THEMIS evidence at 3d25c75 called this defensible). `authoritative_author` now rejects
that at record time, and `_assert_completion_evidence` rejects a stored `artifact_author_skill` that
differs from `assigned_skill`. No in-repo automation/docs pass `--author` (grep found none), so nothing
in this repo breaks; external callers and any in-flight ledger whose stored author differs will need
re-review or reassignment before completion.

---

## 5. Remediation regression audit

- `authority.py::assert_independent_review` signature change: backward compatible with `str`; all
  callers (`uow.py`, tests) pass `str`; iterable path exercised manually and correct.
- Removed test `test_authority_config_loads_and_rejects_unknown_keys`: correctly removed together with
  the dead `load_authority_config` implementation; no remaining references anywhere in code.
- Imports: `ruff check --select F tools/athena` clean; no unused imports left by the removal.
- `checkpoint.py` f-string removal and `test_run.py` blank-line removal are cosmetic and harmless.
- Full suite (170) passes; no skips.
- No new blocking defect was introduced by the remediation itself. The main risk is that the B1 fix
  is incomplete (N1), which is a pre-existing hole rather than a regression.

---

## 6. What I did not verify

- I did not run a live GitHub/PR integration, the `run` watcher with real delegations, or the
  interruption/recovery experiment against real durable state.
- I did not run the suite on a case-insensitive or non-POSIX filesystem; protected-path matching is
  case-sensitive and may behave differently there (pre-existing, outside B1–B6).
- I did not exercise cross-process locking, resource blocking, or the watchdog deadline path; those
  were outside the requested findings.
- I did not audit `delegation.py`, `recovery.py`, `watchdog.py`, or `reconcile.py` beyond what the
  B1–B6 reproductions touched.
- I did not verify behavior of external callers that import the removed `load_authority_config`.
- The earlier `THEMIS-VERDICT-8fd707b.md` was not present, so B1–B6 scope was taken from the task
  description and the base→head diff.

---

## 7. Bottom line

- B2, B4, B5, B6 are closed.
- B1's literal `--author` forge is closed, but **B1 as an independence guarantee is OPEN**: the
  original assignee can still self-verify and complete by relabeling `assigned_skill` (N1), and
  `assigned_skill` is not validated. I recommend not merging on the claim that independence is fixed
  until N1 is addressed or explicitly accepted as a residual by the owner.
- No merge, commit, or push was performed. Merge authority remains with the owner (OD-10 OPEN).
