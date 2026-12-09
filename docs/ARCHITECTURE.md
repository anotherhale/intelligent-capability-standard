# Architecture and Project Boundaries

## Position
ICS is the independent source of truth for capability semantics. The Intelligent Capability Catalog is a managed body of versioned definitions and declarations, not the ontology, registry software or runtime itself.

## Implementation Independence

Implementation Independence is a foundational, cross-cutting ICS principle (D-017). ICS defines capability semantics, normative requirements, assurance obligations and conformance criteria independently of implementation architecture, agent architecture, AI harness, orchestration framework, execution environment, vendor or technology stack. Implementations MAY realize the same capability through different architectures and technologies, but MUST satisfy the same applicable normative semantics.

ICS specifications distinguish:
- **Capability semantics:** the meaning, purpose and required properties of a capability.
- **Normative requirements:** mandatory conditions and constraints for conforming realizations.
- **Implementation realization:** the architecture, mechanisms, technologies and processes used to satisfy requirements.
- **Assurance and conformance evidence:** attributable evidence used to evaluate and demonstrate satisfaction.

ICS does not prescribe a realization except where an explicit normative requirement justifies a necessary constraint. No agent, harness, framework, vendor, reference implementation or technology is canonical by default. Architectural freedom does not permit semantic ambiguity, weakened requirements or conformance by resemblance. See [Foundational Principles](FOUNDATIONAL-PRINCIPLES.md).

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
- **IEC:** platform-independent software evolution governance, including its foundational Constitution and universal protected boundaries for authority, objectives, constraints, evidence, evaluation, containment, transition and recoverability. IEC may consume ICS capability definitions and evidence but does not redefine capability semantics.
- **Orynth:** runtime semantics: discovery/resolution, invocation, durable orchestration, execution lifecycle, validation execution, observability, recovery and evidence collection. It may demonstrate ICS conformance but does not own the universal ontology or independently grant certification.
- **Agent harnesses:** model interaction and agent orchestration. Their manifests may be mapped to ICS concepts but do not define ICS semantics.

## IEC constitutional interface

The IEC Constitution applies to every evolutionary process claiming IEC conformance, regardless of autonomy level. Its constitutional invariants govern the legitimacy of evolution; ICS remains independent and does not incorporate the Constitution as an ICS dependency. ICS specifications may declare capability-level constraints, preconditions, postconditions, permissions, failure behavior and assurance evidence. Those declarations do not create authority to weaken IEC constitutional invariants or any effective hard constraint governing an IEC evolution run. An ICS conformance result is not an IEC constitutional-conformance result, and the two claims must remain separately scoped and evidenced.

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
- Core schemas cannot assume Orynth internals or any other specific implementation's internals.
- Normative semantics and conformance criteria remain stable across conforming implementation realizations; implementation-specific constraints require explicit normative justification.
- Runtime extensions are namespaced and cannot redefine core semantics.

## Open design
Capability identifier strategy (direction accepted in D-013; normative grammar, alias resolution and namespace-authority formalization pending); capability version identity syntax, immutability and compatibility; profile inheritance, composite semantics, evidence envelopes, conformance vocabulary and certification governance.
