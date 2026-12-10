# Requirement Identifiers and Traceability

This document defines the requirement identifier convention, the requirement record
fields and the traceability check for ICS. It implements issue #17 and is governed by
[ADR-0007](adr/0007-requirement-identifiers-and-traceability.md).

> **Status:** The identifier scheme and the requirements below are **proposed** and remain
> subject to owner approval recorded under issue #17. Until that approval exists, identifiers
> introduced under this scheme are marked `proposed`. Nothing in this document is accepted
> normative text yet.

## 1. Normative requirements (proposed)

Each requirement below uses RFC 2119 terminology, states an actor and a condition, and has a
recorded verification strategy. All are `proposed` pending ADR-0007 approval.

### ICS-XC-001 — Requirement identifier form

- **Level:** MUST
- **Statement:** A normative ICS requirement MUST have an identifier of the form `ICS-<AREA>-<NNN>`, where `<AREA>` is an area code from the register in section 2 and `<NNN>` is a zero-padded three-digit sequence.
- **Actor:** requirement author
- **Condition:** whenever a normative requirement is introduced
- **Verification strategy:** mechanical check that every normative requirement heading matches `^ICS-[A-Z]{2,3}-[0-9]{3}$`.
- **Status:** proposed

### ICS-XC-002 — Uniqueness and non-reuse

- **Level:** MUST
- **Statement:** A requirement identifier MUST be unique across the standard and MUST NOT be reused after the requirement is retired.
- **Actor:** numbering authority and requirement authors
- **Condition:** at allocation and at retirement
- **Verification strategy:** the register rejects a duplicate identifier; retired identifiers remain listed with status `retired`.
- **Status:** proposed

### ICS-XC-003 — Actor and condition scope

- **Level:** MUST
- **Statement:** A normative requirement MUST state the actor it applies to and the condition under which it applies.
- **Actor:** requirement author
- **Condition:** for every normative requirement
- **Verification strategy:** review of each requirement record; missing actor or condition is a blocking defect.
- **Status:** proposed

### ICS-XC-004 — Single requirement level

- **Level:** MUST
- **Statement:** A normative requirement MUST carry exactly one RFC 2119 level keyword (MUST, MUST NOT, SHOULD, SHOULD NOT or MAY).
- **Actor:** requirement author
- **Condition:** for every normative requirement
- **Verification strategy:** mechanical check that each record has exactly one level value from the allowed set.
- **Status:** proposed

### ICS-XC-005 — Verification strategy

- **Level:** MUST
- **Statement:** A normative requirement MUST record a verification strategy that identifies how satisfaction is demonstrated.
- **Actor:** requirement author
- **Condition:** before the requirement is marked `active`
- **Verification strategy:** the traceability check reports any requirement without a non-empty verification strategy.
- **Status:** proposed

### ICS-XC-006 — Traceability link

- **Level:** MUST
- **Statement:** A normative requirement MUST be traceable to at least one source issue and, where one exists, the ADR or specification section that motivates it.
- **Actor:** requirement author
- **Condition:** before the requirement is marked `active`
- **Verification strategy:** the traceability register records the issue and source for each requirement; the check reports gaps.
- **Status:** proposed

### ICS-XC-007 — Separation from informative text

- **Level:** MUST
- **Statement:** Normative requirements MUST appear in a dedicated normative section or document and MUST be separated from informative explanation.
- **Actor:** document author
- **Condition:** in every normative document
- **Verification strategy:** review confirms each normative requirement is under a normative heading and not embedded in prose explanation.
- **Status:** proposed

### ICS-XC-008 — Redefinition requires replacement

- **Level:** MUST
- **Statement:** A change to the meaning of a requirement MUST retire its identifier and allocate a new one, and the retired identifier MUST remain listed with a pointer to its replacement.
- **Actor:** requirement author and numbering authority
- **Condition:** whenever a requirement's meaning changes
- **Verification strategy:** diff review of requirement text against the register; a changed meaning without a new identifier is a blocking defect.
- **Status:** proposed

### ICS-XC-009 — Recorded allocation

