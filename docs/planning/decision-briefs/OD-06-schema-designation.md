# OD-06 Decision Brief — Normative Schema Designation and Serialization


> **Archive status (2026-12-08):** This is a historical, informative decision brief, preserved to retain the options, analysis and recommendations available when the owner decision was prepared. The active decision request is superseded. **D-020** is the authoritative accepted decision; it controls wherever this brief differs. The owner approval is recorded on [issue #31](https://github.com/anotherhale/intelligent-capability-standard/issues/31#issuecomment-7507254412). No option or recommendation below should be treated as independently selected by this brief. Historical references to the decision being open describe the state when the brief was prepared, not the current state.

> **Status:** Informative decision brief. Prepared by METIS (planning) with PROMETHEUS
> (research) input during an ATHENA coordination run. **This document remains an informative decision brief and is not itself normative. The owner recorded decisions on issue #31 on 2026-12-07; the accepted directions and remaining open items are summarized in §16 and recorded in D-020. These decisions authorize only the drafting and governance work explicitly described in §16.
>
> - **Decision owner:** ICS project owner
> - **Decision issue:** #31 (WS-03)
> - **Register entry:** OD-06 in [`docs/planning/OWNER-DECISIONS.md`](../OWNER-DECISIONS.md)
> - **Depends on:** OD-02 (version identity, #13), OD-04 (requirement identifiers, #17),
>   OD-05 (controlled-vocabulary governance, #21)
> - **Grounded in:** [WS-03 schema prior-art research](https://github.com/anotherhale/intelligent-capability-standard/blob/93571e2e7cf1a67f1f4c38d303a1b31d573bd50d/docs/research/specification-schema-prior-art.md)
>   (#25; delivered on open PR #67, not yet on `main`)

## 1. Decision question

Is a machine-readable ICS schema normative, which serialization and schema language are
canonical, and how do normative prose and machine-readable constraints relate? The question has
six coupled parts. Each is a separate choice; the owner may answer them independently.

| Sub-decision | Question |
|---|---|
| Q1 | Is a machine-readable schema normative, informative, or normative only when explicitly designated per artifact? |
| Q2 | Which serialization is canonical — JSON, YAML, both, or none at v0.1? |
| Q3 | Which schema language and version is used if a schema is produced? |
| Q4 | What is the relationship between normative prose and machine-readable constraints, and which is the single source of truth? |
| Q5 | May implementers extend a schema, and how are schema compatibility and evolution defined? |
| Q6 | Must a designated schema also pin a validator, dialect and strictness so that validation results are reproducible? |

## 2. Context and constraints

- **WS-03 has a content-model prerequisite.** The capability specification's content model is
  #26's work, and the interface-contract semantics are #27's. This brief governs *designation,
  serialization and validation discipline*, not the fields the specification carries. It
  allocates no requirement identifiers, because OD-04 (#17) is unapproved.
- **No institution and no validator service.** ICS has no editorial staff, registry or
  validation service today. Any designation must be operable by a maintainer with ordinary
  tooling, and must state a guarantee ICS can actually keep.
- **Prose–schema divergence is the dominant failure mode.** The #25 research (§7.1) records that
  the narrative document and the machine-readable artifact drift until they contradict, and
  nothing detects the contradiction. Any option here must state how that drift is detected.
- **"Mechanically validated" is not reproducible without pinning.** The research (§4, §7.2)
  shows that JSON Schema `format` is annotation-only by default and that multiple dialects
  coexist, so two tools can both claim "JSON Schema validation" and disagree on the same
  document. A validation claim needs a named validator, dialect and strictness.
- **Version identity is unresolved (OD-02, #13).** Schema evolution is coupled to capability
  version identity; the research (§5) notes neither can be settled in isolation. This brief
  therefore recommends a discipline but does not fix a version grammar.
- **Vocabulary governance is OD-05's question.** How extension values are namespaced is settled
  under #21; this brief only states how a schema *mechanism* for extensions relates to that
  governance.
- **Technology neutrality (D-003).** No option may depend on a runtime, harness, vendor, model
  provider or registry technology. Choosing a schema language is choosing an interchange
  notation, not a runtime.
- **A declaration is not proof (D-006).** A schema that validates a document proves the document
  is well-formed against the schema. It does not prove a capability is implemented, assured or
  conformant. This brief does not conflate the two.

## 3. Q1 — Normative status of machine-readable schemas

### Options

- **Q1-A — Prose normative, schema informative.** Normative prose is the sole source of
  requirements; any schema is an informative projection that may lag or be incomplete.
  - Strength: one normative authority; no two-document conflict; simplest to operate.
  - Weakness: machine-readability carries no normative force, so a validator cannot establish
    conformance on its own.
- **Q1-B — Schema normative, prose informative.** The schema is authoritative; prose is
  commentary.
  - Strength: mechanically checkable authority.
  - Weakness: schemas express structure, not intent; outcome, assurance and failure semantics do
    not fit in a structure schema and would lose authority.
- **Q1-C — Prose normative by default; a schema becomes normative only when explicitly
  designated per artifact.** Each schema is informative until a recorded designation makes that
  specific artifact normative, and designation requires the Q6 preconditions to be met.
  - Strength: keeps one default normative authority while allowing machine-checkable normative
    artifacts where justified; designation is visible and reversible.
  - Weakness: two regimes to explain, and designation needs a small process.
- **Q1-D — No machine-readable schema at v0.1.** Defer all schema work to a later version.
  - Strength: no premature contract; maximum reversibility.
  - Weakness: blocks #28–#30 and any tooling; the repository already carries a `schemas/`
    directory that would stay empty or purely illustrative.

### Recorded recommendation

**Q1-C.** Prose remains the default normative authority; a schema becomes normative only when
explicitly designated per artifact and only after Q6 is settled. This avoids the two-co-equal-
authorities risk (two documents that can disagree with no tie-break) while still allowing a
machine-checkable normative artifact where a specific schema earns it. It is reversible in the
safe direction: a designated schema can be demoted to informative more cheaply than an
informative schema can be made normative after consumers rely on it.

## 4. Q2 — Canonical serialization

### Options

- **Q2-A — JSON canonical.** One canonical serialization; any YAML is a derived convenience.
  - Strength: unambiguous parsing; aligns with JSON Schema; broadest tooling.
  - Weakness: no comments or anchors for human authoring; numeric and duplicate-key edge cases
    need explicit rules.
- **Q2-B — YAML canonical.**
  - Strength: human-friendly authoring.
  - Weakness: YAML 1.1 vs 1.2 differences, implicit typing and duplicate-key ambiguity make
    canonical comparison fragile; the research does not support YAML as a normative serialization.
- **Q2-C — JSON canonical plus an informative YAML mirror generated mechanically.**
  - Strength: one normative serialization (JSON) with authoring ergonomics from a derived,
    non-normative mirror.
  - Weakness: the mirror needs a generator and a freshness check, or it becomes a second,
    drifting artifact.
- **Q2-D — Both JSON and YAML co-equal canonical.**
  - Strength: consumer choice.
  - Weakness: guarantees the prose–schema divergence failure in serialization form; two
    canonical encodings can differ.

### Recorded recommendation

**Q2-C.** JSON is the single canonical serialization; a YAML mirror, if offered, is generated
mechanically and is explicitly non-normative. This preserves one authoritative byte-level form
and still gives authors a readable surface, without creating two co-equal encodings.

## 5. Q3 — Schema language and version

### Options

- **Q3-A — JSON Schema 2020-12.** JSON documents validated against a schema; vocabularies and
  `$schema` declare the dialect.
  - Strength: widely implemented; vocabulary mechanism supports controlled extension; pairs with
    JSON canonical serialization; explicit dialect pinning.
  - Weakness: `format` is annotation-only by default, so strictness must be pinned; no semantic
    (outcome or behavioural) constraints.
- **Q3-B — SHACL (RDF shapes).**
  - Strength: expressive constraints over linked data; good for cross-artifact rules.
  - Weakness: requires RDF and a graph toolchain; closed-world semantics need care; heavier for
    ordinary implementers.
- **Q3-C — XML Schema 1.1.**
  - Strength: mature typing and assertions.
  - Weakness: XML-only; heavy for modern tooling; conflicts with a JSON canonical serialization.
- **Q3-D — Defer the language choice until the content model (#26) settles.**
  - Strength: no premature notation decision.
  - Weakness: #28–#30 stay blocked.

### Recorded recommendation

**Q3-A**, *conditional on the #26 content model*. JSON Schema 2020-12 is recommended because it
pairs naturally with JSON canonical serialization, is widely implemented, and its `$vocabulary`
mechanism gives controlled extension without a bespoke format. The recommendation is conditional:
the content model (#26) decides *what* must be expressible, and if it requires semantic
constraints that JSON Schema cannot state, that gap is recorded rather than forced into the
schema. Pinning the dialect (2020-12) and strictness is mandatory under Q6.

## 6. Q4 — Relationship between normative prose and machine-readable constraints

### Options

- **Q4-A — Prose is the single source of truth; the schema is a derived projection.** Every
  schema constraint is traceable to the requirement it encodes, and examples validate against
  the schema in a check.
  - Strength: one source of truth; drift is detectable by re-derivation and a traceability check;
    matches the research's mitigation for prose–schema divergence.
  - Weakness: requires a derivation or a maintained traceability binding plus a CI check.
- **Q4-B — Schema is the single source of truth; prose is generated from it.**
  - Strength: schema and prose cannot diverge.
  - Weakness: generated prose reads poorly and cannot carry intent, rationale or outcome
    semantics that a structure schema cannot express.
- **Q4-C — Two independently authored artifacts kept consistent by a conformance test.**
  - Strength: each optimized for its audience.
  - Weakness: without a binding, "consistent" is undefined and the test can only catch some drift.
- **Q4-D — No formal relationship; each authoritative in its own domain.**
  - Strength: no process.
  - Weakness: institutionalises the divergence failure mode.

### Recorded recommendation

**Q4-A.** Normative prose is the single source of truth; the machine-readable schema is a
derived projection bound to the prose by a traceability artifact, and examples are validated
against it in a check. Where a schema constraint cannot be derived from prose, it is not added
silently — it is either promoted into prose or dropped. This makes drift detectable rather than
invisible.

## 7. Q5 — Extension and compatibility behavior

### Options

- **Q5-A — Closed schema; extensions in a reserved namespace with no normative force.**
  Implementers may add namespaced extensions (for example a vendor-extension prefix) that a
  validator ignores by default and that never change ICS meaning. Compatibility is defined
  operationally: within a major version only additive change and deprecation are permitted;
  removal or redefinition requires a major version and an explicit change set.
  - Strength: protects the core contract; compatibility is checkable, not asserted; aligns with
    OD-05 Q4's per-release change set and the research's Protobuf discipline.
  - Weakness: extension registries and reserved prefixes need to be documented; a major version
    is a real cost.
- **Q5-B — Open schema with a registration process for extensions.**
  - Strength: room for community extension.
  - Weakness: without an institution the "registration" is not credible; research shows
    unvalidated vendor extensions become de facto requirements.
- **Q5-C — No extension mechanism.**
  - Strength: simplest core.
  - Weakness: consumers whose case the schema cannot express must fork or misrepresent; research
    shows this drives silent local variation.

### Recorded recommendation

**Q5-A.** A closed core with a reserved, non-normative extension namespace, and compatibility
defined by an explicit per-release change set (additive and deprecation within a major version;
removal or redefinition only in a major version). Compatibility is defined operationally rather
than by a semantic-version adjective, per the research (§5). Extension *value* governance is
OD-05's; this option only fixes the schema *mechanism*.

## 8. Q6 — Validation reproducibility

### Options

- **Q6-A — Pin the validator, dialect and strictness per designated artifact, and publish the
  validation procedure and its results.**
  - Strength: "mechanically validated" becomes reproducible; a third party can re-run and get the
    same result.
  - Weakness: a maintenance obligation to keep the pinned tooling and procedure current.
- **Q6-B — Name only the dialect; leave validator and strictness to implementers.**
  - Strength: no tooling lock-in.
  - Weakness: two validators can disagree on the same document (research §4); the validation
    claim is not reproducible.
- **Q6-C — No validation requirement.**
  - Strength: none beyond simplicity.
  - Weakness: examples normalise invalid practice (research §7.6).

### Recorded recommendation

**Q6-A.** A designated schema pins its dialect, validator and strictness settings, and the
validation procedure and results are published with the artifact. Without this, a claim that an
example is "mechanically validated" is not reproducible, and the research shows the resulting
ambiguity is a live interoperability hazard rather than a theoretical one. This is the
precondition for any Q1-C designation.

## 9. Recommendation summary

| Sub-decision | Recorded recommendation |
|---|---|
| Q1 — Normative status | Q1-C: prose normative by default; schema normative only when designated per artifact, after Q6 |
| Q2 — Serialization | Q2-C: JSON canonical; YAML an informative, mechanically derived mirror |
| Q3 — Schema language | Q3-A: JSON Schema 2020-12, conditional on the #26 content model |
| Q4 — Prose/schema relationship | Q4-A: prose is the single source of truth; schema is a derived, traceability-bound projection |
| Q5 — Extension and compatibility | Q5-A: closed core, reserved non-normative extension namespace, operational compatibility via change sets |
| Q6 — Validation reproducibility | Q6-A: pin validator, dialect and strictness; publish procedure and results |

These are recommendations, not selections. The owner may choose any option per sub-decision.

## 10. Interoperability and compatibility impacts

- **Q1.** A default prose authority keeps one interpretation of ICS; per-artifact designation
  lets a specific schema be machine-checkable without creating a competing authority. Co-equal
  authority (rejected) would let two artifacts disagree with no tie-break.
- **Q2.** One canonical serialization means two parties comparing documents compare the same
  bytes; dual canonical encodings invite "same document, different bytes" disputes.
- **Q3.** Pinning JSON Schema 2020-12 gives interoperable tooling, but only if the dialect is
  pinned — otherwise "JSON Schema" means different things to different validators.
- **Q4.** A derived, traceability-bound schema makes drift detectable; independently authored
  artifacts drift silently.
- **Q5.** Operational compatibility lets a consumer decide upgrade safety mechanically; a bare
  version label leaves it to guesswork. A reserved extension namespace keeps the core stable
  while allowing innovation.
- **Q6.** Pinned validation lets a third party reproduce a conformance check; unpinned validation
  cannot be cited as evidence.

## 11. Reversibility and migration

- **Q1** is reversible in the safe direction: a designated schema can be demoted to informative
  more cheaply than an informative schema can be promoted once consumers depend on it. The
  recommended default keeps the cheap direction available.
- **Q2** is a breaking change for every consumer once documents are published; choosing one
  canonical serialization before publishing is cheaper than migrating later.
- **Q3** is expensive to change after schemas exist: rewriting schemas and revalidating examples
  is a coordinated migration. Deferring the choice until #26 settles is the reversible path.
- **Q4** is cheap to adopt late but its absence lets drift accumulate, which is expensive to
  reconcile after the fact.
- **Q5** compatibility rules are hard to withdraw once a release has been consumed under them;
  extension mechanisms are additive and reversible.
- **Q6** pinning can be updated per artifact as tooling evolves; the cost is keeping the pin
  current, not reversing a decision.

## 12. Downstream work affected

- **#26** — specification content model (must precede the Q3 language choice).
- **#27** — interface contracts (the abstract/binding separation the research identifies).
- **#28** — machine-readable schema (Q1, Q2, Q3, Q6 decide whether and how it is produced).
- **#29** — examples and validation (Q4 and Q6 decide how examples are checked and cited).
- **#30** — schema evolution (Q5 defines compatibility; coupled to OD-02 version identity).
- **#31** — the ADR this brief feeds.
- **OD-05 (#21)** — schema extension mechanism must not contradict vocabulary governance.
- **OD-02 (#13)** — schema evolution depends on capability version identity.
- **OD-04 (#17)** — a traceability binding needs the requirement-identifier scheme.
- Every future artifact in `schemas/` and any published conformance evidence that cites a schema.

## 13. Consequence of deferral

Without this decision, no schema in `schemas/` may be described as normative, #28–#30 stay
blocked, and any "mechanically validated" claim remains unreproducible. WS-03 normative work
cannot start. Deferral is acceptable only with a recorded date and the review trigger that will
bring the decision back, per the register's deferral discipline.

## 14. Explicit owner approval requested

On issue #31, the owner is asked to:

1. choose one option for each of Q1–Q6 (or a combination), and
2. state the date and any conditions.

ATHENA will then record the choice as a dated `D-nnn` entry, create or amend the ADR proposed
under #31, update this register, and direct the normative drafting of the schema artifacts and
the #28–#30 work items. If the owner prefers to defer, a dated deferral with a review trigger is
recorded instead. No schema is designated normative and no `schemas/` artifact is promoted until
that choice is recorded.

## 15. References

- [WS-03 schema prior-art research](https://github.com/anotherhale/intelligent-capability-standard/blob/93571e2e7cf1a67f1f4c38d303a1b31d573bd50d/docs/research/specification-schema-prior-art.md)
  (#25; delivered on open PR #67, not yet on `main`)
- [Owner Decision Register](../OWNER-DECISIONS.md)
- [D-003 — technology neutrality](../../DECISIONS.md), [D-006 — declaration is not proof](../../DECISIONS.md)
- [ADR-0003 — assurance, conformance and certification separation](../../adr/0003-assurance-and-certification-separation.md)
- Issues #26 (content model), #27 (interface contracts), #28 (machine-readable schema),
  #29 (examples and validation), #30 (schema evolution), #31 (this decision),
  #21 (vocabulary governance), #13 (identity), #17 (requirement identifiers)

## 16. Owner decision record (2026-12-07)

**Owner approval:** [Issue #31 owner-decision record](https://github.com/anotherhale/intelligent-capability-standard/issues/31#issuecomment-7507254412). See [D-020 in the decision record](../../DECISIONS.md).

The owner accepted the following schema and validation directions:

1. **Q1 — Prose authority with explicitly designated normative schemas.** Normative prose establishes ICS semantics and requirements. A schema is normative only when ICS explicitly designates the exact artifact and version; it cannot contradict or silently redefine governing prose.
2. **Q2 — JSON canonical; YAML generated mirror.** JSON is the canonical machine-readable representation. YAML is a generated convenience representation and must not introduce independent semantics. Other formats require governed, meaning-preserving transformations.
3. **Q3 — JSON Schema 2020-12.** Every normative schema declares its dialect. Validators must support it; implementations cannot silently substitute different dialect semantics.
4. **Q4 — Prose-first schema development.** Establish normative semantics in prose first, then derive schemas. Schema constraints map to normative source requirements. Structural validation cannot establish requirements that cannot be represented structurally. Changes to either artifact trigger semantic-alignment review.
5. **Q5 — Closed authoritative core with governed extensions.** Extensions occupy distinguishable, namespaced locations and cannot override, replace, or redefine core fields. Unknown extensions follow explicit processing rules and cannot independently satisfy ICS requirements unless recognized by ICS.
6. **Additional accepted validation policy — strict normative validation.** Enforce normative required fields, types, constraints, and enumerations; reject unknown core fields; retain/pass through unknown extensions only where processing rules permit. Validation outcomes distinguish invalid, valid, and valid-with-unrecognized-extensions. Full conformance cannot be claimed where required semantics remain unrecognized or unverified. Schema validity alone is not complete ICS conformance.

**Still to specify:** The original brief's validator reproducibility details—including the precise validation-environment declaration and repeatability protocol—remain to be completed in normative drafting. ICS must publish conformance test vectors and interoperable validation expectations. No validator implementation is selected.

**Authority and implementation boundary:** This decision does not designate any existing schema normative or authorize validator/runtime implementation. It authorizes normative drafting and schema/prose reconciliation only. Where this section differs from the earlier recorded recommendations, this owner decision controls.

## 17. Provenance and limitations

- **Prepared by:** METIS (planning) with PROMETHEUS (research) input, coordinated by ATHENA.
- **Nature:** informative decision support. It takes no decision and creates no requirement.
- **Evidence:** grounded in the #25 prior-art research. That research's source dates carry
  `(verify)` marks where not re-fetched; this brief makes no new external factual claim.
- **Source status:** the #25 research is delivered on open PR #67 and is not yet merged to
  `main`. This brief cites it as the current evidence base; if #67 changes before merge, the
  citations here are reconciled at that point.
- **Review:** this brief has not yet received arm's-length independent review. Any THEMIS or
  APOLLO pass recorded alongside it is a same-harness read-only pass unless a separate reviewer
  is named.
- **Change control:** a decision recorded on #31 supersedes the relevant recommendation here;
  this brief is then retained as decision provenance rather than edited to match the outcome.
