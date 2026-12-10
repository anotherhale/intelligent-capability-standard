# ICS Owner Decision Register

Operational coordination artifact maintained through delegated coordination and documentation functions under the project owner's authority. **This register is informative. It records decisions requested from the project owner; it does not make them.** No entry here is an accepted requirement, and no default is treated as accepted.

The authoritative record of a decision is the owner's written approval on the linked GitHub issue, followed by a dated entry in `docs/DECISIONS.md` (`D-nnn`). This register is an index of outstanding decisions and their dependencies. Its maintenance mechanism, implementation, and participating tools do not confer decision authority.

- **Repository:** `anotherhale/intelligent-capability-standard`
- **Milestone:** ICS v0.1 — Normative Semantic Foundation
- **Maintained by:** delegated coordination/documentation functions; research and evaluation functions may prepare evidence and decision briefs
- **Status values:** `OPEN` (no brief yet) · `OPTIONS PREPARED` (brief exists, awaiting owner)
  · `DECIDED` (owner approval recorded and linked) · `DEFERRED` (owner chose to defer, with a
  recorded date and rationale) · `OPEN — NOT ADOPTED` (a proposal explicitly not adopted by the owner)
- **Scope note:** OD-10 is an authorization gate rather than a standards decision. It is
  included because it is the owner action currently gating integration, and it is labelled as
  such so it is not mistaken for a normative choice.

## Register

| ID | Decision area | Issue | Status | Blocks |
|---|---|---|---|---|
| OD-01 | Canonical capability granularity level | #12, #13 | OPTIONS PREPARED | #13, #15, WS-02, WS-05 |
| OD-02 | Remaining capability identity semantics | #13 | DECIDED — Q1-B, Q2-C, Q3-D, Q4-A | #13 normative identity deliverable, #16, #33 |
| OD-03 | Namespace authority and administrative prerequisites | #61 | DECIDED — GOVERNANCE DIRECTION; ADMINISTRATIVE PREREQUISITES OPEN | #13 acceptance, catalog work |
| OD-04 | Requirement identifier scheme (`ICS-<AREA>-<NNN>`) | #17 | OPTIONS PREPARED | every normative deliverable's identifiers |
| OD-05 | Controlled-vocabulary governance and extension | #21 | DECIDED — Q1–Q6 | #22, #23, #24 |
| OD-06 | Normative schema designation and serialization | #31 | DECIDED — CORE POLICY; VALIDATION REPRODUCIBILITY DETAIL OPEN | #28, #29, #30 |
| OD-07 | Profile inheritance and composition semantics | #45 | DECIDED — Q1–Q6 | #41, #42, #43, #44 |
| OD-08 | Certification scheme and governance | #52 | DECIDED — SCHEME DEFERRED; GOVERNANCE ACCEPTED; LEGAL DETAILS OPEN | #53, #54 |
| OD-09 | Conformance-requirement authority (IEC vs ICS) | F1, #48 | DECIDED — (c) | #46–#54 (boundary reconciliation required) |
| OD-10 | Merge authorization and bounded delegation | #55 | DECIDED — OPTION B ADOPTED (D-023) | Eligible Class A/B PR integration subject to OD-11; Class C excluded |
| OD-11 | Bounded standing delegation for ICS PR integration | #55 | DECIDED — APPROVED (D-024) | Class A/B PRs only, subject to exact-SHA independent THEMIS/APOLLO gates and all prerequisites |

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

