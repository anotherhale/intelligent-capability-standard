# Correction record — UoW ATHENA-ICS-20261209T2312Z-4f63c5

Timestamp: 2026-12-09T23:13Z
Scope: correct two durable-record inaccuracies found while verifying claims made in
`RECONCILE-ATHENA-ICS-20261209T2310Z-fc272d.md` and PR #81. No code change; HEAD `a0c8744`.

## 1. `ATH-AC-62` scope narrowed to what was actually reproduced

The registration overstated one facet. Verified facts at `a0c8744`:

| Claim | Verified result |
|---|---|
| `zeus request --options "clamp,reject"` stores one element | **TRUE** — `options: ["clamp,reject"]` |
| `zeus decide --option clamp` then fails | **TRUE** — `StateError: selected option 'clamp' is not one of ['clamp,reject']` |
| single-option request decides correctly | **TRUE** — `ok True`, `status DECIDED`, `selected_option clamp`, `confers_integration_authority False` |
| `zeus list` exposes no decision IDs | **FALSE as written** — it returns `blocking: [ZEUS-…-2adfa8, ZEUS-…-5570f3]` |
| `zeus list` counts rows instead of decisions | **FALSE** — 17 ledger rows resolve to `total: 8`, so dedupe is correct |

Corrected statement of the second facet: `zeus list` returns summary counts plus blocking
IDs only. It exposes no per-decision rows, no dispositions, no rationale and no
`authority_class`, so a **decided, non-blocking** adjudication cannot be enumerated or
inspected through the CLI; its ID survives only in `state/ZEUS-DECISIONS.jsonl` and in the
one-shot `zeus request` response.

Consequence for AC4 ("durable decision records and provenance"): the records are durable
and the blocking subset is discoverable, but CLI-level enumeration of the decision history
is incomplete. `ATH-AC-62` therefore stays open at priority 1 with the narrowed scope. The
task description cannot be edited in place (`athena task` has no `update`); this file is the
authoritative correction and `ATH-AC-62`'s `next_action` remains valid.

## 2. `ATH-AC-57` carries a stale SHA in its description

- Description: "…of PR #81 head `efc17ac03c11fd7a25e063eeea1795d056c88e0f`…"
- `next_action`: "…spawn distinct THEMIS and APOLLO children at `a0c8744`…"

The current PR head is `a0c87445fd8c9a5b6bb2e17ece99aa9b0076cd40`; `efc17ac` is superseded.
The `next_action` is correct, the description is not. Recorded here rather than edited,
because the same missing `task update` applies. Next UoW that touches `ATH-AC-57` should
state the target SHA as `a0c8744` in every field.

## 3. First-hand re-verification performed in this session (a0c8744, tree unmodified)

- `authority-check --merge` → `ok false`: "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED".
- `authority-check --zeus-action merge` → `ok false`: adjudication cannot authorize `merge`.
- `authority-check --paths docs/planning/OWNER-DECISIONS.md` → `ok false`: constitutional path.
- `run --budget 100000` → `signals.budget.budget_seconds = 1800` (clamped), phases
  RECOVERY → PLANNING → EXECUTION → CHECKPOINT, lock released, `resources` reported.
- `run --budget 0` → `ConfigError: watchdog budget must be a positive number of seconds; got 0`.
- `reconcile --pr 81` → `github.available true`, `errors: []`, PR OPEN/draft/MERGEABLE, head `a0c8744`.
- `curl localhost:8001` → exit 7 (refused). No child spawned; no assurance evidence fabricated.

## 4. Status

PR #81 remains **draft**, head `a0c8744`, not merged. No merge, release, certification or
deployment authority created or claimed. Unattended integration stays disabled pending the
owner decision on OD-10/OD-11 (`ZEUS-20261209T2020Z-5570f3`).
