# Intelligent Capability Standard

ICS is an independent, technology-neutral standard for defining, classifying, specifying, realizing, discovering, and assuring capabilities across software and intelligent systems.

The **Intelligent Capability Catalog** is the catalog artifact maintained under the standard. It is a versioned collection of capability definitions and implementation declarations—not merely a list of tools, products, or agent skills.

## Ecosystem boundaries

| Project | Owns | Does not own |
|---|---|---|
| ICS | Capability ontology, taxonomy, specifications, realizations, profiles, registry, assurance and conformance | Evolution governance or execution runtime |
| IEC | Platform-independent governed evolution semantics: authority, constraints, lifecycle and decisions | Capability execution |
| Orynth | Runtime semantics: discovery, resolution, invocation, durable orchestration, validation and evidence collection | Universal capability ontology or IEC governance |
| Agent harnesses | Model interaction and agent orchestration | Authority over ICS or IEC semantics |

These are distinct authorities linked by contracts, not a mandatory call hierarchy. ICS must be useful without IEC or Orynth.

## Core principles

1. Technology-, vendor-, runtime- and harness-independent definitions.
2. Separate capability identity from implementation and release identity.
3. Evidence over assertion: a declaration is not proof.
4. Independent verification: an implementation cannot be the sole authority validating its own conformance.
5. Composability with explicit dependencies, constraints and failure semantics.
6. Versioning, compatibility, deprecation and provenance are explicit.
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

## Six areas

- Ontology: concepts, identities, relationships, composition.
- Specification: purpose, inputs/outputs, preconditions, postconditions, constraints, dependencies, failure behavior, measurable outcomes.
- Realization: traditional software, products, services, generative systems, agent workflows, composites and adaptive systems.
- Profiles: reusable requirements, contexts, constraints and autonomy limits.
- Assurance: test specifications, evidence, verification, validation and conformance.
- Registry: identifiers, publication, discovery, versioning, provenance and lifecycle.

## Assurance vocabulary

Declaration is a provider claim. Specification validity checks structural and semantic completeness. Implementation conformance evaluates evidence against requirements. Operational assurance evaluates continued behavior in a deployment context. Certification is a formal status under an authorized scheme and is not implied by a local test run.

Certification/accreditation governance, assessor qualification, impartiality, surveillance and appeals remain future design work. This repository does not currently confer certification.

## Status

This repository establishes project direction and initial architecture, not a complete or ratified standard. See `docs/PROJECT-CHARTER.md`, `docs/ARCHITECTURE.md`, `docs/DOMAIN-MODEL.md`, `docs/DECISIONS.md` and `docs/ROADMAP.md`.