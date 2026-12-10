# Capability Identity, Uniqueness and Version Identity

- **Status:** Proposed normative. Every requirement in this document is `proposed`. Nothing
  here is accepted normative text until the review gates, owner ratification of the
  requirement-identifier convention (#17, ADR-0007) and the remaining open decisions in
  Section 7 exist.
- **Workstream:** WS-01 — Capability Ontology and Identity (#5)
- **Issue:** #13 — Define capability identity, uniqueness, namespacing, and version identity
- **Author role:** HEPHAESTUS (drafting) with METIS (decomposition); ATHENA coordinating.
- **Decision basis:** D-013 (identifier strategy direction) and D-015 (capability identity
  semantics, approving OD-02 Q1-B, Q2-C, Q3-D and Q4-A). This document drafts within those
  decisions; it does not extend them.
- **Prerequisite:** [Capability Definition, Boundary and Granularity](capability-definition.md)
  (#12). Identity presupposes the boundary rules that decide *what* is being identified.
- **Informative examples:** [Identity Examples](examples/identity.md) (#13).

## 1. Scope and reading conventions

This document defines how a capability is identified, how capability identity is kept distinct
from version, implementation, release, offering and deployment identity, and how aliases and
resolution behave. It does **not** define capability lifecycle transitions (#14), general
relationship semantics beyond the three identity-coupled relationships in Section 2.6
(#15), taxonomy (WS-02), specification content (WS-03), realization or declaration structure
(WS-04), profile or composition mechanics (WS-05), assurance (WS-06), or any registry,
resolver, catalog or validator implementation.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in
RFC 2119. Normative requirements appear only in Section 2. Sections 3–8 are informative: they
explain, illustrate and record open decisions.

Three layers of identity are used throughout, and the distinction is the point of this
document:

| Layer | Identifies | Defined by |
|---|---|---|
| Capability identity | The enduring ability and contract, across renames and revisions | This document |
| Capability version identity | One immutable published revision of that capability | This document (structure); #14 (lifecycle) |
| Realization, implementation, release, offering, deployment identity | A particular way the capability is provided or delivered | WS-04 (#33, #16) |

Only the first two layers are in scope here. The third is named so that the boundary can be
tested, not so that its identifiers can be defined.

## 2. Normative requirements

Each requirement states one obligation, names its actor and condition, and records a
verification strategy. All are `proposed`. Identifiers use the `ICS-<AREA>-<NNN>` form proposed
in #17 with `ONT` as the WS-01 area code; the scheme is not yet owner-ratified, so identifiers
here are provisional and may be renumbered.

### 2.1 Identity and uniqueness

#### ICS-ONT-013 — Persistent identity

- **Level:** MUST
- **Statement:** A capability MUST retain one canonical identifier for its entire lifetime, unchanged by rename, description change, classification change, status change, deprecation or change of provider.
- **Actor:** capability author and ICS namespace authority
- **Condition:** whenever any attribute of a capability other than its identity changes
- **Rationale:** If identity moved with the name, every reference, evidence record and declaration would break on a rename. (informative)
- **Verification:** compare the canonical identifier recorded before and after each rename or status change; a changed canonical identifier is a blocking defect.
- **Trace:** #13; D-013, D-015 (Q1-B)
- **Status:** proposed

#### ICS-ONT-014 — Global unambiguity

- **Level:** MUST
- **Statement:** Each canonical capability identifier MUST denote exactly one capability, and each capability MUST have exactly one canonical identifier.
- **Actor:** ICS namespace authority and capability author
- **Condition:** at allocation and for the lifetime of the identifier
- **Rationale:** A one-to-one mapping is what makes an identifier usable as a reference key; many-to-one or one-to-many mappings make resolution ambiguous. (informative)
- **Verification:** the allocation record rejects a duplicate canonical identifier; a capability carrying two canonical identifiers is a blocking defect resolved by ICS-ONT-035.
- **Trace:** #13; D-015 (Q1-B)
- **Status:** proposed

#### ICS-ONT-015 — Identifier non-reuse

- **Level:** MUST NOT
- **Statement:** A canonical capability identifier MUST NOT be reassigned to a different capability, including after the original capability is deprecated or retired.
- **Actor:** ICS namespace authority
- **Condition:** at every allocation
- **Rationale:** Reuse silently rewrites history: an old reference would resolve to a different capability than the one it was written for. (informative)
- **Verification:** the allocation record marks retired identifiers permanently unavailable; a reused identifier is a blocking defect.
- **Trace:** #13; D-013
- **Status:** proposed

#### ICS-ONT-016 — Opaque canonical identifier

- **Level:** MUST
- **Statement:** A canonical capability identifier MUST be opaque: it MUST NOT encode the capability name, a version, a vendor, a provider, a classification or any other mutable attribute in a way that consumers are entitled to parse.
- **Actor:** capability author and ICS namespace authority
- **Condition:** whenever a canonical identifier is allocated
- **Rationale:** Readable identifiers invite inference; inference breaks the moment the inferred attribute changes. Human readability is provided by aliases and display names instead. (informative)
- **Verification:** review confirms no normative text instructs a consumer to derive meaning from the identifier token; a documented parse dependency is a blocking defect.
- **Trace:** #13; D-015 (Q1-B)
- **Status:** proposed

#### ICS-ONT-017 — Generated allocation

- **Level:** MUST
- **Statement:** A canonical capability identifier MUST be produced by a generation process under the control of the ICS namespace authority and MUST NOT be authored by hand.
- **Actor:** ICS namespace authority
- **Condition:** at allocation
- **Rationale:** Hand-authored identifiers collide and leak semantics; generation makes uniqueness checkable. (informative)
- **Verification:** the allocation record records the generating process and a uniqueness check for each identifier.
- **Trace:** #13; D-015 (Q1-B)
- **Status:** proposed

#### ICS-ONT-018 — Canonical identifier form

- **Level:** MUST
- **Statement:** A canonical capability identifier MUST be an absolute HTTPS URI whose authority is the ICS-controlled identifier base (provisional: `https://id.intelligentcapability.org`) and whose path contains a capability segment that carries the opaque capability token.
- **Actor:** ICS namespace authority
- **Condition:** whenever a canonical identifier is published
- **Rationale:** An HTTPS URI is linkable, dereferenceable and independent of any registry API; the provisional base is D-013's selected direction. (informative)
- **Verification:** each published identifier parses as an absolute `https` URI under the identifier base named in the statement and carries exactly one capability segment; the concrete token grammar and path form are checked against the decision recorded under Section 7.1.
- **Trace:** #13; D-013
- **Status:** proposed

#### ICS-ONT-019 — Technology-neutral identity

- **Level:** MUST NOT
- **Statement:** Capability identity MUST NOT depend on, or be derived from, a runtime, harness, vendor, model provider, programming language, implementation technology or deployment environment.
- **Actor:** capability author and ICS namespace authority
- **Condition:** in any normative identity rule and in every allocated identifier
- **Rationale:** Identity that encodes technology cannot outlive the technology, which defeats the purpose of a persistent identifier. (informative)
- **Verification:** lexical and review check of identity rules and published identifiers for technology names or derivations; a named technology is permitted only in an informative example.
- **Trace:** #13; D-003, D-015
- **Status:** proposed

### 2.2 Capability identity versus version identity

#### ICS-ONT-020 — Capability and version identity are distinct

- **Level:** MUST
- **Statement:** A capability version identifier MUST be distinct from the canonical capability identifier, and neither identifier MUST be substituted for the other.
- **Actor:** capability author and ICS namespace authority
- **Condition:** whenever a capability version is identified
- **Rationale:** A capability outlives its versions; conflating the two makes every revision look like a new capability. (informative)
- **Verification:** the resolution record for a version and for its capability are different records with different identifiers; substitution is a blocking defect.
- **Trace:** #13; D-015 (Q2-C)
- **Status:** proposed

#### ICS-ONT-021 — Version immutability

- **Level:** MUST
- **Statement:** The semantics identified by a published capability version identifier MUST NOT change; any change to those semantics MUST be published under a new version identifier.
- **Actor:** capability author
- **Condition:** whenever a published version's contract, outcome or constraints change
- **Rationale:** Evidence and conformance claims bind to exact versions; a mutated version silently invalidates them. (informative)
- **Verification:** diff the published version content against the content recorded at publication; a changed semantic with an unchanged version identifier is a blocking defect.
- **Trace:** #13; D-015 (Q2-C)
- **Status:** proposed

#### ICS-ONT-022 — Version identifier form and compatibility metadata

- **Level:** MUST
- **Statement:** A capability version identifier MUST be globally unambiguous within its capability, MUST resolve to the immutable record of that version, and MUST NOT encode compatibility in a way that consumers are entitled to infer; compatibility MUST be recorded as explicit metadata.
- **Actor:** capability author and ICS namespace authority
- **Condition:** whenever a capability version is published
- **Rationale:** Compatibility is a judgment about change, not a property of a string; encoding it invites false inference. (informative)
- **Verification:** the version record carries an explicit compatibility field and no normative text instructs a consumer to derive compatibility from the identifier; the concrete version-identifier form is checked against the decision recorded under Section 7.4.
- **Trace:** #13; D-015 (Q2-C)
- **Status:** proposed

#### ICS-ONT-023 — Identity namespace separation

- **Level:** MUST NOT
- **Statement:** The capability and capability-version identity namespace MUST remain disjoint from every implementation, release, offering and deployment identity namespace, so that no identifier is used in both.
- **Actor:** capability author, implementation publisher and ICS namespace authority
- **Condition:** whenever an identifier is assigned in either direction
- **Rationale:** ICS-ONT-008 forbids deriving capability identity from a release; this requirement forbids the converse reuse, which otherwise lets a provider's release identity masquerade as capability identity. (informative)
- **Verification:** cross-check identifier namespaces in declarations (WS-04) and resolution records; a shared or substituted identifier is a blocking defect.
- **Trace:** #13, #16; D-004, D-015
- **Status:** proposed

### 2.3 Identity-coupled relationships

#### ICS-ONT-024 — `version-of` relationship

- **Level:** MUST
- **Statement:** Every capability version identifier MUST be related to exactly one canonical capability identifier through a `version-of` relationship.
- **Actor:** capability author
- **Condition:** whenever a capability version is published
- **Rationale:** A version that is not bound to a capability cannot be resolved to the capability it revises. (informative)
- **Verification:** each version record names exactly one capability identifier; a version with zero or multiple parents is a blocking defect.
- **Trace:** #13; D-015 (Q4-A)
- **Status:** proposed

#### ICS-ONT-025 — `alias-of` relationship

- **Level:** MUST
- **Statement:** Every alias MUST resolve to exactly one canonical capability identifier through an `alias-of` relationship, and an alias MUST NOT itself be treated as a capability identity.
- **Actor:** ICS namespace authority and capability author
- **Condition:** whenever an alias is published or resolved
- **Rationale:** An alias is a convenience pointer; treating it as identity creates a second identity for the same capability. (informative)
- **Verification:** each alias record names exactly one canonical identifier; an alias with no target or multiple targets is a blocking defect.
- **Trace:** #13; D-015 (Q3-D, Q4-A)
- **Status:** proposed

#### ICS-ONT-026 — `supersedes` and `superseded-by` relationships

- **Level:** MUST
- **Statement:** When one capability replaces another, the replacement MUST be recorded through a `supersedes` relationship and the replaced capability through the inverse `superseded-by` relationship, and both capabilities MUST retain their own identities.
- **Actor:** capability author and ICS namespace authority
- **Condition:** whenever one capability supersedes another
- **Rationale:** Supersession is a relation between two identities, not a merge of them; retaining both identities preserves history and references. (informative)
- **Verification:** both records exist and carry the inverse relationship; a supersession recorded by reusing or deleting an identifier is a blocking defect.
- **Trace:** #13, #14; D-015 (Q4-A)
- **Status:** proposed

#### ICS-ONT-027 — Identity-model relationship closure

- **Level:** MUST NOT
- **Statement:** The identity model MUST NOT define hierarchy, dependency, decomposition or composition relationships; those relationships belong to #15 and WS-05.
- **Actor:** capability author and specification editor
- **Condition:** in any identity specification
- **Rationale:** D-015 Q4-A limits the identity model to the relationships needed to bind identity; broader relationship semantics require their own analysis. Reconciling the identity vocabulary with #15's general relationship model is a review obligation recorded in Section 7.3, not a separate identity rule. (informative)
- **Verification:** review of the identity specification's relationship list against `version-of`, `alias-of`, `supersedes` and `superseded-by`; any additional relationship is out of scope here.
- **Trace:** #13, #15; D-015 (Q4-A)
- **Status:** proposed

### 2.4 Aliases, resolution and retirement

#### ICS-ONT-028 — Alias permanence

- **Level:** MUST NOT
- **Statement:** A published alias MUST NOT be repointed to a different capability and MUST NOT be reused for a different capability; the alias registry MUST be append-only with respect to published aliases.
- **Actor:** ICS namespace authority
- **Condition:** whenever an alias is published, resolved or retired
- **Rationale:** A repointed alias silently rewrites every historical reference that used it. (informative)
- **Verification:** the alias registry rejects a repoint or reuse; the change log for an alias shows only retirement, never retargeting.
- **Trace:** #13; D-015 (Q3-D)
- **Status:** proposed

#### ICS-ONT-029 — Alias redirect semantics

- **Level:** MUST
- **Statement:** Resolution of an alias MUST use an HTTP 308 Permanent Redirect to the canonical capability identifier.
- **Actor:** resolution service operator
- **Condition:** whenever an alias is resolved over HTTP
- **Rationale:** A 308 preserves the method and signals permanence, so clients may cache the mapping and cannot accidentally treat the alias as the canonical location. (informative)
- **Verification:** an HTTP check of each published alias returns `308` with a `Location` equal to the canonical identifier.
- **Trace:** #13; D-015 (Q3-D)
- **Status:** proposed

#### ICS-ONT-030 — Resolution record

- **Level:** MUST
- **Statement:** A canonical capability identifier MUST dereference to a machine-readable resolution record that states the canonical identifier, its aliases, its identity status and its supersession relationships.
- **Actor:** resolution service operator
- **Condition:** whenever a canonical identifier is published
- **Rationale:** A consumer must be able to confirm identity and find successors without out-of-band knowledge. (informative)
- **Verification:** fetch each published canonical identifier and validate the returned record against the fields named here; a missing required field is a blocking defect.
- **Trace:** #13; D-015 (Q3-D)
- **Status:** proposed

#### ICS-ONT-031 — Rename preserves identity through an alias

- **Level:** MUST
- **Statement:** When a capability is renamed, the previous name MUST be published as an alias resolving to the unchanged canonical identifier.
- **Actor:** capability author and ICS namespace authority
- **Condition:** at every rename
- **Rationale:** References written against the old name must keep resolving; this is the concrete mechanism behind ICS-ONT-013. (informative)
- **Verification:** after a rename, the old name resolves by 308 to the same canonical identifier and the canonical identifier is unchanged.
- **Trace:** #13; D-013, D-015 (Q1-B, Q3-D)
- **Status:** proposed

#### ICS-ONT-032 — Bounded, terminating resolution

- **Level:** MUST
- **Statement:** Alias resolution MUST terminate at a canonical capability identifier within a bounded number of redirects and MUST NOT form a redirect cycle or a chain of aliases pointing to aliases.
- **Actor:** resolution service operator
- **Condition:** whenever alias resolution is configured
- **Rationale:** Cycles and chains make resolution non-terminating or fragile and hide a repoint that ICS-ONT-028 forbids. (informative)
- **Verification:** a resolution graph check confirms every alias has exactly one hop to a canonical identifier and contains no cycle.
- **Trace:** #13; D-015 (Q3-D)
- **Status:** proposed

#### ICS-ONT-033 — Namespace authority controls allocation

- **Level:** MUST
- **Statement:** A canonical identifier MUST be allocated only by the ICS namespace authority or by a process it explicitly authorizes; a capability author MUST NOT allocate a public canonical identifier by publishing a definition.
- **Actor:** ICS namespace authority and capability author
- **Condition:** at allocation of any public canonical identifier
- **Rationale:** Uncontrolled allocation defeats global unambiguity and accountability. (informative)
- **Verification:** the allocation record names the authorizing authority for each identifier; an identifier with no recorded authorization is a blocking defect.
- **Trace:** #13, #61; D-013
- **Status:** proposed

#### ICS-ONT-034 — Retirement preserves resolution and identity

- **Level:** MUST
- **Statement:** When a capability is deprecated or retired, its canonical identifier MUST remain resolvable to a resolution record that reports the retirement status and any successor.
- **Actor:** ICS namespace authority and resolution service operator
- **Condition:** at deprecation or retirement
- **Rationale:** Retired capabilities still appear in historical evidence; breaking resolution destroys the audit trail. Deletion and reuse are already prohibited by ICS-ONT-015. Lifecycle transitions and status vocabulary themselves are #14's concern. (informative)
- **Verification:** after retirement, the identifier still resolves and reports retirement; deletion or reuse is a blocking defect under ICS-ONT-015.
- **Trace:** #13, #14; D-015
- **Status:** proposed

#### ICS-ONT-035 — Collision and split handling

- **Level:** MUST
- **Statement:** When two definitions are found to denote the same capability, one canonical identifier MUST be retained and the other recorded as an alias of it; when one definition is found to denote two capabilities, a separate canonical identifier MUST be allocated for the additional capability, and any correction to the retained capability's scope MUST be published as a new version of that capability rather than by silently altering a published version.
- **Actor:** ICS namespace authority
- **Condition:** whenever a duplicate or conflated capability is discovered
- **Rationale:** The two failures — two identities for one capability, and one identity for two capabilities — need opposite repairs, and both preserve history rather than deleting it. (informative)
- **Verification:** the reconciliation record names the retained canonical identifier, the demoted alias or the newly allocated identifier, the reason, and any new version published for a scope correction; see the collision cases in [Identity Examples](examples/identity.md).
- **Trace:** #13; D-015 (Q1-B, Q2-C)
- **Status:** proposed

## 3. Identity layers (informative)

The three layers in Section 1 are related but never interchangeable.

- A **capability** is the enduring subject. It is identified once, and that identity survives
  renames, revisions and changes of provider.
- A **capability version** is an immutable snapshot of the capability's contract at a point of
  publication. It points to its capability with `version-of` and carries explicit compatibility
  metadata. Its immutability is what lets evidence bind to it.
- An **implementation, release, offering or deployment** is a particular way the capability is
  provided. Its identity belongs to the provider and to WS-04. It may claim support for a
  capability version, but it never becomes the capability.

The ordering matters: a reference to a capability says *what*; a reference to a version says
*which revision of what*; a reference to a realization says *who provides which revision, in
which environment*. Collapsing any two of these is the conflation that Section 2.2 and
ICS-ONT-023 forbid.

An **alias** is not a fourth layer. It is a pointer to a canonical identifier, kept so that an
old name or an old reference keeps working. It has no independent identity and never appears as
the subject of a `version-of`, `supersedes` or realization claim.

## 4. Alias and resolution behaviour (informative)

The resolution model is deliberately small:

1. A canonical identifier dereferences to a resolution record (ICS-ONT-030).
2. An alias resolves by a single HTTP 308 redirect to its canonical identifier
   (ICS-ONT-029, ICS-ONT-032).
3. Renames add an alias; they never change the canonical identifier (ICS-ONT-013,
   ICS-ONT-031).
4. Retirement keeps the canonical identifier resolvable and reports the status; it never
   deletes or reuses the identifier (ICS-ONT-015, ICS-ONT-034).

Two properties follow, and both are testable without any implementation decision:

- **Referential persistence.** Any reference ever published against a canonical identifier
  continues to resolve to the same capability.
- **Append-only alias history.** The alias registry grows; it never retargets an existing
  alias.

The machine-readable record's serialization format, field names and schema are not decided
here; they are subject to the schema designation decision in #31 (OD-06). This document fixes
only the facts the record must state.

## 5. Lifecycle and status (informative, owned by #14)

Identity and lifecycle are separate concerns. This document requires that identity survives
lifecycle change (ICS-ONT-013, ICS-ONT-034) but does not define the lifecycle states, their
transitions, the status vocabulary or the timing rules for supersession. Those are #14's
deliverable. A status value appearing in a resolution record is populated according to #14;
this document does not invent one.

## 6. Namespace authority and administrative prerequisites (informative, owned by #61)

ICS-ONT-033 requires that allocation be controlled, but this document does not designate the
authority. The following remain open and are tracked in #61 (OD-03):

- the legal entity or governance body that holds namespace authority, and its succession;
- registration and legal ownership of `intelligentcapability.org`;
- legal review of the namespace and identifier claims;
- the operational resolution and long-term preservation arrangement.

Until those are settled, `intelligentcapability.org` and
`https://id.intelligentcapability.org` are **provisional**. No public identifier may be
allocated, and no resolution guarantee may be relied on. This document records the requirement;
it does not assert that the prerequisite is satisfied.

## 7. Open decisions

No option below is selected on the owner's behalf. Each is recorded with its question, the
options and a recommendation, so the owner can decide.

### 7.1 Concrete opaque token grammar and generation scheme

- **Decision question:** Which concrete token form and generation scheme should the canonical
  capability token use?
- **Context:** D-015 (Q1-B) fixes the *properties* — opaque, generated, immutable, globally
  unique, never reused — but explicitly leaves the token form open. UUIDv7 and ULID were named
  as examples, not selections. ICS-ONT-016 to ICS-ONT-018 constrain any choice.
- **Options:**
  - **(a) Time-ordered 128-bit identifier (for example UUIDv7).** Widely implemented,
    lexicographically sortable, standard tooling.
  - **(b) ULID.** Also time-ordered and sortable, with a Crockford base32 text form; less
    uniformly supported than UUID.
  - **(c) Random opaque token with a fixed length and alphabet chosen by ICS.** Maximum
    control, but requires a bespoke uniqueness and parsing story.
  - **(d) Defer the selection.** Keep the property requirements and publish no token grammar
    yet.
- **Recommendation:** (a) if a token must be selected now; otherwise (d) until the namespace
  authority exists (#61), because publishing a grammar before an allocator exists creates a
  format commitment with no allocator to honour it.
- **Interoperability and compatibility impact:** (a) and (b) are understood by common
  libraries; (c) requires consumers to adopt an ICS-specific parser; (d) delays any
  implementation but commits nothing.
- **Reversibility:** (d) is fully reversible; (a) or (b) become hard to reverse once public
  identifiers are published.
- **Downstream work affected:** #13 acceptance; #28 and #29 (specification examples);
  any future catalog or resolver work.
- **Consequence of deferral:** the identity model is complete in properties but has no
  concrete token to instantiate; no public identifier can be minted.
- **Owner approval requested:** choose (a), (b), (c) or (d) on #13.

### 7.2 Machine-readable resolution record format

- **Decision question:** Is the resolution record's schema normative, and which serialization
  is canonical?
- **Context:** ICS-ONT-030 fixes the facts the record must state; the format is not decided.
  This is the same question as OD-06 (#31), applied to the identity record.
- **Options and recommendation:** as recorded in the OD-06 brief; this document does not
  restate or pre-empt it.
- **Downstream work affected:** #13 examples, #28, #29, #30.
- **Owner approval requested:** decide OD-06 on #31; the identity record follows that decision.

### 7.3 Relationship vocabulary reconciliation with #15

- **Decision question:** Do the names and definitions of `version-of`, `alias-of` and
  `supersedes`/`superseded-by` remain as stated here once #15 defines the general relationship
  model?
- **Context:** D-015 (Q4-A) defers hierarchy, dependency, decomposition and composition to #15
  and requires reconciliation. ICS-ONT-024 to ICS-ONT-027 are drafted to be reconcilable.
- **Options:** (a) adopt these names and definitions unchanged in #15; (b) rename or redefine
  them in #15 and amend this document; (c) leave the identity relationships and the general
  relationship model in separate vocabularies.
- **Recommendation:** (a), with the reconciliation recorded in both documents.
- **Reversibility:** high before any identifier or record is published.
- **Downstream work affected:** #15, #16, #18, WS-05 composition.
- **Owner approval requested:** confirm the relationship vocabulary as part of #15's review;
  no separate owner decision is needed unless the reconciliation changes a definition.

### 7.4 Capability version identifier form and syntax

- **Decision question:** What concrete form does a capability version identifier take, and how
  is it related to the canonical capability identifier?
- **Context:** D-015 (Q2-C) fixes the *properties* — immutable, distinct from capability
  identity, with compatibility as explicit metadata and a monotonic ordinal permitted for
  ordering or display but not as the immutable version identity. D-013 lists the exact version
  identity syntax as still pending. ICS-ONT-020 to ICS-ONT-022 constrain any choice but do not
  select a form. This is separate from the capability token grammar in Section 7.1.
- **Options:**
  - **(a) A version path segment under the canonical identifier**, for example
    `https://id.intelligentcapability.org/capabilities/<token>/versions/<version-token>`,
    using an opaque generated version token.
  - **(b) A version segment carrying a monotonic ordinal** (for example `/versions/2`),
    accepted as ordering only and not as the immutable identity.
  - **(c) A separate opaque identifier minted per version**, unrelated in form to the
    capability identifier and bound by `version-of`.
  - **(d) Defer the selection**, keeping only the property requirements in ICS-ONT-020 to
    ICS-ONT-022.
- **Recommendation:** (a) with an opaque generated version token, or (d) until the namespace
  authority exists (#61); (b) is rejected if the ordinal is treated as identity.
- **Interoperability and compatibility impact:** (a) and (c) keep version identity opaque and
  stable; (b) invites consumers to read ordering or compatibility from the string, which
  ICS-ONT-022 forbids; (d) commits nothing.
- **Reversibility:** (d) is fully reversible; (a)–(c) become hard to reverse once versions are
  published.
- **Downstream work affected:** #13 acceptance; #14 (lifecycle and compatibility); #28 and #29
  (specification examples); the resolution record format in Section 7.2.
- **Consequence of deferral:** version identity is defined by property only; no version
  identifier can be instantiated, so no published version can be resolved.
- **Owner approval requested:** choose (a), (b), (c) or (d) on #13.

## 8. Compatibility, conformance and interoperability analysis (informative)

**Compatibility.** The model is additive to #12: it identifies the entity that #12 defines and
does not change the boundary rules. It introduces no version-numbering scheme, so it does not
constrain how #14 sequences or compares versions. Compatibility between versions is explicit
metadata (ICS-ONT-022), which keeps the identity model neutral to whichever compatibility model
#14 selects.

**Conformance.** Identity requirements are checkable without a registry: one-to-one mapping,
non-reuse, opacity, immutability, alias permanence and bounded resolution are all verifiable
against allocation and resolution records. No requirement here depends on a particular storage
or API, so a conforming implementation may be a static file set, a database or a hosted
service. A capability-conformance claim under ICS does not imply IEC conformance and vice
versa (D-014).

**Interoperability.** HTTPS identifiers are linkable by any consumer and do not require ICS
tooling to follow. Aliases expressed as HTTP 308 redirects are honoured by standard clients.
The cost is that ICS depends on durable domain and hosting arrangements; that dependency is
made explicit rather than hidden, and its prerequisites are tracked in #61. Consumers that
require machine processing depend on the resolution record's format, which remains open
(Section 7.2).

**Known limits.** This document cannot make a provisional namespace durable. It cannot prevent
a third party from registering the unregistered domain. It does not define how a resolver is
operated, funded or preserved. Those are governance and administrative matters, and the
requirements here are only as strong as the authority that eventually satisfies them.

## 9. Alternatives and rejection rationale (informative)

The namespace-level alternatives were analysed in [ADR-0006](../adr/0006-capability-identifier-strategy.md)
and are not repeated in full. In summary:

| Alternative | Status | Why not selected |
|---|---|---|
| `ics.org`, `ics.ai`, `ics-standard.org` domains | Rejected | Ambiguous, over-narrow or less aligned with the standard name (ADR-0006) |
| Reverse-DNS identifiers | Rejected as canonical identity | Couples identity to contributor-controlled domains and fragments a single governed namespace |
| URN identifiers | Rejected as canonical public form | Requires a separate resolution and namespace-governance scheme with no offsetting benefit |
| Content-addressed identifiers | Rejected as canonical identity | Identifies content, not the enduring capability concept; a contract edit would create a new identity |
| Name-derived identifiers | Rejected | Break on rename and invite semantic inference (ICS-ONT-013, ICS-ONT-016) |
| Version-embedded identifiers | Rejected | Conflate capability and version identity (ICS-ONT-020) |
| Hand-authored identifiers | Rejected | Collide and leak semantics (ICS-ONT-017) |

The concrete token scheme remains open (Section 7.1) and is deliberately not chosen here.

## 10. Requirement traceability (informative)

| Requirement | Issue | Motivating source | Status |
|---|---|---|---|
| ICS-ONT-013 | #13 | D-013, D-015 (Q1-B) | proposed |
| ICS-ONT-014 | #13 | D-015 (Q1-B) | proposed |
| ICS-ONT-015 | #13 | D-013 | proposed |
| ICS-ONT-016 | #13 | D-015 (Q1-B) | proposed |
| ICS-ONT-017 | #13 | D-015 (Q1-B) | proposed |
| ICS-ONT-018 | #13 | D-013 | proposed |
| ICS-ONT-019 | #13 | D-003, D-015 | proposed |
| ICS-ONT-020 | #13 | D-015 (Q2-C) | proposed |
| ICS-ONT-021 | #13 | D-015 (Q2-C) | proposed |
| ICS-ONT-022 | #13 | D-015 (Q2-C) | proposed |
| ICS-ONT-023 | #13, #16 | D-004, D-015 | proposed |
| ICS-ONT-024 | #13 | D-015 (Q4-A) | proposed |
| ICS-ONT-025 | #13 | D-015 (Q3-D, Q4-A) | proposed |
| ICS-ONT-026 | #13, #14 | D-015 (Q4-A) | proposed |
| ICS-ONT-027 | #13, #15 | D-015 (Q4-A) | proposed |
| ICS-ONT-028 | #13 | D-015 (Q3-D) | proposed |
| ICS-ONT-029 | #13 | D-015 (Q3-D) | proposed |
| ICS-ONT-030 | #13 | D-015 (Q3-D) | proposed |
| ICS-ONT-031 | #13 | D-013, D-015 (Q1-B, Q3-D) | proposed |
| ICS-ONT-032 | #13 | D-015 (Q3-D) | proposed |
| ICS-ONT-033 | #13, #61 | D-013 | proposed |
| ICS-ONT-034 | #13, #14 | D-015 | proposed |
| ICS-ONT-035 | #13 | D-015 (Q1-B, Q2-C) | proposed |

All requirements are `proposed`. The `ONT` area code and the identifier form come from #17
(ADR-0007), which remains **Proposed**; identifiers here are provisional.

## 11. Open questions and next steps

1. Owner decision on the concrete token grammar and generation scheme (Section 7.1).
2. Owner decision on the capability version identifier form (Section 7.4).
3. Owner decision on the resolution record format (OD-06, #31) before the record is
   instantiated.
4. Reconcile the relationship vocabulary with #15 (Section 7.3).
5. #61 must designate the namespace authority and settle the domain and legal prerequisites
   before any public identifier is allocated.
6. Independent THEMIS review and APOLLO verification of this document at its exact commit.
7. Terminology reconciliation is not complete: `capability identifier` and `capability version
   identifier` remain `candidate` entries in `docs/ontology/TERMINOLOGY.md` until the register
   is ratified (#17).
