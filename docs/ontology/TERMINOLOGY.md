# Cross-Workstream Terminology Register

Living register of terms used across WS-01 to WS-06. It implements issue #17. Definitions
here are **candidate** until the owning workstream promotes them to normative text.

> **Status:** Candidate register. Every term is `candidate` until its owning workstream
> finalizes the normative definition. The register remains **open** until all six workstreams
> have contributed terminology candidates and the milestone-exit reconciliation is complete;
> it must not be closed before then (issue #17).
>
> Whether this register is normative or informative, and which parts are normative, is an
> **open owner decision**. No term below is asserted as an accepted normative definition.

## 1. Term status vocabulary

| Status | Meaning |
|---|---|
| `candidate` | Proposed definition; not yet normative. Default for new terms. |
| `active` | Definition accepted by the owning workstream as the canonical working meaning. |
| `deprecated` | Superseded; retained with a pointer to the replacement. Must not be used in new normative text. |
| `avoided` | Non-canonical synonym; listed only to redirect authors to the canonical term. |

Status `active` does not mean normative; normative status is a separate, owner-controlled
decision.

## 2. Canonical terms

| Term | Definition (candidate) | Status | Owner | Source |
|---|---|---|---|---|
| capability | Technology-independent definition of externally meaningful functionality, described by purpose, contract, constraints and observable outcomes; not a running system, tool, product or implementation. | candidate | WS-01 | Domain Model; #12 |
| capability version | Immutable published contract revision with explicit compatibility and supersession rules. | candidate | WS-01 | Domain Model; #14 |
| capability identifier | Stable identifier for a capability across its lifetime; distinct from a version identifier. | candidate | WS-01 | ADR-0006; #13 |
| capability version identifier | Identifier for one immutable published version of a capability; distinct from the capability identifier. | candidate | WS-01 | ADR-0006; #13 |
| capability composition | Higher-level capability realized through dependencies, with mappings, constraint propagation and failure semantics. | candidate | WS-05 | Domain Model; #42 |
| implementation | Concrete realization such as software, product, service, model-backed system, agent workflow or composite. | candidate | WS-04 | Domain Model; #33 |
| implementation release | Immutable implementation version with provenance, dependencies, configuration and supported capability versions. | candidate | WS-04 | Domain Model; #33 |
| realization | The relationship or act by which an implementation release provides a capability under stated conditions. | candidate | WS-04 | Domain Model; #33 |
| declaration | Provider claim that a release realizes a capability under stated conditions; not proof. | candidate | WS-04 | Domain Model; #34 |
| profile | Reusable set of requirements, constraints, context, assurance expectations or autonomy limits. | candidate | WS-05 | Domain Model; #40 |
| evidence | Attributable artifact or observation bound to source, subject, procedure, time, environment and versions. | candidate | WS-06 | Domain Model; #49 |
| verification | Determination, through objective evidence or tests, of whether stated requirements are satisfied. | candidate | WS-06 | Domain Model; #48 |
| validation | Determination of whether intended use and stakeholder needs are met in a stated context. | candidate | WS-06 | Domain Model; #48 |
| conformance assessment | Evaluation of a subject against a specified standard, capability contract, profile and procedure. | candidate | WS-06 | Domain Model; #48 |
| conformance claim | A statement that a subject conforms to a specification, profile or requirement set, with its scope and conditions. | candidate | WS-06 | #48 |
| assurance | The justified confidence, supported by evidence, that a claim holds under stated conditions. | candidate | WS-06 | #47 |
| certification | Formal attestation under an authorized scheme; requires governance beyond a registry entry or self-run test. | candidate | WS-06 | Domain Model; #52 |
| registry record | Published or discoverable record carrying identity, version, status and provenance. | candidate | WS-06 | Domain Model; #53 |
| provider | Party that publishes a declaration or realization; holds its own provider identity, distinct from capability identity. | candidate | WS-04 | Domain Model |
| offering | A provider's packaged way of making a capability available; distinct from the capability and from an implementation release. | candidate | WS-04 | Domain Model |
| deployment | A particular instantiated environment in which an implementation release runs; distinct from release and offering identity. | candidate | WS-04 | Domain Model |
| requirement | An atomic, testable obligation stated with RFC 2119 terminology, scoped to an actor and condition, with a stable identifier and verification strategy. | candidate | Cross-cutting | TRACEABILITY.md; #17 |
| normative | Text that imposes or defines obligations and that a conforming artifact is assessed against. | candidate | Cross-cutting | AGENTS.md |
| informative | Text that explains, illustrates or motivates without imposing obligations. | candidate | Cross-cutting | AGENTS.md |
| capability boundary | The limit that separates one capability from adjacent capabilities, tools, products, services, workflows, implementations, releases, offerings and deployments. | candidate | WS-01 | #12 |
| granularity | The level of decomposition at which a capability is defined; how coarse or fine a capability is. | candidate | WS-01 | #12 |

## 3. Synonyms and avoided terms

These are not canonical. Authors use the canonical term in the left column.

| Avoided term | Use instead | Reason |
|---|---|---|
| skill (as a capability synonym) | capability | A harness skill is an implementation artifact, not a capability. |
| feature | capability | Features are product-scoped and do not carry the capability's technology-independent contract. |
| service (as a capability synonym) | capability, or offering | A service is a delivery form; capability identity is separate from delivery. |
| model | implementation | A model is one realization technology, not a capability. |
| certification (for a self-run test) | conformance claim | Self-run tests do not confer certification (D-009). |
| proof (for a declaration) | declaration | A declaration is a claim; evidence is what supports it (D-006). |
| tool | capability, or implementation | A tool is an implementation artifact. |

## 4. Conflict resolution rules

1. The canonical term in section 2 wins over any synonym in section 3.
2. A workstream that needs a different meaning for a term raises a conflict on issue #17 rather than redefining it locally.
3. A conflict is resolved explicitly and recorded here; it is not resolved by silence.
4. A deprecated term is retained with a pointer to its replacement and is not reused for a new meaning.
5. Until the owner decides whether the register is normative, a conflict in a normative document is escalated to the owner rather than settled by this register alone.

## 5. Open decisions

- Whether the register is normative or informative, and which parts are normative.
- Term ownership and whether terms can be deprecated.
- Whether a capability must have an externally observable outcome (also open under #12).

No option is selected on the owner's behalf.
