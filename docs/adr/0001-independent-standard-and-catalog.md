# ADR-0001: Independent Standard and Catalog Artifact

- **Status:** Accepted
- **Date:** 2026-12-05

Capability semantics apply beyond Orynth and IEC-governed evolution. Housing them inside either project would couple universal semantics to a runtime or governance framework.

**Decision:** Establish Intelligent Capability Standard (ICS) as an independent, technology-neutral standards project. The Intelligent Capability Catalog is a catalog artifact maintained under the standard, not the entire project. ICS defines ontology, taxonomy, specifications, realizations, profiles, registry semantics, assurance and conformance. IEC defines governed evolution. Orynth implements runtime semantics and may serve as a proving ground.

Consequences: ICS is independently useful; normative content cannot embed Orynth architecture; integrations use versioned contracts; certification needs independent governance; detailed schemas and assessment rules remain future work.
