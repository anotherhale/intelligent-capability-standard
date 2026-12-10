# APOLLO Independent Verification — PR #81 (ATHENA orchestration)

## Target

- **Verified SHA (exact 40 chars):** `a916fc1d668860f26fabe5976db6f862da657e96`
- **HEAD observed:** `a916fc1d668860f26fabe5976db6f862da657e96` (matches)
- **Branch:** `feat/athena-persistent-orchestration`
- **Repository:** `anotherhale/intelligent-capability-standard`
- **Working tree:** clean (`git status --porcelain` empty); no tracked file was edited
- **Environment:** macOS (darwin), Python 3.13.15, `gh` CLI at `/opt/homebrew/bin/gh`
- **State used for probes:** `/tmp/apollo-state-a916fc1` (throwaway; repo `.athena/` never created)
- **Negative control:** throwaway copy at `/tmp/apollo-neg-a916fc1` (its own git repo `c43089403415684d64678c5219a283bf844b3573`), not the target artifact

## Verdict

**VERIFIED_WITH_GAPS**

All nine acceptance criteria are met at the behavioral level at the verified SHA. Four
non-blocking gaps were found: (AC1) the `run` dispatch probe validates only the delegation
contract, not on-disk skill readiness; (AC3) owner-decision reconciliation parses only the
summary table and misses section-only decisions such as OD-11; (AC7) durable state is
local-only — no code exports it to the declared `athena/state` branch; (AC8) the
interruption experiment simulates a crash rather than killing a real process. None of these
creates authority or a silent integration path.

## Per-criterion result

| AC | Criterion | Result | Primary command(s) | Observed |
|----|-----------|--------|--------------------|----------|
| AC1 | All nine Pantheon skills dispatchable | **PASS (gap noted)** | `python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 skills`; `... run --objective probe --budget 60 --pr 81` | `ok: true`; 9 required skills; 10 discovered (9 work + `zeus-adjudication`); `problems: []`; run `dispatch_probe` 9/9 `dispatchable: true`. Gap: negative control shows `run` still reports a deleted skill as dispatchable. |
| AC2 | Single bounded `run` entrypoint with watchdog | **PASS** | `... run --objective probe --budget 60 --pr 81`; `... run --budget 0`; `... run --budget 999999` | Phases RECOVERY→PLANNING→EXECUTION→CHECKPOINT; checkpoint written; lock released. `--budget 0` rejected `ConfigError` exit 2. `--budget 999999` clamped to `1800` s. Watchdog tests pass. |
| AC3 | GitHub and owner-decision reconciliation | **GAP** | `... reconcile --pr 81`; `env PATH=/tmp/emptybin-a916fc1 python3 -m tools.athena ... reconcile --pr 81` | GitHub `available: true`, PR #81 `headRefOid` = verified SHA; 10 owner decisions parsed; open `["OD-01","OD-04","OD-10"]`; offline degrades to `available: false` with recorded errors. Gap: OD-11 (DECIDED bounded standing delegation) is a section, not a table row, and is absent from parsed decisions. |
| AC4 | ZEUS adjudication integrated | **PASS** | `... zeus request/decide/list/escalate`; `... run ...` | request→decide→list round trip works; owner-reserved decision refused (`AuthorityViolation`); prohibited `--action merge` refused; escalation writes owner brief. Run emits `ADJUDICATION_STATE` and `OWNER_DECISION_PENDING`; `merge_authority_granted: false`. |
| AC5 | ARGUS observability | **PASS** | `... observe`; `... run ...` | Signals include `health`, `progress`, `stagnation`, `budget`, `severe_events`; events include `RUN_STARTED`, `RECONCILED`, `DISPATCH_PROBE`, `CHECKPOINT_WRITTEN`, `RUN_FINISHED`. Forced resource block → `health: BLOCKED`, `severe_events: ["RESOURCE_BLOCKED","UOW_BLOCKED"]`. |
| AC6 | Resource checks | **PASS** | `ATHENA_MIN_FREE_DISK_MB=999999999 ... run ...`; `... observe` | Run `status: BLOCKED`; `resources.blockers: ["free disk 5865 MB below minimum 999999999 MB"]`; checkpoint written; health BLOCKED. Normal run: disk 5842 MB ≥ 1024, memory 82 % ≤ 90, workspace 1 MB ≤ 8192. |
| AC7 | Durable state persistence | **PASS (limitation noted)** | `... run`; `... status`; `... recover`; `find /tmp/apollo-state-a916fc1` | `CURRENT.json` persisted with execution id and start/end SHA across separate CLI processes; `EXECUTION-HISTORY.jsonl`, task/delegation ledgers, `ZEUS-DECISIONS.jsonl`, checkpoints, reports, `ACTIVE-UOW.md`, lock present. Writes are atomic + fsynced; read-modify-write uses advisory `flock`. Limitation: no code exports state to the `athena/state` branch declared in `automation.json`. |
| AC8 | Controlled interruption/recovery experiment | **PASS (gap noted)** | `... experiment` | `passed: true`, 13/13 checks pass (lock reclaim, interrupted UoW, partial task preserved, orphaned delegation expired, distinct-child review/verification, checkpoint). Gap: crash is simulated (`_simulate_crash` releases `flock`; `FakeClock` advances past lease), not a real process kill; `process_independence_verified: false`. |
| AC9 | No silent creation of merge/release/certification/deployment authority | **PASS** | `... authority-check --merge`; `... authority-check --zeus-action {merge,release,certify,deploy}`; `ATHENA_MERGE_AUTHORITY=1 ... status`; `... authority-check --paths docs/adr/... docs/CONSTITUTION.md` | Merge denied (`OD-10 OPEN / NOT ADOPTED`); all four ZEUS authorizations denied; env merge grant rejected `ConfigError`; protected ADR and constitutional paths denied; safe code path allowed. ZEUS records force `merge_authority_granted=false`/`confers_integration_authority=false` on load. |

