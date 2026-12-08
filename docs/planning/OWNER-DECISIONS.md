# ICS Owner Decision Register

Operational coordination artifact maintained through delegated coordination and documentation functions under the project owner's authority. **This register is informative. It records decisions requested from the project owner; it does not make them.** No entry here is an accepted requirement, and no default is treated as accepted.

The authoritative record of a decision is the owner's written approval on the linked GitHub issue, followed by a dated entry in `docs/DECISIONS.md` (`D-nnn`). This register is an index of outstanding decisions and their dependencies. Its maintenance mechanism, implementation, and participating tools do not confer decision authority.

- **Repository:** `anotherhale/intelligent-capability-standard`
- **Milestone:** ICS v0.1 — Normative Semantic Foundation
- **Maintained by:** delegated coordination/documentation functions; research and evaluation functions may prepare evidence and decision briefs
- **Status values:** `OPEN` (no brief yet) · `OPTIONS PREPARED` (brief exists, awaiting owner)
  · `DECIDED` (owner approval recorded and linked) · `DEFERRED` (owner chose to defer, with a
  recorded date and rationale) · `OPEN — NOT ADOPTED` (OD-10 proposal pending explicit owner approval)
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
| OD-08 | Certification scheme and governance | #52 | OPEN | #53, #54 |
| OD-09 | Conformance-requirement authority (IEC vs ICS) | F1, #48 | DECIDED — (c) | #46–#54 (boundary reconciliation required) |
| OD-10 | Merge authorization and bounded delegation | #55 | OPEN — NOT ADOPTED (constitutional boundary accepted) | integration of open PRs #57, #58, #65–#76 and #79 |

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
- **Options:** not yet prepared. Sub-questions: whether a scheme should exist, scheme
  ownership, impartiality and independence, accreditation and assessor qualification, legal
  and liability implications.
- **Recorded recommendation:** none.
- **Rationale:** not yet prepared; #46 research is unstarted.
- **Interoperability impact:** a scheme changes how external claims may reference ICS; its
  absence means conformance claims stay self-asserted.
- **Reversibility and migration:** creating a scheme is reversible; withdrawing one after
  certificates are issued is not.
- **Downstream work affected:** #53, #54 and all certification wording.
- **Consequence of deferral:** the standard remains a conformance model with no certification
  path, which is the current, explicitly stated position.
- **Owner approval requested:** none yet — a brief must be prepared first.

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

- **Status:** OPEN — **NOT ADOPTED**. The proposal below is for owner consideration only.
  No standing or automated integration authority is established until the owner explicitly
  adopts a complete policy and records that approval on #55.
- **Decision question:** Define whether, when, and under what bounded conditions changes may be
  integrated into `main`, including the authority source, independent evaluation, verification,
  evidence requirements, and treatment of different change classes.
- **Owner-approved constitutional constraint (2026-12-07):** Constitutional authority is
  permanently outside autonomous execution authority, including if IEC eventually achieves
  fully autonomous evolution or governance. No autonomous system, agent, implementation, or
  governance mechanism may unilaterally modify, suspend, reinterpret, or expand the authority,
  constraints, or constitutional protections governing its own operation. Any such change must
  be authorized through the applicable independent constitutional governance and amendment
  process. This is a constitutional boundary accepted by the owner; it does not itself settle
  the complete constitutional amendment/succession model, adopt the remaining OD-10 policy,
  create an integration delegation, or authorize any PR merge.
- **Foundational constraint:** D-017 (Implementation Independence) applies to governance as
  well as technical semantics. OD-10 therefore defines governance functions and required
  properties, not named agents, products, AI harnesses, orchestration systems, or mandatory
  topologies. See [D-017 in the decision record](../DECISIONS.md) and
  [Foundational Principles](../FOUNDATIONAL-PRINCIPLES.md).
- **Current repository context (2026-12-08):** `main` is at `5ec766f`. Fifteen PRs are open:
  #57, #58, #65–#76, and #79. PR #75 has been rebased onto current `main` and awaits fresh review; PR #79 has been repaired and also awaits fresh review and verification. No PR has thereby acquired merge authorization. This queue is a
  point-in-time coordination snapshot, not a grant of authority or a prescribed merge order.
