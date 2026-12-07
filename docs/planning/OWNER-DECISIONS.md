# ICS Owner Decision Register

Operational coordination artifact maintained by ATHENA. **This register is informative. It
records decisions that are requested from the project owner; it does not take them.** No entry
here is an accepted requirement, and no default is treated as accepted.

The authoritative record of a decision is the owner's written approval on the linked GitHub
issue, followed by a dated entry in `docs/DECISIONS.md` (`D-nnn`). This register is the index
that makes the outstanding set visible in one place and keeps deferral from becoming silent.

- **Repository:** `anotherhale/intelligent-capability-standard`
- **Milestone:** ICS v0.1 — Normative Semantic Foundation
- **Maintained by:** ATHENA (METIS prepares decision briefs; PROMETHEUS supplies evidence)
- **Status values:** `OPEN` (no brief yet) · `OPTIONS PREPARED` (brief exists, awaiting owner)
  · `DECIDED` (owner approval recorded and linked) · `DEFERRED` (owner chose to defer, with a
  recorded date and rationale)
- **Scope note:** OD-10 is an authorization gate rather than a standards decision. It is
  included because it is the owner action currently gating integration, and it is labelled as
  such so it is not mistaken for a normative choice.

## Register

| ID | Decision area | Issue | Status | Blocks |
|---|---|---|---|---|
| OD-01 | Canonical capability granularity level | #12, #13 | OPTIONS PREPARED | #13, #15, WS-02, WS-05 |
| OD-02 | Remaining capability identity semantics | #13 | DECIDED — Q1-B, Q2-C, Q3-D, Q4-A | #13 normative identity deliverable, #16, #33 |
| OD-03 | Namespace authority and administrative prerequisites | #61 | OPEN | #13 acceptance, catalog work |
| OD-04 | Requirement identifier scheme (`ICS-<AREA>-<NNN>`) | #17 | OPTIONS PREPARED | every normative deliverable's identifiers |
| OD-05 | Controlled-vocabulary governance and extension | #21 | OPEN | #22, #23, #24 |
| OD-06 | Normative schema designation and serialization | #31 | OPEN | #28, #29, #30 |
| OD-07 | Profile inheritance and composition semantics | #45 | OPEN | #41, #42, #43, #44 |
| OD-08 | Certification scheme and governance | #52 | OPTIONS PREPARED | #53, #54 |
| OD-09 | Conformance-requirement authority (IEC vs ICS) | F1, #48 | DECIDED — (c) | #46–#54 (boundary reconciliation required) |
| OD-10 | Merge authorization for open pull requests | #55 | OPEN | integration of #56, #57, #59, #60, #62 |

## OD-01 — Canonical capability granularity level

- **Decision question:** Should ICS mandate a single canonical granularity level for the
  catalog, or permit context-relative granularity bounded by `ICS-ONT-009` and `ICS-ONT-010`?
- **Context and constraints:** `ICS-ONT-009` fixes the unit at one externally meaningful
  outcome and `ICS-ONT-010` fixes when a sub-ability may be split out, so the rules bound
  granularity without fixing a level. A fixed level makes counting and comparison predictable;
  a relative level fits domains of very different scale.
- **Options:**
  - (a) Canonical level — define one required granularity and require all entries to match it.
  - (b) Context-relative — permit authors to place the boundary within the ONT-009/010
    constraints and record the chosen boundary with each definition.
  - (c) No additional rule — keep only `ICS-ONT-009`/`ICS-ONT-010`.
