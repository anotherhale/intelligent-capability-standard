# OD-07 Decision Brief — Profile Inheritance and Composition Semantics


> **Archive status (2026-12-08):** This is a historical, informative decision brief, preserved to retain the options, analysis and recommendations available when the owner decision was prepared. The active decision request is superseded. **D-021** is the authoritative accepted decision; it controls wherever this brief differs. The owner approval is recorded on [issue #45](https://github.com/anotherhale/intelligent-capability-standard/issues/45#issuecomment-7507254860). No option or recommendation below should be treated as independently selected by this brief. Historical references to the decision being open describe the state when the brief was prepared, not the current state.

> **Status:** Informative decision brief. Prepared by METIS (planning) with PROMETHEUS
> (research) input during an ATHENA coordination run. **This document remains an informative decision brief and is not itself normative. The owner recorded decisions on issue #45 on 2026-12-07; the accepted directions and remaining open items are summarized in §16 and recorded in D-021. These decisions authorize only the drafting and governance work explicitly described in §16.
>
> - **Decision owner:** ICS project owner
> - **Decision issue:** #45 (WS-05)
> - **Register entry:** OD-07 in [`docs/planning/OWNER-DECISIONS.md`](../OWNER-DECISIONS.md)
> - **Depends on:** #40 (normative profile model and profile classes), #42 (capability
>   composition model), OD-02 (capability identity and version identity, #13),
>   OD-05 (controlled-vocabulary governance, #21)
> - **Grounded in:** [WS-05 profile and composition prior-art research](https://github.com/anotherhale/intelligent-capability-standard/blob/257770a59c6db25cf5e9250a35cf39eb24ecbc13/docs/research/profile-composition-prior-art.md)
>   (#39; delivered on open PR #70, not yet on `main`)

## 1. Decision question

Is profile inheritance permitted, who resolves conflicts, are partial profiles valid, what does
composition mean, and where does standards authority end and runtime resolution begin? The
question has six coupled parts. Each is a separate choice; the owner may answer them
independently.

| Sub-decision | Question |
|---|---|
| Q1 | May a profile inherit from another profile, and if so may it only narrow the base or also extend it? |
| Q2 | When two profiles impose incompatible constraints, who decides the outcome, and by what rule — rejection, precedence, detection-only, or runtime choice? |
| Q3 | Is a profile that addresses only part of its base requirement set a valid artifact, and if so how is its scope recorded? |
| Q4 | What does composing profiles mean — conjunction of constraints, overlay with precedence, or a two-level relation-plus-policy model? |
| Q5 | Which parts of composition semantics are normative, and which belong to runtime resolution and enforcement? |
| Q6 | Do profiles reuse the capability identity and version discipline of OD-02, or carry a separate identity scheme? |

## 2. Context and constraints

- **WS-05 has two normative prerequisites.** The profile model and profile classes are #40's
  work, and the capability composition model is #42's. This brief records the *architectural
  choices* that bound both; it does not define the classes, the composition schema, or the
  constraint fields. Issue #45 itself is blocked by #40 and #42, so a decision recorded here is
  direction for those issues, not a substitute for them.
- **Profiles cannot silently weaken guarantees (ARCHITECTURE design rule).** The architecture
  already states that profiles cannot silently weaken normative guarantees. Any option that
  permits a later or higher-precedence profile to relax a mandatory guarantee without recording
  the loss conflicts with that rule and with the assurance chain in
  [ADR-0003](../../adr/0003-assurance-and-certification-separation.md).
- **Prior art has no dominant conflict strategy.** The #39 research (§4) identifies three
  distinct strategies — reject with explanation (OSGi, Cargo, PubGrub), precedence
  (XACML combining algorithms, CSS cascade), and detect-only (OWL, SHACL) — and records that no
  single strategy is dominant. Rejection is safest but least usable; precedence is usable but
  hides contradictions; detection defers the choice to the consumer.
- **Conjunction is the only monotone composition rule.** The research (§6) shows that
  intersection of constraints is the only rule where adding a member can never weaken the
  result. Overlay with precedence is the only rule that composes conflicting inputs without
  failing. Real systems mix both, which is why a two-level model may be more faithful than a
  single rule.
- **Restriction-only is dominant but not universal.** XSD derivation by restriction and FHIR
  `derivation = constraint` make narrowing a hard invariant; FHIR extensions still add elements,
  so a strict restriction-only rule is a design choice that needs a declared escape hatch
  (research §1).
- **Partial conformance is well established.** OGC conformance classes let an implementation
  claim a declared subset of requirements; that is the closest prior art for a valid partial
  profile (research §1, §8).
- **Capability identity is unresolved (OD-02, #13).** The research (§2) notes that
  OSGi-style resolution works because capabilities carry a machine-comparable version algebra.
  ICS identifiers are opaque URIs without a settled version grammar, so profile identity cannot
  be finalized independently.
- **Vocabulary governance is OD-05's question.** Whether profile classes and constraint kinds
  form an open or closed vocabulary is settled under #21. This brief only states how the
  composition *mechanism* relates to that governance.
- **Technology neutrality (D-003).** No option may depend on a runtime, harness, vendor, model
  provider or registry technology. A resolution algorithm is a runtime concern; the semantics it
  implements are a standards concern.
- **A declaration is not proof (D-006).** A valid composed profile proves the profile artifact is
  internally consistent. It does not prove any implementation conforms to it, and a runtime that
  enforces an envelope produces observations, not normative evidence.

## 3. Q1 — Inheritance and extension

### Options

- **Q1-A — Single-chain restriction-only derivation.** A profile derives from exactly one base
  and may only narrow it: tighten constraints, reduce optionality, restrict value ranges. It
  cannot add requirements or widen a constraint. Declared extensions live in a reserved,
  non-normative namespace and never change ICS meaning.
  - Strength: monotonicity is mechanically checkable; adding derivation cannot weaken a
    guarantee; matches XSD restriction and FHIR constraint derivation; keeps the assurance chain
    intact.
  - Weakness: inflexible for legitimate additions; a genuinely new requirement needs a new base
    or an extension, not a derived profile.
- **Q1-B — Multiple inheritance with a declared conflict algorithm.** A profile may derive from
  several bases; an explicit algorithm resolves collisions.
  - Strength: composition flexibility; supports cross-cutting profiles.
  - Weakness: diamond and ordering problems; the algorithm becomes part of the standard; harder
    to verify and explain.
- **Q1-C — Free extension.** A profile may add requirements and relax constraints.
  - Strength: maximally expressive; accommodates domain additions without a new base.
  - Weakness: breaks monotonicity; enables silent weakening; derived profiles become
    non-comparable and conformance claims become ambiguous.
- **Q1-D — No inheritance; composition only.** Profiles are flat and combined only by
  composition.
  - Strength: simplest semantics; one level to reason about.
  - Weakness: duplication across near-identical profiles; the research (§7.7) records profile
    proliferation as the predictable result.

### Recorded recommendation

**Q1-A.** Single-chain, restriction-only derivation, with a declared, non-normative extension
namespace as the escape hatch. This is the only option that makes "a derived profile cannot
weaken its base" mechanically checkable, and it keeps profile conformance composable with the
assurance separation in ADR-0003. The escape hatch answers the research's disconfirming evidence
(FHIR extensions add elements) without allowing a derived profile to silently change meaning.
This recommendation depends on #40 choosing a profile model that supports a single base.

## 4. Q2 — Conflict-resolution authority and precedence

### Options

- **Q2-A — Reject with an explanation.** Composition is conjunctive and has no implicit
  precedence. A composition whose constraints cannot all hold is invalid; the resolver reports
  the conflicting pair or minimal unsatisfiable set.
  - Strength: no silent weakening; monotone; the safe default; matches OSGi/Cargo/PubGrub.
  - Weakness: rejects legitimate partial overlap; explanation quality becomes a usability
    requirement; may push authors to informal overrides.
- **Q2-B — Declared precedence.** A composed profile may carry an explicit, ordered
  precedence rule (for example most-specific-wins or a named priority list), recorded in the
  profile artifact.
  - Strength: composes genuinely conflicting inputs without failing; familiar from XACML and
    CSS.
  - Weakness: hides contradictions; requires someone with authority to assign precedence;
    a precedence rule can weaken a mandatory guarantee unless constrained.
- **Q2-C — Detect-only.** The standard requires inconsistency to be reported, and resolution is
  left to the consumer or runtime.
  - Strength: no premature authority; the standard stays declarative.
  - Weakness: two conforming implementations can disagree about the same composition and both
    be "right"; the outcome is implementation-defined.
- **Q2-D — Runtime decides by default.** Conflicts are resolved by the runtime at selection
  time.
  - Strength: maximum operational flexibility.
  - Weakness: cedes standards authority to runtime behaviour; directly conflicts with D-003 and
    the ICS/runtime boundary in [`docs/ARCHITECTURE.md`](../../ARCHITECTURE.md).

### Recorded recommendation

**Q2-A as the default, with Q2-B available only as an explicitly declared policy.** A
composition with incompatible constraints is invalid and is rejected with an explanation. Where
an author intends override, the composed profile declares the precedence rule explicitly, the
rule is recorded in the profile identity, and it cannot relax a mandatory guarantee without
recording that relaxation as an explicit, visible change. This keeps the safe default safe and
makes the risky path visible. Conflict-rule authority belongs to the standard; the choice to
invoke an override belongs to the profile author, not the runtime.

## 5. Q3 — Partial profile validity

### Options

- **Q3-A — Partial profiles are invalid.** A profile must address the full base requirement set,
  or mark each unaddressed requirement non-applicable with a justification.
  - Strength: no ambiguity about coverage; a valid profile is a complete statement.
  - Weakness: onerous for narrow use cases; encourages false "not applicable" claims.
- **Q3-B — Declared scope with per-class conformance.** A profile is a valid artifact when the
  subset of requirements it addresses is declared explicitly, and conformance is claimed per
  declared class (the OGC pattern).
  - Strength: partial conformance is first-class and auditable; scope is visible; matches
    established practice.
  - Weakness: requires a declared-scope field and a check that the declaration matches the
    content; a consumer must read the scope, not just the profile name.
- **Q3-C — Draft or incomplete status.** Partial profiles are permitted with a status marker and
  cannot be used for conformance claims.
  - Strength: supports work in progress.
  - Weakness: blurs the line between a valid partial artifact and an unfinished one; status can
    be forgotten.
- **Q3-D — One profile per scope; no partial profiles.**
  - Strength: each artifact is complete for its scope.
  - Weakness: proliferation; overlapping profiles with no relation between them.

### Recorded recommendation

**Q3-B.** A partial profile is a valid artifact only when its scope is declared explicitly and
its conformance claims are made per declared class. The failure mode to prevent is *silent
omission*: a profile that simply leaves a base requirement out and is then read as if it covered
it. Declared scope makes omission visible. Under Q1-A this is a declared scope, not a widening:
an unaddressed requirement is neither tightened nor relaxed, and it must not be read as
satisfied. Draft status (Q3-C) may still exist as a lifecycle state, but it is orthogonal to
validity.

## 6. Q4 — Composition semantics

### Options

- **Q4-A — Conjunction only.** A composed profile holds the intersection of all member
  constraints.
  - Strength: monotone and predictable; adding a member never weakens the result.
  - Weakness: cannot express alternatives, defaults or intentional override; any contradiction
    is fatal.
- **Q4-B — Overlay with precedence.** Later or higher-precedence members override earlier ones.
  - Strength: practical for layered policy; familiar.
  - Weakness: hides contradictions and can silently weaken guarantees.
- **Q4-C — Two-level model: composition relation plus optional conflict policy.** The
  composition relation is conjunction by default; an explicit conflict policy (Q2-B) may be
  declared where override is intended, and the result must remain monotone with respect to
  mandatory guarantees.
  - Strength: faithful to practice (XACML composes by conjunction and resolves rule conflicts by
    algorithm; FHIR derived profiles are conjunctive with slicing); keeps the default safe.
  - Weakness: two concepts to specify and teach; the conflict policy needs its own rules.
- **Q4-D — No composition semantics at v0.1.** Profiles are independent artifacts.
  - Strength: no premature commitment.
  - Weakness: blocks #42 and #43, and leaves WS-05 without its central concept.

### Recorded recommendation

**Q4-C.** Composition is conjunctive by default, with an optional, explicitly declared conflict
policy for intended override. This separates the two things prior art conflates — the
composition relation and the conflict rule — and keeps the monotone default that the assurance
chain depends on. The composition model itself (#42) decides the artifact fields; this option
fixes only the semantics those fields must carry.

## 7. Q5 — Standards versus runtime boundary

### Options

- **Q5-A — Standards specify the full resolution algorithm and its outputs.** Every resolver
  produces the same selection and the same explanation format.
  - Strength: maximum interoperability and reproducibility.
  - Weakness: over-specifies implementation; freezes algorithms that may need to evolve;
    conflicts with D-003 and the architecture's runtime boundary.
- **Q5-B — Standards define declarative composition semantics, validity and conflict rules;
  runtime implements selection, resolution and enforcement.** A runtime may refuse an invalid
  composition, must not silently weaken or reinterpret it, and its observations are not
  normative evidence.
  - Strength: keeps the contract stable while allowing implementation freedom; preserves D-003,
    D-006 and the ICS/runtime boundary.
  - Weakness: conformance of a runtime is judged against the semantics, not a prescribed
    algorithm; assessment needs test specifications (WS-06).
- **Q5-C — Standards define only artifact syntax; all semantics are runtime-defined.**
  - Strength: minimal standard.
  - Weakness: no interoperability guarantee; every runtime can mean something different.
- **Q5-D — No statement.** The boundary stays implicit.
  - Strength: none beyond avoiding a decision.
  - Weakness: the ambiguity is exactly what the research records as failure mode 8
    (declared-but-unenforced envelope) and failure mode 3 (ambiguity resolved by accident).

### Recorded recommendation

**Q5-B.** The standard defines what a valid composition means and which conflicts are errors;
runtime implements selection, resolution and enforcement. A runtime that enforces a declared
operating envelope is performing an implementation concern, and its observations are evidence
inputs, not normative conclusions. This is the only option consistent with D-003, D-006 and the
architecture's statement that runtime observations are not automatically normative evidence.

## 8. Q6 — Profile identity and version

### Options

- **Q6-A — Profiles reuse the OD-02 capability identity and version discipline**, with profile
  identity distinct from capability and implementation identity.
  - Strength: one identity model to learn and govern; consistent with
    [`docs/DOMAIN-MODEL.md`](../../DOMAIN-MODEL.md).
  - Weakness: depends entirely on OD-02, which is unresolved; a profile version grammar may
    differ from a capability version grammar.
- **Q6-B — Profiles have a separate identity scheme.**
  - Strength: can be tailored to profile lifecycle (supersession, withdrawal).
  - Weakness: a second namespace and resolution mechanism to govern; risks collision with OD-03.
- **Q6-C — Defer profile identity until OD-02 and #40 are settled.**
  - Strength: no premature grammar.
  - Weakness: profiles cannot be published or cited stably in the interim.

### Recorded recommendation

**Q6-A, deferred in detail.** Profiles should reuse the identity discipline once OD-02 is
decided, with profile identity kept distinct from capability identity (research §1 records that
FHIR and OGC publish profile identity and version as first-class artifacts). This brief does
not fix a grammar; the exact syntax follows OD-02 and #40. Q6 is recorded here so the coupling is
visible rather than discovered later.

## 9. Recommendation summary

| Sub-decision | Recorded recommendation |
|---|---|
| Q1 — Inheritance | Q1-A: single-chain, restriction-only derivation; reserved non-normative extension namespace |
| Q2 — Conflict resolution | Q2-A default rejection with explanation; Q2-B only as an explicitly declared, recorded policy that cannot silently weaken a mandatory guarantee |
| Q3 — Partial validity | Q3-B: partial profile valid when scope is declared and conformance is claimed per class; silent omission invalid |
| Q4 — Composition semantics | Q4-C: conjunctive by default, optional explicit conflict policy for intended override |
| Q5 — Standards/runtime boundary | Q5-B: standard defines semantics and validity; runtime implements selection, resolution and enforcement without silent weakening |
| Q6 — Profile identity | Q6-A: reuse the OD-02 identity discipline, profile identity distinct; grammar deferred to OD-02 and #40 |

These are recommendations, not selections. The owner may choose any option per sub-decision.

## 10. Interoperability and compatibility impacts

- **Q1.** Restriction-only derivation makes a derived profile's guarantees a subset of its
  base's, so a consumer can rely on the base and be safe. Free extension (rejected) would make
  two profiles with the same name and different guarantees indistinguishable.
- **Q2.** Rejection with explanation gives two parties the same verdict on the same composition.
  Precedence makes composition succeed but lets two parties read the result differently unless
  the precedence rule travels with the profile. Detection-only makes the outcome depend on the
  consumer.
- **Q3.** Declared scope lets a consumer compare a profile's claims with its coverage; silent
  omission produces false assurance.
- **Q4.** Conjunction keeps composed guarantees monotone; overlay can produce a composition
  weaker than one of its members, which breaks cross-party assurance.
- **Q5.** A declarative standard lets independent runtimes interoperate on meaning while
  differing in algorithm; a prescribed algorithm would force identical implementations.
- **Q6.** Reusing one identity discipline lets a profile be cited and resolved with the same
  machinery as a capability; a second scheme doubles the governance surface.

## 11. Reversibility and migration

- **Q1** inheritance rules are hard to withdraw once profiles are published and derived from
  them; restriction-only is the cheaper direction because a later relaxation can grandfather
  existing derived profiles, whereas tightening after free extension would invalidate them.
- **Q2** a default of rejection can be relaxed later by adding an optional declared policy; a
  default of precedence or runtime choice cannot be tightened without breaking existing
  compositions.
- **Q3** partial validity is cheaper to relax (allow more declared scope) than to tighten after
  profiles have claimed coverage they do not have.
- **Q4** conjunction is the reversible base; adding an explicit conflict policy later is
  additive. Starting with overlay and removing it is a breaking change.
- **Q5** a declarative standard can add normative constraints on runtime behaviour later; a
  prescribed algorithm cannot be un-prescribed cheaply.
- **Q6** a profile identity grammar is expensive to change after profiles are published; it
  should follow OD-02 rather than pre-empt it.

## 12. Downstream work affected

- **#40** — normative profile model and profile classes (Q1, Q3 decide the class structure).
- **#41** — profile inheritance and constraint composition (Q1 decides the derivation model).
- **#42** — capability composition model (Q4 decides the composition semantics).
- **#43** — compatibility, conflict detection and incomplete-composition resolution (Q2 and Q3
  decide the rules).
- **#44** — representative examples (must include a satisfiable composition, an unsatisfiable
  one with an explanation, and a partial profile with declared scope, per research §8).
- **#45** — the ADR (ADR-0010) this brief feeds.
- **WS-06 conformance profiles (#48–#54)** — conformance claims are made against profiles, so
  Q3 and Q5 bound what a conformance claim can mean.
- **OD-02 (#13)** — Q6 depends on capability identity and version semantics.
- **OD-05 (#21)** — the profile-class and constraint-kind vocabulary must not contradict
  vocabulary governance.
- **OD-06 (#31)** — if profile artifacts are machine-readable, their schema designation and
  validation follow OD-06.

## 13. Consequence of deferral

Without this decision, WS-05 normative work cannot start: #40 cannot fix profile classes, #41
cannot fix derivation, #42 cannot fix composition, and #43 cannot fix conflict handling. Examples
(#44) can be drafted illustratively but cannot be cited as conforming. WS-06 conformance
profiles inherit the same block. Deferral is acceptable only with a recorded date and the review
trigger that will bring the decision back, per the register's deferral discipline.

## 14. Explicit owner approval requested

On issue #45, the owner is asked to:

1. choose one option for each of Q1–Q6 (or a combination), and
2. state the date and any conditions.

ATHENA will then record the choice as a dated `D-nnn` entry, create or amend ADR-0010 as
proposed under #45, update this register, and direct the normative drafting in #40–#44. Because
#45 is blocked by #40 and #42, a recorded choice here is direction for those issues; it does not
by itself close #45 or make any profile artifact normative. If the owner prefers to defer, a
dated deferral with a review trigger is recorded instead.

## 15. References

- [WS-05 profile and composition prior-art research](https://github.com/anotherhale/intelligent-capability-standard/blob/257770a59c6db25cf5e9250a35cf39eb24ecbc13/docs/research/profile-composition-prior-art.md)
  (#39; delivered on open PR #70, not yet on `main`)
- [Owner Decision Register](../OWNER-DECISIONS.md)
- [D-003 — technology neutrality](../../DECISIONS.md), [D-005 — orthogonal classification](../../DECISIONS.md),
  [D-006 — evidence over declaration](../../DECISIONS.md), [D-008 — assurance states](../../DECISIONS.md)
- [ADR-0003 — assurance, conformance and certification separation](../../adr/0003-assurance-and-certification-separation.md)
- [`docs/ARCHITECTURE.md`](../../ARCHITECTURE.md) — profiles cannot silently weaken normative guarantees
- [`docs/DOMAIN-MODEL.md`](../../DOMAIN-MODEL.md) — profile and composition concepts
- [`docs/profiles/README.md`](../../profiles/README.md)
- Issues #39 (research), #40 (profile model), #41 (inheritance), #42 (composition),
  #43 (conflict and compatibility), #44 (examples), #45 (this decision), #48–#54 (WS-06),
  #13 (identity), #21 (vocabulary governance), #31 (schema designation)

## 16. Owner decision record (2026-12-07)

**Owner approval:** [Issue #45 owner-decision record](https://github.com/anotherhale/intelligent-capability-standard/issues/45#issuecomment-7507254860). See [D-021 in the decision record](../../DECISIONS.md).

The owner accepted all six sub-decisions:

1. **Q1 — Single-parent, restriction-only inheritance.** A child may narrow, strengthen, or further constrain inherited requirements but cannot silently weaken, remove, or override them. Inheritance remains traceable to originating requirements.
2. **Q2 — Conflicts invalidate composition unless an explicit normative ICS rule resolves them.** Conflicts are detected, not silently resolved. Mandatory inherited requirements cannot be overridden through informal precedence. Validation identifies conflicting requirements and origins.
3. **Q3 — Partial profiles within declared scope.** Profiles identify their intended scope, dimensions, and requirements. Unaddressed dimensions are not implicitly satisfied. Partial profiles cannot claim comprehensive conformance; claims identify the exact profile and scope assessed.
4. **Q4 — Conjunctive composition by default.** All applicable requirements from participating profiles apply. Composition cannot silently discard or weaken requirements. The result retains traceability to all contributing profiles and requirements.
5. **Q5 — ICS defines enforcement obligations; implementations choose mechanisms.** ICS defines required outcomes, not a prescribed architecture. Implementations provide verifiable evidence. Conformance evaluates outcomes and evidence, not adherence to a preferred architecture. Undemonstrated enforcement cannot support the corresponding assurance or conformance claim.
6. **Q6 — Globally unique identifiers and immutable versioned definitions.** Every profile has a persistent globally unique identifier and immutable published version. Normative changes require a new version. Composed profiles identify exact contributing versions; historical assessments retain exact profile-version references. Identity follows ICS governance and remains subject to OD-03.

**Authority and implementation boundary:** These decisions authorize normative drafting and reconciliation with the profile model and composition work. They do not select a runtime implementation or authorize catalog/runtime implementation. Where this section differs from the earlier recorded recommendations, this owner decision controls.

## 17. Provenance and limitations

- **Prepared by:** METIS (planning) with PROMETHEUS (research) input, coordinated by ATHENA.
- **Nature:** informative decision support. It takes no decision and creates no requirement.
- **Evidence:** grounded in the #39 prior-art research. That research's source dates carry
  `(verify)` marks where not re-fetched; this brief makes no new external factual claim.
- **Source status:** the #39 research is delivered on open PR #70 and is not yet merged to
  `main`. This brief cites it as the current evidence base; if #70 changes before merge, the
  citations here are reconciled at that point.
- **Dependency limitation:** #45 is blocked by #40 and #42, which are unstarted. The
  recommendations here are therefore direction, not a resolved model, and must be reconciled
  with those issues when they are drafted.
- **Review:** this brief has not yet received arm's-length independent review. Any THEMIS or
  APOLLO pass recorded alongside it is a same-harness read-only pass unless a separate reviewer
  is named.
- **Change control:** a decision recorded on #45 supersedes the relevant recommendation here;
  this brief is then retained as decision provenance rather than edited to match the outcome.
