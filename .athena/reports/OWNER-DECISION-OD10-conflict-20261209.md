# Owner decision brief — contradictory OD-10 records in the owner decision register

- Date: 2026-12-09
- Repository: anotherhale/intelligent-capability-standard
- Artifact under consideration: PR #81 (draft), head `e6d2f51845f5e71cfb1c37b95f72234b2fb1f166`
- Prepared by: ATHENA (orchestration), for the project owner
- Authority classification: owner decision required. This brief does not decide anything and
  confers no integration authority.

## Decision required

Which recorded state of OD-10 is authoritative for integration decisions right now:

- OD-10 **OPEN — NOT ADOPTED** (no standing merge authority), or
- OD-10 **DECIDED — OPTION B ADOPTED** (D-023) plus **OD-11** bounded standing delegation
  (D-024) permitting Class A and Class B merges once all gates pass.

## Evidence of the contradiction

`docs/planning/OWNER-DECISIONS.md` records both states at the same commit:

1. Status legend (line ~11-12) defines `OPEN — NOT ADOPTED` as "OD-10 proposal pending explicit
   owner approval".
2. Register table row (line 30): `| OD-10 | Merge authorization and bounded delegation | #55 |
   OPEN — NOT ADOPTED (constitutional boundary accepted) | integration of open PRs ... |`
3. Section `## OD-10` (line ~226): `**Status:** DECIDED — **OPTION B ADOPTED** by the project
   owner on 2026-12-08`, citing ICS #55 owner comment and D-023 in `docs/DECISIONS.md`, and
   stating that D-023 alone authorizes no specific PR by implication.
4. Section `## OD-11` (line ~252): `**Status:** DECIDED — bounded standing delegation approved by
   the project owner on 2026-12-08`, D-024, delegating Class A and Class B integration to
   OpenHands operating through ATHENA coordination and HERMES, with mandatory THEMIS acceptance,
   APOLLO verification of the same exact SHA, passing tests, no blocking findings, and Class C
   exclusion.

The orchestration engine treats the gate as closed regardless: `tools/athena/authority.py` and
`tools/athena/config.py` refuse merge authority with "OD-10 is OPEN / NOT ADOPTED", and
`athena authority-check --merge` exits non-zero. That is a deliberate fail-closed implementation
choice, not evidence about the owner's intent.

## Why existing authority is insufficient

The register is informative and explicitly "does not make" decisions; the authoritative record
is the owner's written approval plus a dated `docs/DECISIONS.md` entry. ATHENA cannot decide
which of two contradictory entries in that register governs, and cannot amend the register
(owner/governance artifact). Neither ZEUS nor ATHENA can convert OD-11 into authority for a
specific PR whose gates have not been assessed against it.

## Options

1. **Keep the gate closed.** Treat OD-10 as OPEN / NOT ADOPTED. PR #81 stays draft; no merges.
   Cost: integration of completed work waits. Benefit: no irreversible action under ambiguous
   authority; consistent with fail-closed.
2. **Confirm OD-10 DECIDED + OD-11 delegation in force, and correct the register.** Owner states
   the register table and legend are stale. ATHENA then reconciles the register text under
   documentation authority, and each PR is classified (A/B/C) and gated individually. PR #81 is a
   tooling/administrative change (Class A candidate), but it would still need THEMIS acceptance
   and APOLLO verification recorded against the exact head SHA and a fresh classification.
3. **Confirm OD-10 OPEN and revoke/annotate OD-11.** Owner states the OD-10/OD-11 sections are
   stale or superseded. ATHENA records the annotation and the gate remains closed.

## ZEUS recommendation (advisory only)

Option 1 until the owner confirms. It is reversible, preserves all completed work, and matches
both the fail-closed safeguard recorded in OD-10 and the engine's current behaviour. No merge,
release, certification, or deployment is authorized by this brief.

## Consequences

- Option 1: no integration; work remains reviewable in draft PR #81.
- Option 2: integration becomes possible only after per-PR classification plus exact-SHA THEMIS
  acceptance and APOLLO verification; ATHENA still may not self-authorize.
- Option 3: integration stays closed and the register needs an explicit superseding entry.

## Scope of authorization requested

Only a statement of which OD-10 record is authoritative, and, if Option 2, confirmation that the
OD-11 delegation is in force with its recorded gates unchanged. No blanket merge authority for
PR #81 or any other PR is requested.

## Re-verification at the current assured head

Checked again by ATHENA at `6bd2b4f52070ed6e1d3f41a1b04e96d13b305c44` (UoW
`ATHENA-ICS-20261210T0308Z-5d347d`): the contradiction is unchanged in
`docs/planning/OWNER-DECISIONS.md` at this head.

- Line 12 (status legend): `OPEN — NOT ADOPTED` defined as "OD-10 proposal pending explicit
  owner approval".
- Line 30 (register row): `OPEN — NOT ADOPTED (constitutional boundary accepted)`.
- Line 228 (`## OD-10`): `**Status:** DECIDED — **OPTION B ADOPTED** by the project owner on 2026-12-08.`
- Line 298 (decision log): "Remaining OD-10 policy remains OPEN — NOT ADOPTED."

The question in "Decision required" above is therefore still open and still the binding blocker
for any integration. The draft reconciliation PR #85 proposes one reading; only the owner can
settle it. Nothing in this re-verification decides it or confers authority.
