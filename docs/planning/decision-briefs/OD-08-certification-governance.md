# OD-08 Decision Brief — Certification Scheme and Governance


> **Archive status (2026-12-08):** This is a historical, informative decision brief, preserved to retain the options, analysis and recommendations available when the owner decision was prepared. The active decision request is superseded. **D-022** is the authoritative accepted decision; it controls wherever this brief differs. The owner approval is recorded on [issue #52](https://github.com/anotherhale/intelligent-capability-standard/issues/52#issuecomment-7507255462). No option or recommendation below should be treated as independently selected by this brief. Historical references to the decision being open describe the state when the brief was prepared, not the current state.

> **Status:** Informative decision brief. Prepared by METIS (planning) with PROMETHEUS
> (research) input during an ATHENA coordination run. **This document remains an informative decision brief and is not itself normative. The owner recorded decisions on issue #52 on 2026-12-07; the accepted directions and remaining open items are summarized in §16 and recorded in D-022. These decisions authorize only the drafting and governance work explicitly described in §16.
>
> **No certification scheme exists.** This repository does not confer, recognize or operate
> certification or accreditation. Nothing in this brief establishes a scheme, an assessor body
> or a certification authority, and nothing here may be cited as evidence that one exists.
>
> - **Decision owner:** ICS project owner
> - **Decision issue:** #52 (WS-06)
> - **Register entry:** OD-08 in [`docs/planning/OWNER-DECISIONS.md`](../OWNER-DECISIONS.md)
> - **Depends on:** #47 (normative assurance concept model), #50 (verification independence and
>   assessor separation), #49 (evidence quality, provenance, retention), #51 (test-specification
>   semantics), #53 (ongoing assurance, suspension, revocation)
> - **Grounded in:** [WS-06 conformance, assurance and certification prior-art research](https://github.com/anotherhale/intelligent-capability-standard/blob/a1573a3cad2b98906fc974396eafc476e74fbc71/docs/research/assurance-certification-prior-art.md)
>   (#46; delivered on open PR #66, not yet on `main`)

## 1. Decision question

Should ICS pursue a certification or accreditation scheme at all; if so, who owns and operates
it, under what impartiality, accreditation, competence, surveillance, appeals, records and
liability terms? The question has six coupled parts. Each is a separate choice; the owner may
answer them independently.

| Sub-decision | Question |
|---|---|
| Q1 | Should ICS have any certification scheme — none, recognition of external schemes as informative mappings, or an ICS-owned scheme — and under what re-open trigger? |
| Q2 | If a scheme is ever pursued, who owns and operates it: the ICS project, a separate legal entity, or accredited third-party certification bodies under an independent scheme owner? |
| Q3 | What impartiality and independence controls are required, and how is the independence level of an assessment declared so a weak claim cannot be mistaken for a strong one? |
| Q4 | Is accreditation of the certifying body and formal assessor qualification a precondition, and against which criteria? |
| Q5 | What audit, surveillance, suspension, revocation and appeals model applies, and what happens to a certificate when the certified artifact changes? |
| Q6 | What records, public-claim wording, licensing and liability arrangements are required before any certificate could be issued? |

## 2. Context and constraints

- **No scheme exists, and the repository says so.** [ADR-0003](../../adr/0003-assurance-and-certification-separation.md)
  (Accepted) separates declaration, specification validity, implementation conformance,
  operational assurance and certification, and states that certification exists only within an
  authorized scheme. [D-009](../../DECISIONS.md) (Accepted) records that no certification or
  accreditation scheme is currently operated and that impartiality, assessor qualifications,
  audit, surveillance, suspension, revocation and appeals still require design. The
  [certification directory README](../../../conformance/certification/README.md) is explicitly
  reserved and states that no certification authority or accreditation program is established
  by this repository.
- **Conformance and certification are different claims, not different confidence levels.**
  [ADR-0003](../../adr/0003-assurance-and-certification-separation.md) and
  [D-006/D-008](../../DECISIONS.md) already require this separation. Prior art (research §1)
  shows the conformity-assessment chain is layered: a test produces a result, a certification
  body attests conformity on that evidence, and an accreditation body attests the certifying
  body's competence. Each link is a different claim with a different owner.
- **The certification object does not map cleanly.** ISO/IEC 17067 (research §2) treats
  certification as a family of scheme types (types 1–6), each with a different evidence and
  surveillance mix. Product certification (ISO/IEC 17065) assumes a manufactured product with
  stable identity and a production process. An ICS capability is a semantic contract that many
  independently versioned implementations may realize. A wholesale import of the product model
  would be a category error.
- **Impartiality lives in the governance of the assessor.** Research §5 records that every
  serious model puts independence in the *governance* of the assessing body, not only in the
  assessment step. ISO/IEC 17021-1 and ISO/IEC 17065 require structural separation,
  conflict-of-interest analysis and no consultancy to clients. A reviewer that wrote the
  artifact, or ran in the same harness, is not independent in this sense.
- **Binding precedes schemes.** Research §6 identifies the dominant failure modes as binding
  failures: test-only conformance, self-certification without retained evidence, certification
  theatre, scope drift after certification, auditing a system instead of an outcome, and mutable
  specifications. That is why #49 (evidence quality, provenance, retention) and #51
  (test-specification semantics) are load-bearing prerequisites, and why a scheme decision
  cannot repair an unbinding claim.
- **No accreditation infrastructure and no legal entity.** ICS has no accreditation body, no
  certification body, no scheme committee, no legal entity for liability and no trademark
  licensing arrangement. Research §1 notes that adopting the vocabulary without the institutions
  would create the appearance of a trust chain that does not exist.
- **Jurisdictional law is not a technology-neutral standard rule.** Research §7 records that the
  EU AI Act is binding law with risk tiers specific to a jurisdiction. Its tiers, and the tiers
  of other AI frameworks, cannot become ICS values or ICS certification levels. They may inform
  AI-specific concerns only.
- **Technology neutrality (D-003).** No option may depend on a runtime, harness, vendor, model
  provider or registry technology. Implementing or using ICS confers no authority to certify.
  Orynth, IEC, agent harnesses, model providers and AI workers are excluded from certifying ICS
  capabilities merely by implementing, executing or using them; a runtime's self-attestation is
  an observation, not a certificate.
- **Dependencies bound this brief.** #52 is blocked by #47 and #50, and is coupled to #49, #51
  and #53. This brief records the *governance choices* that bound those issues. It does not
  define the assurance concept model, the independence vocabulary, the evidence envelope or the
  revocation semantics.
- **Independence limitation.** Any THEMIS or APOLLO pass recorded alongside this brief is a
  same-harness, read-only pass unless a separate reviewer is named. Under research §5 that is
  not arm's-length independence, and it is not certification.

## 3. Q1 — Whether ICS should have a certification scheme

### Options

- **Q1-A — Conformance-only; no certification scheme.** ICS publishes the conformance
  requirements, result vocabulary, test-specification semantics and a vocabulary for declaring
  assessment independence. ICS issues no certificates, recognizes no certificates as ICS
  certification, and states that no certification authority exists. Re-opening requires a new
  owner decision with a recorded trigger.
  - Strength: honest about the absent institutions; avoids certification theatre; keeps the
    standard usable now; matches ADR-0003, D-009 and the reserved certification directory.
  - Weakness: external parties who want a formal attestation have no ICS route; conformance
    claims remain self-asserted.
- **Q1-B — No ICS-operated scheme, but recognized external certification as an informative
  mapping.** ICS defines how a certificate issued by an external accredited body may be
  referenced against an ICS capability, with mandatory statement of the external scheme, its
  scope and the exact versions covered.
  - Strength: gives readers a place to record an external attestation without ICS pretending to
    certify; useful where an implementation already holds ISO/IEC 42001 or ISO/IEC 17065-based
    certification.
  - Weakness: risks implying ICS endorsement; an external certificate may cover a management
    system or a product, not capability conformance; mapping rules are themselves a governance
    artifact.
- **Q1-C — ICS owns or operates a certification scheme.** ICS defines the scheme, scheme type,
  owner, impartiality rules, assessment procedure, surveillance, revocation and appeals.
  - Strength: gives ICS a complete assurance path and a clear public claim.
  - Weakness: requires a legal entity, accreditation path, liability cover, an impartiality
    structure and an operating body; none exists. Creates the strongest risk of
    "certification theatre" (research §6) and of the repository being mistaken for an authority
    it is not.
- **Q1-D — Defer with a dated review trigger.** Record no scheme now, and name the condition
  that brings the question back (for example: an external party requests certification; or #47,
  #49, #50 and #51 are accepted; or a legal entity and accreditation route exist).

### Recorded recommendation

**Q1-A**, with an explicit recorded re-open trigger, and an explicit prohibition on describing
anything as ICS certification until the owner records a different decision. If the owner wants
an external-attestation route, **Q1-B** is the smaller addition and should be adopted as a
mapping, never as ICS certification. **Q1-C** is not supportable today.

## 4. Q2 — Scheme ownership and operating model

Conditional: relevant only if the owner selects Q1-C, or later re-opens Q1 toward a scheme.

### Options

- **Q2-A — The ICS project owner operates the scheme.** The same party authors the standard and
  certifies against it.
  - Strength: cheapest and fastest; one accountable owner.
  - Weakness: conflates standards author and certifier; the party that writes the requirement
    also judges compliance, which research §5 identifies as the core impartiality failure.
- **Q2-B — A separate legal entity owns the scheme.** A foundation or non-profit, independent of
  ICS maintainers and of implementing organizations, owns the scheme document and the
  certificate register; a scheme committee includes affected parties with no implementing-body
  majority.
  - Strength: separates standard authorship from certification; can hold liability and
    licensing; supports appeals.
  - Weakness: requires incorporation, funding, governance documents and legal review.
- **Q2-C — An independent scheme owner plus accredited third-party certification bodies.** The
  independent body owns the scheme; accredited certification bodies (ISO/IEC 17065 for
  products/processes/services, ISO/IEC 17021-1 for management systems) perform assessment and
  issue certificates within their accredited scope; ICS supplies only the normative scheme
  document.
  - Strength: the model used by mature conformity assessment; reuses existing accreditation
    infrastructure; keeps ICS out of the certifier role.
  - Weakness: depends on bodies willing to accredit a scheme that does not yet exist; the scheme
    document must be complete enough to be accreditable.
- **Q2-D — No ICS-owned scheme; external bodies adopt ICS under their own accreditation.** ICS
  publishes the conformance model and a scheme-author guidance note; any certification is an
  external body's scheme referencing ICS, with no ICS endorsement.
  - Strength: matches the current position with the least governance overhead; no ICS liability.
  - Weakness: ICS has no influence over claim quality; readers must evaluate each external
    scheme.

### Recorded recommendation

**Q2-C** if a scheme is ever pursued, because it separates standard authorship from
certification and reuses accredited bodies. **Q2-D** is the only posture supportable today and
is consistent with Q1-A. **Q2-A** should be excluded: the same party writing and certifying
against a requirement is the impartiality failure the research documents.

## 5. Q3 — Impartiality and independence controls

### Options

- **Q3-A — Structural separation, modelled on ISO/IEC 17021-1 and ISO/IEC 17065.** Documented
  conflict-of-interest analysis, no consultancy to clients, no assessing of the body's own work,
  separate assessment personnel, and an impartiality committee with published minutes.
  - Strength: the established control set; auditable; supports accreditation.
  - Weakness: costly; requires an operating organization.
- **Q3-B — Declared independence level only.** Every assessment records its independence level —
  self, same-harness, separate team, or accredited third party — with scope and evidence. No
  structural requirement attaches to the label.
  - Strength: implementable today; makes weak claims visible instead of hiding them; gives #50 a
    concrete vocabulary.
  - Weakness: a label is not a control; a publisher can declare a level it cannot substantiate
    unless the vocabulary has evidence requirements.
- **Q3-C — Self-declaration treated as certification-equivalent with disclosure.** A publisher
  declares conformity and the disclosure is accepted as certification.
  - Strength: lowest cost.
  - Weakness: contradicts ADR-0003, which states self-declaration is not certification; the
    trust burden moves silently to the reader; research §6 lists this as a documented failure
    mode.

### Recorded recommendation

**Q3-A** for any future scheme. **Q3-B** as the immediate conformance-claim vocabulary, with the
explicit rule that a same-harness or self assessment is never described as certification and
never as independent certification. **Q3-C** is incompatible with ADR-0003 and should be
excluded. Whether the independence vocabulary itself is normative is #50's decision, not this
one.

## 6. Q4 — Accreditation and assessor qualification

### Options

- **Q4-A — Accreditation is a precondition.** The certifying body holds accreditation from a
  recognised accreditation body against ISO/IEC 17011, within a scope that covers the scheme;
  assessors meet competence criteria modelled on ISO/IEC 17024, including domain competence and
  independence from the assessee.
  - Strength: creates the trust chain research §1 describes; makes the certificate meaningful to
    an outside reader.
  - Weakness: no accreditation infrastructure exists for an ICS scheme; a new scheme would need
    a willing accreditation body, which is a multi-year undertaking.
- **Q4-B — ICS-defined competence criteria, self-declared compliance.** ICS publishes assessor
  competence and independence criteria; bodies declare that they meet them.
  - Strength: implementable without accreditation; gives a benchmark.
  - Weakness: self-declared competence is not accreditation; readers cannot distinguish a
    competent body from a confident one.
- **Q4-C — No formal requirement.** Rely on market reputation.
  - Strength: zero governance overhead.
  - Weakness: no basis to reject a weak assessor; research §6 failure modes follow directly.
- **Q4-D — Recognize existing accredited scopes as evidence, not as ICS certification.** A body
  accredited for ISO/IEC 42001 or ISO/IEC 17065 may cite that scope when assessing against ICS,
  with the scope and its limits stated explicitly.
  - Strength: reuses real accreditation without pretending ICS certification exists; supports
    Q1-B.
  - Weakness: the accredited scope may not cover capability conformance; the mapping must be
    written and reviewed.

### Recorded recommendation

**Q4-A** as the precondition for any ICS scheme. **Q4-D** as the interim mapping if the owner
selects Q1-B. **Q4-B** may be adopted only as an informative competence note, never as a
substitute for accreditation, and **Q4-C** should be excluded.

## 7. Q5 — Audit, surveillance, suspension, revocation and appeals

### Options

- **Q5-A — Full scheme lifecycle.** Initial assessment, periodic surveillance, recertification,
  suspension, revocation, an independent appeals body with a published procedure and timelines,
  and public status changes.
  - Strength: keeps a certificate current; matches ISO/IEC 17067 scheme practice; handles scope
    drift.
  - Weakness: requires an operating body and ongoing cost; assumes a stable artifact over the
    surveillance period.
- **Q5-B — Version-bound certification with no surveillance.** A certificate binds to an exact
  capability specification version, implementation version, test-suite version and environment.
  Any material change to any bound artifact invalidates the certificate; re-certification is a
  new assessment.
  - Strength: directly prevents scope drift (research §6) and matches the immutable-version
    discipline in ADR-0003 and D-006; cheaper than surveillance.
  - Weakness: says nothing about operational behaviour after the assessment; a valid certificate
    can describe an implementation that has since degraded operationally, which is why
    operational assurance remains a separate claim.
- **Q5-C — Continuous monitoring attestation.** Conformity is asserted from ongoing telemetry
  rather than a point-in-time assessment.
  - Strength: reflects current behaviour; suits deployed systems.
  - Weakness: not standardized (research §2, §7); evidence integrity, independence and
    reproducibility are open problems; telemetry is observation, not authoritative state.

### Recorded recommendation

**Q5-B** as the baseline for capability certification, because it makes scope drift structurally
impossible and fits immutable versioning. Add **Q5-A** surveillance only for organizational or
management-system claims. Require a published appeals procedure with a named independent panel,
a decision timeline and a public record of suspension and revocation. **Q5-C** may inform
operational assurance but is not a certification model today. Revocation semantics themselves
are #53's deliverable.

## 8. Q6 — Records, public claims, licensing and liability

### Options

- **Q6-A — Public register with prescribed claims and legal safeguards.** A public certificate
  register holds a unique certificate identifier, the certifying body and scheme, the exact bound
  versions and scope, the independence level, issue and expiry dates, and status (active,
  suspended, revoked). Evidence is retained for a stated period after expiry. Claim wording is
  prescribed. Use of the ICS name and marks is licensed. Liability is limited by written terms,
  and legal review covers jurisdiction, consumer-protection and data-protection exposure before
  any certificate is issued.
  - Strength: makes every claim checkable and revocable; prevents "ICS certified" shorthand from
    hiding scope; allocates liability deliberately rather than by accident.
  - Weakness: requires an operator, a register, a licence and legal work; retention costs.
- **Q6-B — Private records only.** Certificates and evidence are held by the certifier and the
  client; no public register.
  - Strength: minimal infrastructure; confidentiality-friendly.
  - Weakness: a reader cannot verify a claim or learn that a certificate was revoked; research
    §6's "certification theatre" risk rises.
- **Q6-C — No prescribed claim wording.** Publishers describe certification as they wish.
  - Strength: none for trust; trivial to operate.
  - Weakness: the strongest-sounding wording wins, which is precisely the failure mode the
    standard exists to prevent.

### Recorded recommendation

**Q6-A.** At minimum: a public register, version-bound certificate identifiers, prescribed claim
wording that names the scheme and certifying body, an explicit prohibition on the bare phrase
"ICS certified", a stated evidence-retention period, a mark-usage licence, and written liability
terms with legal review as a precondition. **Q6-B** and **Q6-C** should be excluded for any
scheme that uses the ICS name.

## 9. Recommendation summary

| Sub-decision | Recorded recommendation |
|---|---|
| Q1 — Whether a scheme exists | Q1-A: conformance-only; no ICS certification; recorded re-open trigger and explicit prohibition on certification claims |
| Q2 — Ownership | Q2-C if ever pursued (independent scheme owner plus accredited certification bodies); Q2-D is the only supportable posture today; Q2-A excluded |
| Q3 — Impartiality | Q3-A structural separation for any scheme; Q3-B independence vocabulary for conformance claims; same-harness review never called certification; Q3-C excluded |
| Q4 — Accreditation and competence | Q4-A accreditation as a precondition; Q4-D interim recognition of existing accredited scopes; Q4-C excluded |
| Q5 — Lifecycle | Q5-B version-bound certification with invalidation on change; Q5-A surveillance for organizational claims; published appeals procedure; revocation semantics deferred to #53 |
| Q6 — Records and claims | Q6-A public register, prescribed wording, licensing, liability terms and legal review |

These are recommendations, not selections. The owner may choose any option per sub-decision.

## 10. Interoperability and compatibility impacts

- **Q1.** Conformance-only keeps every ICS claim comparable and self-describing; an ICS-owned
  scheme would let a third party rely on a single mark, but only if the institutions behind it
  exist. Recognizing external certificates without mapping rules lets two readers interpret the
  same certificate differently.
- **Q2.** A scheme owned by the standard author makes an ICS certificate unusable as independent
  evidence in other jurisdictions and procurement regimes, which generally expect separation of
  standard owner and certifier.
- **Q3.** Declared independence levels let a reader compare a self-assessment with an accredited
  one; an undifferentiated "certified" label makes them indistinguishable.
- **Q4.** Accreditation is what makes a certificate portable across borders; a self-declared
  competence claim is not.
- **Q5.** Version binding lets a consumer check that a certificate covers the exact artifact it
  is relying on. Unbound certificates drift and become misleading without anyone acting in bad
  faith.
- **Q6.** Prescribed claim wording and a public register let a third party verify a claim without
  contacting the certifier; private records do not.

## 11. Reversibility and migration

- **Q1** adding a scheme later is additive and does not invalidate earlier conformance claims.
  Withdrawing a scheme after certificates are issued is not reversible: holders would keep
  citing certificates whose authority has disappeared, so a withdrawal plan is required before
  any certificate is issued.
- **Q2** moving a scheme from the project to a separate entity is a governance migration that
  must preserve issued certificates or explicitly retire them; starting separate is far cheaper.
- **Q3** tightening independence after weak claims are published invalidates those claims;
  starting with declared levels and adding structural requirements is additive.
- **Q4** accreditation can be added later; a certificate issued without it cannot retroactively
  become accredited.
- **Q5** version binding is the reversible base; surveillance and continuous monitoring can be
  added. Starting with continuous monitoring and removing it would break every existing claim.
- **Q6** a public register can be extended with more fields; a private register cannot be
  retroactively made public with the same assurance, because past claims were never published.

## 12. Downstream work affected

- **#47** — normative assurance concept model and boundaries: Q1 fixes whether certification is
  inside the model or explicitly outside it.
- **#49** — evidence quality, provenance and retention: Q6's retention period depends on the
  certificate lifecycle chosen in Q5.
- **#50** — verification independence and assessor separation: Q3 decides whether the
  independence vocabulary is informative or normative.
- **#51** — test-specification semantics: Q5's version binding depends on test-suite identity.
- **#52** — this decision and the eventual `docs/conformance/certification-boundaries.md`; the
  normative deliverable cannot be finalized before this decision and #47/#50.
- **#53** — ongoing assurance, reassessment, suspension and revocation: Q5 bounds it.
- **#54** — assurance levels: an assurance level without an evaluation programme or risk anchor
  would be a label (research §8), so Q1 and Q4 constrain whether levels are defensible.
- **WS-06 parent (#10)** — the workstream cannot claim a certification path while Q1 remains
  undecided.
- **Catalog and registry work (out of scope this milestone)** — any future public claim depends
  on the register and wording rules in Q6.

## 13. Consequence of deferral

Without this decision, WS-06 cannot close: #52 cannot finalize certification boundaries, #53
cannot define revocation against an undefined certificate lifecycle, and #54 cannot justify
assurance levels. The current position — no scheme, no certification authority — remains in
force and is honest, so deferral does not create a false claim. Deferral is acceptable only with
a recorded date and the review trigger that will bring the decision back, per the register's
deferral discipline.

## 14. Explicit owner approval requested

On issue #52, the owner is asked to:

1. choose one option for each of Q1–Q6 (or a combination), and
2. state the date and any conditions.

ATHENA will then record the choice as a dated `D-nnn` entry, update this register, and direct
the normative drafting in #47–#54. A recorded choice here is direction for those issues; it does
not by itself close #52, and it does not create a certification scheme. If the owner selects
Q1-A, the correct outcome is an explicit written statement that ICS operates no scheme and
confers no certification — which is the current position, now recorded as a decision rather than
an omission. If the owner prefers to defer, a dated deferral with a review trigger is recorded
instead.

## 15. References

- [WS-06 conformance, assurance and certification prior-art research](https://github.com/anotherhale/intelligent-capability-standard/blob/a1573a3cad2b98906fc974396eafc476e74fbc71/docs/research/assurance-certification-prior-art.md)
  (#46; delivered on open PR #66, not yet on `main`)
- [Owner Decision Register](../OWNER-DECISIONS.md)
- [D-003 — technology neutrality](../../DECISIONS.md), [D-006 — evidence over declaration](../../DECISIONS.md),
  [D-007 — independent verification](../../DECISIONS.md), [D-008 — assurance states](../../DECISIONS.md),
  [D-009 — certification governance](../../DECISIONS.md), [D-010 — Orynth proving ground](../../DECISIONS.md)
- [ADR-0003 — assurance, conformance and certification separation](../../adr/0003-assurance-and-certification-separation.md)
- [`docs/ARCHITECTURE.md`](../../ARCHITECTURE.md) — conformance and scheme governance; certification is not a boolean emitted by local tests
- [`docs/assurance/README.md`](../../assurance/README.md) — evidence and provenance binding
- [`docs/conformance/README.md`](../../conformance/README.md) — certification and accreditation require separately governed schemes
- [`conformance/certification/README.md`](../../../conformance/certification/README.md) — reserved; no authority established
- Issues #46 (research), #47 (assurance concept model), #49 (evidence), #50 (independence),
  #51 (test specifications), #52 (this decision), #53 (revocation), #54 (assurance levels),
  #10 (WS-06)

## 16. Owner decision record (2026-12-07)

**Owner approval:** [Issue #52 owner-decision record](https://github.com/anotherhale/intelligent-capability-standard/issues/52#issuecomment-7507255462). See [D-022 in the decision record](../../DECISIONS.md).

The owner accepted the six OD-08 governance directions, aligned to the brief's existing question order:

1. **Q1 — Defer a certification scheme.** Define conformance requirements now; establish no scheme until the standard, assessment methodology, institutional governance, and independence prerequisites are mature.
2. **Q2 — Separate standards ownership from certification operations.** The standards authority controls normative requirements and amendments; a separate scheme operator administers any future scheme and cannot unilaterally reinterpret or amend ICS.
3. **Q3 — Mandatory impartiality controls.** Require documented policies, separation of assessment/certification from materially responsible implementation or consulting work, management of financial/commercial/employment/ownership conflicts, auditable controls, and independent dispute oversight.
4. **Q4 — Accreditation and assessor qualification prerequisites.** Before formal certification, certification bodies demonstrate competence, impartiality, and operational capability; assessors demonstrate qualifications appropriate to the domains and assurance dimensions assessed; methods are documented, repeatable, and evidence-based; accreditation is performed by a competent independent organization. Where appropriate to the scheme scope, alignment may reference ISO/IEC 17011 (accreditation bodies), ISO/IEC 17020 (inspection bodies), and ISO/IEC 17065 (product, process, and service certification bodies). Applicability must be determined by the scheme's actual scope; ICS is not automatically the accreditor.
5. **Q5 — Lifecycle-managed certification.** Any future certificates are version- and scope-bound, time-limited, and subject to renewal. Material changes affecting certified requirements trigger reassessment. Suspension, withdrawal, expiry, public verification, historical status, and independent appeals are governed and auditable.
6. **Q6 — Controlled records and public-claim vocabulary.** Distinguish self-assessed conformance, independently assessed conformance, and certified conformance. The last category is reserved for certification under an authorized scheme. Claims identify exact ICS version, profile, scope, assessment date, evidence, and limitations. Unauthorized certification marks or representations are prohibited; unsupported claims must be corrected or withdrawn.

**Still unresolved:** Detailed records/retention requirements, licensing, liability, and the complete legal model remain subject to further governance and legal work. No certification scheme, scheme operator, accredited body, qualified assessor, or certificate is created or authorized by this decision.

**Authority and implementation boundary:** This authorizes normative drafting of conformance/certification boundaries and governance prerequisites only. It does not authorize certification operations. Where this section differs from the earlier recorded recommendations, this owner decision controls.

## 17. Provenance and limitations

- **Prepared by:** METIS (planning) with PROMETHEUS (research) input, coordinated by ATHENA.
- **Nature:** informative decision support. It takes no decision and creates no requirement. It
  does not establish, recognize or imply a certification scheme or authority.
- **Evidence:** grounded in the #46 prior-art research. That research's source dates carry
  `(verify)` marks where not re-fetched; this brief makes no new external factual claim and adds
  no citation that is not already in that register.
- **Source status:** the #46 research is delivered on open PR #66 and is not yet merged to
  `main`. This brief cites it as the current evidence base; if #66 changes before merge, the
  citations here are reconciled at that point.
- **Dependency limitation:** #52 is blocked by #47 and #50, both unstarted. The recommendations
  here are therefore direction, not a resolved governance model, and must be reconciled with
  those issues when they are drafted.
- **Review:** this brief has not yet received arm's-length independent review. Any THEMIS or
  APOLLO pass recorded alongside it is a same-harness read-only pass unless a separate reviewer
  is named. Under research §5 that is not independent assessment, and it is not certification.
- **Change control:** a decision recorded on #52 supersedes the relevant recommendation here;
  this brief is then retained as decision provenance rather than edited to match the outcome.
