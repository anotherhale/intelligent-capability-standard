# Prior Art: Realization Descriptors, Declarations, Attestations and Provenance

- **Status:** Informative. This document records research findings only. It does **not** define ICS requirements and adopts no external format.
- **Workstream:** WS-04 — Implementation Realization and Declaration Schema (#8)
- **Issue:** #32 — Research: realization descriptors, declarations, attestations, and provenance
- **Author role:** PROMETHEUS (research), with METIS decision framing; ATHENA coordinating.
- **Research date:** 2026-12-06
- **Normative transfer:** None. No finding here becomes an ICS requirement without a separate normative issue, THEMIS review, APOLLO verification and an owner decision.

## How to read this document

WS-04 must separate four things that are routinely conflated in practice: what an implementation **is** (a realization descriptor), what its provider **claims** (a declaration), what an independent party **observed** (evidence and attestation), and how that evidence is **bound** to exact artifacts (provenance). D-006 already fixes the governing principle: a declaration is a claim, not proof.

Each section compares materially different approaches and records what each does well, what it does not cover, and the confidence in the claim:

- **High** — the source's scope and central mechanism are stable and widely documented.
- **Medium** — the source is real and relevant, but a detail (edition, exact term, current status) should be re-verified before it is relied on.
- **Low** — the source is emerging, contested, or the claim is an interpretation.

Dates and editions are recorded where known with confidence; unconfirmed details are marked **(verify)**. APOLLO should confirm every date and edition before #32 is accepted. The document is decision input, not a decision.

---

## 1. Supplier and conformity declaration formats

| Approach | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Supplier's declaration of conformity | ISO/IEC 17050-1; supporting documents in 17050-2 | 2004 | The supplier itself states that a product meets a named specification, signs it, and keeps supporting evidence | Cheap, fast, places accountability on the supplier; widely used in regulated trade | Self-assertion only; no independent check; value depends entirely on the named specification and retained evidence | High |
| EU declaration of conformity | EU Decision 768/2008/EC Annex III (model); product directives | 2008 (model) **(verify)** | Signed statement naming the manufacturer, product, directives/standards applied, and authorised signatory | Legally enforceable; harmonised content; tied to market-surveillance regimes | Legal instrument, not a machine-readable capability contract; jurisdiction-specific | Medium |
| Secure software self-attestation | US CISA Secure Software Development Attestation Form; OMB M-22-18 / M-23-16 | 2024 **(verify)** | Producer attests to a fixed set of secure-development practices per product | Standardised questionnaire; names a responsible executive | Attests process, not product behaviour; binary pass/fail; no capability semantics | Medium |
| Common Criteria security target / package | ISO/IEC 15408 (CC) | 3.1 Rev. 5 (2017) **(verify)** | Structured security target plus evaluation assurance level from an accredited lab | Rigorous, independently evaluated, graded | Expensive; security-scoped; not a general capability declaration | Medium |
| Self-declared conformance in open standards | e.g. OGC compliance, W3C implementation reports | varies | Implementer declares conformance to a named test suite; sometimes publishes results | Lightweight; test-suite-anchored | Depends on test-suite coverage; declaration is not certification | Medium |

**Observation.** Every declaration format above has the same anatomy: an **asserting party**, a **named specification or practice set**, a **scope** (product/version), a **claim**, a **signature or accountable signatory**, and **retained supporting evidence**. ICS can reuse this anatomy without adopting any one format. The recurring failure is a declaration that names a specification but not the exact version and test suite, which makes the claim unfalsifiable.

**Disconfirming evidence.** Formal conformity-assessment practice (ISO/IEC 17000) treats a supplier's declaration as one module of a wider assessment chain, and some regimes accept it only where market surveillance can later test it. A declaration model that assumes nobody will ever check the claim can be worse than no declaration, because it manufactures false assurance.

---

## 2. Attestation and provenance frameworks

| Framework | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| in-toto | CNCF; in-toto specification | v1.0 (2021); v1.1 (2023) **(verify)** | Layout defines steps, functionaries and artifact rules; link metadata records what each step consumed and produced; signed envelopes bind it | End-to-end supply-chain integrity; separates who may perform each step | Modelled on build pipelines; no notion of capability or conformance level | High |
| SLSA provenance | OpenSSF SLSA | v1.0 (April 2023) | Machine-readable statement describing builder, build inputs, source and process; graded levels | Widely adopted; explicit trust levels; designed for attestation | Build-provenance scope only; says nothing about runtime capability behaviour | High |
| DSSE (Dead Simple Signing Envelope) | in-toto / Secure Systems Lab | 2018– **(verify)** | PAE-encoded payload + signatures; signer signs a type-tagged envelope | Simple, avoids canonicalisation pitfalls of JSON signing | Envelope only; no trust or identity semantics | Medium |
| W3C Verifiable Credentials | W3C VC Data Model | 1.1 (2022); 2.0 (2025) **(verify)** | Issuer signs claims about a subject; verifier checks proof and status | Rich identity/claim model; selective disclosure; status mechanisms | Requires issuer trust framework and identifier resolution; heavy for simple attestations | Medium |
| IETF RATS / EAT | RFC 9334 (RATS architecture); RFC 9397 (EAT) | 2023 | Attester produces evidence; verifier appraises it against endorsements and reference values; relying party consumes results | Clean separation of attester, verifier and relying party; designed for remote attestation | Focused on platform/device attestation; needs a reference-value supply chain | High |
| SCITT | IETF SCITT WG (draft) | draft, ongoing **(verify)** | Signed statements registered in a transparency service; receipts prove inclusion | Combines attestation with transparency and non-equivocation | Not final; implementation landscape immature | Low |
| C2PA content provenance | Coalition for Content Provenance and Authenticity | 1.3 (2023); 2.0 (2024) **(verify)** | Signed manifests describing content origin and edits, chained to assets | Concrete provenance for media; verifiable edit history | Media-centric; not a general capability/implementation descriptor | Medium |

**Observation.** These frameworks converge on a three-role split that maps well onto ICS: an **attester** produces evidence, a **verifier** appraises it against reference values, and a **relying party** consumes the result. Keeping those roles distinct is what prevents a producer from being the sole validator (D-007). SLSA and in-toto also demonstrate that a useful attestation names the **exact input artifacts** by digest, not by mutable version label.

**Disconfirming evidence.** Provenance frameworks protect *how an artifact was produced*, not *what it does*. A perfectly attested build of a capability that does not meet its specification is still non-conformant. Treating provenance as a proxy for conformance is a category error ICS must avoid.

---

## 3. Software bill of materials and component identity

| Format | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| SPDX | Linux Foundation; ISO/IEC 5962:2021 | 2.3; 3.0 (2024); ISO 2021 | Structured inventory of packages, licences, relationships; 3.0 adds profiles (including AI) | ISO standard; rich relationships; profile extensibility | Inventory of components, not of capabilities; completeness depends on tooling | High |
| CycloneDX | OWASP; Ecma-424 | 1.5/1.6; Ecma-424 (2023) **(verify)** | BOM with components, services, vulnerabilities; ML/AI extensions | Compact; strong security and ML-BOM extensions; multiple serialisations | Extension semantics vary by producer; not a conformance record | High |
| SWID tags | ISO/IEC 19770-2 | 2015 | XML tag identifying installed software by name, version, tag creator | Installed-asset identity; supports licence management | Identity only; no claims or evidence | High |
| Package URL (purl) | purl specification community | 2017– **(verify)** | `pkg:type/namespace/name@version` canonical component address | Ecosystem-neutral; widely implemented | Addresses packages, not capabilities; no immutability guarantee | Medium |
| CPE | NIST IR 7695; CPE 2.3 | 2009–2011 **(verify)** | Structured product/version/vendor naming for vulnerability correlation | Security-tool ecosystem adoption | Lossy naming; matching is heuristic; deprecated in places | Medium |
| OCI image manifest and digest | OCI Image Specification; OCI 1.1 referrers | 1.1 (2024) | Content-addressed manifests; `sha256` digest; referrers attach signatures/SBOMs | Immutable artifact identity; attachable attestations | Container-scoped; digest alone says nothing about capability | High |

**Observation.** Component-identity formats solve *referencing*: they let an attestation point at an immutable artifact. ICS needs the same property for realizations — a release must be addressable by an immutable identifier so evidence can bind to it. The formats also show the value of **attaching** evidence to an artifact (OCI referrers, SPDX relationships) rather than storing it in a separate, drift-prone registry.

**Disconfirming evidence.** SBOM completeness is a known unsolved problem: NTIA's minimum-elements guidance and CISA's 2023 work exist precisely because SBOMs are frequently incomplete or inconsistent. An ICS declaration that leans on an SBOM inherits that incompleteness. Also, purl and CPE are names, not immutable addresses; a mutable tag can be repointed, which breaks evidence binding.

---

## 4. Model cards, system cards and capability documentation

| Convention | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Model Cards | Mitchell et al., FAT* | 2019 | Structured reporting of intended use, factors, metrics, evaluation data, ethical considerations | Widely adopted; makes evaluation conditions explicit | Prose-heavy; no machine schema; self-reported | High |
| Datasheets for Datasets | Gebru et al.; CACM | 2018 (arXiv); 2021 (CACM) | Structured questions about dataset motivation, composition, collection, use | Improves dataset transparency; auditable questions | Dataset-scoped, not capability-scoped | High |
| FactSheets | Arnold et al., IBM | 2019 | Fact sheet for AI services covering accuracy, robustness, explainability, fairness | Service-oriented; ties claims to evidence | Narrative; adoption limited; no standard schema | High |
| System cards | AI developers (e.g. Meta, OpenAI) | 2023– **(verify)** | Narrative description of a deployed system, evaluations and safeguards | Captures system-level context beyond the model | Vendor-specific structure; not comparable across producers | Medium |
| ISO/IEC 42001 AI management system | ISO/IEC | 2023 | Organisational management-system requirements, with documented information | Auditable organisational controls; certification-ready | Process/organisation scope; does not describe an individual capability | High |
| EU AI Act technical documentation | Regulation (EU) 2024/1689, Annex IV | in force 1 Aug 2024 | Prescribed documentation for high-risk systems | Legally required; comprehensive | Jurisdiction- and risk-class-specific; not a capability contract | High |

**Observation.** These conventions report **evaluation context** — data, metrics, conditions, limitations — which is exactly the material ICS needs to make a declaration falsifiable. Model Cards and Datasheets are strong on *what was measured and under what conditions*, and weak on machine-readability and on binding claims to a specific immutable artifact.

**Disconfirming evidence.** Model Cards are self-reported and their field usage is inconsistent across publishers; a card can be complete in form and misleading in substance. Documentation conventions therefore inform *content*, not *trust*. ICS should treat them as evidence inputs, not as proof of conformance.

---

## 5. Signature, transparency-log and revocation mechanisms

| Mechanism | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| Sigstore (cosign, Fulcio, Rekor) | OpenSSF Sigstore | 2021– | Keyless signing bound to OIDC identity; Fulcio issues short-lived certs; Rekor records entries in a transparency log | Low-friction signing; public verifiability; avoids long-lived keys | Depends on OIDC identity and log availability; privacy considerations | High |
| Certificate Transparency | RFC 6962; RFC 9162 (CT v2) | 2013; 2021 | Append-only Merkle logs; inclusion and consistency proofs | Detects mis-issuance and equivocation; mature | TLS-certificate scoped; needs log operators and monitors | High |
| The Update Framework (TUF) | CNCF; TUF specification | 1.0.x **(verify)** | Role-based metadata, thresholds, expiry, delegated targets | Resilient to key compromise and rollback; strong revocation model | Update-metadata scope; complex to operate | High |
| OCSP / CRL | RFC 6960; RFC 5280 | 1999–2008 | Online or list-based revocation status for certificates | Widely deployed | Revocation-check privacy and availability problems; not claim-level | High |
| Verifiable Credential status lists | W3C Bitstring Status List | 2023–2024 **(verify)** | Bitstring encodes revocation/suspension of many credentials compactly | Scalable, privacy-preserving status | Requires VC ecosystem and issuer discipline | Medium |
| OpenSSF Scorecard | OpenSSF | 2020– | Automated checks scoring repository security posture | Cheap signal for project hygiene | Scores process, not product capability | Medium |

**Observation.** Transparency logs provide something a bare signature cannot: **evidence that a claim existed at a point in time and was not silently replaced**. That matters for ICS because a declaration can be withdrawn or superseded. TUF additionally shows how to design revocation and expiry so that a compromised key cannot unilaterally rewrite history.

**Disconfirming evidence.** A valid signature proves *who signed* and *that the bytes are unchanged*; it does not prove the signer was truthful or authorised for that scope. Key compromise, mis-issued identity and signed-but-false claims are all real. Signature verification must therefore be paired with an identity/authority model, which ICS does not yet have (OD-03, #61).

---

## 6. Agent, tool and skill manifest conventions

| Convention | Origin / source | Date | Mechanism | Strength | Gap for ICS | Confidence |
|---|---|---|---|---|---|---|
| OpenAPI operations | OpenAPI Initiative | 3.1.0 (2021); 3.1.1 (2024) | Machine-readable HTTP interface with operations, parameters, schemas | Ubiquitous; tooling-rich; JSON Schema alignment | Describes interfaces, not capability semantics or outcomes | High |
| MCP tool definitions | Model Context Protocol (Anthropic) | spec revisions 2024-11-05 onward **(verify)** | Server advertises tools with name, description and JSON Schema `inputSchema` | Simple, model-agnostic tool discovery | Protocol-scoped; no evidence or conformance model | Medium |
| A2A Agent Card | Agent2Agent protocol (Google) | 2025 **(verify)** | JSON card advertising agent identity, skills, endpoint and capabilities | Cross-vendor agent discovery | Emerging; card is self-asserted; skill vocabulary is local | Low |
| JSON Schema function/tool calling | OpenAI and other model providers | 2023– | JSON Schema describing callable functions | Broad model support | Provider-specific envelopes; no semantic contract | Medium |
| Package/plugin manifests | npm `package.json`; VS Code extension manifest; OCI artifact config | varies | Declarative metadata: name, version, entrypoint, dependencies, permissions | Familiar; tooling support | Packaging-scoped; no capability or evidence semantics | High |

**Observation.** Agent and tool manifests are **descriptors**: they say what an implementation exposes and how to call it. They are the closest existing analogue to an ICS realization descriptor. They are uniformly weak on *evidence*: none binds a claim to independent observation, and most are self-asserted at install time.

**Disconfirming evidence.** Agent ecosystems change fast, and several of these conventions are pre-standard. Adopting any of them as an ICS serialization would import churn and vendor coupling, which D-003 forbids. ICS should borrow the *shape* (declarative descriptor + schema) without depending on a specific protocol.

---

## 7. Cross-cutting failure modes

1. **Declaration treated as proof.** The most common error. A signed declaration is still a claim; only independent evidence supports conformance (D-006, D-007).
2. **Scope drift.** A declaration names a product but not the exact version, artifact digest or test suite, so it cannot be falsified or re-checked.
3. **Mutable references.** Tags and version labels can be repointed, breaking evidence binding; immutable digests are required.
4. **Self-attestation without accountability.** A declaration with no named accountable party and no retained evidence is unfalsifiable.
5. **Signature ≠ truth.** Valid signatures over false or unauthorised claims are possible; identity and authority must be modelled separately.
6. **Provenance/conformance conflation.** Build provenance says how an artifact was made, not whether it meets its specification.
7. **SBOM incompleteness.** Inventories are routinely partial; evidence that depends on them inherits the gap.
8. **Revocation gaps.** Without expiry and status mechanisms, withdrawn or superseded declarations remain verifiable indefinitely.
9. **Non-transfer.** External attestations (EU DoC, CISA form, CC certificate) do not become ICS conformance by citation.

---

## 8. Implications for WS-04 (#33–#38)

- **#33 normative realization and release model:** realizations need immutable, digest-addressable release identity separate from capability identity (D-004), borrowing the OCI/SPDX referencing pattern.
- **#34 declaration structure:** reuse the asserting-party / specification / scope / claim / signature / evidence anatomy, and require the exact specification version and test suite to be named.
- **#35 evidence reference and provenance binding:** bind evidence to artifact digests and procedure versions; support attachment (OCI-referrers-like) rather than a separate drift-prone store; consider transparency-log inclusion for non-equivocation.
- **#36 verification status and trust boundary:** adopt the attester/verifier/relying-party separation from RATS; make "self-declared", "independently verified" and "expired/revoked" explicit and distinct.
- **#37 harness/runtime independence:** keep the descriptor schema technology-neutral; do not adopt MCP, A2A, OpenAPI or any vendor envelope as normative.
- **#38 examples:** illustrate at least one self-declaration, one independently verified attestation, and one superseded/revoked declaration.

---

## 9. Owner questions

- **Q1.** Should an ICS declaration be a standalone document, an attestation attached to a release artifact, or both?
- **Q2.** Must a declaration name an accountable legal or organisational party, or is a role sufficient?
- **Q3.** Is transparency-log inclusion required, recommended or out of scope for ICS v0.1?
- **Q4.** Should ICS define its own status vocabulary (self-declared / verified / expired / revoked), or align to an external one (e.g. VC status lists)?
- **Q5.** Which provenance formats, if any, merit a mapping experiment before normative drafting?
- **Q6.** How should a declaration reference a test suite so the claim remains reproducible after the suite changes?

---

## 10. Source register

| ID | Source | Date / edition | Confidence | Verification note |
|---|---|---|---|---|
| S1 | ISO/IEC 17050-1 supplier's declaration of conformity | 2004 | High | Edition |
| S2 | ISO/IEC 17000 conformity assessment vocabulary | 2020 | High | Edition |
| S3 | EU Decision 768/2008/EC Annex III (DoC model) | 2008 | Medium | Annex **(verify)** |
| S4 | CISA Secure Software Development Attestation Form; OMB M-22-18 / M-23-16 | 2022–2024 | Medium | Dates **(verify)** |
| S5 | ISO/IEC 15408 (Common Criteria) | 3.1 Rev. 5 (2017) | Medium | Revision **(verify)** |
| S6 | in-toto specification | v1.0 (2021); v1.1 (2023) | Medium | Versions **(verify)** |
| S7 | OpenSSF SLSA provenance | v1.0 (2023) | High | — |
| S8 | DSSE signing envelope | 2018– | Medium | Date **(verify)** |
| S9 | W3C Verifiable Credentials Data Model | 1.1 (2022); 2.0 (2025) | Medium | 2.0 status **(verify)** |
| S10 | IETF RFC 9334 RATS architecture | 2023 | High | — |
| S11 | IETF RFC 9397 EAT | 2023 | High | — |
| S12 | IETF SCITT drafts | ongoing | Low | Status **(verify)** |
| S13 | C2PA technical specification | 1.3 (2023); 2.0 (2024) | Medium | Versions **(verify)** |
| S14 | SPDX; ISO/IEC 5962:2021 | 2.3; 3.0 (2024) | High | — |
| S15 | CycloneDX; Ecma-424 | 1.5/1.6; 2023 | Medium | Ecma edition **(verify)** |
| S16 | ISO/IEC 19770-2 SWID tags | 2015 | High | Edition |
| S17 | Package URL (purl) specification | 2017– | Medium | Version **(verify)** |
| S18 | NIST IR 7695 CPE 2.3 | 2009–2011 | Medium | Date **(verify)** |
| S19 | OCI Image Specification 1.1 (referrers) | 2024 | High | — |
| S20 | Mitchell et al., Model Cards for Model Reporting | 2019 | High | — |
| S21 | Gebru et al., Datasheets for Datasets | 2018; CACM 2021 | High | — |
| S22 | Arnold et al., FactSheets | 2019 | High | — |
| S23 | ISO/IEC 42001 AI management system | 2023 | High | Edition |
| S24 | Regulation (EU) 2024/1689 (AI Act), Annex IV | in force 2024 | High | — |
| S25 | Sigstore (cosign, Fulcio, Rekor) | 2021– | High | — |
| S26 | IETF RFC 6962 / RFC 9162 Certificate Transparency | 2013; 2021 | High | — |
| S27 | The Update Framework (TUF) specification | 1.0.x | High | Patch version **(verify)** |
| S28 | IETF RFC 6960 OCSP; RFC 5280 PKIX | 1999–2008 | High | — |
| S29 | W3C Bitstring Status List | 2023–2024 | Medium | Status **(verify)** |
| S30 | OpenAPI Specification | 3.1.0 (2021); 3.1.1 (2024) | High | — |
| S31 | Model Context Protocol specification | 2024-11-05 onward | Medium | Revisions **(verify)** |
| S32 | A2A Agent Card specification | 2025 | Low | Status **(verify)** |
| S33 | NIST AI RMF 1.0; Generative AI Profile (AI 600-1) | 2023; 2024 | High | — |
| S34 | NTIA SBOM minimum elements; CISA SBOM work | 2021; 2023 | Medium | Dates **(verify)** |
| S35 | OpenSSF Scorecard | 2020– | Medium | Version **(verify)** |

**Verification gap (honest disclosure).** Entries marked **(verify)** were not independently re-fetched from primary sources in this run. They reflect stable, widely known publication facts but must be confirmed by APOLLO before #32 is accepted. No claim here should be treated as a verified citation until that check is recorded.

## 11. Non-transfer statement

Nothing in this document is normative. No external declaration, attestation, BOM, signature or manifest format is adopted, and no external practice becomes an ICS requirement by appearing here. Any normative use requires a separate issue, THEMIS review, APOLLO verification and an owner decision, consistent with `AGENTS.md` and the change-control section of #32. A declaration, a valid signature or a passing build attestation is not proof of conformance or certification.
