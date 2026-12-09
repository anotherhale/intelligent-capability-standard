# Foundational Principles — Implementation Independence

- **Status:** Accepted foundational ICS principle, recorded as D-017 on 2026-12-07.
- **Owner approval:** [ICS issue #78](https://github.com/anotherhale/intelligent-capability-standard/issues/78#issuecomment-7501423887).
- **Relationship:** Builds on and clarifies D-003; applies across ICS, not only OD-10.

## 1. Principle

The Intelligent Capability Standard (ICS) MUST define capabilities, governance semantics, assurance requirements, and conformance criteria independently of any particular implementation, agent architecture, AI harness, orchestration framework, execution environment, vendor, or technology stack.

ICS specifies **what a capability means, what a conforming realization must satisfy, what constraints apply, and what evidence demonstrates conformance**. ICS does not prescribe **how an implementation realizes a capability**, except where an implementation constraint is explicitly necessary to satisfy an applicable normative requirement.

Implementations MAY realize ICS-defined capabilities through different architectures, technologies, organizational arrangements, and combinations of human and automated actors.

Implementations MUST demonstrate that their realization satisfies the applicable normative requirements. Architectural or technological differences do not, by themselves, establish nonconformance.

## 2. Required conceptual separation

ICS specifications MUST distinguish the following concerns:

- **Capability semantics:** the meaning, purpose, scope, and externally meaningful properties of a capability.
- **Normative requirements:** mandatory conditions, constraints, and outcomes that every conforming realization must satisfy.
- **Implementation realization:** the architecture, mechanisms, technologies, actors, and processes used by a particular implementation to satisfy those requirements.
- **Assurance and conformance evidence:** attributable evidence and assessment procedures used to evaluate and demonstrate satisfaction of the applicable requirements.

These concerns may be represented together in an artifact, schema, or system, but their meanings and authority MUST remain distinguishable.

## 3. Normative implications

1. ICS specifications MUST NOT make a particular implementation, product, runtime, agent, AI harness, orchestration framework, model provider, vendor, or technology canonical by implication.
2. An implementation-specific constraint MUST be explicit and justified by an applicable normative requirement; incidental characteristics of a reference implementation MUST NOT become requirements.
3. Conforming implementations MAY differ in internal architecture, technology, deployment, actor arrangement, and execution strategy.
4. Such differences MUST NOT change the meaning of the capability or weaken, waive, or reinterpret applicable normative requirements.
5. Conformance MUST be evaluated against the applicable ICS semantics, requirements, profiles, and evidence criteria—not against architectural resemblance to a reference implementation.
6. A reference implementation MAY demonstrate one realization and support interoperability or testing, but MUST NOT become the exclusive realization unless an explicit normative requirement establishes that restriction.
7. These requirements apply across the ontology, taxonomy, capability specifications, realization declarations, profiles, assurance model, conformance requirements, registry semantics, interoperability provisions, and governance mechanisms.

## 4. Governance and functional neutrality

Where ICS defines governance functions such as authorization, implementation, evaluation, verification, or execution, it defines the function and required properties rather than prescribing a named agent or software component.

Implementations MAY distribute these functions across people, agents, services, conventional automation, or combinations thereof. Where one actor or system performs multiple functions, all applicable independence, separation-of-authority, and evidence requirements MUST still be satisfied. Different names or separate agent instances alone do not establish independence.

No agent, harness, framework, execution environment, or implementation acquires authority through capability, performance, confidence, evaluation results, verification results, or successful prior operations. Authority must derive from the applicable legitimate governance source and remain within its explicit scope.

## 5. Relationship to other ICS decisions

- **D-003:** Remains accepted and is clarified by this broader principle.
- **D-004:** Separate capability and implementation identities remain essential; this principle makes the semantic boundary explicit.
- **D-006 and D-007:** Evidence and independent verification remain necessary; implementation diversity does not weaken them.
- **D-010:** Orynth may serve as a proving ground or reference realization, but does not become normative by doing so.
- **D-014 and D-016:** ICS retains its independent normative domain and does not import IEC constitutional semantics as an ICS dependency.
- **OD-10:** Merge authorization is one application of implementation independence. Its policy MUST be agent- and harness-independent.

## 6. Conformance interpretation

Implementation independence is not permission for implementations to define their own meaning of an ICS capability. A conforming realization is free to choose its internal means, but it remains accountable to the same applicable normative semantics, constraints, profiles, and evidence requirements.

This principle does not itself ratify every proposed ICS specification or establish a certification scheme. The normal normative review, approval, assurance, and conformance processes continue to apply.
