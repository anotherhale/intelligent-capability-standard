# ADR-0006: Capability Identifier Strategy

- **Status:** Accepted
- **Decision date:** 2026-12-06
- **Decision authority:** ICS project owner
- **Scope:** Capability identity, namespace strategy and capability-version identity
- **Related work:** WS-01 — Capability Ontology and Identity; issue #13

## Context

ICS requires capability identifiers that remain stable across renames, are globally unambiguous, and do not conflate a capability with a particular version, implementation, release, offering or deployment. The identifier strategy must remain independent of any runtime, harness, vendor, model provider or implementation technology.

The namespace must have an accountable allocation authority. A domain name alone does not establish that authority or prove legal control.

## Decision

1. ICS uses persistent HTTPS URIs as the canonical form of capability identifiers.
2. The provisional namespace domain is **`intelligentcapability.org`**.
3. The provisional identifier base is **`https://id.intelligentcapability.org`**.
4. A stable capability identifier identifies the capability across its lifetime. A distinct immutable version identifier identifies one published semantic version of that capability.
5. A capability rename MUST NOT change its canonical identifier. Renamed or retired names are represented through governed aliases that resolve to the canonical identifier.
6. Canonical identifiers MUST NOT be reassigned or recycled, including after deprecation or retirement.
7. Namespace allocation is controlled by the designated ICS namespace authority. Contributors may propose capability definitions but do not acquire namespace authority merely by authoring them.
8. Capability identity and capability-version identity remain distinct from realization, implementation, release, offering and deployment identities.

Illustrative URI shape:

```text
https://id.intelligentcapability.org/capabilities/{capability-id}
https://id.intelligentcapability.org/capabilities/{capability-id}/versions/{version-id}
https://id.intelligentcapability.org/aliases/{alias}
```

These URI shapes illustrate the decision; exact path grammar, identifier syntax, alias resolution behavior and version semantics are specified by the WS-01 normative deliverable.

## Alternatives considered

- **`ics.org`:** concise, but not selected because the short name is ambiguous and the domain is associated with an existing organization.
- **`ics.ai`:** concise and AI-oriented, but not selected because it is associated with an existing AI business and would overemphasize AI relative to ICS's broader scope.
- **`ics-standard.org`:** descriptive, but less directly aligned with the standard's full name.
- **Reverse-DNS identifiers:** rejected as the canonical capability identity because they couple identity allocation to contributor-controlled domains and complicate a single globally governed namespace.
- **URN or content-addressed identifiers:** not selected as the canonical public identifier form; content addressing identifies content rather than the enduring capability concept, while URN resolution and namespace governance would require a separate operational scheme.

## Consequences

### Positive

- Capability identity is stable across renames and version evolution.
- The namespace has one accountable allocation authority.
- Capability versions can be immutable and independently referenced.
- Implementations and providers can publish realizations without owning canonical capability identity.
- HTTPS identifiers are naturally linkable and can support resolution.

### Trade-offs and follow-up

- The domain is **provisional** until registration and legal review are completed. This ADR does not claim that ICS currently owns or controls it.
- The project must establish the legal entity or governance body authorized to control the namespace, including authority succession if that body changes or ceases to exist.
- Resolution, redirects, long-term preservation and migration behavior must be designed so identifiers remain durable if hosting or domain arrangements change.
- The normative identity specification must define exact identifier grammar, version identity, alias lifecycle, collision handling, deprecation and resolution requirements.
- No catalog, registry, validator or runtime implementation is authorized by this ADR.

## Owner authorization

The ICS project owner explicitly selected `intelligentcapability.org` as the provisional namespace domain and approved proceeding with this identity strategy on 2026-12-06. The decision is recorded in `docs/DECISIONS.md` as D-013 and in the owner comment on issue #13.