- **Recorded recommendation:** (b), from §4.1 of `docs/ontology/capability-definition.md`
  (PR #62). Recorded by HEPHAESTUS/METIS; not selected.
- **Rationale (as recorded):** preserves domain fitness while the recorded boundary keeps
  entries comparable; it can be tightened to (a) later without invalidating conforming
  definitions.
- **Interoperability impact:** (a) gives the strongest cross-domain comparability but risks
  rejecting legitimate entries; (b) accepts variation but requires the boundary to be recorded;
  (c) leaves comparability undefined.
- **Reversibility and migration:** (b) → (a) is a tightening that can grandfather existing
  entries; (a) → (b) is a relaxation and is harder to apply retroactively.
- **Downstream work affected:** #13 identity, #15 relationships and decomposition, WS-02
  taxonomy, WS-05 composition.
- **Consequence of deferral:** catalog-wide capability counting and comparison stay
  provisional; #13 can proceed but cannot promise cross-catalog comparability.
- **Owner approval requested:** choose (a), (b) or (c) on #12 or #13.

## OD-02 — Remaining capability identity semantics

- **Status:** DECIDED — Q1-B, Q2-C, Q3-D and Q4-A approved by the project owner on 2026-12-06.
- **Owner approval record:** [ICS #13 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/13#issuecomment-7470077995).
- **Decision:** Approve the four recommendations in the OD-02 brief as a package:
  - **Q1-B — Canonical identifier:** opaque, generated, immutable canonical capability
    identifier. Human readability comes from aliases and catalog display names.
  - **Q2-C — Version identity:** immutable version identifier distinct from capability
    identity, with compatibility recorded as explicit metadata rather than inferred from the
    identifier. A monotonic per-capability ordinal may provide ordering/display, but is not a
    substitute for immutable version identity.
  - **Q3-D — Alias and resolution:** canonical URLs dereference to a machine-readable record;
    aliases use HTTP 308 permanent redirects; an append-only alias registry prevents reuse or
    repointing; and a machine-readable resolution manifest records canonical identifier,
    aliases, status and supersession.
  - **Q4-A — Identity-coupled relationships:** define only `version-of`, `alias-of`, and
    `supersedes`/`superseded-by` in the identity model. Defer hierarchy, dependency,
    decomposition and composition to #15. Supersession timing and lifecycle remain #14's concern.
- **Conditions and boundaries:**
  1. Approval authorizes normative drafting, not registry/resolver implementation, public
     identifier allocation, or publication of identifiers.
  2. Exact opaque token format, generation algorithm, character set, length, normalization and
     path grammar remain to be specified in `docs/ontology/identity.md`. UUIDv7 and ULID were
     examples, not selections.
  3. Keep immutable version identity separate from any monotonic ordering/display ordinal and
     compatibility metadata.
  4. Reconcile relationship names and definitions with #15 before finalizing either document.
  5. Alias/resolution operational guarantees remain subject to OD-03 namespace authority,
     domain, legal and preservation prerequisites.
- **Implementation status:** owner decision recorded. Normative `docs/ontology/identity.md`
  and examples remain to be drafted and reviewed; #13 stays open until its full acceptance
  criteria are met. Fresh exact-SHA THEMIS review and APOLLO verification are required. This
  decision does not authorize a PR merge.
- **Downstream work affected:** #13, #14, #15, #16, #33, #35 and future catalog entries.

## OD-03 — Namespace authority and administrative prerequisites

- **Decision question:** Who is the ICS namespace authority, how is that authority succeeded,
  and how are domain registration, legal ownership and operational resolution arranged?
- **Context and constraints:** tracked in #61. `intelligentcapability.org` is provisional; the
  repository contains no evidence of registration, legal control, or a designated authority.
- **Options:** not yet prepared. The issue lists the questions and dated deferral criteria.
- **Recorded recommendation:** none.
- **Rationale:** not yet prepared.
- **Interoperability impact:** without a designated authority, third parties cannot know who may
  allocate identifiers, and resolution cannot be depended on.
- **Reversibility and migration:** a domain transfer or authority change after identifiers are
  published requires a migration plan; succession must be defined in advance.
- **Downstream work affected:** #13 acceptance; any future catalog or resolution work.
- **Consequence of deferral:** identifiers stay provisional and the standard cannot claim a
  durable identity namespace.
- **Owner approval requested:** designate the authority and succession, confirm domain
  registration and legal ownership, approve legal review, choose the resolution arrangement.

## OD-04 — Requirement identifier scheme

- **Decision question:** Approve, amend or reject the `ICS-<AREA>-<NNN>` requirement
  identifier scheme and the ICS numbering authority proposed in ADR-0007 (PR #60)?
- **Context and constraints:** #17 requires stable, traceable identifiers before any
  requirement becomes normative. ADR-0007 and `docs/TRACEABILITY.md` propose the format, record
  fields and a traceability matrix. The ADR is `Proposed` and does not mark itself accepted.
- **Options:** (a) approve as proposed; (b) approve with amendments; (c) reject and direct an
  alternative scheme.
- **Recorded recommendation:** none beyond the proposal itself; the choice is the owner's.
- **Rationale:** the scheme is already used provisionally by the open normative drafts
  (`ICS-ONT-*` in PR #62), which is a bootstrap dependency rather than an endorsement.
- **Interoperability impact:** a stable identifier scheme is what allows external parties to
  cite ICS requirements unambiguously.
- **Reversibility and migration:** renaming identifiers after publication breaks citations;
  decide before any requirement is published as normative.
- **Downstream work affected:** every WS-01..WS-06 normative deliverable.
- **Consequence of deferral:** all requirement identifiers remain provisional and no
  requirement can be declared stable.
- **Owner approval requested:** approve, amend or reject on #17.

## OD-05 — Controlled-vocabulary governance and extension

- **Decision question:** Are ICS vocabularies open or closed, who may extend them, how are
  extension namespaces governed, and what deprecation and replacement semantics apply?
- **Context and constraints:** tracked in #21 (WS-02). Without governance, values are added ad
  hoc, vendor extensions collide, and deprecated terms persist.
- **Options:** not yet prepared. The issue names the sub-questions: open vs closed vocabularies,
  extension authority, namespace governance, deprecation and replacement, external mappings.
- **Recorded recommendation:** none.
- **Rationale:** not yet prepared; #19 research is unstarted.
- **Interoperability impact:** open vocabularies improve mapping to external taxonomies but
  weaken comparability; closed vocabularies invert that trade-off.
- **Reversibility and migration:** closing an open vocabulary requires deprecating values
  already in use; extension namespaces can be added later more cheaply.
- **Downstream work affected:** #22, #23, #24 and all classification in the catalog.
- **Consequence of deferral:** WS-02 normative work cannot start; classification stays
  illustrative.
- **Owner approval requested:** none yet — a brief must be prepared first (#19 evidence).

## OD-06 — Normative schema designation and serialization

- **Decision question:** Is a machine-readable schema normative, which schema language and
  serialization is canonical, and how do normative prose and machine-readable constraints
  relate?
- **Context and constraints:** tracked in #31 (WS-03). Draft schemas could otherwise be treated
  as contracts prematurely.
- **Options:** not yet prepared. Sub-questions: normative status of schemas, canonical
  serialization, schema language and version, prose/schema relationship, extension and
  compatibility behavior.
- **Recorded recommendation:** none.
- **Rationale:** not yet prepared; #25 research is unstarted.
- **Interoperability impact:** determines whether third-party tooling can validate against ICS
  without reinterpreting prose.
- **Reversibility and migration:** a canonical serialization change is a breaking change for
  every consumer; choose before publishing schemas.
- **Downstream work affected:** #28, #29, #30 and every schema artifact in `schemas/`.
- **Consequence of deferral:** no schema in `schemas/` may be described as normative.
- **Owner approval requested:** none yet — a brief must be prepared first.

## OD-07 — Profile inheritance and composition semantics

- **Decision question:** Is profile inheritance permitted, who resolves conflicts, are partial
  profiles valid, and where does standards authority end and runtime resolution begin?
- **Context and constraints:** tracked in #45 (WS-05). ADR-0010 is the proposed vehicle.
- **Options:** not yet prepared. Sub-questions: inheritance, conflict resolution, partial
  profile validity, composition semantics, runtime vs standards boundary.
- **Recorded recommendation:** none.
- **Rationale:** not yet prepared; #39 research is unstarted.
- **Interoperability impact:** conflict-resolution authority decides whether two conforming
  implementations can disagree about a composed profile and both be right.
- **Reversibility and migration:** inheritance rules are hard to withdraw once profiles are
  published; partial-profile validity is cheaper to relax later than to tighten.
- **Downstream work affected:** #41, #42, #43, #44 and conformance profiles in WS-06.
- **Consequence of deferral:** WS-05 normative work cannot start.
- **Owner approval requested:** none yet — a brief must be prepared first.

## OD-08 — Certification scheme and governance

- **Decision question:** Should ICS pursue a certification or accreditation scheme at all, and
  if so who operates it, under what impartiality, accreditation, legal and liability terms?
- **Context and constraints:** tracked in #52 (WS-06). No scheme exists, and the repository
  does not confer certification. ADR-0003 already separates assurance, conformance and
  certification.
- **Options:** prepared in
  [`decision-briefs/OD-08-certification-governance.md`](decision-briefs/OD-08-certification-governance.md).
  Sub-questions: whether any scheme should exist (Q1), scheme ownership and operating model
  (Q2), impartiality and independence controls (Q3), accreditation and assessor qualification
  (Q4), audit/surveillance/suspension/revocation/appeals (Q5), and records, public claims,
  licensing and liability (Q6).
- **Recorded recommendation:** Q1-A conformance-only, with a recorded re-open trigger and an
  explicit prohibition on certification claims; Q2-C if a scheme is ever pursued (independent
  scheme owner plus accredited certification bodies), Q2-D the only posture supportable today;
  Q3-A structural impartiality for any scheme, Q3-B independence vocabulary for conformance
  claims; Q4-A accreditation as a precondition, Q4-D interim recognition of existing accredited
  scopes; Q5-B version-bound certification invalidated on change, with a published appeals
  procedure; Q6-A public register, prescribed claim wording, licensing, liability terms and
  legal review. Recorded by METIS/PROMETHEUS; not selected.
- **Rationale (as recorded):** ICS has no accreditation body, certification body, scheme
  committee or legal entity, and research §1 warns that adopting the vocabulary without the
  institutions would create the appearance of a trust chain that does not exist. Version-bound
  certification is the option that makes scope drift structurally impossible, which ADR-0003
  and D-006 require.
- **Interoperability impact:** a scheme changes how external claims may reference ICS; its
  absence means conformance claims stay self-asserted. Prescribed wording and a public register
  let a third party verify a claim without contacting the certifier; private records do not.
- **Reversibility and migration:** creating a scheme is reversible; withdrawing one after
  certificates are issued is not, so a withdrawal plan is required before any certificate is
  issued. Starting separate from the standard author is far cheaper than migrating later.
- **Downstream work affected:** #47, #49, #50, #51, #53, #54 and all certification wording;
  coupled to #53 for revocation semantics and #50 for the independence vocabulary.
- **Consequence of deferral:** the standard remains a conformance model with no certification
  path, which is the current, explicitly stated position. Deferral is acceptable only with a
  recorded date and review trigger.
- **Owner approval requested:** choose one option for each of Q1–Q6 on #52, with a date and any
  conditions, or record a dated deferral with a review trigger.

## OD-09 — Conformance-requirement authority (IEC vs ICS)

- **Status:** DECIDED — option (c), approved by the project owner on 2026-12-06.
- **Owner approval record:** [ICS #48 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/48#issuecomment-7470055010).
- **Decision:** Retain both inventories with an explicit normative boundary. This rejects
  options (a) and (b).
- **Normative ownership:**
  - **ICS** owns capability-standard semantics and requirements: capability ontology,
    identity, taxonomy, specifications, realizations, profiles, composition, capability-level
    assurance, and capability conformance claims.
  - **IEC** owns evolution-framework semantics and requirements: evolution lifecycle,
    governance, authority, policy, evolution evidence, independent validation, advancement,
    recovery, and execution assurance within governed evolution.
  - **Implementations** such as Orynth may implement both standards but do not own either
    standard's normative semantics.
- **Integration rule:** IEC may consume ICS capability definitions and conformance evidence,
  but MUST NOT redefine ICS capability semantics. ICS MUST remain independently usable
  without IEC, an IEC runtime, or an IEC evolution lifecycle. An ICS capability-conformance
  claim does not imply IEC conformance; IEC conformance does not imply that every capability
  conforms to ICS.
- **Required reconciliation:** ICS #48 remains responsible for ICS capability conformance
  requirements and must be scoped accordingly. IEC's inventory remains authoritative only
  for IEC evolution-governance and execution-assurance requirements. Cross-references are
  permitted where concepts intersect; normative ownership must not be duplicated or silently
  transferred.
- **Implementation status:** owner decision recorded; affected documents and issues still
  require reconciliation by ATHENA, followed by exact-SHA THEMIS review and APOLLO verification.
  This decision does not itself approve or merge any PR.
- **Downstream work affected:** ICS #46–#54 and IEC Workstream A/B, including IEC PR #29
  and the Execution Assurance work.

## OD-10 — Merge authorization for open pull requests

- **Decision question:** Authorize merging the open documentation pull requests, and in what
  order?
- **Context and constraints:** six documentation PRs are open against `main` `f97917e`:
  #56 (identity namespace direction, gated), #57 (backlog and coordination report), #59
  (prior-art research), #60 (terminology and requirement identifiers), #62 (capability
  definition), plus the checkpoint PR #58. Review debt is now the main constraint. #60 and #62
  both edit `docs/ontology/README.md`, so the recommended order is #59 → #60 → #62 → #56.
- **Options:** (a) authorize the recommended order; (b) authorize a different order;
  (c) continue holding all merges.
- **Recorded recommendation:** the order in (a), recorded in the run
  `ATHENA-ICS-2026-12-06T19:10Z` report.
- **Rationale:** #60 establishes the identifier convention and terminology that #62 cites;
  #56 is independent and can land last.
- **Interoperability impact:** none directly; the effect is on reviewability and traceability.
- **Reversibility and migration:** merges to `main` are reversible by revert but visible;
  sequencing cannot be undone.
- **Downstream work affected:** every later UOW that must cite these documents from `main`.
- **Consequence of deferral:** new work must continue citing unmerged documents, which prior
  THEMIS review flagged as a defect in PR #62.
- **Owner approval requested:** authorize the order, or state a different one.

## How a decision is recorded

1. The owner writes the decision on the linked issue, stating the chosen option and date.
2. ATHENA updates this register: status `DECIDED`, option chosen, link to the comment.
   ARGUS reconciles this register against issue state on each run, and MNEMOSYNE carries the
   decision into the checkpoint so it survives a conversation boundary.
3. The decision is recorded in `docs/DECISIONS.md` as a new `D-nnn` entry, or an existing
   entry is amended if the decision refines it.
4. Affected issues and pull requests are updated, and any provisional text that depended on the
   decision is reconciled or reopened.

A deferral is recorded with the same discipline: status `DEFERRED`, the owner's reason, the
date, and the review trigger that will bring it back.

## What ATHENA must not do

- Select an option, or describe a recommendation as though it were decided.
- Treat a recommendation, a research finding or a prior-art practice as an ICS requirement.
- Close an issue whose acceptance criteria include an unresolved owner decision.
- Merge, release, certify, or change repository protections without explicit authorization.

## Change log

| Date | Change | Run |
|---|---|---|
| 2026-12-06 | Register created; OD-01 to OD-10 recorded from #12, #13, #17, #21, #31, #45, #52, #61, F1 and the open-PR state. | `ATHENA-ICS-2026-12-06T19:45Z` |
| 2026-12-06 | OD-02 decided: owner approved Q1-B, Q2-C, Q3-D and Q4-A; approval recorded on #13. | Owner decision, #13 comment 7470077995 |
| 2026-12-07 | OD-08 `OPEN` → `OPTIONS PREPARED`; brief linked and recommendations recorded. | `ATHENA-ICS-2026-12-07T18:55Z` |