- **Status:** DECIDED — governance direction accepted; administrative prerequisites remain open.
- **Owner approval:** [ICS #61 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/61#issuecomment-7507253212).
- **Decision record:** D-018 in [docs/DECISIONS.md](../DECISIONS.md).
- **Accepted direction:**
  1. Permanent namespace authority is to be an independent, dedicated institution. The founding organization may serve only as a temporary, formally constrained custodian.
  2. Succession is governed in advance, with triggers, successor eligibility, independent review, public documentation, and narrowly scoped emergency custody. Succession transfers custodial authority, not identifier meanings.
  3. Namespace authority is distinct from legal ownership of domains/infrastructure and delegated operational control. Infrastructure ownership or operation does not confer namespace authority.
  4. Interim custody is formally documented, legally reviewed, periodically reviewed, limited, transferable, and supported by a transition plan. The custodian cannot unilaterally change namespace semantics or allocation policy.
  5. Authoritative identifiers are intended to use persistent, publicly resolvable HTTPS identifiers with human- and machine-readable records and historical status/version resolution. Resolution failure does not invalidate an identifier.
  6. No authoritative identifiers are allocated until the permanent authority is designated. Provisional identifiers are unmistakably non-authoritative; conversion requires ratification by the permanent authority.
- **Not decided:** Registration of intelligentcapability.org; assertion of legal ownership/control; full scope/timing of legal review for domain, trademark, liability, privacy, and permanence commitments; permanent authority designation; identifier publication.
- **Conditions and boundaries:** No registry/resolver implementation or identifier allocation/publication is authorized. Governance and normative drafting may proceed. The original administrative prerequisites remain open.
- **Downstream work:** #13 acceptance and any catalog, registry, resolver, or validator work remain gated by the unresolved administrative prerequisites.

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

- **Status:** DECIDED — all six owner decisions accepted.
- **Owner approval:** [ICS #21 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/21#issuecomment-7507253861).
- **Decision record:** D-019 in [docs/DECISIONS.md](../DECISIONS.md).
- **Accepted direction:**
  1. Closed authoritative core with governed, namespaced extensions. Only the designated ICS authority may change core values; extensions remain outside the authoritative ICS vocabulary and cannot independently satisfy ICS conformance requirements.
  2. Reverse-DNS extension identifiers, distinguishable from ICS identifiers and identifying a responsible namespace owner. Namespace ownership does not confer ICS authority. Identifiers and meanings remain stable; reverse-DNS is a naming convention, not proof of continuing authority.
  3. Retain and annotate published values. Never reuse identifiers; preserve historical interpretation; make future-use restrictions explicit; distinguish deprecated, superseded, withdrawn, and prohibited states.
  4. Publish explicit per-release change sets with version/date, change categories, compatibility implications, migration guidance where applicable, and the governing standard/vocabulary baseline. Distinguish historical interpretation, new declarations, and conformance compatibility.
  5. Support exact, broader, narrower, and related external mappings by reference, with source/target versions, mapping authority, and rationale. Mappings do not redefine ICS semantics or independently establish conformance.
  6. Treat the initial five dimensions as the authoritative baseline, not an immutable ceiling. Dimension changes require formal governance and versioned standards change; new dimensions require definitions, relationships, normative semantics, and conformance implications.
- **Conditions and boundaries:** OD-03 still governs permanent namespace authority. No registry or catalog implementation is authorized. Extensions do not acquire core authority through use.
- **Downstream work:** #22, #23, #24 and all classification semantics may proceed to normative drafting under the accepted governance direction; implementation remains separately gated.

## OD-06 — Normative schema designation and serialization

- **Status:** DECIDED — core schema authority and validation policy accepted; reproducibility details remain to be specified.
- **Owner approval:** [ICS #31 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/31#issuecomment-7507254412).
- **Decision record:** D-020 in [docs/DECISIONS.md](../DECISIONS.md).
- **Accepted direction:**
  1. Normative prose establishes ICS semantics and requirements. A schema is normative only when ICS explicitly designates the exact artifact and version; it cannot contradict or silently redefine the governing prose.
  2. JSON is canonical; YAML is a generated convenience mirror and cannot introduce independent semantics. Other formats require governed, meaning-preserving transformations.
  3. Normative schemas use JSON Schema 2020-12 and declare the dialect; validators must support it and cannot silently substitute different semantics.
  4. Normative semantics are established in prose first; schemas are derived and mapped to source requirements. Structural validation cannot establish non-structural requirements. Changes to either artifact trigger semantic-alignment review.
  5. The authoritative core is closed, with distinguishable namespaced extension locations. Extensions cannot override/redefine core fields; unknown extensions follow explicit processing rules and cannot independently satisfy ICS requirements unless recognized.
  6. Strict normative validation enforces required fields, types, constraints, and enumerations; rejects unknown core fields; retains/passes through unknown extensions only where permitted; and distinguishes invalid, valid, and valid-with-unrecognized-extensions. Schema validity alone is not complete ICS conformance.
- **Still to specify:** Validator reproducibility details, validation-environment declarations, repeatability protocol, and conformance test-vector design. No validator implementation is selected.
- **Conditions and boundaries:** No existing schema is thereby designated normative. No validator/runtime implementation or PR merge is authorized.
- **Downstream work:** #28, #29, #30 and schema artifacts may proceed to normative drafting under these constraints; reproducibility remains an explicit drafting task.

## OD-07 — Profile inheritance and composition semantics

- **Status:** DECIDED — all six owner decisions accepted.
- **Owner approval:** [ICS #45 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/45#issuecomment-7507254860).
- **Decision record:** D-021 in [docs/DECISIONS.md](../DECISIONS.md).
- **Accepted direction:**
  1. Single-parent inheritance chain with restriction-only derivation. Children may narrow, strengthen, or further constrain inherited requirements, but cannot silently weaken/remove/override them.
  2. Conflicts invalidate composition unless an explicit normative ICS rule resolves them. Conflicts are detected and reported with requirement origins.
  3. Partial profiles are valid only within declared scope and constraints. Unaddressed dimensions are not implicitly satisfied; partial profiles cannot claim comprehensive conformance.
  4. Composition is conjunctive by default: all applicable requirements apply; composition cannot silently discard or weaken obligations and retains traceability to all contributors.
  5. ICS defines required enforcement outcomes and obligations; implementations choose mechanisms and provide verifiable evidence. Conformance evaluates outcomes/evidence, not a preferred architecture.
  6. Profiles have globally unique persistent identifiers and immutable published versions. Normative changes require new versions; compositions and historical assessments bind to exact profile versions.
- **Conditions and boundaries:** Identity and namespace details remain subject to OD-02 and OD-03. This decision does not select a runtime implementation or authorize catalog/runtime implementation.
- **Dependencies:** #40 and #42 remain prerequisites for final normative profile/composition acceptance. Normative drafting may proceed only within those dependencies.

## OD-08 — Certification scheme and governance

- **Status:** DECIDED — conformance/claim and future-scheme governance directions accepted; no certification scheme established.
- **Owner approval:** [ICS #52 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/52#issuecomment-7507255462).
- **Decision record:** D-022 in [docs/DECISIONS.md](../DECISIONS.md).
- **Accepted direction:**
  1. Define conformance requirements now; defer an ICS certification scheme until the standard, assessment methodology, institutional governance, and independence prerequisites are mature.
  2. Separate standards ownership from certification operations. A future scheme operator cannot unilaterally reinterpret or amend ICS normative requirements.
  3. Require documented impartiality controls, role separation, conflict identification/management, auditability, and independent dispute oversight.
  4. Before formal certification, require competent and impartial certification bodies, appropriately qualified assessors, documented repeatable methods, and independent accreditation by a competent organization. Where appropriate to scheme scope, alignment may reference ISO/IEC 17011 (accreditation bodies), ISO/IEC 17020 (inspection bodies), and ISO/IEC 17065 (product, process, and service certification bodies); applicability depends on the actual scheme scope. ICS is not automatically the accreditor.
  5. Any future certificates are version- and scope-bound, time-limited, renewable, and subject to reassessment after material changes, suspension/withdrawal/expiry, public verification, historical status, and independent appeals.
  6. Distinguish self-assessed, independently assessed, and certified conformance claims. Certified conformance is reserved for an authorized scheme. Claims identify exact standard/profile versions, scope, assessment date, evidence, and limitations; unauthorized certification representations are prohibited.
- **Still to specify:** Detailed records/retention requirements, licensing, liability, and the complete legal model.
- **Conditions and boundaries:** No scheme, scheme operator, accredited body, qualified assessor, certificate, or certification authority is created or authorized. This decision does not authorize certification operations.
- **Downstream work:** #53 and #54 remain dependent on the assurance model and assessor-separation prerequisites; drafting may proceed without representing a scheme as existing.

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

- **Status:** DECIDED — **OPTION B ADOPTED** by the project owner on 2026-12-08.
- **Owner approval:** [ICS #55 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/55#issuecomment-7541780543).
- **Decision record:** D-023 in [docs/DECISIONS.md](../DECISIONS.md).
- **Decision:** Adopt the proposed merge-authorization policy with the following explicit boundaries and safeguards.
- **Change classes:**
  - **Class A — Informative and administrative:** May be integrated only under an explicit owner delegation with bounded scope, prerequisites, evidence requirements, duration or review trigger, and revocation conditions. Adoption of this policy does not itself name a delegate or create an unrestricted standing delegation.
  - **Class B — Normative ICS semantics:** Requires explicit owner approval of the substantive normative decision, recorded in the authoritative decision record, followed by independent evaluation and verification of the exact proposed artifact. Integration is permitted only where the owner decision and an applicable delegation or explicit merge authorization cover it.
  - **Class C — Constitutional, governance, or authority:** Requires authorization through the applicable independent constitutional governance and amendment process, independent adversarial evaluation and verification, impact analysis, and versioned approval/effective date. It is not covered by ordinary merge delegation. Constitutional authority remains permanently outside autonomous execution authority.
  - **Mixed changes inherit the highest applicable class.** Classification is based on actual impact and authority exercised, not the submitter's classification.
- **Mandatory safeguards for any delegated integration:**
  1. **Legitimate authority:** delegation identifies its source, scope, limits, duration or review trigger, prerequisites, and revocation mechanism.
  2. **Separation of functions:** implementation, independent evaluation, independent verification, and integration functions have demonstrably distinct authority and evidence responsibilities. Separate names or components alone do not prove independence.
  3. **Exact-artifact binding:** evaluation, verification, and integration bind to the same immutable commit/artifact identity; any change invalidates prior gates.
  4. **Evidence and provenance:** decisions, reviews, checks, approvals, and integration outcomes are attributable, durable, and inspectable.
  5. **No self-expansion:** no execution function may create, expand, reinterpret, transfer, or self-authorize its own delegation.
  6. **Fail-closed behavior:** missing, stale, contradictory, or failed authority/review/verification evidence prevents integration.
  7. **No implied conformance:** merge does not itself establish normative acceptance, capability conformance, certification, or accreditation.
- **Constitutional constraint:** No autonomous system, agent, implementation, or governance mechanism may unilaterally modify, suspend, reinterpret, or expand the authority, constraints, or constitutional protections governing its own operation. Any such change must be authorized through the applicable independent constitutional governance and amendment process.
- **Delegation boundary:** D-023 adoption did not itself create standing merge authority. The owner subsequently established the specific bounded standing delegation in OD-11 / D-024. No authority exists beyond that separately recorded scope.
- **Interoperability and governance impact:** The policy defines implementation-independent authority functions and evidence properties, not named agents, products, AI harnesses, orchestration systems, or mandatory topologies. D-017 applies to governance as well as technical semantics.
- **Downstream effect:** Open PRs may be integrated only after their change class, authority, independent review, exact-SHA verification, and other applicable prerequisites are confirmed. Previously recorded review evidence is invalidated by changes to the reviewed artifact.
- **Merge status:** D-023 alone authorizes no specific PR by implication. Eligible Class A and Class B merges may proceed under the separately recorded OD-11 / D-024 delegation after every applicable gate passes. Class C remains excluded.

## OD-11 — Bounded standing delegation for ICS PR integration

- **Status:** DECIDED — bounded standing delegation approved by the project owner on 2026-12-08.
- **Owner approval:** [ICS #55 owner-decision comment](https://github.com/anotherhale/intelligent-capability-standard/issues/55#issuecomment-7541867073).
- **Decision record:** D-024 in [docs/DECISIONS.md](../DECISIONS.md).
- **Delegate:** OpenHands operating through ATHENA coordination and the designated HERMES integration function.
- **Repository scope:** Intelligent Capability Standard repository only.
- **Authorized change classes:**
  1. **Class A:** Informative and administrative PRs within the repository's existing purpose and accepted governance.
  2. **Class B:** PRs that faithfully implement substantive normative decisions already explicitly approved by the owner and recorded in `docs/DECISIONS.md`.
- **Mandatory Class A and B gates:** THEMIS independently ACCEPTS the exact candidate SHA and APOLLO independently ACCEPTS verification of that same SHA; applicable tests and repository validation pass; no blocking finding remains; and the change falls within this delegation. For Class A, THEMIS must additionally confirm that the change is genuinely informative/administrative and does not alter normative semantics or authority. For Class B, the substantive owner-approved decision must already be recorded in `docs/DECISIONS.md` before integration. Any change to the candidate SHA invalidates prior review and verification.
- **Class C exclusion:** Constitutional, governance, or authority changes are excluded and require the applicable independent governance/amendment process and separate owner authorization. Mixed-scope PRs inherit the highest class and are excluded if they include Class C scope.
- **Explicit exclusions:** OH may not make owner decisions, approve new normative semantics, waive dependencies, change branch protections or repository security settings, issue releases or certifications, or delegate, transfer, expand, reinterpret, or self-authorize this authority.
- **Separation of functions:** The implementation contributor may not serve as the sole THEMIS evaluator, APOLLO verifier, or integration authority for its own change. THEMIS and APOLLO must provide independent, attributable, inspectable evidence; ATHENA coordinates and the designated integration function merges only after all gates pass.
- **Duration and review:** Effective immediately and continuing until revoked. Mandatory owner review on 2027-01-07 and every 30 days thereafter, with earlier review upon material changes to D-023, repository governance, or the operating model. The owner may revoke or narrow the delegation at any time.
- **Fail-closed rule:** Missing, stale, contradictory, non-independent, or failed authority, review, verification, test, or validation evidence blocks integration.
- **Effect:** Eligible Class A and Class B PRs may be merged within this scope without per-PR owner merge approval after all applicable gates pass. Merge does not itself establish normative acceptance, conformance, certification, or accreditation.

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
| 2026-12-09 | Reconciled the register index with the already-approved OD-10 / D-023 and OD-11 / D-024 records. No decision or authority was created or changed. | Owner approvals, [#55 OD-10](https://github.com/anotherhale/intelligent-capability-standard/issues/55#issuecomment-7541780543), [#55 OD-11](https://github.com/anotherhale/intelligent-capability-standard/issues/55#issuecomment-7541867073) |
| 2026-12-06 | Register created; OD-01 to OD-10 recorded from #12, #13, #17, #21, #31, #45, #52, #61, F1 and the open-PR state. | `ATHENA-ICS-2026-12-06T19:45Z` |
| 2026-12-06 | OD-02 decided: owner approved Q1-B, Q2-C, Q3-D and Q4-A; approval recorded on #13. | Owner decision, #13 comment 7470077995 |
| 2026-12-07 | OD-10 constitutional boundary accepted: constitutional authority remains permanently outside autonomous execution authority. Remaining OD-10 policy remains OPEN — NOT ADOPTED. | Owner decision, [#55 comment](https://github.com/anotherhale/intelligent-capability-standard/issues/55#issuecomment-7506187421) |
| 2026-12-07 | OD-03 namespace-governance direction accepted; domain registration, full legal review, authority designation, and identifier allocation remain open. | Owner decision, [#61 comment](https://github.com/anotherhale/intelligent-capability-standard/issues/61#issuecomment-7507253212) |
| 2026-12-07 | OD-05 controlled-vocabulary governance accepted (Q1–Q6). | Owner decision, [#21 comment](https://github.com/anotherhale/intelligent-capability-standard/issues/21#issuecomment-7507253861) |
| 2026-12-07 | OD-06 schema authority and strict-validation policy accepted; reproducibility detail remains open. | Owner decision, [#31 comment](https://github.com/anotherhale/intelligent-capability-standard/issues/31#issuecomment-7507254412) |
| 2026-12-07 | OD-07 profile inheritance and composition semantics accepted (Q1–Q6). | Owner decision, [#45 comment](https://github.com/anotherhale/intelligent-capability-standard/issues/45#issuecomment-7507254860) |
| 2026-12-07 | OD-08 certification and claim-governance directions accepted; no scheme established and legal details remain open. | Owner decision, [#52 comment](https://github.com/anotherhale/intelligent-capability-standard/issues/52#issuecomment-7507255462) |
