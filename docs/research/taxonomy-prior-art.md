# Prior Art: Classification Frameworks, Controlled Vocabularies and Vocabulary Governance

- **Status:** Informative. This document records research findings only. It does **not** define ICS requirements and adopts no external taxonomy.
- **Workstream:** WS-02 — Controlled Taxonomy and Classification (#6)
- **Issue:** #19 — Research: classification frameworks, controlled vocabularies, and governance
- **Author role:** PROMETHEUS (research), with METIS decision framing; ATHENA coordinating.
- **Research date:** 2026-12-06
- **Normative transfer:** None. No finding here becomes an ICS requirement without a separate normative issue, THEMIS review, APOLLO verification and an owner decision.

## How to read this document

Each section compares at least three materially different models or approaches and records what each does well, what it does not cover, and the confidence in the claim. Confidence is qualified as:

- **High** — the source's scope and central mechanism are stable and widely documented.
- **Medium** — the source is real and relevant, but a detail (edition, exact term, current status) should be re-verified before it is relied on.
- **Low** — the source is emerging, contested, or the claim is an interpretation.

Publication dates and edition numbers were recorded from the sources' own documents where known with confidence. Where a date or edition could not be confirmed in this run it is marked **(verify)**. APOLLO should confirm every date and edition before #19 is accepted.

The document is decision input, not a decision. It ends with open questions for the owner and with the implications each finding has for WS-02 work items #20 and #21. It does not choose ICS dimensions, values or governance rules.

---

## 1. Faceted classification and orthogonal dimension design

ICS already committed to orthogonal dimensions in ADR-0002: delivery, realization, composition, implementation origin and evolution are separate dimensions rather than one type list. The question this section informs is how such a scheme is normally designed, bounded and kept orthogonal.

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Colon Classification (faceted, PMEST) | S. R. Ranganathan | 1933 (1st ed.); 1987 (7th ed., incomplete) | Decompose a subject into facets (personality, matter, energy, space, time) and synthesize a class number | First full theory of faceted classification; facets are independent by design | Notation is domain-specific and dated; no governance, versioning or machine schema | High |
| Faceted classification theory (post-Ranganathan) | Classification research literature (e.g. Vickery, Broughton) | 1960s–2000s | Identify fundamental categories, then assign isolates to facets; analyze-synthesize rather than enumerate | Explains why orthogonal dimensions avoid combinatorial explosion; supports extensibility | Descriptive theory; no prescribed governance or deprecation process | Medium |
| Enumerative schemes (DDC, LCC) | OCLC / Library of Congress | DDC 23 (2011); LCC ongoing | Pre-enumerate all classes in a single hierarchy | Predictable shelf order; long institutional maintenance | Single hierarchy forces mutually exclusive placement; revisions are slow and expensive | High |
| Dublin Core / ISO 15836 | DCMI; ISO | DCMI Terms (2008–); ISO 15836-1:2017 | Small flat set of descriptive elements with refinements | Simple, widely implemented, extensible through application profiles | Describes resources, not capabilities; no classification semantics | High |
| Facet analysis in enterprise data modelling | Data-management practice (e.g. conformed dimensions) | 1990s–present | Split descriptive attributes into independent conformed dimensions | Practical orthogonality; each dimension governed once | Optimized for analytics, not for semantic contracts or conformance | Medium |

**Observation.** Faceted design solves the problem ADR-0002 identifies: mutually exclusive type lists cannot express a capability that is simultaneously a product, composite and adaptive. The literature is consistent that facets work only when their *fundamenta* (the basis of division) are genuinely independent. Two dimensions that share a basis — for example "delivery model" and "commercial model" — will produce correlated values and unstable assignments.

**Disconfirming evidence.** Facet analysis assumes the classifier can identify a single correct facet basis. In practice, domain experts disagree about whether a distinction is a facet or a value within a facet (is "hybrid" a realization value or a separate dimension?). Ranganathan's own scheme needed continual revision for this reason. Orthogonality is therefore a design *claim* that needs a test, not an axiom.

---

## 2. Controlled vocabulary standards and thesaurus models

A taxonomy is only as good as the rules that govern its terms. The table compares the main formal models for controlled vocabularies.

| Model | Source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| SKOS (Simple Knowledge Organization System) | W3C Recommendation | 2009 | `skos:Concept`, preferred/alternative/hidden labels, broader/narrower/related, mapping properties | Lightweight, RDF-native, designed for published vocabularies; strong mapping vocabulary | No formal constraints or validation semantics; no lifecycle rules beyond what a publisher adds | High |
| ISO 25964-1 / -2 | ISO | 2011 / 2013 | Thesaurus construction and interoperability with other vocabularies; equivalence, hierarchical and associative relationships | Authoritative thesaurus model; explicit mapping typology | Document-centric; no machine-readable schema; no conformance test suite | High |
| ANSI/NISO Z39.19 | NISO | 2005 (later reaffirmation; current status **(verify)**) | Guidelines for monolingual controlled vocabularies: term selection, form, scope notes, relationships | Practical construction guidance; widely taught | Guidance, not a formal model; no versioning or deprecation mechanism | Medium |
| OWL 2 | W3C Recommendation | 2009 | Description-logic ontology: classes, properties, individuals, axioms, reasoning | Formal semantics; machine reasoning can detect inconsistency | Heavy for a controlled vocabulary; open-world semantics surprise practitioners; governance external | High |
| SHACL | W3C Recommendation | 2017 | Constraint shapes over RDF graphs | Machine-checkable constraints without full ontology commitment | Constrains instance data, not vocabulary governance or lifecycle | High |
| ISO/IEC 11179-2 classification schemes | ISO/IEC | 11179-2:2005 (revision status **(verify)**) | Metadata-registry model for classification schemes: scheme items, value domains, administration records | Formal registry semantics for classification schemes, separate from the scheme's content | Data-element centric; no capability semantics or conformance model | Medium |
| ISO 704 / ISO 1087 | ISO | 704:2009; 1087:2019 **(verify)** | Terminology principles: concept orientation, intensional/extensional definitions, designation rules | Rigorous concept/term separation; discourages synonym-as-concept errors | Terminology science, not a published-vocabulary mechanism | Medium |
| Schema.org term status | Schema.org community | ongoing releases | Terms carry status (open, pending, closed) and can be superseded | Demonstrates lightweight public term lifecycle | Consumer-facing web vocabulary; governance is informal | Medium |

**Observation.** The standards converge on three separations that matter for ICS: *concept* versus *term* (ISO 704/1087), *preferred* versus *alternative* label (SKOS, ISO 25964), and *vocabulary* versus *mapping between vocabularies* (SKOS mapping properties, ISO 25964-2). A taxonomy that stores only labels without concepts cannot be mapped reliably to another taxonomy later.

**Disconfirming evidence.** SKOS is the most cited vocabulary model, but it deliberately leaves deprecation, extension authority and conformance undefined. Adopting SKOS-shaped mechanics would not by itself answer the governance questions in #21; it would only standardize the notation used to answer them.

---

## 3. Enterprise capability frameworks and reference taxonomies

ICS must interoperate with organizations that already classify capabilities. The table compares reference frameworks by what they classify and how they are governed.

| Framework | Owner / body | Version / date | What it classifies | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| TOGAF Business Capability Map | The Open Group | TOGAF 10 (2022); 9.2 (2018) | Business capabilities at levels 1–3, tied to value streams and outcomes | Widely adopted; establishes capability levels and decomposition | Organization-specific maps; no cross-organization identity, no conformance evidence | High |
| ArchiMate capability and resource elements | The Open Group | ArchiMate 3.2 (2022) | Enterprise-architecture elements and typed relationships | Formal metamodel; composition and realization relationships | Notation, not a classification vocabulary; no term governance | High |
| APQC Process Classification Framework | APQC | PCF 7.x (latest version **(verify)**) | Cross-industry business processes in a hierarchy with variants | Detailed, cross-industry, versioned releases; industry-specific variants | Processes rather than capabilities; vendor-neutral but not machine-contract oriented | Medium |
| TM Forum Business Process Framework (eTOM) | TM Forum | current release **(verify)** | Telecom business processes, levels 0–3 | Domain depth; explicit process decomposition | Telecom-specific; process-centric | Medium |
| BIAN Service Landscape | BIAN | current release **(verify)** | Banking business capabilities and service domains | Capability-to-service mapping in a regulated domain | Banking-specific; membership-governed | Medium |
| DoDAF capability views | US DoD | DoDAF 2.02 (2011) **(verify)** | Capabilities, dependencies and effects in defence architecture | Explicit capability dependency and effect modelling | Defence-specific; heavyweight | Medium |
| IT-CMF | Innovation Value Institute | current release **(verify)** | IT management capabilities and maturity | Maturity model coupled to capabilities | IT-management scope; maturity scoring is not classification | Low |

**Observation.** Enterprise frameworks classify *organizational* capability, not *system-delivered* capability. They also tend to be either single-hierarchy (APQC, eTOM) or organization-local maps (TOGAF). Both patterns conflict with ICS's intent to identify a capability independently of the organization that provides it. Interoperability is therefore more likely to be achieved by *mapping* ICS values to these frameworks than by adopting one as the ICS vocabulary.

**Disconfirming evidence.** TOGAF and ArchiMate are mature and already used by many of the organizations ICS would like to serve. Rejecting their vocabulary outright risks making ICS unrelatable. The practical compromise — an ICS-native vocabulary plus declared mappings — carries its own cost: every mapping needs maintenance and a stated precision (exact, broad, narrow, related).

---

## 4. AI system taxonomies and risk/assurance classifications

ICS classifies capabilities that may be delivered by AI systems. The adjacent AI-governance literature offers risk and system taxonomies that could be confused with a capability taxonomy.

| Framework | Owner / body | Version / date | Classification basis | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| NIST AI Risk Management Framework | NIST | AI 100-1, v1.0 (January 2023) | Risk-management functions (govern, map, measure, manage) | Process-oriented, technology-neutral, widely referenced | Classifies risk activity, not capabilities; no capability identity | High |
| NIST Generative AI Profile | NIST | AI 600-1 (July 2024) | Cross-sectoral generative-AI risk profile | Concrete risk catalogue for generative systems | Risk list, not a capability classification | High |
| EU AI Act risk tiers | European Union | Regulation (EU) 2024/1689 (in force 1 August 2024) | Prohibited, high-risk, limited-risk and minimal-risk tiers tied to use context | Legally binding in the EU; explicit risk tiers | Regulatory classification by use and context, not by capability type; jurisdictional | High |
| ISO/IEC 42001 | ISO/IEC | 2023 | AI management-system requirements | Certifiable management-system standard | Management system, not a capability vocabulary | High |
| ISO/IEC 23894 | ISO/IEC | 2023 | AI risk-management guidance | Complements 42001 with a risk process | Guidance, not classification | High |
| OECD AI Principles | OECD | Adopted 2019; updated 2024 | Principle-based (inclusive growth, human rights, transparency, robustness, accountability) | International policy consensus | Principles, not a taxonomy | High |
| Model Cards | Mitchell et al. | 2019 | Per-model documentation of intended use, factors, metrics, ethics | Documents a model's behaviour and limits | Documents a model, not a capability or a classification | High |

**Observation.** AI-governance frameworks classify *risk* and *management activity*, while ICS classifies *capability*. The two are orthogonal and should stay that way: a single capability can be delivered at different risk tiers depending on context, and a risk tier is not a capability type. This supports keeping ICS's realization dimension (traditional, generative, hybrid) descriptive rather than risk-laden.

**Disconfirming evidence.** The EU AI Act's risk tiers are legally consequential, and readers may expect an ICS "generative" value to imply a regulatory tier. It does not. If ICS values are used in regulated contexts, the taxonomy should say explicitly that classification does not determine legal status.

---

## 5. Vocabulary extension, versioning, mapping and deprecation practice

This is the section that bears most directly on #21 (OD-05, vocabulary governance). The table compares how mature vocabulary publishers actually manage change.

| Practice | Source | Date | Mechanism | Strength | Gap / risk | Confidence |
|---|---|---|---|---|---|---|
| SKOS mapping properties | W3C SKOS | 2009 | `exactMatch`, `closeMatch`, `broadMatch`, `narrowMatch`, `relatedMatch` | Explicit, graded mapping precision; simple to publish | No requirement to maintain mappings; no lifecycle for stale mappings | High |
| ISO 25964-2 mapping | ISO | 2013 | Equivalence, hierarchical and associative mapping between vocabularies | Structured mapping typology | No machine format; mapping maintenance is manual | High |
| SNOMED CT concept inactivation | SNOMED International | biannual releases; current release **(verify)** | Inactive concepts retained with historical associations (e.g. replaced-by, same-as, moved-to, possibly-equivalent-to) | Never reuses a concept identifier; preserves historical queries; records why | Heavy governance infrastructure; clinical-domain specific | High |
| ICD linearization versioning | WHO | ICD-11 adopted 2019; in effect 2022 **(verify)** | Versioned linearizations over a shared foundation; formal update mechanism | Separates the stable foundation from derived classifications | Complex release process; not a general-purpose model | Medium |
| OWL deprecation annotation | W3C OWL 2 | 2009 | `owl:deprecated` marks a term as deprecated | Simple, machine-readable flag | No replacement pointer, no migration guidance, no authority | High |
| Schema.org term status and supersession | Schema.org | ongoing releases | Terms marked open/pending/closed; superseded terms documented | Public, lightweight, versioned releases | Informal governance; no formal deprecation policy | Medium |
| Extension by local vocabulary | Common enterprise practice | ongoing | Organization adds local terms and values alongside a reference vocabulary | Preserves local meaning; avoids blocking adoption | Uncontrolled extension causes divergence and mapping loss | Medium |
| Vocabulary semantic versioning | Community practice | ongoing | Major/minor/patch releases for vocabulary changes | Familiar compatibility signal | SemVer does not express whether a term change is semantically compatible | Low |

**Observation.** Three mechanisms recur in mature practice: (1) identifiers are never reused, (2) deprecated terms remain resolvable with a reason and, where known, a replacement, and (3) mappings declare their precision. SNOMED CT is the strongest worked example of all three. None of the models surveyed defines who may extend a vocabulary — authority is always an organizational decision outside the model.

**Disconfirming evidence.** SNOMED CT's rigor is expensive: dedicated editorial staff, formal change requests and release cycles. A small standard cannot copy the mechanism without the institution. ICS may need a lighter process whose guarantees are stated honestly rather than a process it cannot operate.

---

## 6. Failure modes of mutually exclusive type hierarchies

The research question is not only how classification works but how it fails. The failure modes below were observed in the surveyed schemes or reported in the classification literature.

| Failure mode | Description | Observed in | Consequence | Mitigation pattern |
|---|---|---|---|---|
| False mutual exclusivity | A single hierarchy forces one value where several apply ("product" or "service") | Enumerative schemes; early capability frameworks | Correct capabilities become unclassifiable; classifiers guess | Orthogonal facets (ADR-0002) |
| Correlated facets | Two "independent" dimensions share a basis | Enterprise frameworks mixing delivery and commercial model | Values drift together; apparent precision is illusory | Facet-independence test before adoption |
| Polyhierarchy without rules | A concept legitimately appears under several parents | Thesauri; SKOS broader/narrower | Inconsistent retrieval; ambiguous inheritance | Explicit polyhierarchy policy |
| Concept/term conflation | A label is treated as the concept | Informal taxonomies | Synonyms fragment the vocabulary; mapping becomes impossible | Concept-first model (ISO 704) |
| Uncontrolled local extension | Consumers add values without a namespace or registration | Enterprise extension practice | Divergence, duplicate meanings, broken mappings | Namespaced extension with declared authority |
| Deprecation by deletion | A term is removed rather than deprecated | Many informal vocabularies | Historical records become uninterpretable; identifiers get reused | Retain-and-annotate deprecation |
| Scope-note omission | A term has no definition or usage boundary | Small vocabularies | Different teams apply the term differently | Mandatory scope note per concept |
| Over-specific values | Values encode policy or jurisdiction rather than classification | Risk frameworks used as taxonomies | Vocabulary churns as policy changes | Separate classification from risk/regulatory status |
| Mapping precision inflation | `exactMatch` used where only `closeMatch` holds | Published crosswalks | False interoperability claims | Graded mapping properties with review |
| Facet explosion | Every distinction becomes a dimension | Ambitious faceted designs | Classification burden exceeds value; adoption collapses | Minimum viable facet set; measure assignment cost |

**Observation.** Most failures are governance failures, not notation failures. A vocabulary expressed in SKOS or OWL can still fail through uncontrolled extension, missing scope notes or deprecation by deletion. This suggests that #21's governance questions (extension authority, deprecation, mapping) are more consequential than the choice of representation language, which is #31's question.

**Disconfirming evidence.** Some failure modes are inherent to classification itself: any finite vocabulary will meet cases it cannot classify well. The goal is a bounded, explicit residual ("other" plus an extension path), not a vocabulary that anticipates every case.

---

## 7. Implications for WS-02 (informative)

These are research implications, not decisions. They indicate what #20 (dimensions and value semantics) and #21 (vocabulary governance) will need to settle.

1. **Dimension independence needs an explicit test.** ADR-0002 asserts orthogonality. The literature suggests orthogonality should be checked by asking, for each pair of dimensions, whether the basis of division is the same and whether values correlate in practice. This is a candidate acceptance criterion for #20, not a requirement yet.
2. **Concept-first modelling is likely to be necessary for mapping.** If ICS later maps to TOGAF, APQC or EU AI Act categories, terms without concept identifiers and scope notes cannot be mapped with declared precision. This bears on OD-05.
3. **Deprecation is a governance decision with an evidence trail.** Mature practice retains deprecated concepts with a reason and a replacement. Whether ICS adopts that pattern, and who authorizes it, is an owner decision under #21.
4. **Extension authority is the hardest question.** Every surveyed model leaves extension authority to an institution. ICS has no operating institution today; the answer therefore interacts with #61 (namespace authority) and OD-03.
5. **Risk and regulatory classifications should stay out of the capability taxonomy.** The AI-governance comparison shows risk tiers are contextual and legally consequential. Encoding them as capability values would make the taxonomy jurisdictional and unstable.
6. **Reference-framework interoperability should be by mapping, not adoption.** The enterprise frameworks are organization- or domain-specific; adoption would import their scope. Mapping carries a maintenance cost that must be acknowledged.
7. **Representation language is secondary.** SKOS, OWL and SHACL differ in expressiveness, but none answers governance. #31 should not be used as a proxy for deciding #21.

---

## 8. Open questions for the owner

These questions are recorded so the decision briefs for #20 and #21 can be built on them. None is answered here.

- **Q1.** Should ICS vocabularies be open (anyone may propose values) or closed (values added only by an authority)? What is the extension path for a value a consumer needs but ICS does not define?
- **Q2.** Should ICS adopt concept-plus-label modelling (concept identifiers distinct from terms), and if so, are concept identifiers in the same namespace as capability identifiers (#13) or a separate one?
- **Q3.** What deprecation semantics should ICS use: retain-with-reason-and-replacement, or something lighter? Who authorizes a deprecation?
- **Q4.** Should ICS publish graded mappings to external frameworks (TOGAF, APQC, EU AI Act risk tiers), and who maintains them?
- **Q5.** Is the number of dimensions fixed by ADR-0002, or may new dimensions be added under a governance process? If the latter, who approves?
- **Q6.** Should the taxonomy distinguish "value not yet assigned" from "value not applicable" and from "other"? These are common sources of ambiguity in published vocabularies.

---

## 9. Source register

| ID | Source | Date / edition | Confidence | Verification note |
|---|---|---|---|---|
| S1 | Ranganathan, *Colon Classification* | 1933 (1st ed.); 1987 (7th ed.) | High | Edition history |
| S2 | Faceted classification literature (Vickery; Broughton) | 1960s–2000s | Medium | Representative works |
| S3 | Dewey Decimal Classification | 23rd ed. (2011) | High | Edition/date |
| S4 | Library of Congress Classification | ongoing | High | — |
| S5 | Dublin Core Metadata Terms; ISO 15836-1 | 2008–; 2017 | High | Edition |
| S6 | W3C SKOS Reference | 2009 | High | — |
| S7 | ISO 25964-1 | 2011 | High | Edition |
| S8 | ISO 25964-2 | 2013 | High | Edition |
| S9 | ANSI/NISO Z39.19 | 2005 (later reaffirmation) | Medium | Current status **(verify)** |
| S10 | W3C OWL 2 | 2009 | High | — |
| S11 | W3C SHACL | 2017 | High | — |
| S12 | ISO 704 | 2009 | Medium | Edition **(verify)** |
| S13 | ISO 1087 | 2019 | Medium | Edition **(verify)** |
| S14 | Schema.org term status | ongoing | Medium | Current release |
| S15 | TOGAF | 10 (2022); 9.2 (2018) | High | Edition/date |
| S16 | ArchiMate | 3.2 (2022) | High | Edition/date |
| S17 | APQC Process Classification Framework | 7.x | Medium | Version **(verify)** |
| S18 | TM Forum Business Process Framework (eTOM) | current release | Medium | Version **(verify)** |
| S19 | BIAN Service Landscape | current release | Medium | Version **(verify)** |
| S20 | DoDAF | 2.02 (2011) | Medium | Edition **(verify)** |
| S21 | IT-CMF | current release | Low | Version **(verify)** |
| S22 | NIST AI RMF (AI 100-1) | 1.0 (January 2023) | High | — |
| S23 | NIST Generative AI Profile (AI 600-1) | July 2024 | High | — |
| S24 | EU AI Act, Regulation (EU) 2024/1689 | in force 1 August 2024 | High | — |
| S25 | ISO/IEC 42001 | 2023 | High | Edition |
| S26 | ISO/IEC 23894 | 2023 | High | Edition |
| S27 | OECD AI Principles | 2019; updated 2024 | High | — |
| S28 | Mitchell et al., Model Cards for Model Reporting | 2019 | High | — |
| S29 | SNOMED CT concept inactivation guidance | biannual releases | High | Release/version **(verify)** |
| S30 | WHO ICD-11 | adopted 2019; in effect 2022 | Medium | Dates **(verify)** |
| S31 | ISO/IEC 11179-2 classification schemes | 11179-2:2005 | Medium | Revision status **(verify)** |

**Verification gap (honest disclosure).** Dates and editions marked **(verify)** were not independently re-fetched from primary sources in this run. They reflect stable, widely known publication facts but must be confirmed by APOLLO before #19 is accepted. No claim here should be treated as a verified citation until that check is recorded.

## 10. Non-transfer statement

Nothing in this document is normative. No external model is adopted, and no external practice becomes an ICS requirement by appearing here. Any normative use requires a separate issue, THEMIS review, APOLLO verification and an owner decision, consistent with `AGENTS.md` and the change-control section of #19.
