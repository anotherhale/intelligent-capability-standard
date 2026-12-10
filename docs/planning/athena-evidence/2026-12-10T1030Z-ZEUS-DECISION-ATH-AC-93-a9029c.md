# ZEUS decision — ATH-AC-93 force-push in the ZEUS-authorization surface

- **Decision ID:** `ZEUS-20261210T0933Z-a9029c`
- **Recorded:** 2026-12-10T09:33Z (request) / 2026-12-10T10:30Z (disposition)
- **Repository:** `anotherhale/intelligent-capability-standard`
- **Task:** ATH-AC-93 (follow-up to ATH-AC-89, assurance cycle 7)
- **PR:** #81 (draft, open; branch `feat/athena-persistent-orchestration` → `main`)
- **Artifact SHA at request:** `d1e1d72eced8536541d000861a19c07573a5d11d` (cycle-7 reviewed artifact)
- **Classification:** `architecture` (engine authority surface)
- **Authority class:** `delegated`
- **Disposition:** `CONDITIONAL`
- **Selected option:** `1: add force-push to PROHIBITED_ACTIONS`
- **Confers integration authority:** no
- **Merge authority granted:** no

This file is the durable decision record for this adjudication. ATHENA references it from the
`ATH-AC-93` task-ledger entry and the next checkpoint. It does not replace the independent
THEMIS verdict or the APOLLO verification verdict, which remain authoritative for their scope.

## Question and scope

Should a ZEUS adjudication be permitted to authorize `force-push`, or should `force-push` join
`PROHIBITED_ACTIONS` while bounded non-protected `push` remains permitted?

Origin: the comment above `PROHIBITED_ACTIONS` claimed the `push` allowance "does not extend to
protected branches, force-push, or merge/release", but enforcement never rejected
`authority-check --zeus-action force-push` (THEMIS assurance cycle 7, finding F2 at `d1e1d72`).
The stated boundary and the enforced boundary disagreed.

Scope: the `PROHIBITED_ACTIONS` set and its comment in `tools/athena/adjudication.py`. No change
to ICS normative requirements, schemas, ADRs, constitutional/protected governance, merge policy,
or branch protection.

## Governing sources

- Orchestration directive §2.3 (ZEUS must not authorize merging, release, certification,
  accreditation, production deployment, or waive review/verification) and §5 (ATHENA pushes code
  changes to the existing PR branch; unattended integration disabled).
- `docs/planning/OWNER-DECISIONS.md` — OD-10 OPEN, NOT ADOPTED; no standing merge authority.
- `ZEUS-20261210T0843Z-6cb22f` — bounded `push` to a non-protected PR/feature branch is execution,
  not authorization (`docs/planning/athena-evidence/2026-12-10T0843Z-ZEUS-DECISION-ATH-AC-89-6cb22f.md`).
- `tools/athena/adjudication.py` at `d1e1d72` — `PROHIBITED_ACTIONS` lacks `force-push` while the
  adjacent comment claims it is excluded from the allowance.

## Options considered

1. **Add `force-push` to `PROHIBITED_ACTIONS`** — keep bounded non-protected `push` permitted and
   make the comment match enforcement.
2. **Narrow the comment to the enforced set** — continue permitting a ZEUS adjudication to
   authorize `force-push`.

## Evidence examined

- `PROHIBITED_ACTIONS` at `d1e1d72`: `merge`, `release`, `deploy`, `certify`, `accredit`,
  `publish`, `tag`, `change-branch-protection`, `waive-review`, `waive-verification`,
  `grant-authority`, `expand-authority`, `alter-constitution`. `force-push` absent.
- `authority-check --zeus-action force-push` at `d1e1d72` returns `ok: true` (verified by ATHENA
  probe and by THEMIS cycle 7).
- THEMIS cycle-7 finding F2 (`docs/planning/athena-evidence/2026-12-10T0915Z-THEMIS-REVIEW-5fa2d13.md`)
  assessed the disagreement as a defence-in-depth gap and referred the choice to ZEUS.
- No specialist recommended permitting an adjudication to authorize `force-push`; no dissent was
  recorded.

## Tradeoffs and downstream implications

- **Option 1** closes the gap in the direction that narrows ZEUS authority. A `force-push`
  rewrites a shared ref: it can destroy reviewed commits and invalidate SHA-bound THEMIS and
  APOLLO evidence. That is destructive shared-history mutation, not bounded delivery, so no
  technical adjudication should be able to authorize it. Bounded non-protected `push` keeps
  working, so ATHENA's §5 delivery is unaffected.
- **Option 2** would leave enforcement permissive and rewrite a boundary the directive already
  asserts. It would require an adjudication to *expand* the surface it polices, which is the
  weaker authority position and contradicts `ZEUS-20261210T0843Z-6cb22f`'s stated exclusion.

## Disposition

`CONDITIONAL` — adopt **Option 1**: add `force-push` to `PROHIBITED_ACTIONS`, keep bounded
non-protected `push` permitted, and make the comment match enforcement.

Rationale: the change narrows what a ZEUS adjudication may authorize; it confers no capability,
removes none, and touches no normative, owner-reserved, or protected-governance matter. It stays
inside delegated authority and does not create or imply integration authority.

## Conditions

1. `force-push` joins `PROHIBITED_ACTIONS` in `tools/athena/adjudication.py`; bounded non-protected
   `push` stays permitted.
2. The comment above `PROHIBITED_ACTIONS` must match enforcement — no claim that the code does not
   enforce.
3. Regression tests assert that a decision naming `force-push` raises `AuthorityViolation` and that
   `authority-check --zeus-action force-push` exits 2, while `--zeus-action push` still exits 0.
4. The implementation must pass a fresh independent THEMIS review and APOLLO verification bound to
   the resulting SHA before ATH-AC-93 is marked COMPLETE. Code presence is not completion.
5. No change to merge/release/deploy/certify/accredit/waiver semantics and no expansion of any
   agent's authority.
6. This record confers no integration authority; OD-10 remains OPEN — NOT ADOPTED.

## Follow-up

ATHENA: implement conditions 1–3, then run assurance cycle 8 (ATH-AC-95) bound to the resulting
head. Until that cycle passes, ATH-AC-93 stays open with this decision ID referenced in the task
ledger. ATHENA dispatches the next bounded action.
