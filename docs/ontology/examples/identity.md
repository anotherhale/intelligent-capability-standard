# Identity Examples

- **Status:** Informative. These examples illustrate the proposed normative requirements in
  [Capability Identity, Uniqueness and Version Identity](identity.md) (#13). They create no
  requirements of their own.
- **Workstream:** WS-01 — Capability Ontology and Identity (#5)
- **Issue:** #13
- **Token placeholders:** identifiers below use the placeholders `TKN-A`, `TKN-B`, `TKN-C` and
  so on. They are **not** a proposed grammar. The concrete opaque token form is an open owner
  decision (identity.md, Section 7.1). Only the URI structure is illustrative of ICS-ONT-018.

All identifiers in this document are fictitious. Nothing here is a published identifier, and
no public identifier may be allocated until #61 designates the namespace authority.

## 1. A capability and two of its versions

A capability is identified once. Each published revision gets its own immutable version
identifier and points back to the capability with `version-of`.

```text
Capability identity
  https://id.intelligentcapability.org/capabilities/TKN-A
  display name: "Invoice Generation"
  status: active

Version 1 (immutable)
  https://id.intelligentcapability.org/capabilities/TKN-A/versions/TKN-A-1
  version-of: https://id.intelligentcapability.org/capabilities/TKN-A
  compatibility: initial publication
  status: superseded by TKN-A-2

Version 2 (immutable)
  https://id.intelligentcapability.org/capabilities/TKN-A/versions/TKN-A-2
  version-of: https://id.intelligentcapability.org/capabilities/TKN-A
  compatibility: backward compatible with TKN-A-1
  status: active
```

Why this satisfies the model:

- One capability identifier, two version identifiers (ICS-ONT-014, ICS-ONT-020).
- Version 1's content does not change after Version 2 is published; a semantic change would
  require a third version identifier (ICS-ONT-021).
- Compatibility is recorded as metadata, not inferred from `TKN-A-2` (ICS-ONT-022).
- Both versions resolve to their own immutable records (ICS-ONT-022).

## 2. Rename keeps identity

The capability is renamed from "Invoice Generation" to "Billing Document Generation". The
canonical identifier does not move.

```text
Before
  canonical: https://id.intelligentcapability.org/capabilities/TKN-A
  alias:     none
  display:   Invoice Generation

After
  canonical: https://id.intelligentcapability.org/capabilities/TKN-A   (unchanged)
  alias:     https://id.intelligentcapability.org/aliases/invoice-generation
             -> 308 -> https://id.intelligentcapability.org/capabilities/TKN-A
  display:   Billing Document Generation
```

- The canonical identifier is unchanged (ICS-ONT-013, ICS-ONT-031).
- The old name is preserved as an alias, not deleted (ICS-ONT-031).
- The alias resolves by a single 308 redirect to the canonical identifier (ICS-ONT-029,
  ICS-ONT-032).

**Negative — identifier derived from the name.** Re-allocating
`https://id.intelligentcapability.org/capabilities/billing-document-generation` on rename would
give the capability a second identity and break every prior reference (ICS-ONT-013,
ICS-ONT-016, ICS-ONT-014).

## 3. Retirement keeps resolution

Version 2 of the capability is retired in favour of a successor capability.

```text
Retired capability
  canonical: https://id.intelligentcapability.org/capabilities/TKN-A
  status: retired
  superseded-by: https://id.intelligentcapability.org/capabilities/TKN-C
  resolution: still dereferences to a record reporting retirement

Successor
  canonical: https://id.intelligentcapability.org/capabilities/TKN-C
  supersedes: https://id.intelligentcapability.org/capabilities/TKN-A
```

- Both identities are retained; supersession is a relationship, not a merge (ICS-ONT-026).
- The retired identifier still resolves and reports its status (ICS-ONT-034).
- The retired identifier is never reassigned (ICS-ONT-015).

**Negative — recycling the identifier.** Publishing a new capability at
`https://id.intelligentcapability.org/capabilities/TKN-A` would make every historical
reference to the retired capability silently resolve to something else (ICS-ONT-015).

## 4. Collision: two definitions, one capability

Two teams independently define "PDF Generation" and both are published with separate
identifiers. They are later found to denote the same capability.

```text
TKN-A  "PDF Generation"        (first published, retained)
TKN-B  "Portable Document Generation"  (second published)

Resolution
  retain:  TKN-A as the canonical identifier
  demote:  TKN-B to an alias of TKN-A
  record:  https://id.intelligentcapability.org/aliases/TKN-B -> 308 -> .../capabilities/TKN-A
```

- One capability now has exactly one canonical identifier (ICS-ONT-014).
- The demoted identifier is recorded as an alias, not deleted, so old references still
  resolve (ICS-ONT-025, ICS-ONT-035).
- The alias is not repointed later; it is permanent (ICS-ONT-028).

## 5. Split: one definition, two capabilities

A single published definition bundles "generate an invoice" and "send an invoice". Under
ICS-ONT-009 it should have been decomposed; it is discovered later.

```text
Original
  TKN-A  "Invoice Generation and Delivery"   (bundled)

Resolution
  retain:    TKN-A re-scoped to "Invoice Generation", published as TKN-A-2
  allocate:  TKN-D for "Invoice Delivery"
  record:    reconciliation note naming the split, the new identifier and the new version
```

- One identity no longer covers two capabilities; a separate identifier is allocated
  (ICS-ONT-035).
- The retained identifier is not reused for a different capability (ICS-ONT-015); its scope
  narrows to the capability it was originally closest to, and the narrowed scope is published
  as a new version rather than by editing the published one (ICS-ONT-021, ICS-ONT-035).

**Negative — silently widening a definition.** Adding "and delivery" to an existing capability
without a new identity, or narrowing it without a new version and a reconciliation record,
breaks the one-to-one mapping (ICS-ONT-014, ICS-ONT-035).

## 6. Conflation cases (negative examples)

Each case is a defect, and each cites the requirement it violates.

| Case | What is done | Why it is wrong |
|---|---|---|
| Version used as capability identity | `https://id.intelligentcapability.org/capabilities/TKN-A-2` is used as the capability's identifier | Version and capability identity are distinct; the capability would appear to change identity on every revision (ICS-ONT-020) |
| Capability used as version identity | Two different revisions both resolve to the capability identifier with no version identifier | Evidence cannot bind to an immutable revision (ICS-ONT-021, ICS-ONT-022) |
| Release used as capability identity | A provider publishes `.../capabilities/release-2026.4` as the capability identifier | Release identity changes on every build and belongs to the provider (ICS-ONT-008, ICS-ONT-023) |
| Implementation used as capability identity | An implementation name is used as the canonical identifier | Identity would die with the implementation and violates technology neutrality (ICS-ONT-019, ICS-ONT-023) |
| Offering used as capability identity | A product SKU is used as the canonical identifier | A product is a delivery form, not the capability (ICS-ONT-023) |
| Provider namespace as global identity | `https://provider.example/capabilities/invoice` is presented as the canonical identifier | Identity becomes scoped to a provider and is not globally unambiguous (ICS-ONT-014, ICS-ONT-019) |
| Name-derived identifier | `.../capabilities/invoice-generation` is allocated from the display name | Breaks on rename and invites semantic inference (ICS-ONT-013, ICS-ONT-016) |
| Hand-authored identifier | An author chooses `.../capabilities/my-invoice-cap` | Collides and leaks semantics (ICS-ONT-017) |

## 7. Alias defects (negative examples)

| Case | What is done | Why it is wrong |
|---|---|---|
| Alias repointed | `.../aliases/invoice-generation` is moved to a different capability | Rewrites every historical reference (ICS-ONT-028) |
| Alias reused | A retired alias is given to a new capability | Old references now resolve to the wrong capability (ICS-ONT-028) |
| Alias chain | Alias A redirects to Alias B, which redirects to the canonical identifier | Adds fragility and hides a repoint; resolution must be one hop (ICS-ONT-032) |
| Redirect cycle | Two aliases redirect to each other | Resolution does not terminate (ICS-ONT-032) |
| Alias treated as identity | A version or supersession claim names an alias as its subject | An alias has no independent identity (ICS-ONT-025) |
| Temporary redirect | An alias answers with 302 instead of 308 | Signals impermanence and invites clients to re-resolve differently (ICS-ONT-029) |

## 8. Relationship examples

The identity model defines only the relationships below (ICS-ONT-027). Hierarchy, dependency,
decomposition and composition are #15 and WS-05.

```text
version-of      version identifier -> one capability identifier
alias-of        alias -> one canonical capability identifier
supersedes      replacement capability -> replaced capability
superseded-by   replaced capability -> replacement capability
```

**Negative — using the identity model for hierarchy.** Recording "Invoice Delivery is a child
of Invoice Generation" as an identity relationship is out of scope here; it belongs to #15 and
must be reconciled before either vocabulary is finalized (ICS-ONT-027).
