# Capability Boundary Examples

- **Status:** Informative. This document illustrates `docs/ontology/capability-definition.md`;
  it imposes no requirements of its own.
- **Workstream:** WS-01 — Capability Ontology and Identity (#5)
- **Issue:** #12 — Define capability, boundary, and granularity normatively

Each example states the candidate entity, whether it is a capability, the boundary test that
decides it, and why. Requirement identifiers refer to
[`capability-definition.md`](../capability-definition.md).

## 1. Positive examples — these are capabilities

| Capability | Outcome (externally observable) | Contract sketch | Tests satisfied |
|---|---|---|---|
| Text translation | Meaning rendered from a source language into a target language | Input text and language pair; output text; stated quality threshold | ICS-ONT-001, 002, 003, 004 |
| Invoice generation | A legally formatted invoice produced from order data | Order input; invoice document; jurisdiction rules; error reporting | ICS-ONT-001, 002, 003, 004 |
| Payment authorization | An approve/decline decision for a transaction under a policy | Transaction input; decision plus reason code; latency bound | ICS-ONT-001, 002, 003, 004 |
| Document summarization | A summary of a document at a stated length and fidelity | Document input; summary; length and fidelity constraints | ICS-ONT-001, 002, 003, 004 |
| Data integrity verification | A determination that a dataset satisfies declared constraints | Dataset and constraint set; pass/fail plus violated constraints | ICS-ONT-001, 002, 003, 004 |

Each of these names one ability, one observable outcome and a contract, and none depends on a
particular implementation.

## 2. Negative examples — these are not capabilities

| Candidate | Why it fails | Modeled as | Test |
|---|---|---|---|
| PostgreSQL 16 | A specific database product, not an ability | Implementation / tool | ICS-ONT-005 |
| Acme Translator Cloud | A packaged hosted offering | Offering mapped to the "Text translation" capability | ICS-ONT-006 |
| Order-to-cash workflow | A sequence of steps, not a single outcome | Workflow; may provide a composite capability | ICS-ONT-007 |
| GPT-4o | A specific model, not a technology-independent ability | Implementation (model) | ICS-ONT-003, 005 |
| Acme Translator v2.3.1 | A release identity | Release of an implementation | ICS-ONT-008 |
| prod-eu-west-1 cluster | A deployment environment | Deployment | ICS-ONT-008 |
| `translate()` in library X | A single function call | Implementation detail | ICS-ONT-005 |

## 3. Counterexamples and edge cases

These are the cases most likely to be mislabeled. The boundary test, not intuition, decides.

### 3.1 "User login"

Ambiguous. Modeled as *steps* ("show a form, check a password, set a cookie") it is a
workflow (ICS-ONT-007). Modeled as an *outcome* ("authenticate a principal and establish a
session at a stated assurance level") with a contract, it is a capability. The same words can
describe either; the author must state the outcome and contract to qualify.

### 3.2 "AI agent"

Not a capability. An agent is an implementation or a composite of capabilities, and naming a
model or harness in the definition would fail ICS-ONT-003 and ICS-ONT-005. An agent *may
realize* capabilities such as "task planning" or "document summarization".

### 3.3 "Send email"

Can be a primitive capability ("deliver a message to a recipient with stated delivery
guarantees") if an outcome and contract are stated. If it only names a single API call, it is
an implementation detail (ICS-ONT-005).

### 3.4 "Data storage"

Too coarse. It bundles independent outcomes — durability, retrieval, consistency and
access control — and therefore fails ICS-ONT-009. It must be decomposed (for example into
"durable object storage" and "query retrieval") or modeled as a composite capability under
WS-05.

### 3.5 "Search"

Bundles retrieval, ranking and filtering. Either decompose into separate capabilities or
model as a composite. A single "search" entry that silently contains all three fails
ICS-ONT-009.

### 3.6 Internal platform capability

An internal-only ability, such as "issue a signed service credential to an internal caller",
can be a capability when its outcome is observable by that caller across the capability
boundary (ICS-ONT-012). "External" is relative to the capability, not to the organization.

## 4. One capability, multiple realizations

Capability identity is independent of implementation and release identity (ICS-ONT-004,
ICS-ONT-008). The table shows one capability realized by materially different implementations.

| Capability | Implementation release A | Implementation release B |
|---|---|---|
| Text translation | On-premises statistical translation engine, release 4.1 | Hosted neural translation service, release 2026-03 |
| Payment authorization | Card-network gateway integration, release 9.0 | In-house rules engine, release 1.7 |
| Document summarization | Extractive summarizer, release 2.2 | Generative summarizer, release 0.9 |

The capability definition does not change when either implementation release changes. A
release identifier is never used as a capability identifier (ICS-ONT-008); the detailed
separation rules belong to #16.

## 5. Applying the boundary test

For each candidate:

1. Does it name one externally observable outcome? (ICS-ONT-002, ICS-ONT-009)
2. Does it state a contract under which the outcome is provided? (ICS-ONT-001)
3. Is it free of implementation, vendor, runtime, model and language references? (ICS-ONT-003)
4. Could a different implementation satisfy the same contract? (ICS-ONT-004)
5. If it is a sequence of steps, a product, a service or a release, is it mapped to the
   capability it delivers rather than defined as one? (ICS-ONT-005 through ICS-ONT-008)

A candidate that answers "no" to 1–4, or that is a workflow/product/service/release in 5, is
not a capability.
