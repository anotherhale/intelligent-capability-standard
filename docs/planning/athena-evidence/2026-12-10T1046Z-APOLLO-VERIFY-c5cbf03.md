APOLLO INDEPENDENT VERIFICATION — assurance cycle 8, artifact c5cbf03
Repository: anotherhale/intelligent-capability-standard
PR: #81 (draft/open), branch feat/athena-persistent-orchestration
Artifact SHA (remediated/reviewed): c5cbf0378596651b2bea8abda8d460c36c6de5bd
Evidence base commit: 73a633def027c96137bdd7ef15f746511bc09b5f
Verifier: APOLLO (independent), child execution `APOLLO-ICS-20261210T1046Z-c5cbf0`
Verdict: VERIFIED
independence_basis: distinct delegated child identity plus overlapping evidence
attestation: ledger-only
process_independence_verified: false

## Acceptance criteria checked

**ATH-AC-92**
1. `authority-check --merge --zeus-action push` reports the merge violation and exits 2 — PASS.
   Live probe output: `ok: false`, `violations: ["merge authority is not delegated: OD-10 is OPEN /
   NOT ADOPTED"]`, exit 2. Regression test
   `test_authority_check_reports_merge_violation_despite_permitted_zeus_action` passes and fails
   at the parent `d1e1d72` with `0 != 2`.
2. `authority-check --zeus-action push` alone still exits 0 — PASS. Output `ok: true`,
   `zeus_actions: ["push"]`, exit 0.

**ATH-AC-93**
3. A ZEUS disposition for force-push is recorded — PASS.
   `docs/planning/athena-evidence/2026-12-10T1030Z-ZEUS-DECISION-ATH-AC-93-a9029c.md`,
   disposition `CONDITIONAL`, option 1, authority class `delegated`.
4. The chosen option is implemented with regression tests and the comment matches enforcement —
   PASS. `force-push` is in `PROHIBITED_ACTIONS`; `authority-check --zeus-action force-push`
   returns `ok: false` and exits 2; `test_force_push_authorization_is_rejected` and
   `test_authority_check_rejects_force_push_zeus_action` pass and fail at the parent
   (`AuthorityViolation not raised`, `0 != 2`). The comment above the set now reads
   `"force-push" is prohibited: it rewrites a shared ref and can destroy reviewed work and
   SHA-bound evidence`, rather than claiming an exclusion the code did not enforce.

**ATH-AC-94**
5. Delegation recording rejects an `artifact_sha` that is not exactly 40 lowercase hex, with a
   test — PASS. `DelegationContract.validate` calls `state.validate_artifact_sha`;
   `test_delegate_rejects_malformed_artifact_sha_in_the_contract` (5 subtests) passes and errors
   at the parent because the field did not exist.
6. A delegation brief builder, where one exists, validates the SHA before writing the prompt —
   PASS. Validation runs in `DelegationContract.validate`, which `DelegationService.delegate`
   calls before the delegation row is written; the brief builder is downstream of that call.

## Evidence obtained

- `PYTHONPATH=tools python3 -m unittest discover -s tools/athena/tests -t tools` -> `Ran 285
  tests in 1.824s ... OK` at `73a633d`.
- Negative control at `d1e1d72` (detached worktree, new test files copied in): 9 matched tests ->
  3 failures, 6 errors. Same 9 tests -> `OK` at `73a633d`.
- Live CLI probes with `--state-dir /tmp/ath93-state` for `merge`, `force-push`, `push`, and
  `--merge --zeus-action push` (exit codes 2, 2, 0, 2).
- Working tree clean before and after the probes; no `.athena` created in the repository tree.

## Gaps and residual risks

- Verification ran on this workstation, not in CI. No CI result is claimed.
- `DelegationContract.artifact_sha` is optional even for assurance skills (THEMIS cycle-8 F2);
  recording remains SHA-gated, so this is defence-in-depth only.
- A hand-written invalid task status poisons state loading (THEMIS cycle-8 F3, tracked as
  ATH-AC-96). Repaired by hand for this UoW; not verified fixed because no fix exists yet.

This verification confers no merge, release, certification, or deployment authority. OD-10
remains OPEN — NOT ADOPTED.
