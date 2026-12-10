# Intelligent Capability Standard

**ICS** is an independent, technology-neutral standard for defining, classifying, specifying, realizing, discovering and assuring capabilities delivered by software and intelligent systems.

The **Intelligent Capability Catalog** is the catalog artifact maintained under this standard. It is a structured, versioned body of capability definitions and implementation declarations—not merely a list of tools, products or agent skills.

## Project boundaries

| Project | Responsibility | Not responsible for |
|---|---|---|
| **ICS** | Capability ontology, taxonomy, specifications, realization models, profiles, registry semantics, assurance and conformance | Governing software evolution or executing implementations |
| **IEC** | Platform-independent semantics for governed software evolution: authority, constraints, decisions and lifecycle | Capability runtime execution |
| **Orynth** | Runtime/execution semantics: discovery, resolution, invocation, durable orchestration, validation and evidence collection | Universal capability ontology or IEC governance |
| **Agent harnesses** | Model interaction and agent orchestration | Independent authority over ICS or IEC semantics |

These are distinct authorities linked by contracts, not a mandatory call hierarchy. ICS must be useful without IEC or Orynth.

### Relationship to the IEC Constitution

IEC has adopted a foundational Constitution that establishes universal protections for governed evolution, including authority, objective, constraint, evidence, evaluation, containment, transition, and recoverability integrity. Those protections apply to every IEC-conformant evolutionary process regardless of autonomy level. ICS does not own or redefine those constitutional semantics. ICS remains independently usable and specifies capability-level semantics, declarations, constraints, profiles, assurance, and conformance. A capability declaration or ICS conformance claim does not itself establish IEC constitutional conformance.

## Foundational principle: implementation independence
ICS defines capability semantics, normative requirements, assurance obligations and conformance criteria independently of any particular implementation, agent architecture, AI harness, orchestration framework, execution environment, vendor or technology stack. Implementations may differ, but they MUST satisfy the same applicable normative semantics. Implementation freedom does not permit semantic ambiguity or weakened requirements. See [Foundational Principles](docs/FOUNDATIONAL-PRINCIPLES.md) and accepted decision [D-017](docs/DECISIONS.md).

## Core principles
1. Implementation-independent semantics and conformance requirements; no canonical realization absent an explicit normative requirement.
2. Separate capability identity from implementation and release identity.
3. Evidence over assertion: a declaration is not proof.
4. Independent verification; implementations cannot be sole authorities for their own conformance.
5. Composability with explicit dependencies, constraints and failure semantics.
6. Explicit versioning, compatibility, deprecation and provenance.
7. Distinguish declaration, verification, operational assurance and certification.
8. Replaceable tools and open interoperability.

## Classification is multidimensional

| Dimension | Illustrative values |
|---|---|
| Delivery model | Product, service, internal, embedded |
| Realization model | Traditional, generative, hybrid |
| Composition | Primitive, composite |
| Implementation origin | Native, external, generated, adapted |
| Evolution model | Static, configurable, adaptive, evolutionary |

These dimensions are orthogonal; they are not one mutually exclusive type list. Terms remain illustrative until formally governed.

## Areas of the standard
- **Ontology:** concepts, identities, relationships and composition.
- **Specification:** purpose, inputs/outputs, preconditions, postconditions, constraints, dependencies, failure behavior and measurable outcomes.
- **Realization:** traditional software, products, services, generative systems, agent workflows, composites and adaptive systems.
- **Profiles:** reusable requirements, contexts, constraints and autonomy limits.
- **Assurance:** test specifications, evidence, verification, validation and conformance.
- **Registry:** identifiers, publication, discovery, versioning, provenance and lifecycle.

## Assurance vocabulary
Declaration is a provider claim. Specification validity checks structural and semantic completeness. Implementation conformance evaluates evidence against requirements. Operational assurance evaluates continued behavior in a deployment context. Certification is a formal status under an authorized scheme and is not implied by a local test run.

Certification/accreditation governance, assessor qualification, impartiality, surveillance and appeals remain future design work. This repository does not currently confer certification.

## Repository status
This repository establishes project direction and initial architecture; it is not yet a complete or ratified standard. See [Project Charter](docs/PROJECT-CHARTER.md), [Architecture](docs/ARCHITECTURE.md), [Domain Model](docs/DOMAIN-MODEL.md), [Decisions](docs/DECISIONS.md) and [Roadmap](docs/ROADMAP.md).
