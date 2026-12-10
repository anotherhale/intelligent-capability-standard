THEMIS INDEPENDENT REVIEW — assurance cycle 8, artifact c5cbf03
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Artifact SHA (remediated/reviewed): c5cbf0378596651b2bea8abda8d460c36c6de5bd
Evidence base commit: 73a633def027c96137bdd7ef15f746511bc09b5f
Reviewer: THEMIS (read-only), child execution `THEMIS-ICS-20261210T1045Z-c5cbf0`
Reviewed range: d1e1d72..c5cbf03 (9 files, +260/-17)
Verdict: APPROVE_WITH_NOTES
independence_basis: distinct delegated child identity plus overlapping evidence
attestation: ledger-only
process_independence_verified: false

## Scope

ATH-AC-92 (authority-check violation accumulation), ATH-AC-93
(`ZEUS-20261210T0933Z-a9029c` force-push), ATH-AC-94 (contract-level artifact SHA
validation), and the two evidence records committed at `c5cbf03`.

## Findings

**F1 — LOW (note).** `cmd_authority_check` still sets
`note: "no prohibited authorization requested"` when a `--zeus-action` probe is permitted,
even if a different probe in the same invocation failed. Live probe
`authority-check --merge --zeus-action push` returns `ok: false`, `violations: ["merge
authority is not delegated: OD-10 is OPEN / NOT ADOPTED"]`, and that note together. A consumer
that reads only `note` could conclude the check passed. The authoritative fields (`ok`,
`violations`, exit status) are correct, so this is cosmetic; the fix is to emit the note only
when no violation was recorded.

**F2 — LOW (note).** `DelegationContract.artifact_sha` is optional for every skill, including
`ASSURANCE_SKILLS`. A review delegation can therefore be built with no SHA and its brief will
not name the artifact. Recording is still gated: `record_review`/`record_verification` require
`artifact_sha` and `reviewed_sha` and reject a mismatch (`authority.py`), so no unbound verdict
can be recorded. The residual risk is a reviewer dispatched against an unstated head. Requiring
`artifact_sha` when `skill in ASSURANCE_SKILLS` would close it.

**F3 — MEDIUM (pre-existing, not introduced by this range).** A single unknown status in
`TASK-LEDGER.json` aborts every state load: `Task.__post_init__` raises `StateError("unknown
task status: ...")`, so `athena status` failed with `unknown task status: NEEDS_ADJUDICATION`
and no command could run until the row was repaired by hand. `NEEDS_ADJUDICATION` exists in no
module; it was hand-written into the ledger. `Delegation.from_dict` already normalizes legacy
rows instead of failing, so the task loader is the outlier. This does not block the current
change but it is a durable-state availability defect and is tracked as ATH-AC-96.

## Assessment against the reviewed claims

- Violation accumulation is correct: each probe appends; `ok` is false when any probe failed;
  exit code is 2. The mask-the-merge scenario is now covered by a test and by a live probe.
- `force-push` is rejected by `PROHIBITED_ACTIONS`; `push` alone still returns `ok: true`.
  The comment above the set now states what the code enforces. This narrows ZEUS authority and
  creates none.
- `DelegationContract.artifact_sha` is validated before the brief is built and carried onto the
  delegation row. `Delegation.from_dict` filters unknown keys and defaults a missing
  `artifact_sha` to `None`, so pre-existing rows still load. No migration needed.
- No normative requirement, schema, ADR, owner decision, or protected governance artifact is
  touched. OD-10 is untouched: nothing here creates merge, release, certification, or
  deployment authority.
- Evidence records name exact 40-character SHAs and satisfy the evidence convention
  (`test_evidence_convention.py` passes in the 285-test run).

## Verification performed

- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` -> `Ran 285
  tests ... OK`.
- Negative control in a detached worktree at `d1e1d72` with the new test files copied in: 9
  matched tests -> 3 failures, 6 errors (force-push permitted, merge violation masked,
  `DelegationContract` has no `artifact_sha`). The same 9 pass at `73a633d`.
- Live CLI probes with `--state-dir /tmp/ath93-state`: `merge` -> exit 2; `force-push` -> exit
  2; `push` -> exit 0; `--merge --zeus-action push` -> exit 2.
- Diff read in full at `c5cbf03`.

## Caveats

Independence is a ledger-level guarantee, not a process attestation
(`process_independence_verified: false`). No merge, release, or certification authority is
conferred by this review.
