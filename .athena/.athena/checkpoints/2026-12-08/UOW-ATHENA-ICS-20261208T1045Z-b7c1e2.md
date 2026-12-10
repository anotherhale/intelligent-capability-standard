# UoW checkpoint ATHENA-ICS-20261208T1045Z-b7c1e2

- Repository: anotherhale/intelligent-capability-standard
- Branch: feat/athena-persistent-orchestration (draft PR #81)
- Start SHA: a4544be8e8e6ffacbbd9fe05857d091dda666d45
- End SHA: cc7bb789a1e68b4cc2f8f916175305c043dafe36 (pushed to origin)
- Working tree: clean; branch restored after a delegated reviewer detached HEAD

## Completed
1. Recovered state; confirmed branch, HEAD, clean tree and `.athena/` presence.
2. Found and closed a governance defect: `AthenaConfig.load` accepted
   `merge_authority` from `.athena/config.json` and from `ATHENA_MERGE_AUTHORITY`,
   so a forged `Authorization` satisfied `AuthorityGuard.assert_merge_allowed`
   although OD-10 is OPEN / NOT ADOPTED. Both routes now raise `ConfigError`.
3. Added three regression tests (env route, config-file route, explicit false).
   Full suite: 113 tests OK.
4. Removed 10 accidentally staged `.athena/` files from the PR commit; they are
   gitignored and belong on `athena/state`.
5. Recorded APOLLO verification evidence for a4544be via `athena verify`.
6. Added task ATH-AC-06 and launched THEMIS delta review at cc7bb789.

## Evidence actually obtained
- `python3 -m unittest discover -s tools/athena/tests -t tools` -> Ran 113 tests, OK.
- Before fix: `MERGE GUARD: ALLOWED with forged authorization under env override`;
  `MERGE ALLOWED via config file`.
- After fix: both probes raise `ConfigError: merge authority cannot be granted by
  config file or environment`.
- APOLLO at a4544be: 110 tests OK, skills 9/9, experiment 11/11, reconcile live and
  offline, run COMPLETE, observe health OK, forced resource BLOCKED path.
  Verdict recorded: PASS_WITH_GAPS.

## Not verified
- THEMIS full review at a4544be: conversation was still running at UoW end.
- THEMIS delta review at cc7bb789: launched, no verdict yet.
- No APOLLO verification of cc7bb789.

## Blockers and observations
- Delegated reviewers run `git checkout --detach` inside the primary worktree and
  leave it detached. Reviews must use an isolated clone or worktree.
- `athena task transition` rejects DISCOVERED -> AWAITING_REVIEW; the lifecycle
  must be walked step by step.
- `athena run` with a non-positive budget raises a traceback instead of a clean
  CLI error; `observe` prints `budget: {}` when no run is active.

## Next concrete action
Collect THEMIS verdicts (a4544be full, cc7bb789 delta). If the delta review
approves, run APOLLO verification at cc7bb789, then close ATH-AC-05 and ATH-AC-06.
PR #81 stays draft; no merge, no release, no protection changes (OD-10 OPEN).
