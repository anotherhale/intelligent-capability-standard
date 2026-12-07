# Prior Art: Profiles, Capability Selection, and Composition Resolution

- **Status:** Informative. This document records research findings only. It does **not** define ICS requirements, adopts no external profile model, and specifies no resolver.
- **Workstream:** WS-05 — Profiles and Composition Semantics (#9)
- **Issue:** #39 — Research: profiles, capability selection, conformance profiles, and composition resolution
- **Author role:** PROMETHEUS (research), with METIS decision framing; ATHENA coordinating.
- **Research date:** 2026-12-07
- **Normative transfer:** None. No finding here becomes an ICS requirement without a separate normative issue, THEMIS review, APOLLO verification and an owner decision.

## How to read this document

Each section compares materially different models or approaches and records what each does well, what it does not cover, and the confidence in the claim. Confidence is qualified as:

- **High** — the source's scope and central mechanism are stable and widely documented.
- **Medium** — the source is real and relevant, but a detail (edition, exact term, current status) should be re-verified before it is relied on.
- **Low** — the source is emerging, contested, or the claim is an interpretation.

Publication dates and editions were recorded from the sources' own documents where known with confidence. Where a date or edition could not be confirmed in this run it is marked **(verify)**. APOLLO should confirm every date and edition before #39 is accepted.

The document is decision input, not a decision. It ends with open questions for the owner and with the implications each finding has for WS-05 items #40–#45. It does not choose profile classes, inheritance rules or conflict-resolution semantics.

---

## 1. Profiles as constrained subsets of a base specification

The most common use of "profile" in standards is a named, published restriction of a base specification that narrows choices without adding new subject matter. The table compares how several mature bodies define and bind that restriction.

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Media profiles and levels | ITU-T H.264 \| ISO/IEC 14496-10; MPEG-4 Part 2 | 2003 (H.264 first edition); later amendments | A profile names a set of coding tools; a level bounds quantitative parameters (resolution, bit rate) | Profile and level are orthogonal: *which* features vs *how much*; conformance is mechanically decidable | Media-codec specific; no identity, provenance or lifecycle rules | High |
| XSD derivation by restriction | W3C XML Schema 1.1 | 2009 (1.1); 2004 (1.0) | A type may restrict another by narrowing facets, occurrence ranges and content; derivation chains are single-parent | Formal, checkable subtyping; "restriction only tightens" is an explicit invariant | Only constrains structure; no notion of requirement text, evidence or assessment | High |
| HL7 FHIR profiling | HL7 | R4 (2019); R5 (2023) | `StructureDefinition` with a `derivation` of `constraint`; derived profiles may further constrain; `mustSupport`, slicing, invariants | Widely used at scale; explicit conformance verbs; publishes profile identity and version | Healthcare data model; inheritance is single-chain; conflicting derived profiles are not resolved by the base standard | High |
| OGC conformance classes | Open Geospatial Consortium | ongoing, e.g. OGC API — Features Part 1 (2019–) | A standard declares conformance classes; an implementation claims the classes it satisfies and is tested per class | Native partial conformance: an implementation can be conformant to a declared subset | Claims are per class, not per constraint; no cross-standard composition rule | High |
| ISO/IEC 17007 conformity-assessment drafting guidance | ISO/CASCO | 2009 | Guidance for writing normative documents whose requirements are objectively assessable | Links requirement phrasing to assessability | Guidance, not a profile model | Medium |
| IETF "profile" usage (e.g. profiles of a base protocol) | IETF | various RFCs | A profile fixes options of a base protocol for a usage domain | Lightweight; deployment-driven | No common meta-model; each RFC defines its own rules | Medium |

**Observation.** Mature practice separates three things that ICS currently keeps in one word: (a) the *base* that supplies meaning, (b) the *profile* that restricts or selects within it, and (c) the *level* or *class* that bounds quantitative parameters. H.264 and XSD both make restriction-only a hard invariant: a profile cannot add capability, only narrow it. FHIR and OGC both publish profile identity and version as first-class artifacts, which is consistent with `docs/DOMAIN-MODEL.md`, where profile ID/version is a separate identity from capability and implementation identity.

**Disconfirming evidence.** Restriction-only is the dominant model, but it is not universal: FHIR extensions *add* elements, and some IETF profiles define behaviour that has no base-protocol counterpart. A strict restriction-only rule for ICS would therefore be a design choice, not a derivation from prior art, and would need an escape hatch for declared extensions.

---

## 2. Capability selection and capability-based planning

ICS profiles will be used to select capabilities for a context. Prior art on selecting among capabilities comes mostly from planning and portfolio practice rather than from data modelling.

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Capability-based planning | Defence and enterprise architecture practice (DoDAF; UK MoD; TOGAF) | 2000s–present | Start from required outcomes, map to capability needs, then to candidate solutions; assess gaps and redundancies | Outcome-first; tolerates multiple providers for one need | Organizational, not machine-checkable; selection stays judgemental | Medium |
| OSGi capability-based resolution | OSGi Alliance | OSGi Core R4.3 (2011) onward | Bundles declare provided and required *capabilities* with attributes; the resolver selects a consistent wiring set | Literal capability-based selection with version ranges and attribute filters; solvable and reproducible | Java-module scoped; requirements are namespace/attribute expressions, not outcomes | High |
| Feature-model configuration | Software product-line research (see §3) | 1990–present | A configuration selects features; validity is defined by the model's cross-tree constraints | Selection and validity are one artifact; analysis is automated | Selection is over features of one product line, not over independent providers | High |
| Multi-criteria decision analysis (MCDA) | Operations research (e.g. AHP, TOPSIS) | 1970s–present | Score alternatives against weighted criteria, then rank | Explicit trade-off handling; auditable weights | Weights are subjective; no notion of conformance or evidence | Medium |
| Market/registry search with filters | Package registries (npm, Maven, PyPI), app stores | 2000s–present | Declared metadata (tags, version, platform) filters candidates; user or tool chooses | Cheap, decentralized, widely understood | Metadata is self-declared and unverified; no guarantee the candidate satisfies the need | High |

**Observation.** Prior art separates *selection* (choosing a candidate for a context) from *conformance* (whether the chosen candidate meets a stated requirement set). OSGi is the closest analogue to ICS intent because it treats capabilities as declared, versioned, and resolvable, and because its resolver produces a *consistent set* rather than a single winner. Registries and app stores show the failure mode of the alternative: self-declared metadata plus ranking, with no resolution guarantee.

**Disconfirming evidence.** OSGi-style resolution works because every capability is expressed in a machine-comparable namespace with a version algebra. ICS capability identity is not yet settled (OD-02, #13), so a comparable resolution model cannot be assumed; if ICS identifiers remain opaque URIs without a version algebra, resolution must fall back to declared relationships and profile constraints.

---

## 3. Feature models and constraint composition

Feature models are the best-documented formalism for "a profile is a set of choices subject to constraints".

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| FODA feature models | Kang et al., SEI technical report CMU/SEI-90-TR-21 | 1990 | Feature tree with mandatory/optional/alternative-or groups plus cross-tree constraints | Original, widely taught; separates variability structure from constraints | Boolean selection only; no quantitative parameters | High |
| Cardinality-based feature models | Czarnecki, Helsen, Eisenecker | 2005 | Feature groups carry lower/upper cardinality; enables cloning and multi-instance composition | Expresses "at least two of these" and repeated composition | Cardinality clones complicate analysis; tool support uneven | Medium |
| Staged/hierarchical configuration | Czarnecki et al.; product-line practice | 2005– | Configuration proceeds in stages by role (domain engineer, application engineer, user) | Matches layered governance: some choices fixed early, some late | Stage boundaries are a process choice, not a semantic one | Medium |
| SAT/BDD-based feature-model analysis | Benavides et al. (survey, *Information Systems*) | 2010 | Translate model to propositional logic; decide validity, dead features, false optional | Decidable and fast; detects contradictions mechanically | Exponential worst case; explanations for unsatisfiability are often opaque | High |
| Kconfig constraint language | Linux kernel build system | 2000s–present | Symbolic options with `depends on`, `select`, `default`, tri-state values | Proven at very large scale; readable constraints | `select` can force values and create hidden conflicts; no standard meta-model | High |
| Configuration languages (CUE, Dhall, Jsonnet) | Vendor/community projects | 2019–present | Types and constraints over data; unification/merge as composition | Constraint and data in one language; merge is defined | General-purpose languages; no standard or assurance semantics | Medium |

**Observation.** Feature-model research supplies the only well-tested vocabulary for the questions in #45: a *valid* configuration is one that satisfies the model; *dead* choices are those no valid configuration can contain; *false optional* choices are declared optional but forced. SAT-based analysis shows that validity and conflict detection can be mechanical, but also that explaining *why* a configuration is invalid is a separate, harder problem. Kconfig's `select` is a documented lesson: an implicit forcing mechanism creates conflicts that the user cannot see locally.

**Disconfirming evidence.** Feature models assume a closed world with a fixed feature set and a single owner of the model. ICS profiles are expected to be authored by different parties and composed across organizational boundaries, which breaks the closed-world assumption and is closer to the dependency-resolution problem in §4.

---

## 4. Dependency resolution and conflict detection

Composition across parties is a dependency-resolution problem. The table compares resolution models that must decide what to do when requirements collide.

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Version-range resolution with backtracking | OSGi resolver; Cargo (PubGrub-derived); Dart pub (PubGrub) | OSGi R4.3 (2011); PubGrub (2018) | Collect version ranges and constraints; search for an assignment satisfying all; report the conflicting pair on failure | Complete search; produces human-readable conflict explanations | Requires a version algebra and a package universe; may be exponential | High |
| SemVer plus peer-dependency rules | Semantic Versioning 2.0.0; npm `peerDependencies` | 2013; npm 7 auto-install (2020) | Compatibility inferred from version numbers; peer constraints checked against the host | Cheap, ecosystem-proven; communicates intent | Version numbers are declarations; breaking changes are undetected in practice | High |
| Distribution-level dependency solving | Debian `apt`/`dpkg`; RPM | 1990s–present | Package relations (`Depends`, `Conflicts`, `Provides`, `Breaks`) solved over a package universe | Explicit conflict and replacement relations; `Provides` enables virtual capability | Imperative maintainer scripts; global state; resolution is heuristic in places | High |
| Policy-combining algorithms | OASIS XACML 3.0 | 2013 | Rules/policies combine under named algorithms: deny-overrides, permit-overrides, first-applicable, only-one-applicable | Explicit, named conflict semantics; "only-one-applicable" makes ambiguity an error | Access-control decisions, not capability composition; no versioning | High |
| Deny-by-default policy languages | Cedar (AWS); Open Policy Agent/Rego | 2023; 2016– | `forbid` overrides `permit`; unmatched requests default to deny | Simple, auditable conflict rule; safe default | One fixed resolution rule; cannot express "most specific wins" | High |
| Cascading style precedence | CSS Cascading and Inheritance | CSS2 (1998); CSS Cascade 4/5 (ongoing) | Ordered origin/importance/specificity rules decide which declaration wins | Demonstrates precedence as an explicit, ordered rule set rather than ad hoc | Presentation domain; precedence is global, not per-constraint | High |
| Consistency checking over logic | OWL 2; SHACL | 2009; 2017 | Detect unsatisfiable classes or violated shapes in a combined graph | Detects contradiction without choosing a winner | No notion of precedence; open-world semantics complicate "missing" vs "conflicting" | High |

**Observation.** Prior art offers three distinct conflict strategies, and they are not interchangeable: *reject* (OSGi/Cargo/PubGrub fail the composition and explain the conflict), *precedence* (XACML combining algorithms, CSS, deny-overrides), and *tolerate with detection* (OWL/SHACL report inconsistency but leave resolution to the caller). The "only-one-applicable" XACML algorithm is notable because it converts an ambiguity into an explicit error instead of silently picking a winner.

**Disconfirming evidence.** Rejection is the safest strategy but the least usable: a resolver that refuses every partial overlap will reject many legitimate compositions, which is why package ecosystems add override mechanisms (npm `overrides`, Cargo `[patch]`) that reintroduce precedence informally. Precedence-based strategies are easy to specify but hide contradictions, which is why policy engines increasingly add analysis tooling. No single strategy is dominant in the sources reviewed.

---

## 5. Operational, context, autonomy and assurance profiles

Several domains use "profile" for a set of context-bound expectations rather than a narrowed data model. These are the closest prior art for profiles that carry operating conditions and limits.

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Autonomy levels | SAE J3016; Sheridan and Verplank 10-level scale | J3016 (2014; revised 2021); 1978 | A discrete level names who performs which part of a task under stated conditions | Simple, communicable, widely referenced in regulation | Levels are ordinal and coarse; critics note they hide scope and fallback behaviour | High |
| Operational design domain (ODD) | SAE J3016; ISO 34503 | J3016 (2014–); 34503:2023 | An explicit statement of the conditions under which a function is designed to operate | Makes scope a first-class, declarable artifact | Domain-specific taxonomy; enforcement left to the implementer | Medium |
| Runtime assurance / safety monitors | Simplex architecture (Sha, 2001); ASTM F3269 | 2001; 2017 **(verify)** | A monitor bounds a complex function at run time and switches to a simpler assured function on violation | Separates declared envelope from runtime enforcement | Requires a trusted fallback; not a standards-profile mechanism | Medium |
| NIST AI RMF profiles | NIST AI 100-1; AI 600-1 Generative AI Profile | 2023; 2024 | A profile is a selected set of framework outcomes matched to a setting, recorded as current vs target | Explicitly context-bound and gap-analysable; not a certification | Self-assessed; no conformance test or independent assessment | High |
| Management-system profiles | ISO/IEC 42001 (AI management system) | 2023 | Clauses and controls apply according to scope and applicability statements | Allows scoped applicability with justification | Auditable management system, not a technical capability contract | High |
| Autonomic control loop (MAPE-K) | Kephart and Chess, IBM | 2003 | Monitor–analyse–plan–execute over shared knowledge, driven by policies | Explains how context profiles drive adaptation | Architecture pattern; no profile semantics | High |

**Observation.** Autonomy levels and NIST AI RMF profiles represent opposite designs: a *small ordinal scale* versus a *selected set of outcomes with current/target states*. The RMF profile is closer to what ICS needs because it can express partial achievement and a remediation gap, whereas a level asserts a single ordinal position. Operational design domain and runtime-assurance practice contribute a third element ICS lacks a word for: a *declared operating envelope* that is distinct from the capability itself and can be monitored at run time.

**Disconfirming evidence.** NIST's profile concept is deliberately self-assessed and is not a conformance claim, so importing it wholesale would weaken ICS's assurance separation (`docs/adr/0003`). Autonomy levels remain the most widely understood shorthand despite their documented coarseness, so a purely set-based model may be harder to communicate to non-specialists.

---

## 6. Composition semantics: what "composed capability" can mean

Before conflict rules matter, the meaning of composition must be fixed. Prior art distinguishes several relations that are often conflated.

| Relation | Origin / source | Meaning | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|
| Structural composition (part-of) | UML composite structure; ArchiMate composition | The whole owns the parts; removing the whole removes the parts | Clear lifecycle implication | Says nothing about behaviour or guarantees | High |
| Aggregation (uses / has) | UML aggregation; ArchiMate aggregation | The whole uses parts that can exist independently | Distinguishes sharing from ownership | Notoriously ambiguous in UML practice | Medium |
| Service composition / orchestration | SOA, BPEL, workflow engines | A composite service invokes constituent services in a defined flow | Behavioural composition is explicit | Flow models are implementation-specific; no capability semantics | High |
| Capability dependency | DoDAF capability views; ArchiMate serving/realization | One capability needs another to deliver its outcome | Matches ICS "depends on" intent | Dependency strength and optionality are usually unstated | Medium |
| Intersection of constraints (conjunction) | XSD restriction; feature-model conjunction; CUE unification | The composed profile holds the conjunction of all member constraints | Predictable, monotone: adding a member never weakens | Cannot express alternatives or defaults; any contradiction is fatal | High |
| Overlay with precedence | CSS cascade; XACML combining; layered profiles | Later or higher-precedence member overrides earlier values | Practical for layered policy; familiar | Contradictions are hidden rather than surfaced | High |

**Observation.** Conjunction is the only composition rule that is monotone — adding a member can never weaken the guarantee — which is why conformance-oriented models (XSD restriction, feature-model validity) use it. Precedence-based overlay is the only rule that composes *conflicting* inputs without failing, which is why policy and presentation models use it. ICS will need to state which of these a "composed profile" uses, because a profile that silently weakens a guarantee when composed would break the assurance chain in `docs/adr/0003`.

**Disconfirming evidence.** Real systems mix both: XACML composes policies by conjunction *and* resolves rule conflicts by algorithm; FHIR derived profiles are conjunctive but allow slicing that behaves like overlay. A single-rule answer may therefore be less faithful to practice than a two-level rule (composition relation plus conflict policy).

---

## 7. Cross-cutting failure modes

1. **Silent weakening.** Overlay or "last wins" composition lets a later profile relax an earlier guarantee, and nothing records that the guarantee was lost.
2. **Unrecorded scope.** A profile applied outside its stated context (an ODD, an autonomy level, an applicability statement) is treated as if it still held.
3. **Ambiguity resolved by accident.** Two applicable rules with no precedence rule produce an implementation-defined outcome; XACML's `only-one-applicable` exists precisely to make this an error.
4. **Unsatisfiable composition with no explanation.** SAT and dependency solvers detect contradiction, but the explanation is often a minimal unsatisfiable core that a non-specialist cannot read.
5. **Implicit forcing.** Kconfig `select` and npm auto-installed peer dependencies show that implicit mechanisms create conflicts invisible at the point of authoring.
6. **Version-number optimism.** SemVer-based compatibility assumes declared intent matches actual behaviour; ecosystems document frequent breakage despite conforming version numbers.
7. **Profile proliferation.** FHIR's experience is that many near-duplicate profiles appear when extension is easier than reuse; identity and deprecation rules are what keep the set navigable.
8. **Declared-but-unenforced envelope.** An operating envelope that no runtime monitor checks is documentation, not assurance.

---

## 8. Implications for WS-05 (informative)

- **#40 profile model and classes.** Prior art supports at least three profile kinds with different mechanics: *constraint profiles* (restriction of a base), *context profiles* (operating conditions and limits), and *assurance profiles* (selected outcomes with current/target state). Whether ICS adopts these as classes is an owner decision, not a finding.
- **#41 inheritance and constraint composition.** XSD and FHIR both use single-chain derivation with restriction-only; that is the most checkable model but the least flexible. Multiple inheritance appears in practice only with an explicit conflict algorithm.
- **#42 composition model.** The conjunction/overlay distinction in §6 is the decision that determines whether composition is monotone. It should be settled before #43.
- **#43 compatibility and conflict resolution.** Three viable strategies exist (reject, precedence, detect-only). §4 shows trade-offs but no dominant choice; OD-07 (#45) should present them as options.
- **#44 examples.** Prior art suggests examples should include one satisfiable composition, one unsatisfiable composition with an explanation, and one partial profile declared against a subset of conformance classes (OGC pattern).
- **#45 / OD-07 decision brief.** The five sub-questions in the directive map onto §6 (composition), §4 (conflict), §1 (partial validity via conformance classes) and §5 (runtime versus standards boundary).

---

## 9. Open questions for the owner

1. Should an ICS profile be restricted to *narrowing* a base (restriction-only), or may it add declared extensions?
2. Is composition conjunctive (adding a member can only tighten) or may a profile override another? If override is allowed, which precedence rule applies?
3. When two profiles conflict, should ICS require rejection with an explanation, require a precedence rule, or permit detection-only with a recorded gap?
4. Is a partially valid profile a conforming artifact (OGC-style declared conformance classes) or an invalid artifact?
5. Does a profile carry a *declared operating envelope* that runtime may monitor, or is context purely descriptive?
6. Which profile identity and version semantics apply, and do they depend on OD-02 (#13)?

None of these questions is answered here. Each requires an owner decision recorded in `docs/DECISIONS.md`.

---

## 10. Source register

| ID | Source | Date / edition | Confidence | Verification note |
|---|---|---|---|---|
| S1 | ITU-T H.264 \| ISO/IEC 14496-10 (AVC), profiles and levels | 2003 (1st ed.); amendments ongoing | High | Edition |
| S2 | ISO/IEC 14496-2 (MPEG-4 Visual), profiles and levels | 1999 (1st ed.) **(verify)** | Medium | Edition **(verify)** |
| S3 | W3C XML Schema 1.1, derivation by restriction | 2009 | High | — |
| S4 | HL7 FHIR R4 / R5 profiling (`StructureDefinition`) | R4 2019; R5 2023 | High | Edition |
| S5 | OGC API — Features Part 1, conformance classes | 2019– (ongoing revisions) **(verify)** | Medium | Edition **(verify)** |
| S6 | ISO/IEC 17007 | 2009 | Medium | Edition |
| S7 | IETF RFCs defining profiles of a base protocol | various | Low | Representative examples needed |
| S8 | DoDAF capability views | 2.02 (2011) **(verify)** | Medium | Edition **(verify)** |
| S9 | TOGAF capability-based planning | 10 (2022) | Medium | Edition |
| S10 | OSGi Core specification, capability-based resolution | R4.3 (2011) onward | High | Edition |
| S11 | Kang et al., FODA (CMU/SEI-90-TR-21) | 1990 | High | — |
| S12 | Czarnecki, Helsen, Eisenecker, cardinality-based feature models | 2005 | Medium | Venue |
| S13 | Benavides et al., automated analysis of feature models | 2010 | High | — |
| S14 | Linux kernel Kconfig language | 2000s–present | High | Current docs |
| S15 | CUE language | 2019–present | Medium | Current version **(verify)** |
| S16 | Dart PubGrub solver | 2018 | High | — |
| S17 | Cargo resolver (PubGrub-derived) | 2021+ **(verify)** | Medium | Version **(verify)** |
| S18 | Semantic Versioning 2.0.0 | 2013 | High | — |
| S19 | npm `peerDependencies` / `overrides` semantics | npm 7 (2020) | High | Version |
| S20 | Debian package relationships (`Depends`, `Conflicts`, `Provides`, `Breaks`) | 1990s–present | High | — |
| S21 | OASIS XACML 3.0 combining algorithms | 2013 | High | — |
| S22 | AWS Cedar policy language | 2023 | High | — |
| S23 | Open Policy Agent / Rego | 2016–present | High | Current version **(verify)** |
| S24 | CSS Cascading and Inheritance | CSS2 1998; Cascade 4/5 ongoing | High | Edition |
| S25 | W3C OWL 2 | 2009 | High | — |
| S26 | W3C SHACL | 2017 | High | — |
| S27 | SAE J3016 driving automation levels | 2014; revised 2021 | High | Revision |
| S28 | Sheridan and Verplank, 10 levels of automation | 1978 | High | — |
| S29 | ISO 34503 (ODD taxonomy) | 2023 | Medium | Edition **(verify)** |
| S30 | Sha, Simplex architecture | 2001 | Medium | Venue |
| S31 | ASTM F3269, run-time assurance | 2017 **(verify)** | Low | Edition/status **(verify)** |
| S32 | NIST AI RMF 1.0 (AI 100-1) profiles | 2023 | High | — |
| S33 | NIST Generative AI Profile (AI 600-1) | 2024 | High | — |
| S34 | ISO/IEC 42001 | 2023 | High | Edition |
| S35 | Kephart and Chess, MAPE-K / autonomic computing | 2003 | High | — |
| S36 | UML 2 composite structure and aggregation | 2005 (2.0); later revisions | Medium | Edition |
| S37 | ArchiMate composition, aggregation, realization | 3.2 (2022) | High | Edition |

**Verification gap (honest disclosure).** Dates and editions marked **(verify)** were not independently re-fetched from primary sources in this run. They reflect stable, widely known publication facts but must be confirmed by APOLLO before #39 is accepted. No claim here should be treated as a verified citation until that check is recorded.

## 11. Non-transfer statement

Nothing in this document is normative. No external profile model, resolution algorithm or policy language is adopted, and no external practice becomes an ICS requirement by appearing here. Any normative use requires a separate issue, THEMIS review, APOLLO verification and an owner decision, consistent with `AGENTS.md` and the change-control section of #39.
