# Interoperability Contracts — Initial Direction

ICS targets independent runtimes, catalogs, toolchains, implementation partners and assessment organizations.

## Principles
- Normative semantics are independent of API, database and transport.
- Define stable identifiers and versioned schemas before protocol bindings.
- Support machine-readable exchange and human interpretation.
- Preserve provenance and exact version references.
- Handle unknown extensions under explicit compatibility rules.
- Namespaced vendor/runtime extensions cannot redefine core semantics.

## Ecosystem mappings
- **IEC:** references capability IDs, spec versions, implementation releases and assurance requirements while governing evolution; ICS grants no evolution authority.
- **Orynth:** consumes specifications/declarations for discovery, compatibility and execution planning. Adapter/invocation semantics remain Orynth-owned. Runtime evidence is not automatically certification.
- **Harnesses:** agents, tools, prompts and workflows may contribute to a capability; a harness manifest is not automatically an ICS contract.
- **External catalogs:** listings, API operations, taxonomies or benchmarks may provide metadata but are not capability specifications without explicit semantic mapping.

## Initial contract topics
Capability/version references; implementation release declarations; profiles/constraint resolution; dependencies/composition; evidence integrity; conformance records; registry discovery; deprecation and compatibility. Formal contracts follow ontology and identifier decisions.
