# Prior Art: Capability Ontologies, Identity, Versioning, Relationships, Provenance and Manifests

- **Status:** Informative. This document records research findings only. It does **not** define ICS requirements.
- **Workstream:** WS-01 — Capability Ontology and Identity (#5)
- **Issue:** #11 — Research: capability ontologies, identity models, and prior standards
- **Author role:** PROMETHEUS (research), with METIS framing; ATHENA coordinating.
- **Research date:** 2026-12-06
- **Normative transfer:** None. No finding here becomes an ICS requirement without a separate normative issue, THEMIS review, APOLLO verification and an owner decision.

## How to read this document

Each section compares at least three materially different models or approaches. For every source we record what it is, what it does well, what it does not cover, and the confidence in the claim. Confidence is qualified as:

- **High** — the standard's scope and central mechanism are stable and widely documented.
- **Medium** — the standard is real and relevant, but a detail (edition, exact term, current status) should be re-verified before it is relied on.
- **Low** — the source is emerging, contested, or the claim is an interpretation.

Publication dates and edition numbers were taken from the standards' own documents where remembered with confidence. Where a date or edition could not be confirmed in this run, it is marked **(verify)**. APOLLO should confirm every date and edition before this issue is accepted.

This is a decision-input document. It ends with open questions that the owner must resolve; it does not answer them.

---

## 1. Capability definition models

ICS's working vocabulary (see `docs/DOMAIN-MODEL.md`) describes a capability as a technology-independent, externally meaningful definition of functionality. The models below define "capability" differently; the differences are the useful part.

| Model | Owner / body | Version / date | What "capability" means | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| TOGAF Business Capability | The Open Group | TOGAF 10 (2022); 9.2 (2018) | A particular ability that a business may possess or exchange to achieve a specific purpose; described by a capability map and capability increments | Ties capability to business outcome and planning; separates capability from implementation | Business-centric; not designed for machine-verifiable contracts or AI systems | High |
| ArchiMate Capability element | The Open Group | ArchiMate 3.2 (2022) | A business-layer element representing an ability the enterprise possesses or exchanges; linked to resources, outcomes, value streams | Formal metamodel with typed relationships; composition and realization modelled | Enterprise-architecture notation, not a conformance contract; no evidence model | High |
| ITIL 4 practice / value system | PeopleCert / Axelos | ITIL 4 (2019) | "Organizational capability" is an ability to do something; delivered through practices and value streams | Outcome- and value-oriented; strong service framing | Practice catalogue is domain-specific; little identity or versioning machinery | Medium |
| DoDAF capability views | US DoD | DoDAF 2.02 (2011) **(verify)** | Capability as an ability to achieve a desired effect under specified conditions; capability dependencies in CV views | Explicit capability dependency and "effect" modelling | Defence-specific; heavyweight; not vendor-neutral contract schema | Medium |
| ISO/IEC/IEEE 42010 architecture description | ISO/IEC/IEEE | 42010:2011 | Defines architecture, concern, viewpoint, view; not "capability" directly | Rigorous separation of concern and view; reusable for describing capability architecture | Does not define capability itself | High |
| ISO/IEC 25010 quality model | ISO/IEC | 25010:2011; revised 25010:2023 **(verify)** | Product quality characteristics (functional suitability, performance, etc.) | Provides measurable quality characteristics a capability contract could reference | Quality model, not capability identity or composition | High |
| SFIA skills framework | SFIA Foundation | SFIA 8 (2021) **(verify)** | Skills and competencies at defined responsibility levels | Mature competency model; useful for human/organizational capability | About people skills, not system capabilities | Medium |

**Observation.** Enterprise-architecture models converge on two ideas ICS already uses: capability is an *ability* described independently of *how* it is realized, and it is tied to an *outcome*. None of them provides a machine-checkable contract, an identity scheme, or an evidence model. That gap is where ICS's contribution lies; ICS should reuse the outcome/ability framing rather than invent a competing vocabulary.

**Disconfirming evidence.** ITIL and TOGAF treat "capability" loosely and sometimes synonymously with "process" or "function". A reader coming from those traditions may expect a capability to include organizational process, people and information — broader than ICS's intended system-function scope. ICS must therefore state its boundary explicitly (this is the job of #12), not assume the term is unambiguous.

---

## 2. Identifier and namespacing schemes

Identity is the subject of #13 and the provisional direction is recorded in D-013 and ADR-0006 (persistent HTTPS URIs under `https://id.intelligentcapability.org`). The comparison below is evidence for that decision, not a re-litigation of it.

| Scheme | Primary source | Date | Mechanism | Strength | Gap / risk | Confidence |
|---|---|---|---|---|---|---|
| URI | RFC 3986 | 2005 | Generic syntax for identifiers; resolvable locators and non-resolvable names | Universal, tool-friendly, supports HTTPS resolution | Says nothing about persistence, allocation authority or versioning | High |
| URN | RFC 8141 | 2017 | Persistent, location-independent name in `urn:` namespace | Location independence; designed for persistence | Resolution requires a resolver; governance of namespaces is external | High |
| IRI | RFC 3987 | 2005 | Internationalized URI | Unicode support | Same governance gaps as URI | High |
| DOI | ISO 26324:2012 | 2012 | Persistent identifier via registration agency and resolver | Mature persistence and redirect infrastructure | Requires a registration agency and fees; object-oriented, not capability-oriented | High |
| PURL | OCLC | ongoing | Persistent URL that redirects to a current location | Simple persistence layer over HTTP | Redirect infrastructure must be maintained; not a standard for semantics | Medium |
| Handle System | RFC 3650–3652 | 2003 | Global handle registry with resolution | Long-lived persistence; used by DOI | Centralized administration; operational dependency | Medium |
| UUID | RFC 9562 | 2024 (supersedes RFC 4122, 2005) | 128-bit identifiers, several versions (v4 random, v5 name-based, v7 time-ordered) | No central authority; cheap to mint; v5 gives deterministic name-based IDs | Opaque; not resolvable or human-meaningful; no persistence guarantee | High |
| Content-addressed ID (CID / digest) | multiformats CID; OCI digest | ongoing; OCI Image Spec 1.1 (2024) | Identifier derived from content hash | Tamper-evident; immutable by construction | Changes when content changes, so unsuitable as a *stable* capability identity | High |
| Reverse-DNS | Java package convention; Android/Apple bundle IDs | convention, no RFC | Namespace by reversed domain (`org.example`) | Familiar; delegates allocation to domain control | Depends on domain ownership and succession; no standard resolution | Medium |
| Decentralized Identifier (DID) | W3C DID 1.0 | 2022 | Self-sovereign identifier with resolvable DID document | No central registry; cryptographic control | Heavy; key management and method diversity complicate interoperability | Medium |

**Observation.** The schemes split into two families: *location/persistence* schemes (URI, URN, DOI, PURL, Handle) and *minted-opaque* schemes (UUID, DID, content hashes). D-013 chose the location/persistence family with a controlled namespace. That choice buys resolution and human meaning but imports the governance burden that every such scheme carries: who controls the namespace, how aliases resolve, and what happens on domain loss.

**Disconfirming evidence.** Content-addressed identifiers are strictly better for *immutability* and *tamper-evidence*. A capability *version* could reasonably use content addressing even if the *capability identity* uses a stable URI. D-013 already separates stable capability identity from immutable version identity; this is the strongest argument for that separation, and it should be made explicit when #13 is drafted.

---

## 3. Versioning and compatibility models

| Model | Source | Date | Scope | Strength | Gap for capability contracts | Confidence |
|---|---|---|---|---|---|---|
| Semantic Versioning 2.0.0 | semver.org | 2013 | `MAJOR.MINOR.PATCH` with compatibility intent | Widely understood; encodes breaking-change intent | SemVer is about an *interface*, not about semantics, evidence or partial compatibility; no notion of "capability contract" | High |
| PEP 440 | Python | 2013 onward | Python version specifiers, epochs, pre/post/dev releases | Rich range operators; handles local versions | Language-ecosystem specific | High |
| Go semantic import versioning | Go project | 2018 onward | Major version in import path (`/v2`) | Makes breaking changes explicit in the identifier | Go-specific; no standard meaning outside Go | Medium |
| JSON Schema | JSON Schema org (2020-12) | 2020 | Schema validation and `$id`/`$schema` versioning | Machine-checkable constraints; versioned metaschema | Schema evolution rules are conventions, not enforced compatibility | High |
| OpenAPI Specification | OpenAPI Initiative | 3.1.0 (2021) | API description versioning | Broad tooling; links schema to interface | API-centric; not a capability contract | High |
| OCI Image Spec | Open Container Initiative | 1.1 (2024) | Content-addressed image manifests and digests | Immutable artifact identity | Software packaging, not semantics | High |
| ISO standard editioning | ISO/IEC | ongoing | Numbered editions and amendments | Stable citation (`ISO/IEC 25010:2011`) | Slow, document-centric; no machine resolution | High |
| Calendar versioning (CalVer) | convention | ongoing | Date-based versions | Communicates recency | No compatibility semantics | Medium |

**Observation.** No mainstream scheme encodes *semantic compatibility of a capability contract*. SemVer assumes a single interface and a binary "breaking or not" judgement. ICS will need an explicit statement of what may change within a compatible version, and that statement is a normative decision (#14, #30), not a research finding.

**Disconfirming evidence.** Proponents of content addressing argue that any version scheme that permits mutable content is unsafe. ICS's provisional direction keeps capability *versions* immutable, which aligns with that critique while preserving stable capability identity.

---

## 4. Relationship and dependency models

| Model | Source | Date | Relationship vocabulary | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| RDF Schema / OWL 2 | W3C | RDFS 2014; OWL 2 2009/2012 | `subClassOf`, `equivalentClass`, `disjointWith`, property characteristics, property chains | Formal semantics; reasoning; equivalence and disjointness | Complexity; open-world reasoning can surprise implementers; no evidence model | High |
| SKOS | W3C | 2009 | `broader`, `narrower`, `related`, `exactMatch`, `closeMatch` | Lightweight vocabulary mapping; good for taxonomies | Concept-scheme oriented; not contracts | High |
| UML / SysML | OMG | UML 2.5.1 (2017); SysML 1.6 (2019) **(verify)** | Generalization, composition, aggregation, dependency, realization | Rich structural modelling; industry tooling | Diagram/notation-centric; not a runtime contract | High |
| ArchiMate relationships | The Open Group | 3.2 (2022) | Composition, aggregation, realization, serving, dependency, association | Enterprise-architecture semantics; pairs with capability element | EA scope; not machine-verifiable | High |
| Basic Formal Ontology (BFO) | ISO/IEC 21838-2 | 2021 | Upper-ontology categories (continuant, occurrent, etc.) | Rigorous top-level ontology for domain ontologies | Very abstract; steep learning curve; not capability-specific | Medium |
| schema.org | schema.org consortium | ongoing | `isPartOf`, `isBasedOn`, `supersededBy` (on some types) | Web-scale adoption; SEO tooling | Loose semantics; not normative | Medium |
| Package dependency graphs | npm, Maven, Cargo, etc. | ongoing | Version-range dependencies, transitive resolution | Practical dependency resolution | No semantic meaning of "capability dependency" | High |

**Observation.** Two distinct notions recur: *taxonomic* relations (broader/narrower, subclass) and *compositional/serving* relations (part-of, realizes, serves). ICS's `DOMAIN-MODEL.md` already distinguishes "has versions" from "may depend on other capabilities". The research supports keeping specialization (taxonomy) and composition (dependency) separate, as ADR-0002's orthogonality principle already implies.

**Disconfirming evidence.** OWL's `equivalentClass` enables automated equivalence reasoning that SKOS's `exactMatch` does not guarantee. If ICS wants machine-checkable capability equivalence, OWL-style semantics are stronger; if it wants pragmatic mapping, SKOS is lighter. This is an unresolved trade-off for #15.

---

## 5. Provenance and attestation models

Relevant to WS-04 (declaration/evidence) and WS-06 (assurance/conformance). ICS's D-006 and D-007 already say declaration is not proof and verification must be independent; these models are candidate machinery for that.

| Model | Source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| W3C PROV | W3C | PROV-O / PROV-DM 2013 | Entities, activities, agents, `wasGeneratedBy`, `wasAttributedTo`, `used` | General, well-specified provenance graph | No integrity or signature built in; does not define evidence quality | High |
| in-toto | CNCF | spec v1.0 **(verify)** | Layout (supply-chain policy) + signed link metadata per step | Verifiable step-by-step supply-chain integrity | Software-supply-chain focus; assumes a build pipeline | High |
| SLSA | OpenSSF | v1.0 (2023) **(verify)** | Levels describing build provenance and hardening | Simple, adoptable assurance ladder | Build-provenance oriented; not capability conformance | High |
| Sigstore / Rekor | OpenSSF | ongoing | Keyless signing, transparency log, Fulcio CA | Transparent, auditable signatures | Requires ecosystem services; operational dependency | Medium |
| SCITT | IETF | drafts **(verify)** | Signed statements in a transparency service | Designed for supply-chain transparency | Emerging; not yet a stable standard | Low |
| SPDX | Linux Foundation / ISO/IEC 5962 | 2021 | SBOM format | ISO-standardized bill of materials | Software components, not capabilities | High |
| CycloneDX | OWASP / ECMA-424 | 2024 **(verify)** | SBOM and attestation BOM | Broad tooling; extensible | Same scope as SBOM | Medium |
| W3C Verifiable Credentials | W3C | 1.1 (2022); 2.0 (2025) **(verify)** | Cryptographically verifiable claims | Portable, holder-controlled attestations | Credential-centric; governance of issuers is external | Medium |

**Observation.** Provenance and attestation are a crowded, fast-moving space. ICS should not invent a provenance format; it should define *what must be provable* (subject, procedure, environment, versions, independence) and *permit* established envelopes. D-006's evidence binding maps closely onto PROV's entity/activity/agent model.

**Disconfirming evidence.** Transparency-log approaches (Rekor, SCITT) provide append-only public evidence that a self-signed attestation cannot. If ICS later wants tamper-evident public evidence, it will need a transparency mechanism, not just signatures. This is a WS-06 decision, not a WS-01 one.

---

## 6. Agent, tool, skill and model manifest conventions

Directly relevant because ICS must remain harness-neutral while still mapping to how agents and tools are actually described.

| Convention | Source | Date | What it describes | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| OpenAPI | OpenAPI Initiative | 3.1.0 (2021) | HTTP API operations, schemas, security | Ubiquitous; machine-readable | HTTP-specific; no capability outcome or assurance | High |
| Model Context Protocol (MCP) | Anthropic, open | 2024–2025 (revisions: 2024-11-05, 2025-03-26, 2025-06-18) | Tools, resources, prompts, transports for model context | De-facto standard for tool exposure; versioned spec | Tool/resource-centric; no capability identity or evidence | High |
| OpenAI tool/function schema | OpenAI | ongoing | JSON-schema function descriptions | Widely implemented | Vendor-shaped; not a standard | Medium |
| Agent2Agent (A2A) | Google-led, open | 2025 **(verify)** | Agent cards, task exchange between agents | Cross-vendor agent interop intent | Emerging; agent-centric | Low |
| Model Cards | Mitchell et al. | 2019 (paper); widely adopted in model hubs | Intended use, performance, limitations | Documents model behaviour transparently | Prose-oriented; not machine-verifiable | High |
| Datasheets for Datasets | Gebru et al. | 2018/2021 | Dataset provenance and composition | Strong documentation practice | Dataset scope | High |
| W3C Web of Things Thing Description | W3C | WoT TD 1.1 (2023) **(verify)** | Device/thing capabilities, properties, actions, events | Non-AI, machine-readable capability description | IoT-scoped | Medium |
| OPC UA information model | IEC 62541 | ongoing | Industrial device information model | Rigorous, non-AI capability-like model | Industrial-automation-scoped; heavy | Medium |

**Observation.** The AI ecosystem describes *tools* and *agents*, not *capabilities*. MCP and OpenAPI describe what can be invoked; they do not describe the externally meaningful outcome, constraints, or evidence. ICS's value is the layer above: a capability contract that tool/agent manifests can be *mapped to*, never the other way round. This matches `docs/ARCHITECTURE.md`'s statement that harness manifests "do not define ICS semantics".

**Disconfirming evidence.** Because MCP and OpenAPI are already machine-readable and widely deployed, some adopters will argue a capability *is* just a tool schema. ICS must show the difference concretely in #12's examples: a tool schema describes an invocation; a capability describes an outcome and its guarantees under conditions, independent of any one tool.

---

## 7. Non-AI comparison domain

The issue requires at least one non-AI domain. Health interoperability provides an unusually close parallel: FHIR has a resource literally named `CapabilityStatement`.

| Model | Source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| HL7 FHIR `CapabilityStatement` | HL7 | R4 (2019); R5 (2023) **(verify)** | Declares a server's supported interactions, resources, search parameters, and versions | Direct precedent: a system declares its capabilities machine-readably with versions | Healthcare-specific; declaration, not independent proof | High |
| ITIL 4 service value system | PeopleCert/Axelos | 2019 | Practices, value streams, service offerings | Outcome and service framing | Process-oriented; no machine contract | Medium |
| OPC UA capability-like information model | IEC 62541 | ongoing | Typed object model with methods and events | Industrial rigour; machine-readable | Domain-specific | Medium |

**Observation.** FHIR's `CapabilityStatement` is the closest existing analogue to what ICS calls a *declaration*: it is a provider's machine-readable claim about what it supports, versioned with the specification. Crucially, FHIR does **not** treat the statement as proof of conformance; it has separate conformance testing (Touchstone, Inferno). That separation — declaration vs. verified conformance — is exactly D-006/D-008, and FHIR's experience supports ICS's insistence on it.

**Disconfirming evidence.** FHIR's capability statements are relatively coarse and are known to drift from actual behaviour; implementers frequently find declared interactions unsupported. This is real-world evidence that *self-declared capability is unreliable*, reinforcing the need for independent verification rather than undermining it.

---

## 8. Cross-cutting synthesis

The evidence points to a small set of recurring design tensions. These are inputs to decisions, not decisions.

1. **Stable identity vs. immutable content.** Every persistence scheme (URI/URN/DOI) needs a governance authority; every content-addressed scheme is immutable but unstable. The two are complements, not alternatives. D-013's split of stable capability ID from immutable version ID is well supported (see §2, §3).

2. **Declaration vs. proof.** FHIR, in-toto/SLSA and D-006 all separate a claim from its verification. ICS's separation is standard practice, not idiosyncratic.

3. **Taxonomy vs. composition.** Specialization (broader/narrower, subclass) and dependency (part-of, serves, depends-on) are distinct relation families with different formal semantics (§4). Conflating them is a known modelling error.

4. **Contract vs. manifest.** Tool/agent manifests describe invocation surfaces; capability contracts describe outcomes and guarantees. ICS must occupy the contract layer and map to manifests, never adopt a vendor manifest as the ontology (§6).

5. **Provenance format vs. provenance requirement.** ICS should specify *what must be provable* and allow established envelopes (PROV, in-toto, VC), rather than inventing a format (§5).

6. **Granularity is a governance problem, not a technical one.** None of the models reviewed supplies a test for "how big is one capability". This is exactly #12's unresolved owner question (who may authorize a boundary or split/merge).

## 9. Implications for dependent workstreams

| Workstream / issue | Implication of these findings |
|---|---|
| #12 capability definition | Reuse the ability/outcome framing from TOGAF/ArchiMate/ITIL; state explicitly that a capability is not a tool, manifest or process; granularity needs a governance rule, not only a technical test |
| #13 identity | Evidence supports D-013's URI + immutable version split; content addressing is a candidate for version identity; alias/resolution governance must be designed explicitly |
| #14 lifecycle/versioning | No mainstream version scheme encodes capability-contract compatibility; ICS must define what may change within a compatible version |
| #15 relationships | Keep specialization (OWL/SKOS) and composition (UML/ArchiMate) separate; choose between OWL-grade equivalence and SKOS-grade mapping |
| #16 identity separation | Reinforced: capability ID, version ID, implementation/release ID and evidence ID are distinct families |
| #17 terminology register | Reuse established terms (capability, outcome, realization, evidence, provenance) with explicit ICS scoping notes |
| #26/#28 specification schema | OpenAPI/JSON Schema are the mature schema substrate; capability contract is the novel layer above them |
| #32/#35 declaration/evidence | PROV, in-toto, SLSA, VC are candidate envelopes; ICS defines required provability, not a new format |
| #47–#52 assurance/conformance | FHIR's declaration-vs-conformance-testing split is direct precedent for D-006/D-008; transparency logs are an option for tamper-evident evidence |

## 10. Recommendations (informative, not binding)

1. Adopt the *ability + externally meaningful outcome* framing as the descriptive starting point for #12, while explicitly excluding organizational process from scope.
2. Treat capability identity (stable) and version identity (immutable) as complementary, and evaluate content addressing for versions in #14.
3. Do not adopt any single external ontology wholesale. Use OWL/SKOS semantics selectively and record the choice in #15.
4. Specify provenance *requirements* in WS-04/WS-06 and permit established envelopes rather than inventing a format.
5. Cite FHIR `CapabilityStatement` as the canonical non-AI precedent for declaration-vs-conformance separation.
6. Require that any mapping from a vendor manifest (MCP, OpenAPI, A2A) into ICS is one-directional: manifest → capability contract, never the reverse.

## 11. Open questions for owner decision

These are recorded for the owner; research does not answer them.

- **Q1 (granularity):** Should ICS adopt a test for capability granularity, or leave boundary authorization to a designated authority with published criteria? (Feeds #12.)
- **Q2 (outcome requirement):** Must every capability have an externally observable outcome, or are internal-only capabilities in scope? (Feeds #12.)
- **Q3 (equivalence):** Does ICS need machine-checkable capability equivalence (OWL-grade) or pragmatic mapping (SKOS-grade)? (Feeds #15.)
- **Q4 (version semantics):** What may change within a compatible capability version? (Feeds #14, #30.)
- **Q5 (provenance):** Is tamper-evident public evidence required, or is signed private evidence sufficient? (Feeds #47–#52.)
- **Q6 (deeper comparison):** Which prior model, if any, warrants a follow-up deep comparison or prototype? (The issue's own owner-decision point.)

## 12. Source register and verification status

| Ref | Source | Edition / date | Confidence | Verify before acceptance |
|---|---|---|---|---|
| S1 | TOGAF Standard | 10th ed. (2022); 9.2 (2018) | High | Edition/date |
| S2 | ArchiMate Specification | 3.2 (2022) | High | Edition/date |
| S3 | ITIL 4 | 2019 | Medium | Edition/date |
| S4 | DoDAF | 2.02 (2011) | Medium | Edition/date |
| S5 | ISO/IEC/IEEE 42010 | 2011 | High | Current edition |
| S6 | ISO/IEC 25010 | 2011; 2023 revision | High | Current edition |
| S7 | SFIA | 8 (2021) | Medium | Edition/date |
| S8 | RFC 3986 (URI) | 2005 | High | — |
| S9 | RFC 8141 (URN) | 2017 | High | — |
| S10 | RFC 3987 (IRI) | 2005 | High | — |
| S11 | ISO 26324 (DOI) | 2012 | High | Current edition |
| S12 | Handle System RFC 3650–3652 | 2003 | High | — |
| S13 | RFC 9562 (UUID) | 2024 | High | — |
| S14 | OCI Image Spec | 1.1 (2024) | High | Edition/date |
| S15 | W3C DID Core | 1.0 (2022) | Medium | Status |
| S16 | Semantic Versioning | 2.0.0 (2013) | High | — |
| S17 | PEP 440 | ongoing | High | — |
| S18 | JSON Schema | 2020-12 | High | — |
| S19 | OpenAPI Specification | 3.1.0 (2021) | High | Edition/date |
| S20 | RDF Schema / OWL 2 | 2014 / 2009–2012 | High | Edition |
| S21 | SKOS | 2009 | High | — |
| S22 | UML / SysML | 2.5.1 (2017) / 1.6 (2019) | High | Edition/date |
| S23 | ISO/IEC 21838-2 (BFO) | 2021 | Medium | Edition |
| S24 | W3C PROV | 2013 | High | — |
| S25 | in-toto | 1.0 | Medium | Edition/date |
| S26 | SLSA | 1.0 (2023) | Medium | Edition/date |
| S27 | Sigstore / Rekor | ongoing | Medium | Status |
| S28 | SCITT (IETF) | drafts | Low | Status |
| S29 | SPDX (ISO/IEC 5962) | 2021 | High | Edition |
| S30 | CycloneDX (ECMA-424) | 2024 | Medium | Edition/date |
| S31 | W3C Verifiable Credentials | 1.1 (2022); 2.0 (2025) | Medium | Status/date |
| S32 | Model Context Protocol | 2024–2025 revisions | High | Current revision |
| S33 | A2A protocol | 2025 | Low | Status/date |
| S34 | Model Cards (Mitchell et al.) | 2019 | High | — |
| S35 | Datasheets for Datasets (Gebru et al.) | 2018/2021 | High | — |
| S36 | W3C WoT Thing Description | 1.1 (2023) | Medium | Edition/date |
| S37 | IEC 62541 (OPC UA) | ongoing | Medium | Edition |
| S38 | HL7 FHIR | R4 (2019); R5 (2023) | High | Edition/date |

**Verification gap (honest disclosure).** Dates and editions marked "(verify)" were not independently re-fetched from primary sources in this run. They reflect stable, widely known publication facts but MUST be confirmed by APOLLO before #11 is accepted. No claim here should be treated as a verified citation until that check is recorded.

## 13. Non-transfer statement

Nothing in this document is normative. No external model is adopted, and no external practice becomes an ICS requirement by appearing here. Any normative use requires a separate issue, THEMIS review, APOLLO verification and an owner decision, consistent with `AGENTS.md` and the change-control section of #11.
