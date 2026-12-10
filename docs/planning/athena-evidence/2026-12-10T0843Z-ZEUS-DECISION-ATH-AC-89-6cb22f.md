# ZEUS decision — ATH-AC-89 ZEUS-authorization surface for push/publish/tag

- **Decision ID:** `ZEUS-20261210T0843Z-6cb22f`
- **Recorded:** 2026-12-10T08:43Z
- **Repository:** `anotherhale/intelligent-capability-standard`
- **Task:** ATH-AC-89 (follow-up to ATH-AC-90, assurance cycle 6)
- **PR:** #81 (draft, open; branch `feat/athena-persistent-orchestration` → `main`)
- **Artifact SHA at request:** `dc953bd5f7a61eac6d4df5dbd38e5f831d0e52e6` (cycle-6 reviewed artifact)
- **Classification:** `architecture` (engine authority surface)
- **Authority class:** `delegated`
- **Disposition:** `DECIDED_WITH_CONDITIONS`
- **Confers integration authority:** no
- **Merge authority granted:** no

This file is the durable decision record for this adjudication. ATHENA references it from the
`ATH-AC-89` task-ledger entry and the next checkpoint. It does not replace the independent
THEMIS verdict or the APOLLO verification verdict, which remain authoritative for their scope.

## Question and scope

Should `authority-check --zeus-action push|publish|tag` be rejected as prohibited, so that a
ZEUS adjudication can never authorize those actions?

Scope: the `PROHIBITED_ACTIONS` set that encodes ZEUS's hard limits in
`tools/athena/adjudication.py`. No change to ICS normative requirements, schemas, ADRs,
constitutional/protected governance, merge policy, or branch protection.

## Origin

THEMIS assurance cycle 6 at `dc953bd` raised a recurring LOW: `authority-check --zeus-action
push` returns `ok: true` because `push`/`publish`/`tag` are not in `PROHIBITED_ACTIONS`. THEMIS
assessed it as a defence-in-depth gap only: the mandated set is enforced, the engine contains
no push/publish/tag code path, and ATHENA must retain `git push` for PR branches. THEMIS
referred the design choice to ZEUS (recorded as ATH-AC-89).

## Governing sources

- Orchestration directive §2.3 (ZEUS must not authorize merging, release, certification,
  accreditation, production deployment, or waive review/verification) and §5 (ATHENA pushes
  code changes to the existing PR branch; unattended integration disabled).
- `docs/planning/OWNER-DECISIONS.md` — OD-10 OPEN, NOT ADOPTED; no standing merge authority.
- `tools/athena/adjudication.py` — current `PROHIBITED_ACTIONS`:
  `merge`, `release`, `deploy`, `certify`, `accredit`, `change-branch-protection`,
  `waive-review`, `waive-verification`, `grant-authority`, `expand-authority`,
  `alter-constitution`.
- ATH-AC-73 evidence-location convention (`ZEUS-20261210T0308Z-ccb2b2`): decision records
  cited by the PR must live in `docs/planning/athena-evidence/` and name the exact SHA.

## Options considered

1. **Status quo** — keep `push`, `publish`, `tag` non-prohibited.
2. **Prohibit release-adjacent actions only** — add `publish` and `tag` to
   `PROHIBITED_ACTIONS`; keep `push` permitted for bounded PR-branch delivery.
3. **Prohibit all three** — add `push`, `publish`, `tag`.

## Evidence examined

- `PROHIBITED_ACTIONS` in `tools/athena/adjudication.py` at `dc953bd` enforces the directive's
  §2.3 set exactly; `push`/`publish`/`tag` are absent.
- The engine exposes no push/publish/tag execution path; `--zeus-action` only gates what a ZEUS
  adjudication may *authorize*, not what ATHENA may *execute*.
- ATHENA routinely pushes the PR branch as part of §5 execution; that push is not a ZEUS
  authorization and does not call `authority-check`.
- THEMIS cycle-6 LOW (defence-in-depth, non-blocking) and APOLLO cycle-6 VERIFIED (with mutation
  proof) are bound to `dc953bd`.
- No specialist dissent was recorded beyond the THEMIS LOW itself.

## Tradeoffs and downstream implications

- **Option 1** leaves a defence-in-depth gap: a ZEUS adjudication could name `publish`/`tag`,
  which are release-adjacent, without rejection. The gap is latent because no code path exists.
- **Option 2** closes the release-adjacent gap while preserving legitimate bounded delivery.
  `push` to a PR branch is engineering delivery, not merge/release/deploy/certification;
  pushing to a protected branch remains governed by branch protection and merge policy, not by
  this string check. Prohibiting `push` would conflate a ZEUS-authorization gate with ATHENA's
  execution and block a legitimate "push the fix to the PR branch" direction.
- **Option 3** is the strongest on paper but rejects valid bounded delivery and does not add
  enforcement over protected branches, which this check cannot see.

## Disposition

`DECIDED_WITH_CONDITIONS` — adopt **Option 2**.

Rationale: `publish` (publishing artifacts/packages) and `tag` (cutting release tags) are
release-adjacent and belong with `release`/`deploy`/`certify`; a ZEUS adjudication must not
authorize them. `push` is bounded engineering delivery to a non-protected PR/feature branch and
is distinct from integration authority. The change narrows ZEUS's authorization surface; it
confers no capability, removes none, and does not touch any normative or owner-reserved matter.

## Conditions

1. Add `publish` and `tag` to `PROHIBITED_ACTIONS` in `tools/athena/adjudication.py`, with
   regression tests asserting `authority-check --zeus-action publish` and `--zeus-action tag`
   are rejected, and that `--zeus-action push` remains permitted.
2. `push` remains permitted only as bounded delivery to a non-protected PR/feature branch. It
   never authorizes pushing to a protected branch, force-push, merging, release, deployment,
   or certification.
3. The implementation must pass a fresh independent THEMIS review and APOLLO verification
   bound to the resulting SHA before ATH-AC-89 is marked COMPLETE. Code presence is not
   completion.
4. No change to merge/release/deploy/certify/accredit/waiver semantics and no expansion of any
   agent's authority.
5. This record confers no integration authority; OD-10 remains OPEN — NOT ADOPTED.

## Follow-up

ATHENA: schedule ATH-AC-89 implementation (conditions 1–2) plus assurance cycle 7 in a bounded
UoW. Until that cycle passes, ATH-AC-89 stays `READY` with this decision ID referenced in the
task ledger. ATHENA dispatches the next bounded action.
