# Capability Domain Model (Initial)

Informative starting vocabulary pending normative specifications and schemas.

## Semantics and realization boundary

ICS capability semantics describe what a capability means and the externally meaningful properties a conforming realization must satisfy. An implementation realization describes how a particular product, service, software system, agent workflow, or composite satisfies those requirements. These are separate concerns: multiple materially different realizations may conform to the same capability version.

Normative requirements apply consistently across conforming realizations. A particular architecture, agent topology, AI harness, orchestration framework, runtime, vendor or technology is not implied by a capability definition. Any necessary implementation constraint must be stated explicitly and justified by an applicable normative requirement. Conformance is established through attributable evidence against the requirements, not by resemblance to a reference implementation. This separation is an application of the foundational Implementation Independence principle (D-017); see [Foundational Principles](FOUNDATIONAL-PRINCIPLES.md) and [D-017 in the decision register](DECISIONS.md#d-017--implementation-independence).

## Entities
- **Capability:** technology-independent definition of externally meaningful functionality, described by purpose, contract, constraints and observable outcomes; not a running system, tool, product or implementation.
- **Capability version:** immutable published contract revision with explicit compatibility/supersession.
- **Capability composition:** higher-level capability realized through dependencies, with mappings, constraint propagation and failure semantics.
- **Implementation:** concrete realization such as software, product, service, model-backed system, agent workflow or composite.
- **Implementation release:** immutable implementation version with provenance, dependencies, configuration and supported capability versions.
- **Declaration:** provider claim that a release realizes a capability under stated conditions; not proof.
- **Profile:** reusable requirements, constraints, context, assurance expectations or autonomy limits.
- **Evidence:** attributable artifact/observation bound to source, subject, procedure, time, environment and versions.
- **Verification:** determines whether requirements are satisfied through objective evidence/tests.
- **Validation:** determines whether intended use and stakeholder needs are met in a stated context.
- **Conformance assessment:** evaluation against a specified standard, capability contract, profile and procedure. Capability conformance is an ICS concern; evolution-framework conformance is an IEC concern (D-014).
- **Certification:** formal attestation under an authorized scheme, requiring governance beyond a registry entry or self-run test.
- **Registry record:** published/discoverable record with identity, version, status and provenance.

## Separate identities
Capability ID/version; implementation ID/release; provider ID; profile ID/version; test procedure/suite ID/version; evidence ID; assessment ID; certification ID/status. Do not conflate them.

## Relationships
A capability has versions and may depend on other capabilities. A capability version can have multiple implementation releases. An implementation release may declare multiple realizations. Profiles apply under defined rules. Evidence supports claims about subjects under conditions. Assessments evaluate evidence. Schemes may issue, suspend, revoke or expire certification.

## Initial orthogonal classification dimensions

| Dimension | Illustrative terms |
|---|---|
| Delivery | product, service, internal, embedded |
| Realization | traditional, generative, hybrid |
| Composition | primitive, composite |
| Origin | native, external, generated, adapted |
| Evolution | static, configurable, adaptive, evolutionary |

These terms are illustrative, not controlled vocabularies. Classification never substitutes for a normative contract.

## Contract concepts
Purpose/scope, actors, inputs/outputs, preconditions, postconditions, invariants, constraints, dependencies, authority assumptions, failure modes, quality attributes, measurable outcomes, security/privacy/safety, context and verification approach. Normative schemas define required and conditional fields.