- **Proposed policy — change classes:**
  - **Class A — Informative and administrative changes:** May be integrated under an explicit,
    standing owner delegation with a bounded scope, prerequisites, evidence, and revocation
    conditions. Independent evaluation and verification gates must be applied as defined by
    the adopted policy and proportionate to risk.
  - **Class B — Normative ICS semantics:** A substantive normative decision must first receive
    explicit owner approval recorded in the authoritative decision record. Independent
    evaluation and verification must then pass against the exact proposed artifact. A
    delegated execution function may integrate it only where the owner decision and standing
    delegation explicitly authorize that action.
  - **Class C — Constitutional, governance, or authority changes:** Require authorization
    through the applicable independent constitutional governance and amendment process,
    together with independent adversarial evaluation, verification, impact analysis, and a
    versioned approval/effective date. Constitutional authority remains permanently outside
    autonomous execution authority, regardless of the autonomy achieved by an IEC system.
    The process or system whose authority is constrained MUST NOT authorize a change to that
    authority, its constraints, or its constitutional protections on its own behalf. These
    changes are not covered by ordinary standing merge delegation.
  - **Mixed changes inherit the highest applicable class.** Classification is based on actual
    impact and authority exercised, not the submitting party's self-classification.
- **Required safeguards for any delegated integration:**
  1. **Legitimate authority:** the delegation identifies its source, scope, limits, duration or
     review trigger, and revocation mechanism.
  2. **Separation of functions:** the implementing function, independent evaluation function,
     independent verification function, and execution function have demonstrably distinct
     authority and evidence responsibilities. Separate names or components alone do not prove
     independence; one actor or system combining functions must demonstrate the required
     independence properties.
  3. **Exact-artifact binding:** evaluation, verification, and integration are bound to the
     same immutable commit/artifact identity. Any change invalidates the prior gates.
  4. **Evidence and provenance:** decisions, reviews, checks, approvals, and integration
     outcomes are attributable, durable, and inspectable.
  5. **No self-expansion:** an execution function cannot create, expand, reinterpret, transfer,
     or self-authorize its own delegation.
  6. **Fail-closed behavior:** missing, stale, contradictory, or failed authority/review/
     verification evidence prevents integration.
  7. **No implied conformance:** integration or merge does not itself establish normative
     acceptance, capability conformance, certification, or accreditation.
- **Options:** (a) adopt the proposed policy as written; (b) adopt with specified amendments;
  (c) reject and direct a replacement; (d) defer adoption while retaining the integration hold.
- **Recorded recommendation:** adopt only after the owner has reviewed the full policy and
  confirmed the class boundaries, independence safeguards, delegation limits, and fail-closed
  conditions. This recommendation is not an owner decision.
- **Interoperability and governance impact:** a clear, implementation-independent authority
  model supports multiple compliant tools and organizational arrangements while preserving
  owner control, review independence, traceability, and predictable integration.
- **Reversibility and migration:** delegation can be narrowed or revoked prospectively. Already
  integrated changes remain part of repository history and require explicit corrective action
  if later found invalid.
- **Downstream work affected:** all pull requests seeking integration, all future delegated
  integration workflows, and any policy that claims authority to change the normative baseline.
- **Consequence of deferral:** PR integration remains on hold unless the owner explicitly authorizes an individual merge;
  no automated or standing integration authority may operate before OD-10 is adopted.
- **Owner approval requested:** choose (a), (b), (c), or (d) on #55. If amending, state the
  required changes. Until the owner records an explicit decision, OD-10 remains OPEN and
  NOT ADOPTED.

## How a decision is recorded

1. The owner writes the decision on the linked issue, stating the chosen option and date.
2. The delegated documentation function updates this register to `DECIDED`, records the
   selected option, and links to the approval. A designated reconciliation function may check
   register consistency against issue state; checkpoint mechanisms preserve the decision and
   its provenance.
3. The decision is recorded in `docs/DECISIONS.md` as a new `D-nnn` entry, or an existing
   entry is amended if the decision refines it.
4. Affected issues and pull requests are updated, and any provisional text that depended on the
   decision is reconciled or reopened.

A deferral is recorded with the same discipline: status `DEFERRED`, the owner's reason, the
date, and the review trigger that will bring it back.

## Limits on delegated coordination and documentation functions

- Select an option, or describe a recommendation as though it were decided.
- Treat a recommendation, a research finding or a prior-art practice as an ICS requirement.
- Close an issue whose acceptance criteria include an unresolved owner decision.
- Merge, release, certify, or change repository protections without explicit authorization.

## Change log

| Date | Change | Run |
|---|---|---|
| 2026-12-06 | Register created; OD-01 to OD-10 recorded from #12, #13, #17, #21, #31, #45, #52, #61, F1 and the open-PR state. | `ATHENA-ICS-2026-12-06T19:45Z` |
| 2026-12-06 | OD-02 decided: owner approved Q1-B, Q2-C, Q3-D and Q4-A; approval recorded on #13. | Owner decision, #13 comment 7470077995 |
| 2026-12-07 | OD-10 constitutional boundary accepted: constitutional authority remains permanently outside autonomous execution authority. Remaining OD-10 policy remains OPEN — NOT ADOPTED. | Owner decision, [#55 comment](https://github.com/anotherhale/intelligent-capability-standard/issues/55#issuecomment-7506187421) |
