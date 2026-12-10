ATHENA REMEDIATION EVIDENCE
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Subject: ATH-AC-77 / ATH-AC-78 / ATH-AC-79 remediation of the `7534197` assurance findings
Author: ATHENA (orchestrator). This is an implementation report, not a review and not a verification.
Authority: no merge, release, certification or deployment authority is created or implied. OD-10 remains OPEN — NOT ADOPTED.
Artifact SHA (remediated/reviewed): 7534197061e26aaf1eff54fdbadfa944aaec342c
Evidence base commit: 6a377145d56a711f37e5784df992bdf90e368494
Identifier note: ATH-AC-79 covers the `14/14` → `13/13` correction only. The `observe.resources` addition is an unnumbered extra (ARGUS resource signal), not part of ATH-AC-79.
Header provenance: this record was first committed in `6a37714`, where its 256-test evidence ran; its negative-control counts were corrected in `3979984`, and its single SHA header was split into artifact and evidence-base fields by the ATH-AC-86 remediation. The original claims remain visible above.

## What the prior assurance found (bound to `7534197061e26aaf1eff54fdbadfa944aaec342c`)

THEMIS REJECT, APOLLO NOT_VERIFIED. Convergent findings:

1. HIGH — `delegation-result --sha` accepted the value but persisted it only on the task row; the delegation row kept `artifact_sha: null`, and short/non-hex SHAs were accepted.
2. MEDIUM — `UOW_FINISHED` in `EXECUTION-HISTORY.jsonl` carried no evidence field, so evidence was visible in the checkpoint and report but absent from the durable audit ledger.
3. MEDIUM — a second `14/14` experiment count in `2026-12-10-ASSURANCE-APOLLO-VERIFY-e6d2f51-fullscope.md` contradicted the 13-check experiment and was not annotated.
4. LOW — the PR body cited `dispatch_probe_total` / `dispatch_probe_all_ok`, which do not exist; the real field is a `dispatch_probe` list.
5. LOW — `athena observe` omitted resource signals, so AC8 resource data was run-scoped only.

## Changes made

- `tools/athena/state.py` — `validate_artifact_sha()` is now the single validator (full 40-character lowercase hex); `DelegationLedger.record_result` calls it.
- `tools/athena/delegation.py` — `DelegationService.record_result` validates `artifact_sha` before writing and forwards `artifact_sha=` to `DelegationLedger.record_result`, so attribution survives the CLI → service → ledger path.
- `tools/athena/uow.py` — `_evidence_items()` extracted; `finish()` renders from it and the `UOW_FINISHED` history record now carries `evidence: [...]`.
- `tools/athena/cli.py` — `observe` adds a `resources` block from `ResourceMonitor.check()` (live probe; not written to the derived signal file).
- Tests — `test_cli.py` (CLI forwarding, malformed-SHA rejection, `observe.resources`), `test_delegation.py` (service-level forwarding and rejection), `test_uow.py` (evidence persisted in `EXECUTION-HISTORY`). Fixtures that used short SHAs (`abc123`, `sha-1`) were corrected to full 40-hex values, because the single validator now rejects them.
- Docs — `2026-12-10-ASSURANCE-APOLLO-VERIFY-e6d2f51-fullscope.md` corrected to `13/13` with an errata block that keeps the original claim visible; `docs/planning/ATHENA-ORCHESTRATION.md` status line updated to the current test count and the open assurance gate, with a new section recording the `7534197` outcome and this remediation.

## Validation actually run by ATHENA (local, macOS, Python 3.13, `PYTHONPATH=tools`)

1. `python3 -m unittest discover -s tools/athena/tests -t tools` → `Ran 256 tests ... OK` (10.2 s; the `observe` test now probes disk, memory and workspace size).
2. Negative control — the six regression tests added or changed for this remediation were run against the complete `7534197` engine sources, checked out in a detached worktree (`git worktree add --detach /tmp/athena-7534197 7534197`), with only the three `6a37714` test files copied in: `FAILED (failures=4, errors=2)` out of 256. They fail without the fix and pass with it; this is not a test that passes either way.
   - `test_result_forwards_artifact_sha_to_the_ledger` — FAIL (`artifact_sha` is None)
   - `test_result_rejects_malformed_artifact_sha` — FAIL (no rejection)
   - `test_delegation_result_forwards_artifact_sha_to_the_ledger` — FAIL (ledger row null)
   - `test_delegation_result_rejects_malformed_artifact_sha` — FAIL (`exit 0 != 2`)
   - `test_finish_persists_every_evidence_item_in_execution_history` — ERROR (no `evidence` key)
   - `test_observe_defaults_health_to_current_execution` — ERROR (no `resources` key in `observe`)

   Errata: an earlier revision of this section said "five new/changed regression tests ... 4 failures and 1 error" and described copying individual modules to `/tmp/prefix`. That undercounted the suite (`test_observe_defaults_health_to_current_execution` also fails at `7534197`) and described a weaker method. The counts and method above are the reproduced result; the original wording is preserved here so the correction is visible rather than rewritten.
3. Live CLI probe in a throwaway state dir (`--repo $(mktemp -d)`), never the repository state dir:
   - `delegate ... --deliverable commit --criterion "sha bound" --evidence "pytest output"` → exit 0.
   - `delegation-result --task-id PRB-1 --result SUCCEEDED --evidence "pytest: 256 passed" --sha 9f2c1ab34d5e6f708192a3b4c5d6e7f8091a2b3c` → exit 0; CLI echo `artifact_sha: 9f2c1ab34d5e6f708192a3b4c5d6e7f8091a2b3c`; `DELEGATION-LEDGER.json` row `artifact_sha: 9f2c1ab34d5e6f708192a3b4c5d6e7f8091a2b3c`.
   - `delegation-result ... --sha abc123` → `StateError: artifact_sha must be a full 40-character lowercase hex commit SHA, got 'abc123'`, exit 2, no ledger write.
4. `begin` → `finish --reason probe --evidence EVIDENCE-ALPHA-123 --evidence EVIDENCE-BETA-456` → `UOW_FINISHED` record `evidence: ["EVIDENCE-ALPHA-123", "EVIDENCE-BETA-456"]`; both values appear once in the checkpoint and once in the report.
5. `python3 -m athena experiment --out /tmp/ir-experiment.json` → `passed: true`, 13 checks, 13 passed (lock acquisition, crash, HELD lease, recovery, interrupted UoW, preserved partial task, expired orphan delegation, no re-selection, orchestrator-written review rejected, distinct-child review recorded, gated completion, no repetition, recovery checkpoint written).
6. `python3 -m athena skills` → `ok: true`, 9 required skills, `problems: []`.
7. `python3 -m athena authority-check --merge` → `ok: false`, `merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED`.
8. `python3 -m athena observe` → keys `budget, execution_id, generated_at, health, progress, resources, severe_events, stagnation`; `resources: {free_disk_mb: 4958, workspace_mb: 3, memory_percent: 83, active_children: 0, blockers: []}`.

## Not claimed

- No independent review or verification is claimed for the head that contains this remediation. The gate stays open until THEMIS reviews and APOLLO verifies the exact artifact SHA.
- Checks not run: Windows/PowerShell paths, non-macOS memory probing, CI (no workflow run for this head at the time of writing), and a live GitHub reconcile beyond what `gh pr view` returned.
- Residual LOW findings 4 and 5 are addressed in code and PR text respectively; THEMIS may still judge them differently.

## Next action

Request independent THEMIS review and APOLLO verification bound to the head commit that contains this record, then record both verdicts (or the refusal) in `docs/planning/athena-evidence/`.
