# Initial Decisions

- **D-001 — Independent standard (Accepted):** ICS is independent of IEC and Orynth and usable without either.
- **D-002 — Name (Accepted):** Project is Intelligent Capability Standard (ICS); its catalog artifact is the Intelligent Capability Catalog.
- **D-003 — Technology/harness independence (Accepted):** normative definitions do not depend on language, vendor, runtime, model provider or harness.
- **D-004 — Separate identities (Accepted):** capability differs from implementation; one capability may have many realizations.
- **D-005 — Orthogonal classification (Accepted):** delivery, realization, composition, origin and evolution are dimensions, not mutually exclusive types.
- **D-006 — Evidence over declaration (Accepted):** declaration is a claim, not proof; evidence binds to exact versions and conditions.
- **D-007 — Independent verification (Accepted):** an implementation cannot be the sole authority validating its conformance.
- **D-008 — Assurance states (Accepted):** declaration, specification validity, conformance, operational assurance and certification are distinct.
- **D-009 — Certification governance (Accepted):** no certification/accreditation scheme is currently operated; impartiality, assessor qualifications, audit, surveillance, suspension, revocation and appeals require design.
- **D-010 — Orynth proving ground (Accepted):** Orynth may implement/test ICS but does not own normative semantics or independently certify.
- **D-011 — IEC boundary (Accepted):** IEC governs evolution; ICS defines capability semantics/contracts.
- **D-012 — Pantheon (Accepted):** Pantheon skills are adapted for ICS; AGENTS.md establishes this repo's authority and standards discipline.
- **D-013 — Capability identifier strategy (Accepted):** Capability identity uses persistent, globally unambiguous HTTPS URIs under an ICS-controlled namespace. The provisional namespace domain is `intelligentcapability.org`; the identifier base is `https://id.intelligentcapability.org`. A stable capability identifier is distinct from its immutable version identifier. Renames MUST preserve the canonical identifier and use aliases; identifiers MUST NOT be reassigned or recycled, including after deprecation or retirement. Namespace allocation is controlled by the ICS namespace authority once formally designated. Domain registration, legal review, legal ownership, formal designation of the namespace authority, authority succession and operational resolution arrangements remain governance/administrative prerequisites and are not asserted by this decision. ADR-0006 remains Proposed; the normative identity requirements, exact identifier grammar, version identity syntax, alias-resolution policy and namespace-authority formalization remain pending. See [ADR-0006](adr/0006-capability-identifier-strategy.md).

## Open decisions
Normative document structure; capability identifier normative grammar, version identity syntax/immutability, alias/redirect resolution policy and formal namespace-authority designation/succession; semantic versioning/compatibility; taxonomy governance/deprecation; composition semantics; profile types/inheritance/conflicts; evidence envelope/integrity/provenance/retention; conformance result vocabulary/suite packaging; certification/accreditation governance; registry trust/discovery/federation; licensing and contribution governance.
