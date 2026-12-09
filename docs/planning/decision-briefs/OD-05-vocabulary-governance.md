# OD-05 Decision Brief — Controlled-Vocabulary Governance, Extension and Deprecation


> **Archive status (2026-12-08):** This is a historical, informative decision brief, preserved to retain the options, analysis and recommendations available when the owner decision was prepared. The active decision request is superseded. **D-019** is the authoritative accepted decision; it controls wherever this brief differs. The owner approval is recorded on [issue #21](https://github.com/anotherhale/intelligent-capability-standard/issues/21#issuecomment-7507253861). No option or recommendation below should be treated as independently selected by this brief. Historical references to the decision being open describe the state when the brief was prepared, not the current state.

> **Status:** Informative decision brief. Prepared by METIS (planning) with PROMETHEUS
> (research) input during an ATHENA coordination run. **This document remains an informative decision brief and is not itself normative. The owner recorded decisions on issue #21 on 2026-12-07; the accepted directions and remaining open items are summarized in §16 and recorded in D-019. These decisions authorize only the drafting and governance work explicitly described in §16.
>
> - **Decision owner:** ICS project owner
> - **Decision issue:** #21 (WS-02)
> - **Register entry:** OD-05 in [`docs/planning/OWNER-DECISIONS.md`](../OWNER-DECISIONS.md)
> - **Depends on:** OD-03 (namespace authority, #61), OD-04 (requirement identifiers, #17),
>   OD-06 (schema designation, #31)
> - **Grounded in:** [`docs/research/taxonomy-prior-art.md`](../../research/taxonomy-prior-art.md)
>   (#19, merged) and [ADR-0002](../../adr/0002-orthogonal-classification-dimensions.md)

## 1. Decision question

How are ICS controlled vocabularies governed? The question has six coupled parts. Each is a
separate choice; the owner may answer them independently.

| Sub-decision | Question |
|---|---|
| Q1 | Are ICS vocabularies open (anyone may propose values) or closed (values added only by an authority), and what is the extension path for a value a consumer needs but ICS does not define? |
| Q2 | How are extension namespaces structured and governed, and how are collisions between extensions prevented? |
| Q3 | What deprecation, replacement and removal semantics apply, and who authorizes them? |
| Q4 | How is a vocabulary versioned, and what compatibility guarantee does a version make? |
| Q5 | How may ICS map to external taxonomies, and can an external mapping redefine an ICS term? |
| Q6 | Is the dimension set fixed by ADR-0002, or may dimensions be added or removed under a governance process? |

## 2. Context and constraints

- **Orthogonal dimensions (D-005, ADR-0002).** Classification uses separate dimensions (delivery,
  realization, composition, origin, evolution). The current terms are explicitly illustrative,
  not controlled vocabularies. This brief governs how they become controlled; it does not define
  the values, which is #20's work.
- **No operating institution.** ICS has no editorial staff or registry service today. Every
  mature vocabulary surveyed (SNOMED CT, ICD, Schema.org) relies on an institution for change
  authority. ICS must state guarantees it can actually operate rather than copy a process it
  cannot run.
- **Extension authority interacts with OD-03 (#61).** Who may extend a vocabulary is the same
  kind of question as who may mint capability identifiers. If the namespace authority in #61 is
  designated, vocabulary extension authority should align with it or be explicitly separate.
- **Requirement identifiers (OD-04, ADR-0007) are unapproved.** This brief therefore allocates
  no `ICS-<AREA>-<NNN>` identifiers. Any later normative text inherits the scheme chosen under
  OD-04.
- **Representation language is #31's question, not this one.** SKOS, OWL and SHACL differ in
  expressiveness but none answers governance. The research found most vocabulary failures are
  governance failures, not notation failures.
- **Technology neutrality (D-003).** Governance rules must not depend on a runtime, harness,
  vendor, model provider or registry technology.
- **Classification is not a contract (D-004, D-006).** A vocabulary value classifies; it never
  substitutes for a capability contract or a conformance claim.

## 3. Q1 — Open versus closed vocabularies

### Options

- **Q1-A — Open.** Anyone may propose and, with review, add values to the ICS vocabulary.
  - Strength: adapts quickly; low friction for consumers.
  - Weakness: values drift, comparability weakens, and the vocabulary becomes a lowest common
    denominator; without an institution the "review" is not credible.
- **Q1-B — Closed.** Only the ICS authority adds values; consumers cannot extend.
  - Strength: strongest comparability and control.
  - Weakness: consumers whose case the vocabulary cannot express are blocked or must classify
    wrongly; research shows this drives silent, uncontrolled local extension.
- **Q1-C — Closed authoritative core with a governed, namespaced extension path.** The ICS core
  vocabulary is closed and authoritative. A consumer needing an undefined value registers a
  namespaced extension that is explicitly *not* an ICS value. A well-justified extension may be
  promoted into the core through the change process.
  - Strength: preserves comparability of the core while not blocking legitimate cases; the
    extension is labelled as non-ICS so it cannot be mistaken for ICS meaning.
  - Weakness: two-tier vocabulary; promotion process and tooling add overhead.

### Recorded recommendation

**Q1-C.** A closed authoritative core with a namespaced, clearly-labelled extension path. It
matches the observed failure mode (uncontrolled local extension) with the observed mitigation
(namespaced extension with declared authority), and it states a guarantee ICS can operate
without an editorial institution.

## 4. Q2 — Extension namespaces and collision rules

### Options

- **Q2-A — Reverse-DNS extension identifiers** owned by the extender (for example
  `org.example.taxonomy.delivery.some-value`), distinct from the ICS namespace.
  - Strength: collision-free by construction; ties an extension to a responsible authority.
  - Weakness: requires the extender to control a domain; opaque to readers.
- **Q2-B — URI extensions** under the extender's own URI base, mirroring the capability
  identifier approach in ADR-0006.
  - Strength: consistent with the identity model; resolvable.
  - Weakness: depends on resolution arrangements that are themselves unresolved (#61).
- **Q2-C — Unnamespaced extension values** added alongside core values.
  - Strength: simplest.
  - Weakness: guarantees collisions and meaning drift; rejects the research finding outright.

### Recorded recommendation

**Q2-A**, with the rule that an extension value is never expressed in the ICS namespace and
never presented as an ICS value. Reverse-DNS is chosen over Q2-B because it does not depend on
the unresolved resolution arrangements in #61. This is a recommendation only; if the owner
selects Q2-B, it must be reconciled with OD-03.

## 5. Q3 — Deprecation, replacement and removal

### Options

- **Q3-A — Retain-and-annotate.** A deprecated value is retained, marked deprecated, carries a
  reason and, where known, a replacement pointer. It is never deleted and its identifier is
  never reused.
  - Strength: historical records stay interpretable; matches SKOS, OWL `owl:deprecated`,
    SNOMED CT inactivation, and Schema.org supersession.
  - Weakness: requires a place to record status and a process to maintain it.
- **Q3-B — Removal.** Deprecated values are deleted in a later release.
  - Strength: keeps the vocabulary small.
  - Weakness: breaks historical interpretation and invites identifier reuse; the research names
    deprecation-by-deletion as a failure mode.
- **Q3-C — Defer.** Specify no deprecation semantics yet.
  - Strength: no premature rule.
  - Weakness: values will be removed ad hoc; the issue's acceptance criteria require notice and
    compatibility behavior.

### Recorded recommendation

**Q3-A.** Retain-with-reason-and-replacement. Deprecation is authorized by the same vocabulary
authority selected under Q1/OD-03. A minimum notice period is set at the vocabulary-versioning
level (Q4) rather than in this brief.

## 6. Q4 — Versioning and compatibility

### Options

- **Q4-A — Semantic versioning only** (major/minor/patch).
  - Strength: familiar signal.
  - Weakness: SemVer cannot express whether a *term* change is semantically compatible; the
    research rates this confidence Low.
- **Q4-B — Explicit change-set classification per release.** Each release carries a
  machine-readable change set (values added, deprecated, removed, redefined). A
  backward-compatible release contains only additions and deprecations; removals or redefinitions
  require a major release.
  - Strength: states the actual compatibility contract; machine-checkable.
  - Weakness: more bookkeeping than a version number alone.
- **Q4-C — Version tied to the ICS standard version.**
  - Strength: one version to cite.
  - Weakness: couples unrelated change cadences; a vocabulary fix would force a standard release.

### Recorded recommendation

**Q4-B.** A vocabulary version identity separate from the ICS standard version, with an explicit
per-release change set. Semantic versioning may be used as the version *label*, but compatibility
is defined by the change set, not inferred from the label.

## 7. Q5 — External taxonomy mapping

### Options

- **Q5-A — Graded mapping by reference.** ICS publishes mappings with declared precision
  (`exact`, `close`, `broad`, `narrow`, `related`, per SKOS), maintained by a named mapping owner.
  External terms never redefine ICS terms.
  - Strength: honest interoperability; the research shows ungraded mapping inflates precision
    claims.
  - Weakness: mappings need maintenance and can go stale.
- **Q5-B — Adopt external frameworks as ICS values.**
  - Strength: immediate coverage.
  - Weakness: imports their scope, jurisdiction and cadence; the research recommends mapping,
    not adoption, for organization- or domain-specific frameworks.
- **Q5-C — No external mapping.**
  - Strength: no maintenance burden.
  - Weakness: blocks interoperability and invites private, ungraded crosswalks.

### Recorded recommendation

**Q5-A.** Mappings are informative, graded and owned; an external mapping can never redefine,
override or substitute for an ICS term. Risk and regulatory classifications (for example AI risk
tiers) are mapped, not encoded as capability values.

## 8. Q6 — Dimension set mutability

### Options

- **Q6-A — Fixed by ADR-0002.** The five dimensions are final; no additions.
  - Strength: stable and simple.
  - Weakness: no path for a genuinely missing dimension; pressure to overload existing facets.
- **Q6-B — Extensible under governance.** ADR-0002 fixes the current five as the starting set;
  adding or removing a dimension is a governance change requiring owner approval and an ADR
  amendment, not an ad hoc edit.
  - Strength: room to evolve without silent drift; every change is recorded.
  - Weakness: an approval step for each change.
- **Q6-C — Open dimension set.** Any consumer may add a dimension.
  - Strength: maximum flexibility.
  - Weakness: facet explosion and correlated facets; comparability collapses.

### Recorded recommendation

**Q6-B.** The dimension set is extensible only through the recorded governance change process;
ADR-0002's five dimensions remain the starting set. This keeps orthogonality reviewable (a
candidate criterion for #20) without freezing the model.

## 9. Recommendation summary

| Sub-decision | Recorded recommendation |
|---|---|
| Q1 — Open vs closed | Q1-C: closed authoritative core plus namespaced extension path |
| Q2 — Extension namespaces | Q2-A: reverse-DNS extensions, never in the ICS namespace |
| Q3 — Deprecation | Q3-A: retain-with-reason-and-replacement, never delete or reuse |
| Q4 — Versioning | Q4-B: explicit per-release change set; compatibility from the change set |
| Q5 — External mapping | Q5-A: graded mapping by reference; external terms never redefine ICS |
| Q6 — Dimensions | Q6-B: extensible only through recorded governance change |

These are recommendations, not selections. The owner may choose any option per sub-decision.

## 10. Interoperability and compatibility impacts

- **Q1/Q2.** A closed core keeps cross-party classification comparable; a namespaced extension
  path keeps consumers unblocked without polluting the core. Without namespacing, extensions
  collide and mappings to external frameworks break.
- **Q3.** Retain-and-annotate lets other parties interpret historical classifications; deletion
  makes archived data ambiguous and invites identifier reuse.
- **Q4.** An explicit change set lets consumers decide upgrade safety mechanically; a bare version
  number leaves compatibility to guesswork.
- **Q5.** Graded mappings prevent false "exact match" claims that create illusory interoperability.
- **Q6.** A governed dimension set keeps the orthogonality claim defensible; an open set erodes it.

## 11. Reversibility and migration

- **Q1/Q2** are hard to reverse once extensions are published: closing an open vocabulary
  requires deprecating values already in use, and re-namespacing breaks existing extensions.
  Choosing the closed-core-with-extension-path model early is cheaper than tightening later.
- **Q3** is effectively irreversible per value once published: a deleted identifier cannot be
  restored without reuse, which the identity model forbids.
- **Q4** can add a change set later, but consumers who inferred compatibility from a version label
  may already rely on the wrong signal.
- **Q5** mappings are reversible and additive; stale mappings can be re-graded or retired.
- **Q6** is reversible in the sense that a dimension can be deprecated, but values assigned under
  a removed dimension must be preserved and re-mapped.

## 12. Downstream work affected

- **#20** — classification dimensions and value semantics (must align with Q6 and Q1).
- **#22** — classification rules, constraints and validation criteria (depends on Q2/Q3/Q4).
- **#23** — taxonomy evolution, compatibility and external mapping (depends on Q3/Q4/Q5).
- **#24** — taxonomy examples and conformance (depends on the whole set).
- **#61 / OD-03** — namespace authority; Q2 must not contradict the designated authority.
- **#31 / OD-06** — representation language and schema; this brief defines governance, not syntax.
- Every future catalog classification and any mapping published to an external framework.

## 13. Consequence of deferral

Without this decision, WS-02 normative work cannot start: `docs/taxonomy/vocabulary-governance.md`
and the proposed ADR-0008 cannot be accepted, classification stays illustrative, and #22/#23 are
blocked. Deferral is acceptable only with a recorded date and the review trigger that will bring
the decision back, per the register's deferral discipline.

## 14. Explicit owner approval requested

On issue #21, the owner is asked to:

1. choose one option for each of Q1–Q6 (or a combination), and
2. state the date and any conditions.

ATHENA will then record the choice as a dated `D-nnn` entry, update ADR-0002 or create the
proposed ADR-0008 where the choice settles it, update this register, and direct the normative
drafting of `docs/taxonomy/vocabulary-governance.md` under #21. If the owner prefers to defer, a
dated deferral with a review trigger is recorded instead.

## 15. References

- [D-005 — Orthogonal classification](../../DECISIONS.md), [ADR-0002](../../adr/0002-orthogonal-classification-dimensions.md)
- [Taxonomy prior-art research](../../research/taxonomy-prior-art.md) (#19, merged)
- [Owner Decision Register](../OWNER-DECISIONS.md)
- Issue #21 (vocabulary governance), #20 (dimensions), #22 (classification rules),
  #23 (evolution and mapping), #61 (namespace authority), #31 (schema designation)

## 16. Owner decision record (2026-12-07)

**Owner approval:** [Issue #21 owner-decision record](https://github.com/anotherhale/intelligent-capability-standard/issues/21#issuecomment-7507253861). See [D-019 in the decision record](../../DECISIONS.md).

The owner accepted all six sub-decisions:

1. **Q1 — Closed authoritative core with governed namespaced extensions.** Only the designated ICS authority may add or change core values. Separately namespaced extensions remain outside the authoritative ICS vocabulary and cannot independently satisfy ICS conformance requirements.
2. **Q2 — Reverse-DNS extension identifiers.** Extensions must be distinguishable from ICS identifiers and identify a responsible namespace owner. Namespace ownership does not confer ICS authority. Published identifiers and meanings remain stable; domain changes or loss of control do not silently transfer ownership. Reverse-DNS is a naming convention, not proof of continuing authority.
3. **Q3 — Retain and annotate.** Published identifiers are never reused. Historical meanings remain interpretable. Deprecation does not invalidate historical use; future-use restrictions are explicit. Deprecation, supersession, withdrawal, and prohibition are distinct states.
4. **Q4 — Explicit per-release change sets.** Each release has a unique version/date and records additions, modifications, deprecations, supersessions, withdrawals, compatibility implications, migration guidance where applicable, and the governing ICS standard/vocabulary baseline. Compatibility is distinguished for historical interpretation, new declarations, and conformance assessment.
5. **Q5 — Graded external mappings by reference.** Support exact, broader, narrower, and related mappings. Each mapping identifies source/target vocabularies and versions, mapping authority, and rationale. External mappings do not redefine ICS semantics or independently establish conformance.
6. **Q6 — Governed dimension extensibility.** The initial five dimensions are the authoritative baseline, not an immutable ceiling. Adding, removing, or materially changing dimensions requires formal governance and a versioned standards change. New dimensions require definitions, relationships, normative semantics, and conformance implications; extensions cannot silently introduce authoritative dimensions.

**Authority and implementation boundary:** OD-03 still governs permanent namespace authority. This decision creates no registry and does not authorize catalog, validator, or runtime implementation. It authorizes normative drafting and reconciliation only. Where this section differs from the earlier recorded recommendations, this owner decision controls.

## 17. Provenance and limitations

- **Prepared by:** METIS (planning) with PROMETHEUS (research) input, coordinated by ATHENA.
- **Nature:** informative decision support. It takes no decision and creates no requirement.
- **Evidence:** grounded in the merged #19 prior-art research. That research's source dates carry
  `(verify)` marks where not re-fetched; this brief makes no new external factual claim.
- **Review:** this brief has not yet received arm's-length independent review. Any THEMIS or
  APOLLO pass recorded alongside it is a same-harness read-only pass unless a separate reviewer
  is named.
- **Change control:** a decision recorded on #21 supersedes the relevant recommendation here;
  this brief is then retained as decision provenance rather than edited to match the outcome.
