# Capability Definition, Boundary and Granularity

- **Status:** Proposed normative. Every requirement in this document is `proposed`. The
  requirement-identifier convention (ADR-0007, issue #17) is on `main` but remains **Proposed**
  pending owner approval, so identifiers here are provisional. Nothing here is accepted
  normative text until the review gates, owner ratification of the identifier convention and
  the owner decisions in Section 4.1 exist.
- **Workstream:** WS-01 — Capability Ontology and Identity (#5)
- **Issue:** #12 — Define capability, boundary, and granularity normatively
- **Author role:** HEPHAESTUS (drafting) with METIS (decomposition); ATHENA coordinating.
- **Evidence base:** the prior-art research for #11 is on `main` (merged via PR #59). It is
  informative input only; no finding in it is imported as an ICS requirement.

## 1. Scope and reading conventions

This document defines what a capability is, where its boundary lies, and how coarse or fine a
capability may be. It does **not** define identity syntax (#13), lifecycle states (#14),
relationship semantics (#15), classification terms (WS-02), realization or declaration
structure (WS-04), profiles or composition mechanics (WS-05), or assurance (WS-06).

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in
RFC 2119. Normative requirements appear only in Section 2. Sections 3–6 are informative:
they explain, illustrate and record open decisions.

## 2. Normative requirements

Each requirement states one obligation, names its actor and condition, and records a
verification strategy. All are `proposed`.

### ICS-ONT-001 — Capability definition

- **Level:** MUST
- **Statement:** A capability MUST be defined as a technology-independent statement of an externally meaningful ability that specifies (a) the outcome the ability produces and (b) the contract under which it is provided, independent of any implementation, release, offering or deployment that realizes it.
- **Actor:** capability author
- **Condition:** whenever a capability is defined
- **Rationale:** An ability alone is not a contract; a contract without an outcome cannot be observed. Both are required for a capability to be verifiable. (informative)
- **Verification:** review each definition against a four-point checklist — names an ability; names an externally observable outcome; states a contract; contains no implementation, vendor, runtime, model or language reference in its normative text.
- **Trace:** #12; D-004
- **Status:** proposed

### ICS-ONT-002 — Externally observable outcome

- **Level:** MUST
- **Statement:** A capability MUST specify the externally observable outcome through which its result is observed across the capability boundary by a party other than the provider.
- **Actor:** capability author
- **Condition:** whenever a capability is defined
- **Rationale:** An outcome that only the provider can observe cannot be independently verified. (informative)
- **Verification:** each definition names the outcome and the party who can observe it; the traceability check rejects a definition whose only stated outcome is provider-internal.
- **Trace:** #12
- **Status:** proposed

### ICS-ONT-003 — Technology neutrality

- **Level:** MUST NOT
- **Statement:** A capability definition MUST NOT depend on a specific runtime, harness, vendor, model provider, programming language or implementation technology.
- **Actor:** capability author
- **Condition:** in the normative text of a capability definition
- **Rationale:** Coupling a definition to a technology makes substitution impossible and violates D-003. (informative)
- **Verification:** lexical and review check of normative statements for vendor, product, runtime, model and language names; a named technology is permitted only in a clearly informative example.
- **Trace:** #12; D-003
- **Status:** proposed

### ICS-ONT-004 — Implementation independence

- **Level:** MUST
- **Statement:** A capability definition MUST remain valid under substitution of any implementation that satisfies its contract.
- **Actor:** capability author
- **Condition:** whenever a capability is defined
- **Rationale:** The value of a capability is that it can be realized more than once; a definition tied to one implementation is a release description, not a capability. (informative)
- **Verification:** review confirms that at least two materially different implementations could satisfy the stated contract without changing the definition.
- **Trace:** #12; D-004
- **Status:** proposed

### ICS-ONT-005 — Boundary: tools and implementation artifacts

- **Level:** MUST NOT
- **Statement:** A tool, model, library, function or other implementation artifact MUST NOT be defined as a capability.
- **Actor:** capability author
- **Condition:** whenever classifying an entity as a capability
- **Rationale:** Implementation artifacts are one way an ability is realized; equating them with a capability collapses the realization layer. An artifact may be referenced as an implementation or implementation detail under WS-04. (informative)
- **Verification:** the boundary test in Section 3 classifies each candidate. An artifact is rejected because it names no externally observable outcome and states no contract (ICS-ONT-001, ICS-ONT-002, ICS-ONT-009), not because it fails ICS-ONT-004 — an artifact can be perfectly substitutable.
- **Trace:** #12
- **Status:** proposed

### ICS-ONT-006 — Boundary: products, services and offerings

- **Level:** MUST
- **Statement:** A product, service or offering MUST be modeled as a delivery form of a capability, not as the capability itself.
- **Actor:** capability author and delivery publisher
- **Condition:** whenever an entity is packaged for delivery
- **Rationale:** Delivery form is a classification dimension (D-005), not capability identity; the same capability can be delivered as different products or services. (informative)
- **Verification:** boundary test confirms the entity names a packaged delivery rather than an ability and contract; such an entity is mapped to the capability it delivers.
- **Trace:** #12; D-005
- **Status:** proposed

### ICS-ONT-007 — Boundary: workflows and processes

- **Level:** MUST NOT
- **Statement:** A workflow or process MUST NOT be defined as a primitive capability; where a workflow is offered as a capability it is a composite capability under WS-05.
- **Actor:** capability author
- **Condition:** whenever a sequence of steps is proposed as a capability
- **Rationale:** A workflow is a *how*; a capability is a *what*. A workflow can itself provide a composite capability under WS-05, but that is a composition decision, not a primitive definition. (informative)
- **Verification:** boundary test confirms whether the entity names a sequence of steps (workflow) or a single outcome with a contract (capability).
- **Trace:** #12
- **Status:** proposed

### ICS-ONT-008 — Boundary: releases and deployments

- **Level:** MUST
- **Statement:** Capability identity MUST be independent of the identity of any implementation release or deployment that realizes it.
- **Actor:** capability author and implementation publisher
- **Condition:** whenever a release or deployment is described
- **Rationale:** Release and deployment identity change on every build or environment; capability identity must persist across them. (informative)
- **Verification:** review confirms that capability identifiers and release/deployment identifiers are distinct, that no capability identifier is derived from a release tag or environment name, and that no release or deployment identifier is used as a capability identifier. Detail is owned by #16.
- **Trace:** #12; #16
- **Status:** proposed

### ICS-ONT-009 — Granularity unit

- **Level:** MUST
- **Statement:** A capability MUST be defined at the level of exactly one externally meaningful outcome; a definition that bundles two or more independent outcomes MUST be decomposed into separate capabilities or modeled as a composite capability under WS-05.
- **Actor:** capability author
- **Condition:** whenever a capability definition covers more than one outcome
- **Rationale:** Bundled outcomes cannot be verified or replaced independently and produce arbitrary capability counts. (informative)
- **Verification:** each definition states exactly one outcome; a definition with multiple independent outcomes is rejected and referred to decomposition or WS-05 composition.
- **Trace:** #12; #42
- **Status:** proposed

### ICS-ONT-010 — Decomposition criteria

- **Level:** MAY
- **Statement:** A candidate sub-ability MAY be defined as a separate capability only if it (a) has its own externally observable outcome, (b) has its own contract, and (c) can be realized independently of the parent's realization.
- **Actor:** capability author
- **Condition:** when deciding whether to decompose a capability
- **Rationale:** Decomposition is permitted but not required; these three conditions keep decomposition from producing fragments that are not independently meaningful. (informative)
- **Verification:** for each proposed sub-capability, review records that all three conditions hold; a missing condition blocks separate definition.
- **Trace:** #12; #15
- **Status:** proposed

### ICS-ONT-011 — Inclusion and exclusion test

- **Level:** MUST
- **Statement:** A candidate ability MUST be admitted as a capability only if it satisfies ICS-ONT-001 through ICS-ONT-004 and ICS-ONT-009; otherwise it MUST be modeled as an implementation detail, a workflow step, or a composite capability under WS-05.
- **Actor:** capability author
- **Condition:** at admission of any candidate ability
- **Rationale:** A single admission test prevents arbitrary labeling and keeps the catalog boundary defensible. (informative)
- **Verification:** the boundary test in Section 3 is applied and its result is recorded for each candidate.
- **Trace:** #12
- **Status:** proposed

### ICS-ONT-012 — Boundary-relative externality

- **Level:** MUST
- **Statement:** "Externally observable" MUST be interpreted relative to the capability boundary, so an internal-only ability is a capability when a consumer observes its outcome across that boundary.
- **Actor:** capability author
- **Condition:** when classifying an internal-only ability
- **Rationale:** "External" means external to the capability, not external to the organization; otherwise internal platform capabilities could never be defined. (informative)
- **Verification:** each internal-only capability names the consumer that observes its outcome across its boundary.
- **Trace:** #12
- **Status:** proposed

## 3. Boundary decision table (informative)

Apply the rows in order and take the first match. The artifact and realization rows (2 and 5)
take precedence over the outcome row (1), so a substitutable artifact is not admitted merely
because a contract could be written for it.

| Candidate entity | Capability? | Model as | Test that decides |
|---|---|---|---|
| Ability with one observable outcome and a contract | Yes | Capability | ICS-ONT-001, 002, 009 |
| Library, tool, model, function | No | Implementation artifact (WS-04) | ICS-ONT-005 |
| Product, service, packaged offering | No | Delivery form / offering mapped to a capability | ICS-ONT-006 |
| Workflow or process | No as a primitive | Ordered step composition; may provide a composite capability (WS-05) | ICS-ONT-007 |
| Implementation | No | Realization (WS-04) | ICS-ONT-004, 005 |
| Release | No | Release identity, separate from capability (see #16) | ICS-ONT-008 |
| Deployment | No | Deployment identity, separate from capability (see #16) | ICS-ONT-008 |
| Ability visible only inside a system boundary | Possibly | Capability if a consumer observes its outcome across that boundary | ICS-ONT-012 |

## 4. Granularity guidance (informative)

Granularity is bounded by two testable rules, not by a fixed size. ICS-ONT-009 fixes the unit
at one externally meaningful outcome; ICS-ONT-010 fixes when a sub-ability may be split out.
A capability is therefore as coarse as the largest single outcome that can be independently
observed and contracted, and no coarser.

Decomposition is a modeling choice, not a requirement. Two authors may legitimately place the
boundary at different points and still satisfy these rules. What the rules forbid is a
definition that bundles independent outcomes (too coarse) or a fragment with no independent
outcome or contract (too fine).

### 4.1 Owner decision requested — canonical granularity level

The rules above leave one question open that this document does not decide.

- **Decision question:** Should ICS mandate a single canonical granularity level for the
  catalog, or permit context-relative granularity bounded by ICS-ONT-009 and ICS-ONT-010?
- **Context:** Issue #13 lists capability granularity as unresolved. The testable rules here
  constrain granularity but do not fix a canonical level. A fixed level makes catalog
  comparison and counting predictable; a relative level fits domains of very different scale.
- **Options:**
  - **(a) Canonical level.** Define one required granularity (for example, "one
    user-meaningful outcome") and require all catalog entries to match it.
  - **(b) Context-relative (recommended).** Permit authors to place the boundary within the
    ICS-ONT-009/010 constraints, and record the chosen boundary with each definition.
  - **(c) No additional rule.** Keep only ICS-ONT-009/010 and say nothing about a canonical
    level.
- **Recommendation:** (b). It preserves domain fitness while the recorded boundary keeps
  entries comparable, and it can be tightened to (a) later without invalidating conforming
  definitions.
- **Interoperability and compatibility impact:** (a) gives the strongest cross-domain
  comparability but risks rejecting legitimate entries; (b) accepts variation but requires
  the boundary to be recorded; (c) leaves comparability undefined.
- **Reversibility:** (b) → (a) is a tightening that can grandfather existing entries; (a) →
  (b) is a relaxation and is harder to apply retroactively. (b) is the safer first choice.
- **Downstream work affected:** #13 identity, #15 relationships and decomposition, WS-02
  taxonomy, WS-05 composition.
- **Consequence of deferral:** Catalog-wide capability counting and comparison stay
  provisional; identity work (#13) can proceed but cannot promise cross-catalog comparability.
- **Owner approval requested:** choose (a), (b) or (c). No option is treated as decided; the
  examples in this document are consistent with any of the three.

## 5. Requirement traceability (informative)

| Requirement | Issue | Motivating source | Status |
|---|---|---|---|
| ICS-ONT-001 | #12 | D-004; this document §2 | proposed |
| ICS-ONT-002 | #12 | this document §2 | proposed |
| ICS-ONT-003 | #12 | D-003 | proposed |
| ICS-ONT-004 | #12 | D-004 | proposed |
| ICS-ONT-005 | #12 | this document §3 | proposed |
| ICS-ONT-006 | #12 | D-005 | proposed |
| ICS-ONT-007 | #12 | this document §3 | proposed |
| ICS-ONT-008 | #12, #16 | this document §3 | proposed |
| ICS-ONT-009 | #12, #42 | this document §4 | proposed |
| ICS-ONT-010 | #12, #15 | this document §4 | proposed |
| ICS-ONT-011 | #12 | this document §2 | proposed |
| ICS-ONT-012 | #12 | this document §2 | proposed |

Identifiers use the `ICS-<AREA>-<NNN>` form proposed in #17, with `ONT` proposed as the WS-01
area code. The scheme is **not yet owner-ratified**: `docs/TRACEABILITY.md` and ADR-0007 are on
`main` (merged via PR #60) but ADR-0007 remains **Proposed**. Every identifier here is therefore
provisional and may be renumbered if #17 changes the scheme. All requirements are `proposed`.

## 6. Open questions and next steps

1. Owner decision on canonical granularity level (Section 4.1).
2. Independent THEMIS review and APOLLO verification of this document at its exact commit.
3. Terminology reconciliation is **not complete**. The candidate register
   `docs/ontology/TERMINOLOGY.md` is on `main` (merged via PR #60) but remains an unratified
   candidate register, so there is no owner-approved vocabulary to reconcile against yet.
   `offering`, `deployment` and `delivery form` have no definition in `docs/DOMAIN-MODEL.md` or
   ADR-0002 and are working terms only.
4. `docs/DOMAIN-MODEL.md` describes a capability by "observable outcome**s**" (plural), while
   ICS-ONT-009 requires exactly one outcome. The conflict is unresolved and must be settled in
   #17 or by a domain-model change before either text is treated as agreed vocabulary.
5. ICS-ONT-001 requires a contract without defining one. The contract content model belongs to
   WS-03 (#26, #27); this document does not decide it.
6. #13 may now use this definition as its prerequisite; identity syntax remains out of scope
   here.
