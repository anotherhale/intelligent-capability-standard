# Architecture and Project Boundaries

## Position
ICS is the independent source of truth for capability semantics. The Intelligent Capability Catalog is a managed body of versioned definitions and declarations, not the ontology, registry software or runtime itself.

## Logical concerns
1. Ontology: concepts and relationships.
2. Taxonomy: controlled classification dimensions and terms.
3. Specification: normative capability and implementation contracts.
4. Profiles: reusable requirement/constraint sets.
5. Registry: publication, identity, discovery and lifecycle.
6. Assurance: evidence, tests, verification and validation.
7. Conformance/certification: assessment requirements and scheme governance.
8. Reference tooling: validators, catalog tools and examples.

## Ecosystem boundaries
- **ICS:** capability identity/semantics, classifications, contracts, realization descriptors, profiles, catalog metadata, assurance and conformance.
- **IEC:** platform-independent software evolution governance: authority, permissions, constraints, lifecycle and advancement decisions. IEC may reference ICS definitions but does not redefine them.
- **Orynth:** runtime semantics: discovery/resolution, invocation, durable orchestration, execution lifecycle, validation execution, observability, recovery and evidence collection. It may demonstrate ICS conformance but does not own the universal ontology or independently grant certification.
- **Agent harnesses:** model interaction and agent orchestration. Their manifests may be mapped to ICS concepts but do not define ICS semantics.

## Interaction model
A publisher authors a capability specification under ICS. An implementation provider declares that a release realizes it. A runtime discovers/resolves the declaration. Execution produces observations/evidence. Verification evaluates evidence against requirements and profiles. IEC may govern evolution of an implementation and require renewed evidence after material change. An authorized scheme may issue certification under its own rules.

## Design rules
- Separate capability, realization, offering, build, deployment and assessment identities.
- Keep classification dimensions orthogonal unless formally constrained.
- Composition defines dependencies, constraints, compatibility and failure semantics.
- Profiles cannot silently weaken normative guarantees.
- Evidence binds to exact versions and conditions.
- Runtime observations are not automatically normative evidence.
- Certification is not a boolean emitted by local tests.
- Core schemas cannot assume Orynth internals.
- Runtime extensions are namespaced and cannot redefine core semantics.

## Open design
Capability identifier strategy (direction accepted in D-013; normative grammar, alias resolution and namespace-authority formalization pending); capability version identity syntax, immutability and compatibility; profile inheritance, composite semantics, evidence envelopes, conformance vocabulary and certification governance.
