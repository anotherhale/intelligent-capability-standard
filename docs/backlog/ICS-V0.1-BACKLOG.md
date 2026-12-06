# ICS v0.1 — Normative Semantic Foundation Backlog

**Status:** Backlog established; milestone not complete  
**Milestone:** [#1 — ICS v0.1 — Normative Semantic Foundation](https://github.com/anotherhale/intelligent-capability-standard/milestone/1)  
**Backlog snapshot:** `8a413c9973457e31435ef9249928ff68206f56c7a3ea645610294fb4fa2923f7`  
**Date:** 2026-12-05  
**Backlog count:** 50 issues (6 workstreams + 44 subordinate). The milestone also contains a separate coordination record issue (#55), excluded from this count and from the review snapshot.  
**Coordinator:** ATHENA · **Planning owner:** METIS · **Independent reviewer:** THEMIS · **Verification owner:** APOLLO

> This is a planning and traceability artifact. It is not a normative specification and does not confer conformance or certification. GitHub issue bodies are authoritative for scope, acceptance criteria and dependencies.

## Purpose

This backlog defines the work required to establish the normative semantic foundation of the Intelligent Capability Standard (ICS) before any catalog, registry, validator, runtime or Orynth integration work. It is dependency-aware, traceable to the ICS charter and ADRs, and structured so that an independent implementation team can work without Orynth or IEC.

## Boundary statement

ICS defines the standard. IEC governs evolution. Orynth executes governed work. AI harnesses consume and implement capabilities. This milestone deliberately excludes catalog, registry, validator, runtime and Orynth integration work. No Orynth, IEC, harness, vendor, model-provider or runtime behavior is normative merely because it exists.

## Workstreams

| Workstream | Issue | Sub-issues | Issue numbers |
|---|---|---|---|
| WS-01 | [Capability Ontology and Identity](https://github.com/anotherhale/intelligent-capability-standard/issues/5) | 8 | 11–18 |
| WS-02 | [Controlled Taxonomy and Classification](https://github.com/anotherhale/intelligent-capability-standard/issues/6) | 6 | 19–24 |
| WS-03 | [Capability Specification Schema](https://github.com/anotherhale/intelligent-capability-standard/issues/7) | 7 | 25–31 |
| WS-04 | [Implementation Realization and Declaration Schema](https://github.com/anotherhale/intelligent-capability-standard/issues/8) | 7 | 32–38 |
| WS-05 | [Profiles and Composition Semantics](https://github.com/anotherhale/intelligent-capability-standard/issues/9) | 7 | 39–45 |
| WS-06 | [Assurance and Conformance Model](https://github.com/anotherhale/intelligent-capability-standard/issues/10) | 9 | 46–54 |

Normative sequencing is WS-01 → WS-02 → WS-03 → WS-04 → WS-05 → WS-06. Research issues are intentionally unblocked so discovery can proceed in parallel.

## Sub-issue index

### WS-01 — Capability Ontology and Identity

| Issue | Key | Blocked by |
|---|---|---|
| [#11](https://github.com/anotherhale/intelligent-capability-standard/issues/11) — Research: capability ontologies, identity models, and prior standards | `ont.research` | none (ready) |
| [#12](https://github.com/anotherhale/intelligent-capability-standard/issues/12) — Define capability, boundary, and granularity normatively | `ont.definition` | #11 |
| [#13](https://github.com/anotherhale/intelligent-capability-standard/issues/13) — Define capability identity, uniqueness, namespacing, and version identity | `ont.identity` | #12 |
| [#14](https://github.com/anotherhale/intelligent-capability-standard/issues/14) — Define capability lifecycle, versioning, compatibility, deprecation, and supersession | `ont.lifecycle` | #13 |
| [#15](https://github.com/anotherhale/intelligent-capability-standard/issues/15) — Define capability relationships, hierarchy, dependency, and decomposition | `ont.relationships` | #12 |
| [#16](https://github.com/anotherhale/intelligent-capability-standard/issues/16) — Separate capability identity from implementation, release, offering, and deployment identity | `ont.impl-separation` | #13 |
| [#17](https://github.com/anotherhale/intelligent-capability-standard/issues/17) — Establish cross-workstream terminology register and requirement identifier convention | `ont.terminology` | none (ready) |
| [#18](https://github.com/anotherhale/intelligent-capability-standard/issues/18) — Produce ontology examples and consistency checks across AI and non-AI domains | `ont.examples` | #12, #13, #15, #16 |

### WS-02 — Controlled Taxonomy and Classification

| Issue | Key | Blocked by |
|---|---|---|
| [#19](https://github.com/anotherhale/intelligent-capability-standard/issues/19) — Research: classification frameworks, controlled vocabularies, and governance | `tax.research` | none (ready) |
| [#20](https://github.com/anotherhale/intelligent-capability-standard/issues/20) — Define classification dimensions and value semantics | `tax.dimensions` | #19, #12 |
| [#21](https://github.com/anotherhale/intelligent-capability-standard/issues/21) — Define controlled vocabulary governance, extension, and deprecation | `tax.vocab-governance` | #20 |
| [#22](https://github.com/anotherhale/intelligent-capability-standard/issues/22) — Define classification rules, constraints, and validation criteria | `tax.rules` | #20 |
| [#23](https://github.com/anotherhale/intelligent-capability-standard/issues/23) — Define taxonomy evolution, compatibility, and external mapping | `tax.evolution` | #21, #22 |
| [#24](https://github.com/anotherhale/intelligent-capability-standard/issues/24) — Produce taxonomy examples and validation corpus | `tax.examples` | #20, #22 |

### WS-03 — Capability Specification Schema

| Issue | Key | Blocked by |
|---|---|---|
| [#25](https://github.com/anotherhale/intelligent-capability-standard/issues/25) — Research: capability/service specification schemas and schema evolution | `spec.research` | none (ready) |
| [#26](https://github.com/anotherhale/intelligent-capability-standard/issues/26) — Define the normative capability specification content model | `spec.content-model` | #12, #15, #20, #25 |
| [#27](https://github.com/anotherhale/intelligent-capability-standard/issues/27) — Define technology-neutral interface and interaction contract semantics | `spec.interface-contracts` | #26 |
| [#28](https://github.com/anotherhale/intelligent-capability-standard/issues/28) — Propose machine-readable capability specification schema and validation rules | `spec.schema` | #26, #27 |
| [#29](https://github.com/anotherhale/intelligent-capability-standard/issues/29) — Create valid and invalid capability specification examples and mechanical validation | `spec.examples` | #28 |
| [#30](https://github.com/anotherhale/intelligent-capability-standard/issues/30) — Define capability specification schema evolution, versioning, and compatibility | `spec.evolution` | #28 |
| [#31](https://github.com/anotherhale/intelligent-capability-standard/issues/31) — ADR: normative schema designation and serialization policy | `spec.adr-normative-designation` | #26 |

### WS-04 — Implementation Realization and Declaration Schema

| Issue | Key | Blocked by |
|---|---|---|
| [#32](https://github.com/anotherhale/intelligent-capability-standard/issues/32) — Research: realization descriptors, declarations, attestations, and provenance | `real.research` | none (ready) |
| [#33](https://github.com/anotherhale/intelligent-capability-standard/issues/33) — Define normative realization and release model | `real.model` | #16, #26, #32 |
| [#34](https://github.com/anotherhale/intelligent-capability-standard/issues/34) — Define declaration structure and semantics | `real.declaration` | #33 |
| [#35](https://github.com/anotherhale/intelligent-capability-standard/issues/35) — Define declaration evidence reference and provenance binding | `real.evidence-provenance` | #33, #26 |
| [#36](https://github.com/anotherhale/intelligent-capability-standard/issues/36) — Define declaration verification status and trust boundary vocabulary | `real.trust-status` | #34, #35 |
| [#37](https://github.com/anotherhale/intelligent-capability-standard/issues/37) — Define harness/runtime independence and extension namespacing rules | `real.independence-namespacing` | #33 |
| [#38](https://github.com/anotherhale/intelligent-capability-standard/issues/38) — Produce multiple-realization declaration examples | `real.examples` | #34, #35, #36 |

### WS-05 — Profiles and Composition Semantics

| Issue | Key | Blocked by |
|---|---|---|
| [#39](https://github.com/anotherhale/intelligent-capability-standard/issues/39) — Research: profiles, capability selection, conformance profiles, and composition resolution | `prof.research` | none (ready) |
| [#40](https://github.com/anotherhale/intelligent-capability-standard/issues/40) — Define normative profile model and profile classes | `prof.model` | #39, #26, #20 |
| [#41](https://github.com/anotherhale/intelligent-capability-standard/issues/41) — Define profile inheritance, extension, and constraint composition | `prof.inheritance` | #40 |
| [#42](https://github.com/anotherhale/intelligent-capability-standard/issues/42) — Define capability composition model | `comp.model` | #15, #26, #39 |
| [#43](https://github.com/anotherhale/intelligent-capability-standard/issues/43) — Define compatibility, conflict detection, and incomplete-composition resolution | `comp.compatibility` | #42, #40 |
| [#44](https://github.com/anotherhale/intelligent-capability-standard/issues/44) — Produce representative profile and composition examples | `prof.examples` | #40, #42, #43 |
| [#45](https://github.com/anotherhale/intelligent-capability-standard/issues/45) — ADR: profile inheritance and composition conflict-resolution approach | `prof.adr` | #40, #42 |

### WS-06 — Assurance and Conformance Model

| Issue | Key | Blocked by |
|---|---|---|
| [#46](https://github.com/anotherhale/intelligent-capability-standard/issues/46) — Research: conformance assessment, assurance levels, and certification schemes | `ass.research` | none (ready) |
| [#47](https://github.com/anotherhale/intelligent-capability-standard/issues/47) — Define normative assurance concept model and boundaries | `ass.concept-model` | #46, #34, #35, #26 |
| [#48](https://github.com/anotherhale/intelligent-capability-standard/issues/48) — Define conformance requirements and conformance claim semantics | `ass.conformance` | #47 |
| [#49](https://github.com/anotherhale/intelligent-capability-standard/issues/49) — Define evidence quality, provenance, integrity, and retention | `ass.evidence-quality` | #47, #35 |
| [#50](https://github.com/anotherhale/intelligent-capability-standard/issues/50) — Define verification independence and assessor separation requirements | `ass.independence` | #47 |
| [#51](https://github.com/anotherhale/intelligent-capability-standard/issues/51) — Define test specification semantics and conformance result vocabulary | `ass.test-spec` | #48 |
| [#54](https://github.com/anotherhale/intelligent-capability-standard/issues/54) — Assess and define assurance levels, if justified | `ass.levels` | #46, #47 |
| [#52](https://github.com/anotherhale/intelligent-capability-standard/issues/52) — Define certification boundaries and governance prerequisites | `ass.certification-boundaries` | #47, #50 |
| [#53](https://github.com/anotherhale/intelligent-capability-standard/issues/53) — Define ongoing assurance, reassessment, suspension, and revocation semantics | `ass.ongoing` | #48, #52 |


## Dependency structure

- The parent workstreams form an ordered chain: WS-01 blocks WS-02, WS-02 blocks WS-03, WS-03 blocks WS-04, WS-04 blocks WS-05, and WS-05 blocks WS-06.
- Six research issues are ready immediately: `ont.research`, `tax.research`, `spec.research`, `real.research`, `prof.research` and `ass.research`.
- Cross-workstream normative dependencies are represented as native GitHub **blocked-by** links and repeated in each issue body.
- Drafting and research may proceed in parallel where useful. Acceptance and finalization MUST NOT occur until prerequisites are sufficiently resolved and owner decisions are recorded.
- The dependency graph is acyclic. APOLLO verified 73 native dependency edges with no cycles.

### Issue-level dependency map

- `ws-01` (#5) — blocked by: none (ready)
- `ws-02` (#6) — blocked by: #5
- `ws-03` (#7) — blocked by: #6
- `ws-04` (#8) — blocked by: #7
- `ws-05` (#9) — blocked by: #8
- `ws-06` (#10) — blocked by: #9
- `ont.research` (#11) — blocked by: none (ready)
- `ont.definition` (#12) — blocked by: #11
- `ont.identity` (#13) — blocked by: #12
- `ont.lifecycle` (#14) — blocked by: #13
- `ont.relationships` (#15) — blocked by: #12
- `ont.impl-separation` (#16) — blocked by: #13
- `ont.terminology` (#17) — blocked by: none (ready)
- `ont.examples` (#18) — blocked by: #12, #13, #15, #16
- `tax.research` (#19) — blocked by: none (ready)
- `tax.dimensions` (#20) — blocked by: #19, #12
- `tax.vocab-governance` (#21) — blocked by: #20
- `tax.rules` (#22) — blocked by: #20
- `tax.evolution` (#23) — blocked by: #21, #22
- `tax.examples` (#24) — blocked by: #20, #22
- `spec.research` (#25) — blocked by: none (ready)
- `spec.content-model` (#26) — blocked by: #12, #15, #20, #25
- `spec.interface-contracts` (#27) — blocked by: #26
- `spec.schema` (#28) — blocked by: #26, #27
- `spec.examples` (#29) — blocked by: #28
- `spec.evolution` (#30) — blocked by: #28
- `spec.adr-normative-designation` (#31) — blocked by: #26
- `real.research` (#32) — blocked by: none (ready)
- `real.model` (#33) — blocked by: #16, #26, #32
- `real.declaration` (#34) — blocked by: #33
- `real.evidence-provenance` (#35) — blocked by: #33, #26
- `real.trust-status` (#36) — blocked by: #34, #35
- `real.independence-namespacing` (#37) — blocked by: #33
- `real.examples` (#38) — blocked by: #34, #35, #36
- `prof.research` (#39) — blocked by: none (ready)
- `prof.model` (#40) — blocked by: #39, #26, #20
- `prof.inheritance` (#41) — blocked by: #40
- `comp.model` (#42) — blocked by: #15, #26, #39
- `comp.compatibility` (#43) — blocked by: #42, #40
- `prof.examples` (#44) — blocked by: #40, #42, #43
- `prof.adr` (#45) — blocked by: #40, #42
- `ass.research` (#46) — blocked by: none (ready)
- `ass.concept-model` (#47) — blocked by: #46, #34, #35, #26
- `ass.conformance` (#48) — blocked by: #47
- `ass.evidence-quality` (#49) — blocked by: #47, #35
- `ass.independence` (#50) — blocked by: #47
- `ass.test-spec` (#51) — blocked by: #48
- `ass.levels` (#54) — blocked by: #46, #47
- `ass.certification-boundaries` (#52) — blocked by: #47, #50
- `ass.ongoing` (#53) — blocked by: #48, #52

## Labels

Created for this backlog: `standards-development`, `normative`, `ontology`, `taxonomy`, `schema`, `assurance`, `conformance`, `research`, `architecture-decision`, `needs-owner-decision`, and `ws-01` through `ws-06`.

Reused existing repository label: `documentation`.

`needs-owner-decision` marks issues whose primary deliverable is an owner decision, or whose finalization is gated by one. Other issues may still record decisions in their bodies and in the coordination report; those decisions are not approved merely because the label is absent.

## Owner decision register

These decisions are recorded, not approved. No agent may silently convert a proposal into an accepted normative requirement.

### WS-01 — Capability Ontology and Identity
- Identifier and namespace strategy: URI, URN, reverse-DNS, content-addressed or another scheme; global vs namespace-scoped identity.
- Version identity syntax and whether capability versions are immutable.
- Capability granularity criteria and who may authorize a capability boundary.
- The minimal relationship set and whether specialization implies substitutability.
- The requirement identifier format and traceability authority.

### WS-02 — Controlled Taxonomy and Classification
- The final dimension set and whether any additional dimensions are justified.
- Whether dimension values are closed or open, and who approves additions.
- Extension namespace syntax and whether vendor extensions can affect conformance.
- Deprecation windows and compatibility guarantees for vocabulary changes.
- Authority for mapping external taxonomies.

### WS-03 — Capability Specification Schema
- Canonical serialization and whether a machine-readable schema is normative.
- The schema language for the draft proposal and the process for changing it.
- The specification versioning and compatibility model.
- Extensibility policy and whether unknown fields are rejected, ignored or preserved.
- The boundary between capability interface contracts and concrete protocol bindings.

### WS-04 — Implementation Realization and Declaration Schema
- Whether realization is a class, a release or a deployment-scoped entity.
- Provider identity and the scope of a declaration (release vs deployment vs environment).
- The minimal declaration status vocabulary and who may set each status.
- Whether signatures are required or optional for declarations and evidence.
- Evidence reference format, integrity mechanism and retention expectations.

### WS-05 — Profiles and Composition Semantics
- The profile class taxonomy and whether one profile may combine classes.
- Whether inheritance is permitted and whether multiple inheritance is permitted.
- Conflict resolution authority and precedence rules.
- Whether partial profiles are valid and how incomplete compositions are represented.
- The boundary between standards-level composition semantics and runtime resolution.

### WS-06 — Assurance and Conformance Model
- Whether assurance levels are justified and how they are defined.
- Independence criteria and whether AI agents may act as assessors.
- Conformance result vocabulary and partial-conformance semantics.
- Evidence retention, privacy and access rules.
- Whether and how ICS should pursue certification/accreditation governance; scheme ownership and legal/licensing implications.


## Milestone exit criteria status

- [x] Six workstreams have an actionable, dependency-aware backlog.
- [x] Every issue contains the required issue structure (APOLLO verified).
- [ ] Core terminology is consistent across workstreams (requires the WS-01 terminology register and milestone-exit reconciliation).
- [ ] Capability identity is independent of implementation identity (WS-01 deliverables).
- [ ] Classification is explicitly multidimensional (WS-02 deliverables).
- [ ] Specification and declaration semantics are distinct (WS-03 and WS-04 deliverables).
- [ ] Profiles and composition have defined conceptual boundaries (WS-05 deliverables).
- [ ] Assurance and conformance are distinct from certification (WS-06 deliverables).
- [ ] Every normative deliverable has acceptance criteria and traceability (issues do; deliverables are not yet produced).
- [ ] THEMIS has independently reviewed the proposed semantic architecture (an in-run structured review is recorded; independent confirmation is pending).
- [ ] APOLLO has verified the completed deliverables (backlog structure verified; normative deliverables pending).
- [ ] All unresolved owner decisions are explicitly documented (documented here and in issues; approvals pending).

The milestone is therefore **not complete**. This document establishes the backlog only.

## Normative and schema impact

None. This document and the associated issues introduce no normative requirements, schemas, catalog records, validators or runtime behavior. They define work to be done under the required review and authorization controls.