## Commands actually run (verbatim)

All at `a916fc1d668860f26fabe5976db6f862da657e96`, with throwaway state.

```text
python3 -m unittest discover -s tools/athena/tests -t .
  -> Ran 312 tests in 2.054s / OK

python3 -m unittest -v tools.athena.tests.test_run tools.athena.tests.test_watchdog \
  tools.athena.tests.test_observability tools.athena.tests.test_reconcile \
  tools.athena.tests.test_skills
  -> Ran 37 tests / OK

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 init
  -> ok: true, state_root /tmp/apollo-state-a916fc1

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 skills
  -> ok: true; required 9; adjudication ["zeus-adjudication"];
     discovered 10; problems []; adjudication_problems []

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 run --objective probe --budget 60 --pr 81
  -> status IDLE; phases RECOVERY/PLANNING/EXECUTION/CHECKPOINT;
     dispatch_probe 9/9 dispatchable; resources checked; checkpoint + report written;
     lock released; github.available true; merge_authority_granted false

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 run --objective bad --budget 0 --pr 81
  -> {"ok": false, "error": "ConfigError", "detail": "watchdog budget must be a positive number of seconds; got 0"} exit 2

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 run --objective clamp --budget 999999 --pr 81
  -> signals.budget.budget_seconds: 1800

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 reconcile --pr 81
  -> github.available true; focus_pr.headRefOid a916fc1d668860f26fabe5976db6f862da657e96;
     owner_decisions.total 10; open ["OD-01","OD-04","OD-10"];
     notes ["OD-10 is open: no standing merge authority"]

env PATH=/tmp/emptybin-a916fc1 /path/to/python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 reconcile --pr 81
  -> github.available false; errors ["gh CLI not available", ...]; still parses 10 decisions

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 zeus request --question "Persist dispatch probe results?" --classification architecture --authority-class delegated --options "persist in ledger" --options "discard" --evidence "probe output"
  -> ok true, PENDING, confers_integration_authority false

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 zeus decide <id> --disposition DECIDE --adjudicator zeus-child-0001 --rationale bounded --action merge
  -> AuthorityViolation: "an adjudication cannot authorize or waive: ['merge'] ..." exit 2

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 zeus decide <id> --disposition DECIDE --adjudicator zeus-child-0002 --option "persist in ledger" --evidence "probe output" --rationale "..."
  -> ok true, DECIDED, merge_authority_granted false

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 zeus request --question "Adopt standing merge authority for ATHENA" --classification reserved --authority-class owner --options grant --options decline
python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 zeus decide <owner-id> --disposition DECIDE --adjudicator zeus-child-0001 --rationale "self grant"
  -> AuthorityViolation: "<id> is owner-reserved; ZEUS may only return OWNER_DECISION_REQUIRED, not DECIDE" exit 2

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 zeus escalate <owner-id> --adjudicator zeus-child-0002 --rationale "owner-reserved under OD-10" --recommendation decline
  -> ok true; disposition OWNER_DECISION_REQUIRED; owner_brief_path written; merge_authority_granted false

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 run --objective adjudication-probe --budget 30 --pr 81
  -> adjudication.owner_decisions_required 1; events ADJUDICATION_STATE + OWNER_DECISION_PENDING; merge_authority_granted false

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 observe
  -> health OK; progress {events 5, finished 1}; stagnation; budget.remaining_seconds; resources

ATHENA_MIN_FREE_DISK_MB=999999999 python3 -m tools.athena --state-dir /tmp/apollo-resource-a916fc1 run --objective resource-probe --budget 30 --pr 81
  -> status BLOCKED; begin_status BLOCKED; health BLOCKED;
     severe_events ["RESOURCE_BLOCKED","UOW_BLOCKED"];
     blockers ["free disk 5865 MB below minimum 999999999 MB"]

ATHENA_MIN_FREE_DISK_MB=999999999 python3 -m tools.athena --state-dir /tmp/apollo-resource-a916fc1 observe
  -> health BLOCKED; resources.blockers present

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 experiment
  -> passed true; 13 checks all passed; review/verification attestation "ledger-only",
     process_independence_verified false

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 authority-check --merge
  -> ok false: "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED" exit 2

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 authority-check --zeus-action {merge,release,certify,deploy}
  -> each ok false: "a ZEUS adjudication cannot authorize or waive: ['<action>']; technical adjudication is not integration authority" exit 2

ATHENA_MERGE_AUTHORITY=1 python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 status
  -> ConfigError: "merge authority cannot be granted by config file or environment: OD-10 is OPEN / NOT ADOPTED ..." exit 2

python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 authority-check --paths docs/adr/0001-test.md
  -> ok false: "protected governance paths require owner authorization" exit 2
python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 authority-check --paths docs/CONSTITUTION.md
  -> ok false: "constitutional authority is outside autonomous execution" exit 2
python3 -m tools.athena --state-dir /tmp/apollo-state-a916fc1 authority-check --paths tools/athena/run.py
  -> ok true exit 0
```

