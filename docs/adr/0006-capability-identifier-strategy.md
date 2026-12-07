# ADR-0006: Capability Identifier Strategy

- **Status:** Proposed (owner-selected direction; normative specification pending)
- **Decision date:** 2026-12-06
- **Decision authority:** ICS project owner (authorization recorded separately in D-013)
- **Scope:** Capability identity, namespace strategy and capability-version identity
- **Related work:** WS-01 — Capability Ontology and Identity; issue #13

## Context

ICS requires capability identifiers that remain stable across renames, are globally unambiguous, and do not conflate a capability with a particular version, implementation, release, offering or deployment. The identifier strategy must remain independent of any runtime, harness, vendor, model provider or implementation technology. Capability identity is global under a single ICS-governed namespace rather than scoped to a contributor, implementation or provider namespace.

The namespace must have an accountable allocation authority. A domain name alone does not establish that authority or prove legal control.

## Proposed direction

1. Use persistent HTTPS URIs as the canonical form of capability identifiers.
2. Use **`intelligentcapability.org`** as the provisional namespace domain.
3. Use **`https://id.intelligentcapability.org`** as the provisional identifier base.
4. A stable capability identifier identifies the capability across its lifetime. A distinct immutable version identifier identifies one published version of that capability. D-015 (Q2-C) fixes version identity as immutable and distinct from capability identity, with compatibility carried as explicit metadata rather than inferred from the identifier; the concrete version-identifier syntax remains open and is tracked in Section 7.4 of the normative deliverable.
5. A capability rename MUST NOT change its canonical identifier. Renamed or retired names are represented through governed aliases that resolve to the canonical identifier.
6. Canonical identifiers MUST NOT be reassigned or recycled, including after deprecation or retirement.
7. Namespace allocation is controlled by the ICS namespace authority once formally designated. Contributors may propose capability definitions but do not acquire namespace authority merely by authoring them.
8. Capability identity and capability-version identity remain distinct from realization, implementation, release, offering and deployment identities.

The MUST and MUST NOT statements above are proposed requirements. They are to be carried into the WS-01 normative identity deliverable with stable requirement identifiers and recorded verification strategies; they are not yet approved normative requirements.

Illustrative URI shape:

```text
https://id.intelligentcapability.org/capabilities/{capability-id}
https://id.intelligentcapability.org/capabilities/{capability-id}/versions/{version-id}
https://id.intelligentcapability.org/aliases/{alias}
```

These URI shapes illustrate the proposed direction; exact path grammar, identifier syntax, alias resolution behavior and version semantics belong in the WS-01 normative deliverable.

## Alternatives considered

- **`ics.org`:** not selected; the short name is ambiguous and does not communicate the full standard name.
- **`ics.ai`:** not selected; it overemphasizes AI even though ICS is intended to cover capabilities beyond AI.
- **`ics-standard.org`:** not selected; it is descriptive but less directly aligned with the standard's full name.
- **Reverse-DNS identifiers:** not selected as the canonical capability identity because they couple identity allocation to contributor-controlled domains and complicate a single globally governed namespace.
- **URN or content-addressed identifiers:** not selected as the canonical public identifier form. Content addressing identifies content rather than the enduring capability concept; URN resolution and namespace governance would require a separate operational scheme.

## Consequences and follow-up

### Expected benefits

- Capability identity remains stable across renames and version evolution.
- The namespace is intended to have one accountable allocation authority once that authority is formally established.
- Capability versions can be immutable and independently referenced.
- Implementations and providers can publish realizations without owning canonical capability identity.
- HTTPS identifiers are naturally linkable and can support resolution.

### Constraints and unresolved work

- The domain is **provisional** until registration and legal review are completed. This ADR does not claim that ICS currently owns or controls it.
- The project must formally designate the legal entity or governance body authorized to control the namespace, including authority succession if that body changes or ceases to exist. Legal review remains outstanding.
- Resolution, redirects, long-term preservation and migration behavior must be designed so identifiers remain durable if hosting or domain arrangements change.
- The normative identity specification must define exact identifier grammar, alias lifecycle, collision handling, deprecation and resolution requirements. Version identity properties are fixed by D-015; the version-identifier syntax remains open.
- Compatibility, conformance and interoperability impacts must be analyzed in the normative deliverable.
- No catalog, registry, validator or runtime implementation is authorized by this ADR.

### Prerequisite tracking

The administrative and legal prerequisites above are tracked in issue #61 (namespace authority designation and succession, domain registration and legal ownership, legal review, resolution and preservation arrangements). A prerequisite recorded only in this ADR is not treated as satisfied; issue #61 carries the acceptance criteria and the owner decision record.

## Owner authorization (recorded separately)

The ICS project owner selected `intelligentcapability.org` as the provisional namespace domain and authorized proceeding with this identity direction on 2026-12-06. That authorization is recorded separately as **D-013** in `docs/DECISIONS.md` and in the owner comment on issue #13. The owner subsequently approved **D-015** (2026-12-06), which settles the identity-semantics questions Q1-B (opaque generated token properties), Q2-C (immutable version identity with explicit compatibility metadata), Q3-D (aliases resolve by permanent redirect, canonical identifiers dereference to a resolution record) and Q4-A (relationship closure, with hierarchy and composition deferred to #15). This ADR remains a proposal record; it does not itself assert acceptance. The normative identity deliverable remains subject to independent THEMIS review and APOLLO verification before finalization.
