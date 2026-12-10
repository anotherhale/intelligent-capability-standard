# ZEUS decision — ATH-AC-73 evidence-location convention

- **Decision ID:** `ZEUS-20261210T0308Z-ccb2b2`
- **Recorded:** 2026-12-10T03:35:38Z (requested 2026-12-10T03:08:47Z)
- **Adjudicator execution:** `ZEUS-ADJ-20261210T0340Z-a73`
- **Requester execution:** `ATHENA-ICS-20261210T0308Z-5d347d`
- **Repository:** `anotherhale/intelligent-capability-standard`
- **Task:** ATH-AC-73
- **PR:** #81 (draft, open; branch `feat/athena-persistent-orchestration` → `main`)
- **Artifact SHA at request:** `6bd2b4f52070ed6e1d3f41a1b04e96d13b305c44`
- **Classification:** `pr-disposition`
- **Authority class:** `delegated`
- **Disposition:** `CONDITIONAL`
- **Confers integration authority:** no
- **Merge authority granted:** no

The engine record in `.athena/state/ZEUS-DECISIONS.jsonl` is authoritative. This file is the
in-repo, reviewable mirror required by the evidence-location convention it decides.

## Question and scope

Where must PR #81 assurance reports live relative to the reviewed artifact SHA, and how must
the PR cite them so every citation resolves at review time?

Scope: PR #81 evidence provenance only. No code, schema, normative, or governance change.

## Governing sources

- `AGENTS.md` reporting conventions (changed files, checks actually run, reviewed SHA/verdict).
- The orchestration directive's evidence rules (exact 40-character SHA; changed SHA
  invalidates prior evidence; never fabricate a review or a result).
- Existing `docs/planning/athena-evidence/` precedent in this repository.
- PR #81 body, which states `.athena/` is gitignored and persisted on the `athena/state`
  branch.

## Options considered

The request recorded the three alternatives as one pipe-joined field:
`commit-reports-into-pr-tree|cite-state-branch-commit|dual-state-authoritative-plus-pr-index`.

1. **commit-reports-into-pr-tree** — commit exact-SHA reports under
   `docs/planning/athena-evidence/`, named with the reviewed SHA, and cite them by
   repo-relative path.
2. **cite-state-branch-commit** — keep reports only on `athena/state` and cite a commit SHA
   plus path on that branch.
3. **dual-state-authoritative-plus-pr-index** — keep `athena/state` authoritative and add a
   PR-tree index that points at it.

## Evidence examined

- `docs/planning/athena-evidence/` exists in the PR tree at `6bd2b4f` with 57 records, the
  newest bound to `e6d2f51`. The `6bd2b4f` THEMIS/APOLLO reports existed only on
  `athena/state` at `.athena/reports/2026-12-10T0206Z-THEMIS-REVIEW-6bd2b4f.md` and
  `.athena/reports/2026-12-10T0206Z-APOLLO-VERIFY-6bd2b4f.md`.
- `git ls-tree` comparison: `docs/planning/athena-evidence/` has 57 files on the PR branch and
  0 on `athena/state`; `.athena/reports/` holds the current-SHA reports only on `athena/state`.
- The PR #81 body cited `.athena/reports/THEMIS-REVIEW-e631514.md` and
  `.athena/reports/APOLLO-e6d2f51-verification.md`, which do not resolve in the PR tree.
- No specialist dissent was recorded.

## Tradeoffs and downstream implications

- Option 1 makes every citation resolvable by any reviewer with the PR branch alone, at the
  cost of committing assurance prose into the repository. A report for SHA X must be
  committed in a commit after X, so the file necessarily postdates the artifact it reviews.
  Naming the file with the 40-character SHA and restating the SHA in the body keeps that
  distinction explicit, and a changed SHA is visibly a different file.
- Option 2 keeps the repository clean but makes the evidence unreachable without the
  `athena/state` branch, which is not part of the PR's review surface.
- Option 3 preserves a single authoritative store but still leaves the PR citing a
  non-resolving location unless the index copies the full record, at which point it is
  option 1 with extra indirection.

## Disposition

`CONDITIONAL` — adopt **commit-reports-into-pr-tree**, subject to the conditions below.

Rationale: the earlier full-scope THEMIS finding required an in-repo exact-SHA record.
`.athena/` is gitignored and lives on `athena/state`, so `.athena/reports/...` citations do
not resolve in the PR tree. Committing the reports is documentation and PR metadata only; it
confers no integration authority and does not alter any verdict.

## Conditions

1. Each assurance report file name contains the reviewed 40-character SHA.
2. Each report body names the exact reviewed SHA and the review scope.
3. PR #81 cites only repo-relative paths that exist in the PR tree; no `.athena/reports/...`
   citations remain.
4. The `athena/state` copy may remain as the operational record but is not the PR's citation
   target.
5. Committing a report does not alter any verdict; a changed reviewed SHA requires fresh
   independent review and verification.

## Follow-up

ATHENA: copy the `6bd2b4f` and new-HEAD reports into `docs/planning/athena-evidence/` and
update PR #81 body citations. ATHENA dispatches the next bounded action.