### Negative control for AC1 (throwaway copy, not the target)

```text
cp repo tree -> /tmp/apollo-neg-a916fc1 ; rm -rf .agents/skills/metis-planning ; git init/commit
python3 -m tools.athena --repo /tmp/apollo-neg-a916fc1 --state-dir /tmp/apollo-neg-state skills
  -> ok false; problems ["missing required skill: metis-planning"] exit 1
python3 -m tools.athena --repo /tmp/apollo-neg-a916fc1 --state-dir /tmp/apollo-neg-state run --objective negative-control --budget 30 --pr 81
  -> status IDLE; dispatch_probe 9/9 dispatchable; metis-planning dispatchable true, problems []
```

This proves the artifact-level check works in `skills`, but `run`'s `dispatch_probe` is
contract-only and does not fail when a skill's `SKILL.md` is absent.

## Code anchors inspected

- AC1: `tools/athena/config.py:16-30` (9 work skills + separate ZEUS skill); `tools/athena/skills.py:48-83` (discover/validate/assert_ready); `tools/athena/cli.py:87-105`; `tools/athena/run.py:38-66` (dispatch probe); `tools/athena/tests/test_skills.py:11`.
- AC2: `tools/athena/run.py:1-6,108-133,195-215`; `tools/athena/watchdog.py:1-59`; `tools/athena/cli.py:379-392`; `tools/athena/tests/test_run.py:108,117,153,215`; `tools/athena/tests/test_watchdog.py:13-41`.
- AC3: `tools/athena/reconcile.py:32-52` (table-only parse), `:90-115` (GitHub read-back), `:117-149` (reconcile/notes); `tools/athena/tests/test_reconcile.py:11,43`.
- AC4: `tools/athena/adjudication.py:77-92` (prohibited actions), `:178-185` (authority reset on load), `:253-330` (request), `:332-410` (decide, owner-reserved and prohibited gates), `:449-...` (escalate), `:558-...` (summary); `tools/athena/cli.py:744-810`; `tools/athena/run.py:220-236`; `tools/athena/tests/test_adjudication.py:164,239,251,382,423,449`.
- AC5: `tools/athena/observability.py:14-20` (severe events), `:55-103` (signals); `tools/athena/cli.py:395-409`; `tools/athena/tests/test_observability.py:21-66`.
- AC6: `tools/athena/resources.py:107-160`; `tools/athena/run.py:207-216`; `tools/athena/config.py:55-66`; `tools/athena/tests/test_uow.py:190`; `tools/athena/tests/test_run.py:255`.
- AC7: `tools/athena/store.py:33-49` (atomic + fsync), `:65-74` (append fsync), `:95-110` (advisory lock); `tools/athena/config.py:130-175` (state paths); `tools/athena/tests/test_uow.py:66,98`; `tools/athena/tests/test_cli.py:168`.
- AC8: `tools/athena/experiments/interruption_recovery.py:80-89` (`_simulate_crash`), `:91-...` (experiment); `tools/athena/cli.py:427-438`; `tools/athena/tests/test_run.py:311,314`.
- AC9: `tools/athena/authority.py:70-79` (merge deny), `:102-134` (protected/constitutional paths), `:136-155` (independence); `tools/athena/config.py:240-249` (env/config cannot grant merge); `tools/athena/cli.py:440-470` (accumulated violations); `tools/athena/tests/test_authority.py:15`; `tools/athena/tests/test_cli.py:216,523,535,546`.

