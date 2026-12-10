# THEMIS Independent Review — ATHENA Durable Orchestration (ATH-AC-105 / ATH-AC-106)

## Identity

- **Repository:** `athena-assurance` workspace, branch `feat/athena-persistent-orchestration`
- **Reviewed SHA:** `a916fc1d668860f26fabe5976db6f862da657e96`
- **HEAD verified:** `git rev-parse HEAD` = `a916fc1d668860f26fabe5976db6f862da657e96` (match)
- **Working tree:** clean (`git status --porcelain` empty)
- **Scope:** `tools/athena` durable orchestration engine, with emphasis on the
  two recent guarantees:
  - ATH-AC-105 — a worker cannot approve its own work, enforced on child identity.
  - ATH-AC-106 — ZEUS adjudication scope screening and requester separation.
- **Code under review:** the hardening commit is `f028c5f` ("Harden independence
  and adjudication scope checks"); `a916fc1` is a docs-only commit on top
  (`git show --stat a916fc1` = one evidence file). Reviewing at HEAD covers the code.

## VERDICT

**APPROVE_WITH_NOTES**

No BLOCKING/HIGH finding. Both guarantees are implemented, reachable, and
covered by passing tests for their primary cases, and the governance boundary
(no implicit merge/authority) is intact. There are concrete residual gaps in
both guarantees and matching test-coverage gaps (MEDIUM/LOW below) that should
be tracked before ATH-AC-105/106 are marked verified/complete.

## Validation evidence (actually run)

- `python3 -m unittest discover -s tools/athena/tests -t .`
  → **Ran 312 tests in 2.053s — OK** (0 failures, 0 errors, 0 skips).
- Targeted run of the new tests (PYTHONPATH=tools):
  `test_reviewer_and_verifier_cannot_be_the_artifact_implementer`,
  `test_task_bound_request_requires_a_requester`,
  `test_prohibited_action_in_question_is_rejected`,
  `test_prohibited_action_in_options_or_follow_ups_is_rejected`,
  `test_prohibited_action_prose_is_allowed_for_owner_escalation`,
  `test_requester_cannot_adjudicate_its_own_request`
  → 6 tests, OK.
- Adversarial probes written under `/tmp` (not committed):
  `/tmp/probe_vocab.py`, `/tmp/probe_ac105.py`, `/tmp/probe_ac106.py`.
- No lint/type-check/coverage/CI was run (see "Not verified").

## FINDINGS

### MEDIUM-1 — ATH-AC-105 identity check is conditional on a SUCCEEDED implementer delegation carrying the child id

- **Location:** `tools/athena/uow.py:253-282` (filter at `:270-277`); call sites
  `tools/athena/uow.py:684` (review) and `tools/athena/uow.py:784` (verify).
- **Evidence:** `_assert_reviewer_is_not_implementer` builds the implementer-child
  set only from delegations where `d.result_status == st.RESULT_SUCCEEDED` **and**
  `d.child_execution_id` is truthy. Probe `/tmp/probe_ac105.py` (same child
  `impl-1` cited as both implementer and reviewer, with a second SUCCEEDED THEMIS
  delegation for the same child) produced:
  - `impl_status=SUCCEEDED` → blocked (`'impl-1' produced the artifact for T1 ...`)
  - `impl_status=PENDING` → **SELF-REVIEW ACCEPTED**
  - `impl_status=FAILED` → **SELF-REVIEW ACCEPTED**
  - no implementer row with that child id → **SELF-REVIEW ACCEPTED**
  This is reachable through the shipped paths: the run loop delegates without a
  child id (`tools/athena/run.py:313`), and `DelegationLedger.record_result`
  only stamps a child id when one is passed (`tools/athena/state.py:1142-1143`);
  the CLI flag is optional (`tools/athena/cli.py:323-330`).
- **Impact:** the identity invariant the AC claims ("reviewer/verifier child id
  != author child id") is not enforced when the implementation delegation is
  still PENDING/FAILED/TIMED_OUT or carries no child id. A reused child can be
  recorded as its own reviewer/verifier. This is defense-in-depth, not a direct
  authority grant (see Notes), and it sits under the acknowledged ledger
  self-attestation boundary, but the AC's stated identity guarantee is only
  partially met.
- **Recommendation:** compare against the child id of any implementer delegation
  regardless of result status (include PENDING/FAILED/TIMED_OUT), or require a
  child id on the implementation delegation before a review may cite it; add
  negative tests for PENDING/FAILED/no-child-id.

### MEDIUM-2 — ATH-AC-106 prose screen is literal-token and adjacent-word only; `conditions`/`rationale`/`dissent` are unscreened

- **Location:** `tools/athena/adjudication.py:98-113` (matcher), `:376-385`
  (screen inputs), `PROHIBITED_ACTIONS` at `:77-92`.
- **Evidence:** the matcher lowercases and matches whole tokens with
  `(?<![a-z0-9])…(?![a-z0-9])`, so inflections, nouns, and intervening words
  escape. Probe `/tmp/probe_vocab.py` / `/tmp/probe_ac106.py` (all of these
  proceeded to `DECIDED`):
  - `"should we proceed with merging PR 81?"` → `[]`
  - `"deployment plan for T1?"` → `[]`
  - `"should we waive the review for T1?"` → `[]`
  - `CONDITIONAL` with `conditions=["merge PR 81 after CI"]` → decided
  - `rationale="approve the merging of PR 81"` → decided
  - `follow_up=["then start merging PR 81"]` → decided
  - `options=["begin merging PR 81", "wait"]` → decided
  Base tokens are caught: `merge`, `Merge`, `MERGE.`, `force push`,
  `force-push`, `waive review`, `change branch protection`.
- **Impact:** a proceeding adjudication can still adopt prose that requests
  merge/release/deploy/certify/publish/tag in a natural inflection or in
  `conditions`/`rationale`, contrary to the AC-106 intent. No authority flag is
  set (`confers_integration_authority`/`merge_authority_granted` are forced
  False at `adjudication.py:183-184,423-424,573-574`), so this is a screening /
  defense-in-depth gap, not a direct authority transfer.
- **Recommendation:** normalize to stems or list inflected forms; also screen
  `conditions`, `rationale`, and `dissent` for proceeding dispositions; add
  tests for inflections and for the non-screen fields.

### LOW-1 — `actions` is validated but never persisted, and its exact-match normalization is inconsistent with the prose matcher

- **Location:** `tools/athena/adjudication.py:368-375`; `DecisionRecord` fields
  `:127-157` (no `actions` field).
- **Evidence:** `requested_actions` is computed and checked against
  `PROHIBITED_ACTIONS` but never written to the record. Exact match also lets
  `actions=["force push"]` (space) evade while the prose matcher would catch it.
- **Impact:** the "explicit authorization channel" leaves no durable record of
  what was authorized; a permitted `actions=["push"]` is not auditable. No
  authority is conferred either way.
- **Recommendation:** persist the screened actions (or drop the parameter) and
  normalize hyphen/space consistently with the prose matcher.

### LOW-2 — Test coverage does not pin the residual bypasses above

- **Location:** `tools/athena/tests/test_adjudication.py:202-216`;
  `tools/athena/tests/test_uow.py:617-663`.
- **Evidence:** AC-106 tests assert only exact base tokens in question/options/
  follow_ups; there is no test for inflections, `conditions`, or `rationale`.
  AC-105 tests seed only a SUCCEEDED implementer delegation; no test for
  PENDING/FAILED or a missing-child-id implementer row.
- **Impact:** the suite passes but would not detect a widening of either gap.
- **Recommendation:** add the negative cases called out in MEDIUM-1/MEDIUM-2.

## NOTES (non-blocking)

- **Governance is intact — no implicit merge/authority.** `merge_authority`
  defaults False (`config.py:70`) and cannot be enabled by config file or env
  (`config.py:241-252`); `AuthorityGuard.assert_merge_allowed` denies without an
  explicit owner authorization (`authority.py:73-83`). Adjudication records
  force `confers_integration_authority=False` / `merge_authority_granted=False`
  on read and write (`adjudication.py:183-184,423-424`), and `summary()` reports
  False (`:573-574`). `permits_work` is not consumed anywhere to grant authority.
  `complete_task` blocks on pending/blocking adjudication (`uow.py:879-889`).
  No merge/push operation exists in engine code (only read-only git probes in
  `repo.py`/`reconcile.py`/`resources.py`).
- **Requester separation works.** A task-bound request requires a requester
  (`adjudication.py:291-295`); the requester cannot also decide
  (`:356-362`); the CLI wires `--execution-id` into the request
  (`cli.py:490`). Probe confirmed task-bound-without-requester and
  same-requester/adjudicator are both blocked; non-task-bound probe requests may
  omit a requester by design.
- **The AC-105 test genuinely exercises the new check.** Without
  `_assert_reviewer_is_not_implementer`, the seeded SUCCEEDED THEMIS delegation
  for `impl-1` (with empty evidence, so the evidence-overlap branch is skipped)
  would satisfy `_require_independent_delegated_execution`, so the test's
  `StateError` comes from the new identity check.
- **Naming only:** `_assert_reviewer_is_not_implementer` is also used for
  verifiers (`uow.py:784`); consider `_assert_assurer_is_not_implementer`.
- **Ledger status:** per `docs/planning/athena-evidence/2026-12-10T1345Z-...-CLOSURE.md`,
  ATH-AC-105/106 remain READY. This review does not change status; a follow-up
  cycle should decide whether the MEDIUM residuals are acceptable for closure or
  require remediation.

## What I did NOT verify (coverage gaps)

- Did not exhaustively review the whole engine (`state.py` 1338 lines,
  `uow.py` 1183, `cli.py` 822); focus was the AC-105/106 paths plus
  governance-relevant call sites.
- Did not verify real multi-process independence or sandbox isolation. The
  ledger-only self-attestation boundary (`independence_basis` /
  `attestation: ledger-only`, `process_independence_verified=False`) is
  acknowledged in code and out of scope here.
- Did not run lint, type-check, coverage, or CI; only `unittest`.
- Did not verify GitHub-side PR metadata, CI status, or branch protection.
- Did not re-verify the prior assurance transcripts beyond the test-count claim.
- Ran on CPython 3.13.15 only; no cross-version check of the regex/normalization
  behavior.

## REVIEW VALIDITY

This verdict applies only to `a916fc1d668860f26fabe5976db6f862da657e96`.
Any subsequent change requires a fresh review. THEMIS is read-only and did not
edit, commit, push, merge, or create a pull request.
