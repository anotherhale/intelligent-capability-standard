# ADR-0007: Requirement Identifiers and Traceability Convention

- **Status:** Proposed (owner approval pending)
- **Decision date:** 2026-12-06
- **Decision authority:** ICS project owner (approval not yet recorded)
- **Scope:** Requirement identifier scheme, requirement record fields and requirement-to-evidence traceability
- **Related work:** WS-01 — Capability Ontology and Identity; issue #17

## Context

Every ICS workstream must produce normative requirements that are atomic, testable, traceable and scoped to an actor and condition (AGENTS.md, standards discipline). Six workstreams (WS-01 to WS-06) will each author requirements, and the acceptance criteria of nearly every issue depend on "a stable identifier in the agreed scheme" and "a recorded verification or conformance strategy."

No such scheme currently exists. Without one:

- Requirements cannot be cited unambiguously across issues, ADRs and conformance tests.
- Requirements can be silently redefined when a document is edited, breaking traceability.
- Reviewers cannot confirm that every normative statement has a verification strategy.
- The milestone cannot demonstrate traceability at exit.

This ADR proposes a scheme. It does not itself adopt one; adoption requires owner approval recorded separately.

## Decision proposal

1. A normative requirement identifier has the form `ICS-<AREA>-<NNN>`.
2. `<AREA>` is one of a fixed set of area codes, each mapped to a workstream (see table).
3. `<NNN>` is a zero-padded, three-digit sequence allocated within an area, starting at `001`.
4. Identifiers are unique across the whole standard and are never reused, including after a requirement is retired.
5. A requirement's statement may be clarified without changing its identifier only when the meaning is unchanged. Any change to meaning retires the identifier and allocates a new one; the retired identifier is retained with a pointer to its replacement.
6. Each requirement records the fields in `docs/TRACEABILITY.md`: identifier, title, RFC 2119 level, statement, actor, condition, rationale, verification strategy, traceability links, status and source workstream.
7. Normative requirements appear only in a dedicated normative section or document and are separated from informative explanation.
8. The numbering authority is the ICS namespace authority once formally designated; until then, allocation is performed by ICS maintainers and recorded in the traceability register.

### Area codes

| Area code | Workstream | Scope |
|---|---|---|
| `ONT` | WS-01 | Ontology and identity |
| `TAX` | WS-02 | Controlled taxonomy and classification |
| `SPC` | WS-03 | Capability specification schema |
| `RLM` | WS-04 | Implementation realization and declaration |
| `PRF` | WS-05 | Profiles and composition |
| `ASR` | WS-06 | Assurance and conformance |
| `XC` | Cross-cutting | Requirement identifiers, traceability, terminology and other cross-workstream rules |

Example identifiers: `ICS-ONT-001`, `ICS-SPC-014`, `ICS-XC-003`.

## Options considered

- **Option A — Area-prefixed sequential (`ICS-ONT-001`) [recommended].** Human-readable, groups requirements by workstream, supports independent allocation per area, and makes ownership obvious. Cost: area codes must be governed to avoid drift.
- **Option B — Flat sequential (`ICS-0001`).** Simple and collision-free within one counter. Cost: no workstream signal, and a single global counter becomes a coordination bottleneck across parallel workstreams.
- **Option C — Semantic or slug identifiers (`ICS-ONT-capability-boundary`).** Descriptive. Cost: identifiers change when wording changes, which defeats stability; long slugs are error-prone to cite.
- **Option D — Content hash or UUID.** Globally unique and tamper-evident. Cost: unreadable, unmemorable and unsuitable for human review or normative citation.

Option A is recommended because it balances stability, readability and independent per-workstream allocation while keeping a single namespace.

## Consequences

### Expected benefits

- Every normative requirement can be cited unambiguously from issues, ADRs and tests.
- Requirements can be traced to a verification strategy and to the issue that motivated them.
- Retiring and replacing a requirement is explicit, so meaning cannot drift silently.
- Milestone exit can be checked mechanically for missing identifiers or verification strategies.

### Costs and constraints

- Area codes and numbering blocks must be allocated and recorded by a numbering authority.
- Authors must maintain the traceability register as requirements change.
- The scheme is provisional until the owner approves it; documents authored before approval must mark identifiers as proposed.

### Compatibility and interoperability

The scheme is technology-neutral and adds no runtime dependency. It is internal to ICS documentation and does not constrain external implementations or schemas.

## Owner approval requested

This ADR remains **Proposed**. The owner is asked to approve or reject:

- the `ICS-<AREA>-<NNN>` identifier form;
- the area-code set in the table above;
- the numbering authority (ICS maintainers now, ICS namespace authority once designated).

Until approval is recorded, identifiers introduced under this scheme are marked `proposed`.

## Alternatives and rejection rationale

Options B, C and D are recorded above with their rejection rationale. None is adopted on the owner's behalf.

## Related documents

- `docs/TRACEABILITY.md` — requirement record fields, register and consistency check.
- `docs/ontology/TERMINOLOGY.md` — cross-workstream terminology register.
- Issue #17 — origin of this proposal.
- AGENTS.md — standards discipline (atomic, testable, traceable requirements).