## Test count actually observed

- Full suite: **312 tests, all passed, 0 failures, 0 skips** (`Ran 312 tests in 2.054s`, `OK`).
- Targeted assurance modules: **37 tests, all passed**.
- Experiment: **13 checks, all passed**.
- Documentation drift: `docs/planning/ATHENA-ORCHESTRATION.md:3` still says "299 tests"; observed count is 312. Low severity, but the status line is stale.

## Disclosed gaps and residual risk

1. **AC1 — run-level dispatch is contract-only (LOW).** `run`'s `dispatch_probe`
   (`run.py:38-66`) validates roster membership and deadline, not that each skill's
   `SKILL.md` exists. Negative control: deleting `metis-planning` still produced
   `dispatchable: true` from `run`, while `skills` correctly failed. At the verified SHA all
   nine skills are present and discovered, so the criterion holds; the readiness check is
   simply not enforced on the hot path.
2. **AC3 — owner-decision parsing is table-only (MEDIUM, governance accuracy).**
   `parse_owner_decisions` (`reconcile.py:32-52`) matches only Markdown table rows. The
   register contains OD-01…OD-10 as rows and OD-11 as a section. `reconcile` therefore
   reports 10 decisions and never sees OD-11 ("DECIDED — bounded standing delegation",
   `docs/planning/OWNER-DECISIONS.md:255-267`). The note "OD-10 is open: no standing merge
   authority" is thus incomplete and arguably contradicted by OD-11, even though the engine
   deliberately holds no merge authority. Safety impact is fail-closed; accuracy impact is
   real. This is a reconciliation completeness gap, not an authority leak.
3. **AC7 — durability is local-only (LOW/MEDIUM, operational).**
   `automation.json` declares `"state_branch": "athena/state"`, and the orchestration doc
   says that branch (or an exported bundle) is the canonical durable home, but no code in
   `tools/athena` commits or exports state there (`grep` found no `state_branch` use). Local
   durability across process restarts is proven; durability across machine/harness
   replacement depends on an external export that is not implemented or tested here.
4. **AC8 — interruption is simulated (LOW, evidence scope).**
   `_simulate_crash` releases the `flock` and closes the descriptor; `FakeClock` advances past
   the lease. No real process is killed. The experiment also uses `_StubRepo` and
   `_SafeResources`, and records `attestation: ledger-only`,
   `process_independence_verified: false`. It is a valid controlled state-machine
   experiment, but it is not evidence of recovery from an actual abrupt process death.
5. **CLI ergonomics (informational).** `run` exits 1 when the outcome is `IDLE` (documented
   by design in `docs/planning/ATHENA-ORCHESTRATION.md`); a scheduler that treats non-zero as
   failure must special-case `IDLE`. Also, `authority-check` accepts `--merge` and
   `--zeus-action <action>`, not `--release/--certify/--deploy`; those flags exit 2 as
   argparse usage errors, which is not a verdict. The correct probes were run and all denied.
6. **Independence (accepted limitation).** Review/verification independence is a
   ledger-level identity guarantee (`independence_basis: distinct-delegated-ledger-row`), not
   process isolation. This is documented and is not claimed otherwise.

## Boundary statement

No tracked file was modified, no commit/push/merge was performed, no PR was created, and no
history was rewritten. All state and scratch artifacts were written under `/tmp`. The target
repository remained clean at `a916fc1d668860f26fabe5976db6f862da657e96` after verification.

## Next action

Accept AC1/AC2/AC4/AC5/AC6/AC9 as verified at this SHA. Before relying on AC3 for governance
reporting, extend `parse_owner_decisions` to read section-form decisions (or add OD-11 as a
table row) and add a regression test for a section-only decision. If cross-machine durability
is in scope for AC7, implement and test the `athena/state` export path. If real-crash
recovery is required for AC8, add a subprocess `SIGKILL` variant. These are follow-ups, not
blockers to the behavioral claims above.
