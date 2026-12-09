# OD-02 Decision Brief — Capability Identity Semantics


> **Archive status (2026-12-08):** This is a historical, informative decision brief, preserved to retain the options, analysis and recommendations available when the owner decision was prepared. The active decision request is superseded. **D-015** is the authoritative accepted decision; it controls wherever this brief differs. The owner approval is recorded on [issue #13](https://github.com/anotherhale/intelligent-capability-standard/issues/13#issuecomment-7470077995). No option or recommendation below should be treated as independently selected by this brief. Historical references to the decision being open describe the state when the brief was prepared, not the current state.

> **Status:** Informative decision brief. Prepared by METIS (planning) with PROMETHEUS
> (research) input during an ATHENA coordination run. **This document does not take a
> decision.** It records options and a recorded recommendation so the owner can choose. No
> text here is an ICS requirement, and no option in it was selected by this document.
>
> - **Decision owner:** ICS project owner
> - **Decision issue:** #13
> - **Register entry:** OD-02 in [`docs/planning/OWNER-DECISIONS.md`](../OWNER-DECISIONS.md)
> - **Owner decision:** **D-015 (accepted 2026-12-06)** approves Q1-B, Q2-C, Q3-D and Q4-A as
>   a package. The approval is recorded in [`docs/DECISIONS.md`](../../DECISIONS.md) and on
>   [#13](https://github.com/anotherhale/intelligent-capability-standard/issues/13#issuecomment-7470077995).
>   D-015 is the authority; where this brief differs from it, D-015 governs. The approval
>   authorizes normative drafting only — not registry, resolver or identifier-allocation work.
> - **Depends on:** OD-01 (granularity, #12), OD-03 (namespace authority, #61)
> - **Governed by:** D-013, D-015 and [ADR-0006](../../adr/0006-capability-identifier-strategy.md)

## 1. Decision question

Which capability identity semantics beyond the owner-approved namespace direction become
normative? The namespace *direction* is settled (D-013): persistent HTTPS URI identifiers under
`https://id.intelligentcapability.org`, a stable capability identity that is separate from an
immutable version identity, renames preserved through aliases, and identifiers never reused.
Four semantic questions remain open:

| Sub-decision | Question |
|---|---|
| Q1 | What is the exact canonical identifier grammar? |
| Q2 | What is the capability-version identity syntax, and what immutability and compatibility rules apply? |
| Q3 | How do aliases resolve to canonical identifiers, and what is the resolution behavior? |
| Q4 | Which identity-coupled relationship semantics become normative, and where is the boundary with #15? |

## 2. Context and constraints

- **Approved direction (D-013, ADR-0006).** Canonical capability identity is a persistent HTTPS
  URI. A stable capability identifier is distinct from an immutable version identifier. A rename
  must not change the canonical identifier; renamed or retired names are represented through
  governed aliases that resolve to the canonical identifier. Canonical identifiers must not be
  reassigned or recycled, including after deprecation or retirement.
- **Granularity (OD-01, #12).** The proposed `ICS-ONT-009`/`ICS-ONT-010` rules fix the unit at
  one externally meaningful outcome but leave the canonical granularity level open. The identity
  model must not silently assume a granularity level.
- **Namespace authority (OD-03, #61).** Who may mint identifiers, and the succession and
  legal/operational arrangements, are unresolved. The grammar can be specified before the
  authority is designated, but identifiers stay provisional until it is.
- **Requirement identifiers (OD-04, ADR-0007).** The `ICS-<AREA>-<NNN>` scheme is proposed, not
  approved. This brief therefore allocates no new requirement identifiers.
- **Technology neutrality (D-003).** The identity rules must not depend on a runtime, harness,
  vendor, model provider or implementation technology.
- **Declaration is not proof (D-006).** Resolution of an identifier identifies a record; it does
  not by itself assert conformance, quality or certification.

## 3. Q1 — Canonical identifier grammar

The canonical form must satisfy ADR-0006 clauses 5 and 6: a rename must not change the canonical
identifier, and identifiers must never be reused. A grammar that embeds the capability's name
creates tension with both.

### Options

- **Q1-A — Semantic slug.** `https://id.intelligentcapability.org/capabilities/{slug}`, where
  `{slug}` is derived from the capability name (for example `text-summarisation`).
  - Strength: human-readable and guessable; good for display and linking.
  - Weakness: a rename either changes the canonical identifier (violating clause 5) or leaves a
    slug that no longer matches the name. Slugs also invite collisions and require a
    disambiguation suffix, which reintroduces opacity.
- **Q1-B — Opaque immutable identifier.** `https://id.intelligentcapability.org/capabilities/{id}`,
  where `{id}` is an opaque, generated, immutable token (for example a UUIDv7 or ULID). Human
  readability is provided by aliases and catalog display names, not by the canonical token.
  - Strength: fully rename-independent; no collision-by-name; the identifier carries no claim
    that can become stale.
  - Weakness: not human-readable; relies on a catalog or alias to be usable by people.
- **Q1-C — Hybrid.** An opaque immutable identifier with an advisory readable segment that is
  *not* part of the identity, for example `/capabilities/{readable-slug}/{opaque-id}` where only
  the opaque part is identity-bearing.
  - Strength: readable URLs while identity stays opaque.
  - Weakness: two-segment paths invite consumers to treat the readable part as authoritative;
    needs an explicit rule that the readable segment is advisory and may change.
- **Q1-D — Defer grammar.** Specify no grammar; let the namespace authority define it later.
  - Strength: maximum flexibility before the authority exists.
  - Weakness: blocks #13's acceptance criteria and leaves third parties unable to mint or
    compare identifiers; defers the decision past the point where it is cheapest to make.

### Evaluation

| Criterion | Q1-A | Q1-B | Q1-C | Q1-D |
|---|---|---|---|---|
| Rename stability (ADR-0006 §5) | weak | strong | strong | n/a |
| Non-reuse enforcement | manual | strong | strong | n/a |
| Human readability | strong | weak | strong | n/a |
| Collision resistance | weak | strong | strong | n/a |
| Tooling simplicity | strong | strong | medium | n/a |
| Resolves #13 acceptance | partial | yes | yes | no |

### Recorded recommendation (accepted as D-015)

**Q1-B.** Use an opaque, generated, immutable token as the canonical identifier. Provide
human-readable aliases and catalog display names for usability. Rationale: only an opaque
canonical token satisfies the rename-preservation and non-reuse rules without coupling identity
to a mutable name; Q1-C's readability benefit does not justify the ambiguity of a two-segment
identity. If readability is weighted above simplicity, Q1-C is the fallback, but it must then
state unambiguously that the readable segment is advisory.

If Q1-B is chosen, the following still need to be fixed in the normative identity deliverable:
token format and generation method, character set, length, case-normalization, prohibition on
percent-encoding, and whether the version path nests under the capability path (see Q2). The
generation method must also avoid leaking sensitive metadata: a time-ordered token such as UUIDv7
reveals creation time, so the normative deliverable must either accept that by policy or use a
non-time-ordered token.

## 4. Q2 — Capability-version identity, immutability and compatibility

D-013 requires version identity to be immutable and distinct from capability identity. It does
not fix the syntax. The choice decides whether compatibility can be inferred from the identifier
or must be read from metadata.

### Options

- **Q2-A — Semantic versioning embedded.** `.../versions/{major}.{minor}.{patch}`.
  - Strength: widely understood; compatibility intent is visible in the string.
  - Weakness: turns the identifier into a compatibility contract; consumers may infer guarantees
    that the standard has not defined; capability compatibility is semantic, not syntactic.
- **Q2-B — Monotonic ordinal per capability.** `.../versions/{n}` where `n` increases per
  published version.
  - Strength: simple, total ordering, no implied compatibility.
  - Weakness: conveys no compatibility signal; inserts or corrections must never renumber.
- **Q2-C — Opaque immutable version identifier plus explicit compatibility metadata.** An opaque
  token (UUID/ULID) or a monotonic ordinal identifies the version; a separate recorded
  classification states the relationship to prior versions (for example backward-compatible,
  breaking, corrective).
  - Strength: keeps identity separate from compatibility; compatibility is an explicit,
    reviewable claim; supports non-linear histories.
  - Weakness: consumers must read metadata rather than parse a version string; more fields to
    govern.
- **Q2-D — Date-based.** `.../versions/{yyyy-mm-dd}`.
  - Strength: natural chronology.
  - Weakness: multiple versions per day, ambiguous ordering, and no compatibility signal.

### Recorded recommendation (accepted as D-015)

**Q2-C**, using a monotonic ordinal for human ordering within a capability and an explicit
compatibility classification recorded as metadata. Rationale: ADR-0006 already separates
capability identity from version identity; extending that separation to compatibility keeps the
identifier free of guarantees the standard has not defined. Q2-A remains viable if the owner
prefers familiar semver semantics, but only with strict rules on what each segment promises.

Regardless of option, the normative deliverable should require that: a published version
identifier and the definition it references are immutable; a correction is a new version, not an
edit; and the compatibility relation is recorded, not inferred from the identifier string.

## 5. Q3 — Alias and resolution behavior

ADR-0006 requires aliases to resolve to the canonical identifier and requires identifiers to
remain durable if hosting or domain arrangements change. Resolution is an operational concern,
but its contract must be normative enough for third parties to depend on.

### Options

- **Q3-A — HTTP permanent redirects.** Alias URLs return `301`/`308` to the canonical URL.
  - Strength: works with any HTTP client and browser; simple to operate.
  - Weakness: `301` lets clients rewrite methods; `308` preserves them. Redirect chains can grow
    and obscure the canonical target.
- **Q3-B — Content negotiation / `303 See Other`.** The alias returns `303` to a resolution
  document or the canonical record.
  - Strength: separates "where the record is" from "what it is".
  - Weakness: more moving parts; clients must follow and interpret.
- **Q3-C — Registry API resolution only.** No HTTP redirects; a resolution API maps aliases to
  canonical identifiers.
  - Strength: rich, machine-readable, versioned responses.
  - Weakness: not usable by a plain link; couples durability to the API service.
- **Q3-D — Hybrid.** Canonical URLs dereference to a machine-readable record; aliases return
  `308` to the canonical URL; a resolution manifest lists canonical identifier, aliases, status
  and supersession.
  - Strength: link-friendly and machine-readable; the manifest gives an auditable mapping.
  - Weakness: the most components to operate and keep consistent.

### Recorded recommendation (accepted as D-015)

**Q3-D.** Use `308` permanent redirects from aliases to canonical URLs, an append-only alias
registry (aliases are never reused or repointed to a different capability), and a machine-readable
resolution manifest that records canonical identifier, aliases, status and supersession. Rationale:
`308` preserves method semantics and works with ordinary links; the manifest makes the mapping
auditable and supports migration. The normative deliverable must also define behavior when the
authority or hosting fails, and must state that resolution identifies a record and does not itself
assert conformance. Preservation and migration arrangements remain tracked under #61.

## 6. Q4 — Identity-coupled relationship semantics

OD-02's register entry names relationship semantics, but the full relationship, hierarchy,
dependency and decomposition model belongs to #15. The identity decision should cover only the
relations that are inseparable from identity, to avoid two competing relationship vocabularies.

### Options

- **Q4-A — Minimal identity relations now, defer the rest to #15.** Define only: `version-of`
  (a version identifies a version of a capability), `alias-of` (an alias denotes the same
  identity), and `supersedes`/`superseded-by` (a capability replaces another but does not inherit
  its identity).
  - Strength: bounded, avoids prejudging #15, prevents the most damaging conflations.
  - Weakness: relationship coverage is incomplete until #15 lands.
- **Q4-B — Full typed relationship model now.** Define hierarchy, dependency, decomposition and
  composition relations in this decision.
  - Strength: one place to look.
  - Weakness: duplicates and prejudges #15 and WS-05; high rework risk.
- **Q4-C — No relationship semantics in identity scope.** Leave all relations to #15.
  - Strength: clean separation.
  - Weakness: leaves the alias/version/supersession distinctions undefined, which are exactly
    where identity conflation happens.

### Recorded recommendation (accepted as D-015)

**Q4-A.** Define only the identity-coupled relations and explicitly defer hierarchy, dependency,
decomposition and composition to #15. Rationale: it prevents the three most likely conflations
(rename mistaken for a new identity, version mistaken for a new capability, supersession mistaken
for identity inheritance) without duplicating #15. Supersession *timing* and lifecycle remain #14's
concern; Q4 fixes only that supersession does not inherit identity. The chosen relation names must
be reconciled with #15's vocabulary before either document is finalized.

## 7. Recommendation summary

| Sub-decision | Recorded recommendation |
|---|---|
| Q1 — Identifier grammar | Q1-B: opaque immutable canonical token, human-readable aliases |
| Q2 — Version identity | Q2-C: immutable version identifier plus explicit compatibility metadata |
| Q3 — Alias and resolution | Q3-D: 308 alias redirects, append-only alias registry, resolution manifest |
| Q4 — Relationship scope | Q4-A: minimal identity relations now; defer the rest to #15 |

These were recommendations when written. **D-015 accepted all four on 2026-12-06**, subject to
the qualifications D-015 states: the exact token grammar and generation remain to be specified
(UUIDv7 and ULID are examples, not selections), the relationship vocabulary must be reconciled
with #15, and operational alias and resolution guarantees remain subject to OD-03.

## 8. Interoperability and compatibility impacts

- **Q1.** An opaque canonical identifier maximizes durability and lets any party compare
  identifiers without a shared name registry. A semantic slug is friendlier to humans but makes
  cross-party comparison depend on naming conventions. Either way, third parties need the
  grammar fixed to mint and validate identifiers.
- **Q2.** Parsing compatibility from a version string creates an interoperability promise that
  the standard must then honor. Explicit metadata avoids promising more than is defined, at the
  cost of one more field for consumers to read.
- **Q3.** HTTP-based resolution is consumable by ordinary tools; an API-only scheme is not.
  A resolution manifest gives auditors a stable mapping but must not be treated as the
  authoritative record.
- **Q4.** A minimal, well-chosen relation set prevents the common identity conflations while
  leaving room for #15 to define the richer model.

## 9. Reversibility and migration

- **Identifier grammar** is effectively irreversible once identifiers are published: changing it
  breaks every external citation. Choose before publication. Q1-B and Q1-C are both hard to
  change later; Q1-A is the hardest to reconcile with rename stability.
- **Version identity** is irreversible for published versions. Adding compatibility metadata
  later is cheaper than changing a version-string contract. Q2-A is the least reversible because
  it bakes compatibility into the identifier.
- **Alias and resolution** can evolve operationally, but aliases must never be repointed or
  reused, so the alias registry's rules are effectively permanent once populated. Adding an API
  later is cheap; changing redirect semantics after clients depend on them is not.
- **Relationship semantics** is the most reversible of the four, which is why Q4-A defers the
  rest to #15.

## 10. Downstream work affected

- **#13** — normative identity model (`docs/ontology/identity.md`) and its examples.
- **#15** — relationship, hierarchy and decomposition model (must align with Q4).
- **#16** — separating capability identity from implementation, release, offering and deployment
  identity.
- **#14** — lifecycle, versioning, compatibility, deprecation and supersession.
- **#33 and #35** — realization/release model and evidence provenance binding.
- Every future catalog entry and any resolution tooling.

## 11. Consequence of deferral

Without this decision, `docs/ontology/identity.md` cannot be finalized; #13's acceptance criteria
stay unmet; #15 and #16 cannot be accepted; and third parties cannot depend on identifiers. The
catalog and resolution work cannot begin. Deferral is acceptable only with a recorded date and
the review trigger that will bring the decision back, per the register's deferral discipline.

## 12. Explicit owner approval requested

On issue #13, the owner is asked to:

1. choose one option for each of Q1–Q4 (or a combination), and
2. state the date and any conditions.

ATHENA will then record the choice as a dated `D-nnn` entry, update ADR-0006 from Proposed to
Accepted where the choice settles it, update this register, and direct the normative drafting of
`docs/ontology/identity.md` under #13. If the owner prefers to defer, a dated deferral with a
review trigger is recorded instead.

## 13. References

- [D-013 — Capability identifier strategy](../../DECISIONS.md)
- [ADR-0006 — Capability Identifier Strategy](../../adr/0006-capability-identifier-strategy.md)
- [Capability Definition, Boundary and Granularity](../../ontology/capability-definition.md) (#12)
- [Requirement Identifiers and Traceability](../../TRACEABILITY.md) (#17, ADR-0007)
- [Owner Decision Register](../OWNER-DECISIONS.md)
- Issue #13 (capability identity), #15 (relationships), #16 (identity separation), #61 (namespace
  authority)

## 14. Provenance and limitations

- **Prepared by:** METIS (planning) with PROMETHEUS (research) input, coordinated by ATHENA.
- **Nature:** informative decision support. It takes no decision and creates no requirement.
- **Review:** this brief has not yet received arm's-length independent review. Any THEMIS or
  APOLLO pass recorded alongside it is a same-harness read-only pass unless a separate reviewer
  is named.
- **Change control:** a decision recorded on #13 supersedes the relevant recommendation here;
  this brief is then retained as decision provenance rather than edited to match the outcome.