- **Level:** MUST
- **Statement:** The numbering authority MUST record each area-code and number-block allocation so that parallel workstreams cannot allocate the same identifier.
- **Actor:** numbering authority
- **Condition:** at allocation
- **Verification strategy:** the allocation record in section 2 lists every area code and its current high-water mark.
- **Status:** proposed

### ICS-XC-010 — Milestone-exit traceability check

- **Level:** MUST
- **Statement:** Before the milestone exits, a cross-workstream traceability check MUST confirm that every normative requirement has an identifier, an RFC 2119 level, an actor and condition, a verification strategy and a source link.
- **Actor:** assurance reviewer
- **Condition:** at milestone exit
- **Verification strategy:** run the traceability check in section 5 and record the result in the milestone issue.
- **Status:** proposed

## 2. Area-code register

| Area code | Workstream | Current high-water mark | Notes |
|---|---|---:|---|
| `ONT` | WS-01 Ontology and identity | 035 | 001–012 allocated by #12; 013–035 allocated by #13 |
| `TAX` | WS-02 Controlled taxonomy | 000 | none allocated yet |
| `SPC` | WS-03 Capability specification | 000 | none allocated yet |
| `RLM` | WS-04 Realization and declaration | 000 | none allocated yet |
| `PRF` | WS-05 Profiles and composition | 000 | none allocated yet |
| `ASR` | WS-06 Assurance and conformance | 000 | none allocated yet |
| `XC` | Cross-cutting | 010 | ICS-XC-001 to ICS-XC-010 defined above |

The high-water mark is the highest number currently allocated in an area. New allocations
start at the next number. Numbers are never reclaimed.

## 3. Requirement record fields

Each normative requirement is recorded with the following fields.

| Field | Description |
|---|---|
| `id` | Identifier, `ICS-<AREA>-<NNN>` |
| `title` | Short human title |
| `level` | Exactly one of MUST, MUST NOT, SHOULD, SHOULD NOT, MAY |
| `statement` | The requirement text, atomic and testable |
| `actor` | Who or what the requirement applies to |
| `condition` | When or under what circumstances it applies |
| `rationale` | Why the requirement exists (informative) |
| `verification` | How satisfaction is demonstrated |
| `trace_issue` | Source issue number(s) |
| `trace_source` | Motivating ADR or specification section |
| `workstream` | WS-01 to WS-06, or cross-cutting |
| `status` | `proposed`, `active`, `deprecated` or `retired` |

## 4. Traceability matrix

The matrix links each requirement to its source and verification. It is maintained as
requirements are added. Example rows:

| Requirement | Issue | Source | Verification | Status |
|---|---|---|---|---|
| `ICS-XC-001` | #17 | ADR-0007 | identifier regex check | proposed |
| `ICS-XC-005` | #17 | ADR-0007 | missing-strategy report | proposed |
| `ICS-XC-010` | #17, #55 | ADR-0007 | milestone traceability check | proposed |
| `ICS-ONT-001`–`ICS-ONT-012` | #12 | `docs/ontology/capability-definition.md` §2 | per-requirement verification in that document; traceability table in §5 | proposed |
| `ICS-ONT-013`–`ICS-ONT-035` | #13 | `docs/ontology/identity.md` §2 | per-requirement verification in that document; traceability table in §10 | proposed |

Workstream requirements are added to this matrix as their owning issues produce them. Each
range row is expanded by the per-requirement traceability table in the owning document; the
range row records the allocation and its source, not a substitute for the per-requirement
record.

## 5. Cross-workstream traceability check

A reviewer performs the following check before milestone exit:

1. Every normative requirement heading matches `^ICS-[A-Z]{2,3}-[0-9]{3}$`.
2. No identifier appears twice, and no retired identifier is reused.
3. Every requirement has exactly one level, an actor, a condition and a verification strategy.
4. Every requirement has at least one source issue.
5. The area-code high-water marks are consistent with the identifiers in use.

The result is recorded in the milestone issue (#55). A failure is a blocking defect; it is not
waived because other checks pass.

## 6. Open decisions

- Whether the register and this convention are normative or informative, and which parts are normative.
- The requirement identifier format and the numbering authority (ADR-0007, issue #17).
- Term ownership and whether terms can be deprecated (see `docs/ontology/TERMINOLOGY.md`).

No option above is selected on the owner's behalf.
