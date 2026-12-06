# Prior Art: Capability Specification Schemas and Schema Evolution

- **Status:** Informative. This document records research findings only. It does **not** define ICS requirements and adopts no external format.
- **Workstream:** WS-03 — Capability Specification Schema (#7)
- **Issue:** #25 — Research: capability/service specification schemas and schema evolution
- **Author role:** PROMETHEUS (research), with METIS decision framing; ATHENA coordinating.
- **Research date:** 2026-12-06
- **Normative transfer:** None. No finding here becomes an ICS requirement without a separate normative issue, THEMIS review, APOLLO verification and an owner decision.

## How to read this document

Each section compares at least three materially different models or approaches and records what each does well, what it does not cover, and the confidence in the claim. Confidence is qualified as:

- **High** — the source's scope and central mechanism are stable and widely documented.
- **Medium** — the source is real and relevant, but a detail (edition, exact term, current status) should be re-verified before it is relied on.
- **Low** — the source is emerging, contested, or the claim is an interpretation.

Publication dates and edition numbers were recorded from the sources' own documents where known with confidence. Where a date or edition could not be confirmed in this run it is marked **(verify)**. APOLLO should confirm every date and edition before #25 is accepted.

The document is decision input, not a decision. It ends with open questions for the owner and with the implications each finding has for WS-03 work items #26–#31. It does not choose a schema language, a content model or a serialization policy.

---

## 1. Service and API descriptor formats

The closest prior art to a capability specification is the family of machine-readable service descriptors. Each was designed for a narrower purpose than a capability contract: describing *how to call* an endpoint, not *what outcome a capability guarantees*.

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| OpenAPI Specification 3.1 | OpenAPI Initiative (Linux Foundation) | 3.1.0, February 2021; 3.0.0, July 2017 | JSON/YAML document describing paths, operations, parameters, request/response bodies and reusable components | Ubiquitous tooling; 3.1 aligns its Schema Object with JSON Schema 2020-12 | Transport- and HTTP-centric; no outcome, assurance or conformance semantics; cannot describe non-API capabilities | High |
| AsyncAPI 3.0 | AsyncAPI Initiative | 3.0.0, 2023 **(verify)**; 2.0.0, 2021 | Channel/operation/message model for event-driven interfaces; reuses a JSON Schema dialect for payloads | Models asynchronous and message-based interaction, which OpenAPI does not | Event-centric; message schemas say nothing about capability-level guarantees | Medium |
| WSDL 2.0 | W3C | Recommendation, 26 June 2007; WSDL 1.1, March 2001 | XML description of abstract interface (portType), binding and service endpoint | Clean separation of abstract interface from concrete binding | Verbose; SOAP-era assumptions; effectively superseded in new work | High |
| OASIS TOSCA | OASIS | 1.0, 2013; Simple Profile in YAML 1.3, 2016; TOSCA 2.0, 2024 **(verify)** | Node types, relationship types, capabilities, requirements, interfaces and policies, packaged as a service template | Only mainstream format with first-class *capability* and *requirement* constructs plus composable templates | Deployment-topology oriented; specification is large; capability is a typed property container, not an externally observable outcome | Medium |
| Protocol Buffers / gRPC service definitions | Google | Protobuf language guide, ongoing; gRPC, 2015 | `service`/`rpc`/`message` definitions compiled to stubs | Strong typed contracts and mature compatibility rules (§5) | Interface-only; schema is code-generation input, not a standards artifact | High |
| RAML 1.0 | RAML workgroup | 1.0, 2016 | YAML API description with traits and resource types for reuse | Early reuse-by-composition model (traits, resource types) | Project activity effectively ceased; not a viable forward dependency | Medium |

**Observation.** Two design ideas recur and matter for ICS. First, separation of the *abstract* interface from its *binding* (WSDL 2.0, and OpenAPI's separation of components from servers) is what allows one contract to have several realizations — the same problem WS-04 must solve for declarations. Second, TOSCA is the only member of this family that names capability and requirement as model elements, which is why its composition model is the most directly relevant prior art for WS-05 even though its semantics are deployment-oriented.

**Disconfirming evidence.** Descriptor ubiquity is not evidence of semantic sufficiency. OpenAPI's adoption came from tooling economics, not from expressiveness: it cannot state that a capability has a measurable outcome, a failure mode, an assurance level or a compatibility promise. Adopting a descriptor format because it is popular would give ICS machine-readability without capability semantics — the failure mode the charter warns against.

---

## 2. Interface and interaction contract description

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| WSDL 2.0 abstract interface | W3C | 2007 | Interface + operation + message exchange pattern, independent of binding | Explicit message-exchange patterns (in-only, in-out, etc.) | No behavioural contract beyond message shape | High |
| OpenAPI operations + JSON Schema payloads | OpenAPI Initiative | 2021 (3.1) | Request/response schemas per operation, with status codes | Familiar, mechanically validatable | Behaviour, ordering and state are prose-only | High |
| CloudEvents 1.0 | CNCF | 1.0, 2019 | Envelope attributes (type, source, subject, id, time) plus data payload | Standard event envelope with an extensible attribute set | Envelope only; says nothing about the capability that produced the event | High |
| OWL-S / SAWSDL semantic annotations | W3C | OWL-S 2004 submission; SAWSDL Recommendation, 2007 | Annotate service descriptions with ontology terms for inputs, outputs, preconditions and effects (IOPE) | The only family that models preconditions and effects explicitly | Requires a shared ontology; tooling and adoption never matured | Medium |
| OSLC resource shapes | OASIS | OSLC Core 3.0, 2021 **(verify)** | RDF shapes constraining resources and their properties across lifecycle tools | Cross-tool linked-data contracts | Tool-integration scope; RDF tooling barrier | Medium |
| Model Context Protocol tool definitions | Anthropic-originated, open specification | 2024-11-05 initial revision **(verify)** | JSON Schema for tool input, plus prose description and annotations | Shows current practice for declaring callable capability surfaces to AI harnesses | Harness-specific and fast-moving; explicitly not a standards authority | Low |

**Observation.** Every approach above describes *interaction*, and none describes *outcome*. OWL-S is the sole exception: its IOPE model treats preconditions and effects as part of the contract. ICS's own boundary statement requires externally meaningful outcomes, so the IOPE idea is the most transferable concept here — as a concept, not as a format.

**Disconfirming evidence.** OWL-S is also the strongest cautionary tale: expressive preconditions and effects require a shared formal ontology and a reasoner, and adoption collapsed under that cost. Any ICS interface-contract semantics must state how much behavioural precision is required before validation becomes infeasible for ordinary implementers.

---

## 3. Capability, model and system documentation conventions

Human-readable documentation conventions carry the parts of a capability that descriptors omit: intended use, limitations, evaluation and provenance.

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Model Cards | Mitchell et al. (Google) | 2019 | Structured narrative: intended use, factors, metrics, evaluation data, ethical considerations | Establishes that limitations and evaluation belong in the artifact | Narrative, not machine-checkable; no identity or version binding | High |
| Datasheets for Datasets | Gebru et al. | 2018; CACM 2021 | Questionnaire-style documentation of dataset motivation, composition, collection, maintenance | Forces provenance disclosure | Dataset-scoped, not capability-scoped | High |
| FactSheets / System Cards | IBM Research; platform system cards | 2019–2022 **(verify)** | Structured claim sets about system behaviour, testing and assurance | Closest to a claim-and-evidence structure | Vendor-specific templates; no shared schema | Medium |
| ISO/IEC/IEEE 42010 architecture description | ISO/IEC/IEEE | 2011; 2022 revision | Viewpoints, views, concerns and correspondence rules for architecture descriptions | Defines how to keep multiple stakeholder views coherent | Architecture, not capability contract | Medium |
| CycloneDX / SPDX | OWASP; SPDX (Linux Foundation) | CycloneDX 1.5, 2023 **(verify)**; SPDX 2.3, 2022; SPDX 3.0, 2024 | Machine-readable component inventory and provenance | Mature evidence-binding precedent for artifacts | Supply-chain scope; no capability semantics | Medium |

**Observation.** The documentation tradition supplies the *evidence* dimension that descriptors lack: intended use, limitations, measured outcomes and provenance. Its weakness is that it is prose. The interesting synthesis for ICS is a specification that keeps claim-bearing fields structured enough to validate while allowing narrative where judgement is required.

**Disconfirming evidence.** Model Cards and Datasheets are voluntary and self-reported, and nothing in either template requires a third party to check that a field was completed. Because the obligation is unverified, a field that is optional in practice can be omitted without consequence. If ICS makes a field normative, it needs a verification strategy; if it leaves a field informative, it should expect uneven completion.

---

## 4. Schema languages and validation approaches

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| JSON Schema | JSON Schema organisation (IETF drafts) | draft-07, 2018; 2019-09; 2020-12, 2022 **(verify)** | JSON documents validated against a schema; vocabularies and `$schema` declare dialect; format assertion is optional by default | Widely implemented; vocabulary mechanism allows controlled extension | `format` is annotation-only by default, so validation strictness varies by implementation; no semantic constraints | High |
| XML Schema 1.1 | W3C | Recommendation, 5 April 2012; 1.0, 2004 | Typed XML with complex types, assertions, substitution groups | Mature typing and assertions | XML-only; heavy for modern tooling | High |
| SHACL | W3C | Recommendation, 20 July 2017 | Shapes graph constraining an RDF data graph | Expressive constraints over linked data; good for cross-artifact rules | Requires RDF; closed-world semantics need care | High |
| CDDL | IETF | RFC 8610, June 2019 | Concise data definition for CBOR and JSON structures | Compact, human-readable, good for wire formats | Limited tooling ecosystem | Medium |
| LinkML | LinkML project | 1.x, 2023– **(verify)** | Schema-definition layer that generates JSON Schema, SHACL, OWL and code | Schema-as-source generating multiple targets | Emerging; long-term governance unclear | Low |
| Protobuf schema evolution rules | Google | Protobuf editions, 2023 **(verify)** | Numbered fields, reserved ranges, explicit presence and wire-compatibility rules | Strongest published compatibility discipline in §5 | Wire-format scope only | High |

**Observation.** The choice of schema language and the choice of validation strictness are separable decisions. JSON Schema 2020-12, for example, permits a document to validate while violating a `format` assertion, because format is annotation-only unless an implementation opts in. Any ICS claim that examples are "mechanically validated" therefore needs to name the validator, the dialect and the strictness settings — otherwise "validated" is not reproducible.

**Disconfirming evidence.** Multiple dialects coexisting (draft-07 vs 2019-09 vs 2020-12) means two tools can both claim "JSON Schema validation" and disagree on the same document. This is a live interoperability hazard, not a theoretical one, and it argues for pinning a dialect explicitly if ICS ever designates a schema.

---

## 5. Schema versioning, compatibility and extension practice

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Semantic Versioning 2.0.0 | T. Preston-Werner | 2013 | MAJOR.MINOR.PATCH with promises tied to backward compatibility of a public API | Widely understood; makes compatibility intent explicit | Depends on an agreed definition of "public API"; frequently applied to artifacts where the promise is unverifiable | High |
| Protobuf field rules | Google | ongoing; editions 2023 **(verify)** | Never reuse or renumber fields; reserve removed numbers and names; additive change only | Mechanically checkable compatibility discipline | Only for protobuf-encoded messages | High |
| JSON Schema vocabulary and dialect versioning | JSON Schema organisation | 2019-09 onward | `$schema` pins the dialect; `$vocabulary` declares which vocabularies are required | Explicit, discoverable versioning of the meta-schema itself | Requires consumers to honour `$vocabulary` strictly | Medium |
| OpenAPI major-version breakage | OpenAPI Initiative | 3.0 → 3.1, 2021 | Major version signals incompatibility; 3.1 changed schema dialect to 2020-12 | Clear signalling | Ecosystem lag: tools supporting only 3.0 could not consume 3.1 documents | High |
| TOSCA type versioning | OASIS | 1.0 onward | Types declare versions; derived types must respect the base version's contract | Versioned type derivation | Complexity of the type system raises implementation cost | Medium |
| Extension registries and namespaced extensions | W3C/IETF practice (`x-` vendor extensions, `$vocabulary`, IANA registries) | ongoing | Reserve a namespace for non-standard extensions so core remains stable | Allows innovation without core churn | Vendor extensions are unvalidated by definition and tend to become de facto requirements | High |

**Observation.** Every mature scheme separates three questions: what changed, whether consumers can still interpret it, and who is allowed to say so. SemVer answers all three for an API surface, but its promises are only as good as the definition of the surface. Protobuf is instructive because compatibility is defined operationally (wire format) and enforced by rules rather than by adjectives.

**Disconfirming evidence.** SemVer inflation is common: version numbers are incremented by convention or marketing pressure rather than by a verified compatibility analysis. A standards body that adopts SemVer without defining the compatibility surface and a verification method inherits that weakness. For ICS, version identity (WS-01 #14, OD-02) and schema evolution (WS-03 #30) are therefore coupled, and neither can be settled in isolation.

---

## 6. Quality-attribute and measurable-outcome models

A capability contract that states an outcome needs a way to name and measure it.

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| ISO/IEC 25010 quality model | ISO/IEC | 25010:2011; 25010:2023 revision **(verify)** | Product quality characteristics and sub-characteristics (functional suitability, performance efficiency, reliability, etc.) | Shared vocabulary for quality attributes across domains | Characteristics are categories, not measurable metrics; no measurement procedure | Medium |
| SLO/SLI practice | Site-reliability engineering literature (Google SRE) | 2016– | Service level indicator, objective and error budget as operational measurement | Turns quality into an explicit, measurable target | Operational and per-service; assumes a running service, not a capability definition | High |
| OpenTelemetry semantic conventions | OpenTelemetry project (CNCF) | evolving, 2019– | Named, versioned conventions for telemetry attributes | Shows how to standardise measurement vocabulary and evolve it | Telemetry scope; conventions change frequently | Medium |
| TOSCA policies | OASIS | 1.0 onward | Declarative policy types attached to templates | Attaches non-functional constraints to a modelled artifact | Enforcement semantics are outside the specification | Medium |
| ISO/IEC 25040 evaluation process | ISO/IEC | 2011 **(verify)** | Evaluation process: establish requirements, specify evaluation, design, execute, conclude | Separates requirement from measurement from conclusion — the discipline ICS needs | Process, not a data model | Low |

**Observation.** The most useful idea is the SLO discipline: an outcome claim is only checkable when it names an indicator, a target and a measurement window. ISO/IEC 25010 supplies the vocabulary to *name* the attribute; SRE practice supplies the structure to *measure* it. A capability specification plausibly needs both, but ICS must decide whether measurement procedure is in scope or delegated to conformance (WS-06).

**Disconfirming evidence.** Measurable outcomes are only comparable when the measurement procedure is fixed. Two providers can both claim "99.9% availability" with different windows, exclusions and definitions of "available". Without a shared measurement definition, a measurable outcome is a slogan with a decimal point.

---

## 7. Failure modes observed across these approaches

1. **Prose–schema divergence.** The narrative document and the machine-readable artifact drift until they contradict each other, and nothing detects the contradiction. Prior art mitigates this only when the schema is generated from, or validated against, the normative text.
2. **Dialect confusion.** "JSON Schema validated" without a pinned dialect and strictness produces irreproducible results (§4).
3. **Optional-field decay.** Fields declared optional are omitted in practice; normative fields without a verification strategy become optional fields in effect (§3).
4. **Version inflation.** Version numbers incremented without compatibility analysis, so the number stops carrying information (§5).
5. **Over-constraint.** Attempts to encode every behavioural rule in a machine-checkable schema make the artifact unmaintainable and deter implementers — the OWL-S outcome (§2).
6. **Unvalidated examples.** Example documents shipped without mechanical validation, which then normalise invalid practice.
7. **Descriptor capture.** A popular external format becomes de facto normative through tooling availability rather than through a recorded decision.

---

## 8. Implications for WS-03 (informative)

- **#26 content model.** The comparison separates four content kinds that the prior art treats in different artifacts: interface (§1–§2), outcome and quality (§6), evidence and provenance (§3), and lifecycle/version metadata (§5). WS-03 should decide explicitly which kinds the capability specification carries and which belong to WS-04 declarations or WS-06 assurance.
- **#27 interface contracts.** The abstract-interface/binding separation (WSDL 2.0, OpenAPI components) is directly reusable as a design pattern. IOPE-style preconditions and effects are the most expressive option and the most expensive; the cost should be stated before adoption.
- **#28 machine-readable schema.** If a schema is produced, the artifact must pin its dialect, its validator and its strictness, or "mechanically validated" is not reproducible (§4, §7).
- **#29 examples and validation.** The validation corpus should include negative examples that fail for the *intended* reason, not merely documents that fail to parse.
- **#30 schema evolution.** Compatibility must be defined operationally (as Protobuf does) rather than by SemVer adjectives, and it depends on the version identity decision in WS-01 (§5).
- **#31 ADR on normative schema designation.** This is the OD-04 decision. The prior art offers a precedent worth noting: formats that became normative by adoption rather than by designation (OpenAPI, JSON Schema dialects) produced fragmentation; formats with explicit designation and versioned vocabularies (XSD, SHACL, Protobuf) produced stability at the cost of adoption.

---

## 9. Open questions for the owner

- **Q1.** Should the capability specification be prose-first with an optional machine-readable projection, machine-first with normative prose as commentary, or two co-equal normative artifacts?
- **Q2.** If a schema is designated normative, must ICS also designate a validator, a dialect and strictness settings, so that validation results are reproducible?
- **Q3.** Should the specification carry measurable-outcome structure (indicator, target, window), or only reference outcomes defined elsewhere?
- **Q4.** Should preconditions and effects be modelled, and at what precision — free text, controlled vocabulary, or formal expression?
- **Q5.** Is compatibility defined at the capability level (outcome and interface promises) or at the artifact level (document structure), or both with separate rules?
- **Q6.** May implementers extend the specification, and if so in a reserved namespace with no normative force, or through a registration process?
- **Q7.** Which schema language, if any, merits a prototype before designation — noting that prototyping a language is not adopting it?

---

## 10. Source register

| ID | Source | Date / edition | Confidence | Verification note |
|---|---|---|---|---|
| S1 | OpenAPI Specification 3.1.0 | 2021-02-15 | High | — |
| S2 | OpenAPI Specification 3.0.0 | 2017-07-26 | High | — |
| S3 | AsyncAPI Specification 3.0.0 | 2023 **(verify)** | Medium | Release date |
| S4 | AsyncAPI Specification 2.0.0 | 2021 | Medium | Release date **(verify)** |
| S5 | WSDL 2.0 (W3C Recommendation) | 2007-06-26 | High | — |
| S6 | WSDL 1.1 (W3C Note) | 2001-03-15 | High | — |
| S7 | OASIS TOSCA 1.0 | 2013 | High | — |
| S8 | OASIS TOSCA Simple Profile in YAML 1.3 | 2016 | Medium | Edition **(verify)** |
| S9 | OASIS TOSCA 2.0 | 2024 **(verify)** | Medium | Publication status |
| S10 | Protocol Buffers language guide | ongoing | High | — |
| S11 | Protobuf editions | 2023 **(verify)** | Medium | Introduction date |
| S12 | gRPC | 2015 | High | — |
| S13 | RAML 1.0 | 2016 | Medium | Project status **(verify)** |
| S14 | CloudEvents 1.0 (CNCF) | 2019 | High | — |
| S15 | OWL-S 1.0 (W3C submission) | 2004 | Medium | Version **(verify)** |
| S16 | SAWSDL (W3C Recommendation) | 2007 | High | — |
| S17 | OSLC Core 3.0 (OASIS) | 2021 **(verify)** | Medium | Publication date |
| S18 | Model Context Protocol specification | 2024-11-05 **(verify)** | Low | Revision date; emerging |
| S19 | Mitchell et al., *Model Cards for Model Reporting* | 2019 | High | — |
| S20 | Gebru et al., *Datasheets for Datasets* | 2018; CACM 2021 | High | — |
| S21 | IBM *FactSheets* | 2019–2020 **(verify)** | Medium | Publication venue |
| S22 | ISO/IEC/IEEE 42010 | 2011; 2022 | Medium | Edition **(verify)** |
| S23 | CycloneDX specification | 1.5, 2023 **(verify)** | Medium | Version |
| S24 | SPDX | 2.3, 2022; 3.0, 2024 | Medium | Version **(verify)** |
| S25 | JSON Schema draft-07 | 2018 | High | — |
| S26 | JSON Schema 2019-09 / 2020-12 | 2019; 2022 **(verify)** | Medium | Publication status of 2020-12 |
| S27 | XML Schema 1.1 (W3C Recommendation) | 2012-04-05 | High | — |
| S28 | SHACL (W3C Recommendation) | 2017-07-20 | High | — |
| S29 | CDDL (RFC 8610) | 2019-06 | High | — |
| S30 | LinkML | 1.x, 2023– **(verify)** | Low | Version and governance |
| S31 | Semantic Versioning 2.0.0 | 2013 | High | — |
| S32 | ISO/IEC 25010 | 2011; 2023 **(verify)** | Medium | Revision |
| S33 | ISO/IEC 25040 | 2011 **(verify)** | Low | Edition |
| S34 | Google SRE, *Site Reliability Engineering* (SLO chapter) | 2016 | High | — |
| S35 | OpenTelemetry semantic conventions | evolving, 2019– | Medium | Version |

**Verification gap (honest disclosure).** Dates and editions marked **(verify)** were not independently re-fetched from primary sources in this run. They reflect stable, widely known publication facts but must be confirmed by APOLLO before #25 is accepted. No claim here should be treated as a verified citation until that check is recorded.

## 11. Non-transfer statement

Nothing in this document is normative. No external format is adopted, and no external practice becomes an ICS requirement by appearing here. Any normative use requires a separate issue, THEMIS review, APOLLO verification and an owner decision, consistent with `AGENTS.md` and the change-control section of #25.
