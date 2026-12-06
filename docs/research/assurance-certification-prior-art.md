# Prior Art: Conformance Assessment, Assurance Levels and Certification Schemes

- **Status:** Informative. This document records research findings only. It does **not** define ICS requirements and adopts no external scheme or assurance level.
- **Workstream:** WS-06 — Assurance and Conformance Model (#10)
- **Issue:** #46 — Research: conformance assessment, assurance levels, and certification schemes
- **Author role:** PROMETHEUS (research), with METIS decision framing; ATHENA coordinating.
- **Research date:** 2026-12-06
- **Normative transfer:** None. No finding here becomes an ICS requirement without a separate normative issue, THEMIS review, APOLLO verification and an owner decision.

## How to read this document

Each section compares materially different models or approaches and records what each does well, what it does not cover, and the confidence in the claim. Confidence is qualified as:

- **High** — the source's scope and central mechanism are stable and widely documented.
- **Medium** — the source is real and relevant, but a detail (edition, exact term, current status) should be re-verified before it is relied on.
- **Low** — the source is emerging, contested, or the claim is an interpretation.

Publication dates and edition numbers were recorded from the sources' own documents where known with confidence. Where a date or edition could not be confirmed in this run it is marked **(verify)**. APOLLO should confirm every date and edition before #46 is accepted.

The document is decision input, not a decision. It ends with open questions for the owner and with the implications each finding has for WS-06 work items #47–#54. It does not choose an assurance level model, a certification scheme or an assessor qualification rule.

---

## 1. The conformity-assessment chain: testing, inspection, certification, accreditation

ICS already separated declaration, conformance, assurance and certification in ADR-0003. The question this section informs is how established conformity-assessment practice keeps those claims distinct.

| Activity | Source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Testing | ISO/IEC 17025 (laboratory competence) | 2017 | A laboratory determines one or more characteristics of an object against a procedure | Binds a result to a procedure and a competent body | Tests one sample/version; says nothing about ongoing conformity | High |
| Inspection | ISO/IEC 17020 | 2012 | Examination of a product, process, service or installation against requirements, with professional judgement | Handles non-measurable requirements; allows judgement | Judgement is not reproducible the way a test is | High |
| Certification of products/processes/services | ISO/IEC 17065 | 2012 | A third-party body attests that a product/process/service conforms to specified requirements | Independent attestation with a defined scheme and surveillance | Requires an operating scheme, competent body and impartiality controls | High |
| Certification of management systems | ISO/IEC 17021-1 | 2015 | A third-party body audits an organization's management system against a standard | Auditable at organizational scale; supports surveillance and recertification | Audits a system, not a specific product outcome; can pass a system that still fails outcomes | High |
| Accreditation of conformity-assessment bodies | ISO/IEC 17011 | 2017 | An authoritative body evaluates the competence and impartiality of conformity-assessment bodies | Creates a chain of trust without certifying the product directly | Requires a national/regional accreditation infrastructure ICS does not have | High |
| Supplier's declaration of conformity | ISO/IEC 17050-1/-2 | 2004 (current status **(verify)**) | The supplier itself declares conformity and holds supporting evidence | Low cost; appropriate for low-risk claims | Self-assertion; the trust burden moves to the reader | Medium |
| Conformity-assessment vocabulary | ISO/IEC 17000 | 2020 | Defines testing, inspection, certification, accreditation and related terms | Common, precise vocabulary across the chain | Vocabulary only; no assurance levels or scheme governance | High |

**Observation.** The chain is deliberately layered: a test produces a result, a certification body attests conformity based on that evidence, and an accreditation body attests the certification body's competence. Each link is a different claim with a different owner. This mirrors ADR-0003's separation and confirms that "passing tests" and "certified" are not the same claim at different confidence — they are different claims.

**Disconfirming evidence.** The layered model assumes a functioning accreditation infrastructure. ICS has no accreditation body and states it confers no certification today. Copying the vocabulary without the institutions would create the appearance of a trust chain that does not exist. The vocabulary is safe to adopt; the institutional claims are not.

---

## 2. Certification scheme design: management system, product and personnel

Even within third-party certification, the object of certification changes the evidence and the surveillance model.

| Scheme type | Source | Date | Object certified | Evidence | Surveillance model | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|---|
| Management-system certification | ISO/IEC 17021-1; ISO/IEC 42001 | 2015; 2023 | The organization's system | Audit of processes, records, interviews | Periodic surveillance audits; 3-year cycle typical | Certifies a system, not a capability's behaviour | High |
| Product certification | ISO/IEC 17065; ISO/IEC 17067 | 2012; 2013 | A product, process or service | Type testing, inspection, factory assessment | Surveillance of production; scheme-defined | A "capability" is a contract, not a physical product; the product model does not map cleanly | High |
| Personnel certification | ISO/IEC 17024 | 2012 **(verify current)** | An individual's competence | Examination, experience review | Recertification by continuing competence | Relevant to assessor qualification, not to capability conformance | Medium |
| Scheme fundamentals | ISO/IEC 17067 | 2013 | Design of product-certification schemes (types 1–6) | Scheme type determines testing/inspection/surveillance mix | Scheme-defined | Offers a menu of scheme shapes; ICS would still have to choose one | High |
| Programmable/algorithmic conformity | Emerging practice (e.g. model/system cards, continuous monitoring) | 2019–present | A deployed model or system over time | Metrics, monitoring, attestations | Continuous | Not standardized; evidence integrity and independence are open problems | Low |

**Observation.** ISO/IEC 17067 is the most directly reusable input for #52: it shows that "certification" is not one thing but a family of scheme types, each with a different evidence and surveillance mix. A decision on whether ICS should have a certification scheme is therefore partly a decision on *which* scheme type, not merely yes/no.

**Disconfirming evidence.** The scheme types are designed for manufactured products with stable identity and a production process. A capability specification is a semantic contract that may be realized by many independently versioned implementations. Continuous, multi-realization conformance may not fit the type-1–6 taxonomy, which weakens the case for importing it wholesale.

---

## 3. Graded assurance levels: EALs, safety integrity levels and their justification

Several domains grade assurance into ordered levels. The question for #54 is whether such grading is justified for ICS and how it would be anchored.

| Model | Source | Date | How levels are set | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Evaluation Assurance Levels (EAL1–EAL7) | ISO/IEC 15408 (Common Criteria) | CC 3.1 R5, 2017 **(verify)** | Increasing rigour of design evidence and independent analysis | Precisely defined evidence packages per level | Heavy, product/software-evaluation oriented; levels describe evaluation depth, not capability quality | High |
| Safety Integrity Levels (SIL 1–4) | IEC 61508 | 2010 **(verify)** | Risk-based target failure measures per function | Ties rigour to quantified risk | Requires a hazard/risk model ICS does not have for general capabilities | High |
| Automotive Safety Integrity Levels (ASIL A–D) | ISO 26262 | 2018 **(verify)** | Risk-based from severity, exposure, controllability | Domain-proven; explicit risk inputs | Domain-specific; not transferable to arbitrary capabilities | High |
| Software Assurance Levels (DAL A–E) | DO-178C | 2011 | Failure-condition category drives objectives | Clear objective sets per level | Airborne domain; assumes a system safety assessment | High |
| Assurance cases instead of levels | ISO/IEC 15026-2; GSN; SACM | 2013; 2011; 2019 **(verify)** | A structured argument that a claim is satisfied by evidence | Handles novel systems where fixed levels do not fit | No comparability across cases; argument quality is hard to assess | Medium |

**Observation.** Fixed assurance levels work where a risk model exists to anchor them (SIL/ASIL/DAL) or where the evaluation depth itself is the product (EAL). ICS today has neither a hazard model for arbitrary capabilities nor an evaluation programme. A level scale adopted without such an anchor would be a label with no reproducible meaning — exactly the failure ADR-0003 warns against.

**Disconfirming evidence.** Assurance cases are the usual alternative when fixed levels do not fit, but the literature on assurance-case quality is largely about *how* to argue, not *whether* the argument is true. An assurance case can be internally coherent and still wrong, so it is weaker evidence than a level tied to a measurable risk.

---

## 4. Structured assurance cases and evidence-based assurance

Where levels do not fit, structured argumentation is the dominant pattern. This bears on #49 (evidence quality and provenance).

| Model | Source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Goal Structuring Notation (GSN) | Assurance Case Working Group / University of York | 2011 (community standard) | Goals decomposed into sub-goals, strategies and solutions (evidence) | Readable, widely taught; makes the argument explicit | Notation, not a quality or truth guarantee | Medium |
| Structured Assurance Case Metamodel (SACM) | OMG | 2.2 (2019) **(verify)** | Machine-readable metamodel for claims, arguments and evidence | Enables tooling and interchange | A model, not an assessment method | Medium |
| Systems and software assurance | ISO/IEC 15026-1/-2 | 2019; 2013 **(verify)** | Assurance case concepts and a minimum structure | Standardizes the claim/argument/evidence structure | Does not define sufficiency of evidence | Medium |
| Evidence-based assurance (security) | NIST SP 800-53A; NIST RMF SP 800-37 | 2014 (rev 4) **(verify)**; rev 2, 2018 | Assess controls against defined assessment procedures | Binds each control to an assessment method | Control-catalogue specific; ICS has no control catalogue | High |
| Trustworthiness case | ISO/IEC TR 24028 | 2020 | Overview of AI trustworthiness concerns and approaches | Names the concerns (robustness, transparency, etc.) | Informative technical report; not an assessment method | Medium |

**Observation.** The common structure across these models is *claim → argument → evidence*, with evidence bound to a specific artifact, procedure and environment. That structure is compatible with ADR-0003's requirement to bind evidence to exact versions and conditions, and it is the most reusable idea for #49 and #50 regardless of whether ICS ever adopts levels.

**Disconfirming evidence.** Structured arguments can be gamed: an assessor can construct a plausible goal tree around weak evidence. Independence of the assessor (section 5) matters more than the notation chosen, which suggests ICS should not treat a standard argument format as a substitute for independent assessment.

---

## 5. Independence, impartiality and the separation of assessor from assessee

The directive's own review model (THEMIS read-only and independent of implementers) is an instance of a general principle in conformity assessment.

| Control | Source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Impartiality requirements for certifiers | ISO/IEC 17021-1; ISO/IEC 17065 | 2015; 2012 | Structural separation, conflict-of-interest analysis, no consultancy to clients | Prevents the assessor from auditing its own work | Requires an operating body; ICS has none | High |
| Accreditation oversight | ISO/IEC 17011 | 2017 | External evaluation of the certifier | Adds a second independent layer | Needs accreditation infrastructure | High |
| Separation of duties in assurance cases | ISO/IEC 15026; safety practice | 2013; ongoing | Independent review of the argument and evidence | Detect weak or circular arguments | "Independent" is often self-declared | Medium |
| Peer review / adversarial review | Scientific and standards practice | ongoing | Independent experts attempt to refute claims | Catches overstatement | No formal assurance level; ad hoc | Medium |

**Observation.** Every serious model puts independence in the *governance* of the assessor, not only in the assessment step. A same-harness reviewer that also wrote the artifact is not independent in this sense. ICS's own THEMIS/APOLLO gates are honest about this limitation, which is the correct posture until an independent assessor exists.

**Disconfirming evidence.** Full structural independence is expensive and, for a pre-institutional standard, impossible. The realistic path is to *declare* the independence level of each claim (self, same-harness, separate team, accredited third party) rather than to imply independence that is not there. That points toward an independence *vocabulary* (#50) rather than an independence *requirement* ICS cannot yet satisfy.

---

## 6. Self-declaration, test-only claims and certification failure modes

The directive warns that a declaration is not proof and passing tests are not certification. The literature supports this with concrete failure patterns.

| Failure mode | Where observed | Mechanism | Consequence | Confidence |
|---|---|---|---|---|
| Test-only conformance | Software and AI assurance literature | A suite passes on the tested inputs but does not cover the contract | False confidence; untested behaviour is unconstrained | High |
| Self-certification without evidence retention | Supplier-declaration practice (ISO/IEC 17050) | Supplier declares without keeping or publishing evidence | Claim cannot be independently checked | High |
| "Certification theatre" | AI governance commentary | A certificate exists but its scope is narrow or its assessor is not independent | Readers over-trust a weak claim | Medium |
| Scope drift after certification | Product certification practice | Certified version changes; certificate still cited | Certificate no longer describes the artifact | High |
| Auditing the system, not the outcome | Management-system certification | Process looks compliant while outputs fail | System passes, capability still non-conformant | Medium |
| Mutable specifications | Any scheme without immutable versioning | Spec changes under a fixed claim | Conformance claim becomes meaningless | High |

**Observation.** The failure modes are mostly *binding* failures: the claim is not tied to an exact specification, implementation, test suite and environment, or the claim outlives the artifact. This is exactly what ADR-0003 and AGENTS.md item 11 require ICS to prevent. It suggests ICS's first assurance deliverable should be binding and provenance (#49), before any level or scheme.

**Disconfirming evidence.** Binding alone does not make a claim true; it only makes it checkable. A perfectly bound claim can still rest on a weak test suite. Binding is necessary but not sufficient, so #49 and #51 (test-specification semantics) are jointly load-bearing.

---

## 7. AI-specific assurance frameworks

ICS classifies AI and non-AI capabilities. The AI-specific frameworks are informative for how AI assurance is currently structured, but they are not automatically applicable to non-AI capabilities.

| Framework | Source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| NIST AI Risk Management Framework | NIST AI 100-1 | 1.0, January 2023 | Govern, Map, Measure, Manage functions | Widely referenced; risk-oriented | Voluntary framework, not a conformance scheme; US-context | High |
| NIST Generative AI Profile | NIST AI 600-1 | July 2024 | Cross-sectoral profile of risks and suggested actions | Concrete GenAI risks | Profile, not requirements | High |
| ISO/IEC 42001 | ISO/IEC | 2023 | Certifiable AI management system | Provides a certifiable object | Management system, not capability conformance | High |
| ISO/IEC 23894 | ISO/IEC | 2023 | AI risk-management guidance | Integrates with ISO management systems | Guidance, not assessment | High |
| EU AI Act | Regulation (EU) 2024/1689 | in force 1 August 2024 | Risk-tiered legal obligations and conformity assessment | Legally binding in the EU | Jurisdictional and legal; cannot be imported as a technology-neutral ICS rule | High |
| Algorithmic auditing practice | Emerging literature and practice | 2020s | Independent audit of model/system behaviour | Empirical, independent | Not standardized; reproducibility varies | Low |

**Observation.** The AI frameworks cluster around *risk management* and *management systems*, not around capability conformance. The EU AI Act is law, not a voluntary standard, and its risk tiers are jurisdictional. Importing its tiers as ICS values would make ICS legally situated and unstable — the same conclusion the taxonomy research reached for risk classifications.

**Disconfirming evidence.** AI assurance practice is moving fast and some mechanisms (continuous monitoring, model/system cards) may become the de facto evidence format. ICS should not freeze an assurance model that ignores them, but it also should not encode a moving target as a normative requirement today.

---

## 8. Implications for WS-06 (informative)

These are research implications, not decisions. They indicate what #47–#54 will need to settle.

1. **Adopt the vocabulary, not the institutions.** ISO/IEC 17000's separation of testing, inspection, certification and accreditation is safe and useful. Claiming any of those institutional roles requires governance ICS does not have.
2. **Binding and provenance precede levels and schemes.** The dominant failure mode is an unbound or outlived claim. #49 (evidence quality/provenance) and #51 (test-specification semantics) are prerequisites for any level or scheme decision.
3. **Graded levels need an anchor.** EAL/SIL/ASIL/DAL each rest on an evaluation programme or a risk model. Absent both, an ICS level scale would be a label without reproducible meaning. #54 should treat "no levels yet" as a defensible option.
4. **Independence is a declared property, not a binary.** The realistic output is a vocabulary for independence (self / same-harness / separate team / accredited third party) recorded per claim (#50), not a requirement ICS cannot meet.
5. **Certification is a scheme family, not a yes/no.** ISO/IEC 17067 shows multiple scheme types. #52 should frame the owner decision as "whether, and if so which scheme type", with impartiality and liability consequences stated.
6. **A declaration is never proof.** Self-declaration and test-only claims should be representable as *weak* claims with explicit scope, not as equivalent to independent certification.
7. **AI frameworks inform, they do not govern.** NIST AI RMF, ISO/IEC 42001 and the EU AI Act are inputs for AI-specific concerns; none becomes an ICS requirement without a normative issue and owner decision.

---

## 9. Open questions for the owner

These questions are recorded so the decision briefs for #47–#54 can be built on them. None is answered here.

- **Q1.** Should ICS define assurance *levels* at all, or only a vocabulary for declaring the independence and scope of a claim? If levels, what risk or evaluation anchor justifies them?
- **Q2.** Should ICS ever operate or recognize a certification scheme, and if so which ISO/IEC 17067 scheme type? Who would be the scheme owner?
- **Q3.** How should ICS represent the independence of an assessment (self, same-harness, separate team, accredited third party) so that readers cannot mistake a weak claim for a strong one?
- **Q4.** What minimum binding must every conformance claim carry (specification version, implementation version, test-suite version, environment, date) before ICS will publish it?
- **Q5.** How long must evidence be retained, and what happens to a claim when its evidence expires or its artifact changes?
- **Q6.** Should ICS accept supplier declarations of conformity, and under what scope limits, given that ADR-0003 says self-declaration is not certification?
- **Q7.** Should AI-specific frameworks (NIST AI RMF, ISO/IEC 42001, EU AI Act) be referenced as informative mappings only, or should any AI-specific assurance requirement enter ICS normatively?

---

## 10. Source register

| ID | Source | Date / edition | Confidence | Verification note |
|---|---|---|---|---|
| S1 | ISO/IEC 17000 — conformity assessment vocabulary | 2020 | High | Edition |
| S2 | ISO/IEC 17025 — testing and calibration laboratory competence | 2017 | High | Edition |
| S3 | ISO/IEC 17020 — inspection body requirements | 2012 | High | Edition |
| S4 | ISO/IEC 17065 — product/process/service certification bodies | 2012 | High | Edition |
| S5 | ISO/IEC 17021-1 — management-system certification bodies | 2015 | High | Edition |
| S6 | ISO/IEC 17011 — accreditation bodies | 2017 | High | Edition |
| S7 | ISO/IEC 17050-1/-2 — supplier's declaration of conformity | 2004 | Medium | Current status **(verify)** |
| S8 | ISO/IEC 17024 — personnel certification bodies | 2012 | Medium | Edition/status **(verify)** |
| S9 | ISO/IEC 17067 — fundamentals of product certification schemes | 2013 | High | Edition |
| S10 | ISO/IEC 15408 (Common Criteria) | CC 3.1 R5, 2017 | Medium | Revision **(verify)** |
| S11 | IEC 61508 — functional safety | 2010 | Medium | Edition **(verify)** |
| S12 | ISO 26262 — automotive functional safety | 2018 | Medium | Edition **(verify)** |
| S13 | RTCA DO-178C — airborne software | 2011 | High | Edition |
| S14 | ISO/IEC 15026-1 — assurance concepts | 2019 | Medium | Edition **(verify)** |
| S15 | ISO/IEC 15026-2 — assurance case structure | 2013 | Medium | Edition **(verify)** |
| S16 | GSN Community Standard | 2011 | Medium | Version **(verify)** |
| S17 | OMG Structured Assurance Case Metamodel (SACM) | 2.2, 2019 | Medium | Version **(verify)** |
| S18 | NIST SP 800-53A — security control assessment | rev 4, 2014 | Medium | Revision **(verify)** |
| S19 | NIST RMF SP 800-37 | rev 2, 2018 | High | — |
| S20 | NIST AI RMF (AI 100-1) | 1.0, January 2023 | High | — |
| S21 | NIST Generative AI Profile (AI 600-1) | July 2024 | High | — |
| S22 | ISO/IEC 42001 — AI management system | 2023 | High | Edition |
| S23 | ISO/IEC 23894 — AI risk management | 2023 | High | Edition |
| S24 | ISO/IEC TR 24028 — AI trustworthiness overview | 2020 | Medium | Edition **(verify)** |
| S25 | EU AI Act, Regulation (EU) 2024/1689 | in force 1 August 2024 | High | — |
| S26 | Regulation (EC) No 765/2008 — accreditation and market surveillance | 2008 | High | — |
| S27 | Decision No 768/2008/EC — conformity-assessment modules | 2008 | High | — |
| S28 | UL 4600 — autonomous product safety | 2020 | Medium | Edition **(verify)** |

**Verification gap (honest disclosure).** Dates and editions marked **(verify)** were not independently re-fetched from primary sources in this run. They reflect stable, widely known publication facts but must be confirmed by APOLLO before #46 is accepted. No claim here should be treated as a verified citation until that check is recorded.

## 11. Non-transfer statement

Nothing in this document is normative. No external model is adopted, and no external practice becomes an ICS requirement by appearing here. Any normative use requires a separate issue, THEMIS review, APOLLO verification and an owner decision, consistent with `AGENTS.md` and the change-control section of #46.
