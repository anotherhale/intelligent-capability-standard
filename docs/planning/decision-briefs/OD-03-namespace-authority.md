# OD-03 Decision Brief — Namespace Authority and Administrative Prerequisites


> **Archive status (2026-12-08):** This is a historical, informative decision brief, preserved to retain the options, analysis and recommendations available when the owner decision was prepared. The active decision request is superseded. **D-018** is the authoritative accepted decision; it controls wherever this brief differs. The owner approval is recorded on [issue #61](https://github.com/anotherhale/intelligent-capability-standard/issues/61#issuecomment-7507253212). No option or recommendation below should be treated as independently selected by this brief. Historical references to the decision being open describe the state when the brief was prepared, not the current state.

> **Status:** Informative decision brief. Prepared by METIS (planning) with PROMETHEUS
> (research) input during an ATHENA coordination run. **This document remains an informative decision brief and is not itself normative. The owner recorded decisions on issue #61 on 2026-12-07; the accepted directions and remaining open items are summarized in §16 and recorded in D-018. These decisions authorize only the drafting and governance work explicitly described in §16.
>
> **No namespace authority has been designated and no domain control is asserted.** This
> repository does not claim that ICS owns, controls or has registered
> `intelligentcapability.org`. The evidence recorded in §2.2 shows the domain did not resolve in
> public DNS and was not present in the `.org` registry's RDAP service at the time of the check.
> Nothing in this brief may be cited as evidence that a namespace authority has been designated or
> that the identifier base resolves.
>
> - **Decision owner:** ICS project owner
> - **Decision issue:** #61 (WS-01 administrative track; not a normative deliverable)
> - **Register entry:** OD-03 in [`docs/planning/OWNER-DECISIONS.md`](../OWNER-DECISIONS.md)
> - **Governed by:** D-013 and [ADR-0006](../../adr/0006-capability-identifier-strategy.md)
> - **Blocks:** acceptance of #13; any future catalog, registry, resolver or validator work
> - **Grounded in:** [WS-01 capability ontology prior-art research](../../research/capability-ontology-prior-art.md)
>   (#11; merged)

## 1. Decision question

Who holds the ICS namespace authority, how is that authority succeeded, and how are domain
registration, legal ownership, legal review and operational resolution arranged? The question has
six coupled parts. Each is a separate choice; the owner may answer them independently.

| Sub-decision | Question |
|---|---|
| Q1 | Which legal entity or governance body holds ICS namespace authority, and what is the interim arrangement before it exists? |
| Q2 | How is authority succeeded if the holder changes, dissolves or ceases to operate? |
| Q3 | When and in whose name is `intelligentcapability.org` registered, given the dated check that found it unregistered? |
| Q4 | What legal review is required, on what scope, and before which commitment? |
| Q5 | What operational resolution, redirect and long-term preservation arrangement keeps published identifiers durable? |
| Q6 | Who may allocate identifiers before the authority is designated, and what may be published in the meantime? |

## 2. Context and constraints

### 2.1 Approved direction and its administrative tail

- **Approved direction (D-013, ADR-0006).** Capability identity uses persistent HTTPS URIs under
  an ICS-controlled namespace. The provisional domain is `intelligentcapability.org` and the
  provisional identifier base is `https://id.intelligentcapability.org`. A stable capability
  identifier is distinct from an immutable version identifier. A rename does not change the
  canonical identifier; renamed or retired names are represented by governed aliases.
  Identifiers are never reassigned or recycled, including after deprecation or retirement.
  Namespace allocation is controlled by the ICS namespace authority *once formally designated*.
- **The approval covers drafting only.** D-013 explicitly states that domain registration, legal
  review, legal ownership, formal designation of the namespace authority, authority succession
  and operational resolution remain administrative prerequisites, and that the decision asserts
  none of them. ADR-0006 remains Proposed.
- **Why this is load-bearing.** The prior-art research (§2) splits identifier schemes into
  location/persistence schemes and minted-opaque schemes. D-013 chose the location/persistence
  family with a controlled namespace. Research §2 records the consequence plainly: that choice
  buys resolution and human meaning, but it imports the governance burden every such scheme
  carries — who controls the namespace, how aliases resolve, and what happens on domain loss.
  Research §8 states the same point directly: every persistence scheme needs a governance
  authority, which is why this administrative question cannot be closed by drafting alone.
- **Administrative, not normative.** This brief allocates no requirement identifiers, defines no
  identifier grammar, and decides no version, alias or relationship semantics. Those belong to
  #13 and its OD-02 brief.

### 2.2 Verified current state (evidence, dated)

The following checks were run during this coordination run. They are observations at a
timestamp, not a legal determination, and they must be re-run before any decision is recorded.

| Prerequisite | Observed state | Method and time |
|---|---|---|
| Domain registration | Not present in the `.org` registry RDAP service | `https://rdap.org/domain/intelligentcapability.org` redirected to `https://rdap.publicinterestregistry.org/rdap/domain/intelligentcapability.org` and returned HTTP 404; a control query for `example.org` on the same endpoint at the same time returned HTTP 200. 2026-12-07T02:12Z. |
| Public DNS | No address or name-server records returned | `dig +short intelligentcapability.org A` returned nothing, as did `dig +short intelligentcapability.org NS` and `dig +short id.intelligentcapability.org A`. 2026-12-07T02:15Z. |
| Designated namespace authority | None recorded | No designation entry exists in [`docs/DECISIONS.md`](../../DECISIONS.md); #61 has no owner decision comment. |
| Legal ownership | None asserted | ADR-0006 states the domain is provisional; no legal-entity record exists in the repository. |
| Legal review | None recorded | No review record or reference exists in the repository. |
| Resolution service | None | No resolver, redirect host or preservation arrangement exists in the repository. |
| Published identifiers | None minted | No catalog entries or identifier assignments exist; the only URI shapes are illustrative examples in ADR-0006. |

Two consequences follow. First, the approved identifier base does not currently resolve, so any
published identifier would be a name with no operational backing. Second, because no identifier
has been minted, the migration cost of changing the base is currently near zero; that changes the
moment the first identifier is published.

### 2.3 Constraints on this decision

- **ATHENA cannot perform the decision.** Designating an authority, registering a domain,
  engaging counsel and committing funds are owner actions. This brief prepares the choice; it
  does not take it.
- **Squatting is a live risk.** The domain is unregistered at the recorded check. Anyone may
  register it, and a third party holding it could make the approved base unusable or could
  publish content that appears to be ICS-controlled. This is the one prerequisite where delay has
  an external cost.
- **A domain is not an authority.** Holding a registration confers control of the name, not the
  legitimacy to allocate identifiers in a standard. ADR-0006 already separates the two. The
  brief keeps them separate in every option.
- **Technology neutrality (D-003).** Resolution technology is an operational choice; the
  authority decision is organizational. Neither may make capability identity depend on a
  runtime, harness, vendor, model provider or implementation technology.
- **No claim before satisfaction.** #61 requires that no claim of ownership, control or
  certification is made before the corresponding prerequisite is satisfied. Every option below
  preserves that rule.
- **Institutional capacity is the binding constraint.** The project currently has no legal
  entity, no counsel and no operating service. Options that assume an institution are recorded
  with their formation cost, not presented as free.

## 3. Q1 — Who holds ICS namespace authority

### Options

- **Q1-A — The project owner as a natural person.** The owner is designated as the namespace
  authority, acting in a personal capacity.
  - Strength: available today at no cost; one accountable person; no formation delay.
  - Weakness: authority is tied to an individual, so succession and continuity depend entirely
    on Q2; an individual cannot easily hold a permanent public trust; personal liability is
    unclear.
- **Q1-B — A dedicated legal entity.** A foundation, association or similar body is formed or
  adopted and designated as the namespace authority, with the standard's governance in its
  charter.
  - Strength: durable, separable from any individual, able to hold a domain, contract, insure
    and be succeeded; the arrangement a permanent identifier namespace normally expects.
  - Weakness: formation cost and time; requires governance documents, officers and a legal
    review; premature if the project has no other reason to incorporate.
- **Q1-C — An external standards body or trustee organization.** An existing organization is
  invited to hold the namespace under a written trust or stewardship agreement.
  - Strength: immediate institutional durability and external legitimacy; no entity formation.
  - Weakness: depends on another organization's willingness and terms; the project loses direct
    control of its namespace; exit and reversion terms are difficult to negotiate; likely
    premature for a standard with no published normative deliverable.
- **Q1-D — Defer designation.** Record no authority and an explicit interim rule: no identifiers
  are minted and no ownership is claimed.
  - Strength: honest; costs nothing; preserves every option; consistent with the current state.
  - Weakness: #13 cannot be accepted and the standard cannot claim a durable identity namespace;
    deferral must be dated and carry a review trigger, and it does not remove the squatting risk
    in Q3.

### Evaluation

| Criterion | Q1-A | Q1-B | Q1-C | Q1-D |
|---|---|---|---|---|
| Available without formation | yes | no | depends | yes |
| Durability beyond one person | weak | strong | strong | n/a |
| Direct project control | strong | strong | weak | n/a |
| Legal clarity of holding a domain | medium | strong | strong | n/a |
| Cost and delay | low | high | medium | none |
| Resolves #61 acceptance | partial | yes | yes | no |

### Recorded recommendation

**Q1-B as the target, with Q1-A as a documented interim custodian only until the entity exists.**
Rationale: a permanent identifier namespace is a long-lived public commitment, and only an entity
can hold it across changes of personnel. Q1-C is the fallback if an external body volunteers
terms the project can accept, but giving away namespace control before the normative model is
settled is hard to reverse. Q1-D is acceptable only as a dated deferral that also addresses the
squatting risk in Q3; it is not a neutral choice, because an unregistered domain is exposed.

If Q1-B is chosen, the charter must state at minimum: the authority's exclusive power to allocate
and retire identifiers, the rule that contributors do not acquire authority by authoring
definitions, the succession clause required by Q2, and the constraint that the authority cannot
alter normative capability semantics.

## 4. Q2 — Succession and continuity

### Options

- **Q2-A — Charter clause with a named successor class and credential escrow.** The governing
  document names the class of body that succeeds, requires advance transfer of domain and
  registry credentials to an escrow arrangement, and binds the successor to the same allocation
  rules.
  - Strength: continuity is defined before it is needed; the commitment survives dissolution;
    escrow removes the single-person failure mode.
  - Weakness: requires a legal instrument and an escrow custodian; must be reviewed and tested
    periodically or it becomes a document nobody can execute.
- **Q2-B — Contractual transfer on dissolution to a named trustee.** A single named organization
  receives the namespace if the holder dissolves, under a written agreement.
  - Strength: simpler than a successor class; one counterparty to negotiate with.
  - Weakness: fails if the trustee also disappears or refuses; needs a backup; may require
    consideration and a contract the project cannot yet sign.
- **Q2-C — No formal succession; revisit when the holder changes.** Record the gap and handle it
  ad hoc.
  - Strength: no cost now.
  - Weakness: the failure mode is exactly the one that destroys identifier durability; a
    dissolution with no successor leaves published identifiers orphaned and contradicts D-013's
    non-reuse and rename-preservation commitments.
- **Q2-D — Defer succession with a dated trigger.** Record that succession is undefined and set
  the trigger (for example, first published identifier or entity formation) at which it must be
  decided.
  - Strength: honest and dated; keeps the gap visible instead of silent.
  - Weakness: the gap remains real; acceptable only while no identifier is published.

### Evaluation

| Criterion | Q2-A | Q2-B | Q2-C | Q2-D |
|---|---|---|---|---|
| Continuity on dissolution | strong | medium | none | none |
| Survives loss of one person | strong | medium | no | no |
| Cost and legal effort | high | medium | none | low |
| Consistent with D-013 durability | yes | partial | no | only while unpublished |

### Recorded recommendation

**Q2-A**, adopted together with Q1-B. Rationale: D-013 commits identifiers to survive renames,
deprecation and retirement, which is impossible if the namespace holder can disappear without a
successor. Q2-B is an acceptable simplification if only one credible trustee exists, provided a
backup is named. Q2-D is acceptable only while no identifier is published; it must carry a date
and the trigger that forces the decision.

## 5. Q3 — Domain registration and legal ownership

### Options

- **Q3-A — Register only after the authority is designated, in that entity's name.** Registration
  follows designation; nothing is registered before the holder exists.
  - Strength: ownership and authority coincide from day one; no transfer step; no personal
    holding to unwind.
  - Weakness: the domain stays exposed to third-party registration for the whole formation
    period, and formation may take months.
- **Q3-B — Defensive registration now, in the owner's name, with a recorded transfer
  commitment.** Register `intelligentcapability.org` and its identifier subdomain immediately;
  enable registrar lock, DNSSEC, multi-year renewal, auto-renew and monitored expiry; record a
  written commitment to transfer to the designated authority at no cost once it exists.
  - Strength: closes the squatting exposure now, which is the only irreversible risk in this
    brief; costs one registration fee; transfer to a designated entity is a routine registrar
    operation.
  - Weakness: places a public-namespace asset in a personal name for an interim period; requires
    a written transfer commitment and succession arrangement so the asset does not become part
    of an estate or a dispute; ownership and authority are temporarily separated, which must be
    stated openly.
- **Q3-C — Defer registration; mint no identifiers.** Keep the base provisional and publish
  nothing that depends on resolution.
  - Strength: consistent with the current state; no personal holding; no cost.
  - Weakness: leaves the approved base unregistered and available to anyone; if a third party
    registers it, the approved direction must be reopened or bought out.
- **Q3-D — Substitute a base that is already controlled.** Choose a different domain the owner
  already holds and amend D-013.
  - Strength: removes the registration dependency immediately.
  - Weakness: reopens an owner-approved decision; a substitute name is unlikely to carry the
    same meaning; adds churn before any identifier exists.

### Evaluation

| Criterion | Q3-A | Q3-B | Q3-C | Q3-D |
|---|---|---|---|---|
| Closes squatting exposure now | no | yes | no | yes |
| Ownership matches authority | yes | no (interim) | n/a | yes |
| Cost and effort | low later | low now | none | medium |
| Preserves D-013 unchanged | yes | yes | yes | no |
| Requires unwinding later | no | yes (transfer) | no | no |

### Recorded recommendation

**Q3-B, treated as time-sensitive.** Rationale: the domain was verifiably unregistered at the
recorded check, so the approved identifier base can be taken by anyone at any time. That is the
one prerequisite whose delay creates an irreversible loss. Defensive registration in the owner's
name, with registrar lock, DNSSEC, multi-year term and a written commitment to transfer to the
designated authority, costs little and preserves the approved direction. Q3-A is the better
ordering only if entity formation will complete before the exposure is judged acceptable. If
Q3-B is chosen, the brief records that ownership and authority are temporarily separated and that
no identifier is minted until the authority is designated (Q6-C).

## 6. Q4 — Legal review

### Options

- **Q4-A — Full review before any public commitment.** Counsel reviews trademark position, terms
  of use for the identifier namespace, the permanence and non-reuse commitments, liability for
  resolution failures, privacy of any registration data, and the transfer/succession instruments.
  - Strength: the commitments in D-013 become legally coherent before the public relies on them;
    the succession and transfer instruments are drafted by someone qualified.
  - Weakness: cost and time; the project has no legal entity or budget recorded; may be
    disproportionate before a normative deliverable exists.
- **Q4-B — Narrow review scoped to publication of the base and alias policy.** Counsel reviews
  only the public statements the project will make about the identifier base and the alias
  behaviour.
  - Strength: cheaper and faster; covers the statements that create reliance.
  - Weakness: leaves the permanence commitments, liability and succession instruments
    unreviewed, which are the parts most likely to matter later.
- **Q4-C — Defer with a dated trigger and a publication freeze.** No review until a recorded
  trigger; until then no public statement commits the project to permanence or resolution.
  - Strength: honest; keeps the commitment level matched to the review level.
  - Weakness: a trigger that is never reached leaves the gap silent unless the register keeps it
    visible.
- **Q4-D — Self-assessment recorded as accepted risk.** The owner records that no external
  review will be obtained and accepts the risk.
  - Strength: explicit rather than accidental.
  - Weakness: an accepted-risk record does not make the commitments enforceable or the transfer
    instruments sound.

### Evaluation

| Criterion | Q4-A | Q4-B | Q4-C | Q4-D |
|---|---|---|---|---|
| Covers permanence and succession | yes | no | no | no |
| Cost | high | medium | none | none |
| Matches commitment level | yes | partial | yes (frozen) | no |
| Protects third-party reliance | yes | partial | partial | no |

### Recorded recommendation

**Q4-A before any public commitment to permanence or resolution; Q4-B is acceptable for merely
publishing the base URI and the alias policy.** Rationale: the irreversible commitments in this
brief are the non-reuse rule, the alias-preservation rule and the succession arrangement. Those
are exactly the items a narrow review omits. If Q4-A is not affordable yet, Q4-C is the coherent
alternative, but it requires the publication freeze to be real: no identifier minted, no
permanence claim published.

## 7. Q5 — Operational resolution, redirects and long-term preservation

### Options

- **Q5-A — Minimal durable resolution service.** A stable HTTPS host at the identifier base
  answers every canonical identifier with a redirect (303 See Other for dereferencing, with
  content negotiation for machine-readable records) to the current authoritative record, serves
  alias redirects, publishes a machine-readable alias map, keeps snapshots of published records
  in escrow, and documents caching and change policy.
  - Strength: satisfies the "persistent HTTPS URI" direction without inventing a registry; the
    redirect layer is small, replaceable and can be hosted anywhere; alias maps make renames
    auditable; snapshots survive host loss.
  - Weakness: still an operating service with uptime, certificate and monitoring obligations;
    requires the authority to own the process, not just the name.
- **Q5-B — Full persistent-identifier agency.** Register with or emulate a DOI/Handle-style
  registration agency with formal identifier registration, metadata and resolution.
  - Strength: mature persistence model with external precedent; strong preservation story.
  - Weakness: requires an agency relationship, fees, and a metadata scheme the project has not
    defined; imports an external governance layer before the internal one exists.
- **Q5-C — Names only; no resolution service.** Identifiers are non-resolvable names.
  - Strength: no operational burden.
  - Weakness: contradicts the "persistent HTTPS URI" direction in D-013, which relies on
    resolution for alias behaviour and durability; a non-resolving HTTPS identifier is a broken
    promise.
- **Q5-D — Defer resolution; publish nothing resolvable.** Record that identifiers are not yet
  resolvable and set the trigger for building the service.
  - Strength: honest; consistent with the current state.
  - Weakness: blocks any identifier publication and leaves #13's durability claims untested.

### Evaluation

| Criterion | Q5-A | Q5-B | Q5-C | Q5-D |
|---|---|---|---|---|
| Matches D-013 direction | yes | yes | no | partial |
| Operational cost | medium | high | none | none |
| Preservation on host loss | medium (escrow) | strong | none | none |
| Can be built without new institutions | yes | no | yes | yes |

### Recorded recommendation

**Q5-A.** Rationale: it is the smallest arrangement that actually keeps a persistent HTTPS
identifier persistent — a redirect layer, an alias map and snapshot escrow — and it can be hosted
on ordinary infrastructure by whoever holds the domain. Q5-B should be reconsidered only if the
project later needs an external preservation guarantee. Q5-C should be excluded because it
contradicts the approved direction.

If Q5-A is chosen, the normative identity deliverable (#13) must state the resolution behaviour
it relies on, and the operating procedure must define certificate renewal, monitoring, snapshot
cadence, escrow custody and the procedure for retiring an alias without breaking it.

## 8. Q6 — Allocation control in the interim

### Options

- **Q6-A — Owner-only allocation with an in-repository allocation log.** Until the authority is
  designated, only the owner allocates identifiers, and every allocation is recorded in a versioned
  log in the repository.
  - Strength: single accountable allocator; the log makes allocation auditable before any
    registry exists; no new process needed.
  - Weakness: concentrates authority in one person and depends on the owner being available;
    a manual log can drift from reality if it is not enforced by review.
- **Q6-B — Delegated maintainer allocation with review.** Maintainers may allocate under a
  published rule with a second-review requirement, recorded in the same log.
  - Strength: scales and survives owner unavailability; review catches collisions.
  - Weakness: allocates namespace authority before the authority is formally designated, which
    ADR-0006 clause 7 says contributors do not acquire merely by authoring; risks precedent that
    is hard to withdraw.
- **Q6-C — No allocation until the authority is designated.** Nothing is minted; all examples use
  reserved example namespaces or clearly marked placeholders, and the standard states that no
  identifier is allocated yet.
  - Strength: strictly consistent with D-013 and ADR-0006 clause 7; no authority is exercised
    before it exists; no identifier can become orphaned.
  - Weakness: #13 cannot publish concrete identifiers, so its examples stay illustrative.
- **Q6-D — Defer the allocation rule.** Record that allocation control is undefined and revisit
  at authority designation.
  - Strength: no cost.
  - Weakness: an undefined rule invites ad hoc allocation, which is the failure mode the
    prerequisite exists to prevent.

### Evaluation

| Criterion | Q6-A | Q6-B | Q6-C | Q6-D |
|---|---|---|---|---|
| Consistent with ADR-0006 clause 7 | partial | no | yes | partial |
| Auditable | yes (log) | yes (log) | n/a | no |
| Allows concrete examples | yes | yes | no | yes |
| Risk of premature authority | medium | high | none | medium |

### Recorded recommendation

**Q6-C.** Rationale: no authority has been designated, so no one may exercise allocation. The
current state already mints nothing, so Q6-C records the existing position rather than imposing a
new restriction, and it removes the risk that a convenience allocation becomes a precedent. If
the owner prefers to allow allocation before designation, Q6-A is the only defensible variant,
and it must be paired with a written statement that the allocation is provisional and revisable
without notice.

## 9. Recommendation summary

| Sub-decision | Recorded recommendation | Conditional on |
|---|---|---|
| Q1 Authority holder | Q1-B dedicated legal entity; Q1-A interim custodian only | entity formation |
| Q2 Succession | Q2-A charter clause, named successor class, credential escrow | Q1-B |
| Q3 Domain registration | Q3-B defensive registration now with lock, DNSSEC and transfer commitment | owner action; Q1-B for transfer target |
| Q4 Legal review | Q4-A before any public permanence commitment; Q4-B for base publication only | budget |
| Q5 Resolution | Q5-A minimal durable redirect layer with alias map and snapshot escrow | domain control |
| Q6 Interim allocation | Q6-C no allocation until the authority is designated | Q1 |

The recommendations are internally consistent as a set: Q3-B closes the immediate exposure,
Q6-C keeps the standard from exercising authority it does not have, Q1-B and Q2-A build the
durable holder, Q4-A reviews the commitments before they are published, and Q5-A gives the
identifiers somewhere to resolve to. Selecting only Q3-B without the rest is coherent as a
holding action but leaves the authority question open.

## 10. Interoperability and compatibility impacts

- **Third-party minting.** Without a designated authority, a third party cannot know who may
  allocate identifiers, whether a minted identifier is legitimate, or whom to ask about a
  collision. The options in Q1 and Q6 decide whether that ambiguity is resolved by an
  institution (Q1-B), an individual (Q1-A), an external body (Q1-C) or left standing (Q1-D).
- **Resolution dependence.** If the identifier base does not resolve, every external system that
  stores an ICS identifier stores a name that cannot be dereferenced. Q5 decides whether that
  remains true.
- **Alias and rename behaviour.** D-013's rename-preservation rule depends on an alias resolver.
  Without Q5, the rule is unenforceable in practice, and external systems that cached a retired
  name have no way to follow it.
- **Domain substitution risk.** If a third party registers the domain, the approved base becomes
  unusable and the project must either negotiate or reopen D-013. Q3 measures that risk directly.
- **Preservation.** External reliance on an identifier assumes the record survives host loss.
  Q5's escrow is the difference between a documented commitment and a claim.

## 11. Reversibility and migration

| Choice | Reversibility | Migration implication |
|---|---|---|
| Q1-A → Q1-B | high | transfer domain and credentials; publish the change of authority |
| Q1-B → Q1-C | medium | renegotiate stewardship; transfer assets; harder once identifiers exist |
| Q3-C → Q3-A/B | low if a third party registers the domain | may require buying the name or reopening D-013 |
| Q3-B → Q3-A | high | routine registrar transfer before identifiers are minted |
| Q5-C → Q5-A | medium | identifiers published without resolution need a resolver retrofitted |
| Q5-A → Q5-B | medium | redirect layer can front an agency registration |
| Q6-C → Q6-A/B | high | allocation simply begins later |

The dominant irreversible risk is Q3: an unregistered domain can be lost to a third party, and
that loss is not recoverable by project action alone. The second is publishing identifiers before
the authority and resolution exist, because non-reuse makes them permanent. Both are avoidable
without waiting for the full institutional build-out.

## 12. Downstream work affected

- **#13** — capability identity, uniqueness and namespacing: cannot be accepted while the
  namespace authority and legal ownership are unresolved. Its OD-02 brief already records this
  dependency.
- **#16** — separation of capability identity from implementation and release identity: can be
  drafted, but its identifier examples depend on Q6 and Q3.
- **#15, #14** — relationships, lifecycle and versioning: reference identifiers, so they inherit
  whatever resolution and allocation behaviour is chosen.
- **WS-02 through WS-06** — every later deliverable that cites a capability identifier inherits
  the base, the resolution behaviour and the allocation rule.
- **Catalog, registry, resolver and validator work** — out of scope for this milestone, but their
  feasibility depends on Q1, Q3 and Q5. None is authorized by this brief.
- **Repository governance** — a written authority and succession arrangement changes who may
  approve namespace-affecting changes, so `AGENTS.md` and the decision register are affected
  after a decision is recorded.

## 13. Consequence of deferral

Deferral is the current state, and it is honest: no authority, no registration, no resolution, no
published identifiers. It does not create a false claim. It does carry two costs. First, #13
cannot be accepted and the standard cannot claim a durable identity namespace. Second, the
unregistered domain stays available to anyone, which is the one cost that grows with time rather
than staying flat. Deferral is therefore acceptable only if it is recorded with a date, a review
trigger, and an explicit statement about the domain exposure — either that defensive registration
is authorized (Q3-B) or that the owner accepts the risk of losing the name (Q3-A or Q3-C,
recorded as accepted risk with a review trigger).

## 14. Explicit owner approval requested

On issue #61, the owner is asked to:

1. choose one option for each of Q1–Q6, or a combination, with a date and any conditions;
2. if deferring any part, record the dated deferral and the trigger that brings it back;
3. state whether defensive registration of `intelligentcapability.org` is authorized now
   (Q3-B) or the exposure is accepted until the authority is designated (Q3-A/Q3-C).

ATHENA will then record the choice as a dated `D-nnn` entry, update this register, and direct the
workstreams that depend on it. A recorded choice is direction for #13 and later work; it does not
by itself close #61, which also requires THEMIS review of the recorded governance state and APOLLO
verification that each prerequisite traces to evidence. If the owner selects Q1-D or Q3-C, the
correct outcome is an explicit written statement of the interim state, with no claim of ownership
or resolution.

## 15. References

- [Owner Decision Register](../OWNER-DECISIONS.md) — OD-03 and the other open decisions
- [D-013 — capability identifier strategy](../../DECISIONS.md) — approved direction, pending
  prerequisites
- [ADR-0006 — capability identifier strategy](../../adr/0006-capability-identifier-strategy.md) —
  proposed direction and unresolved administrative work
- [WS-01 capability ontology prior-art research](../../research/capability-ontology-prior-art.md)
  — §2 identifier schemes and the governance burden; §8 cross-cutting synthesis
- [ADR-0001 — independent standard and catalog](../../adr/0001-independent-standard-and-catalog.md)
- [ADR-0004 — ecosystem boundaries](../../adr/0004-ecosystem-boundaries.md)
- [`docs/ontology/README.md`](../../ontology/README.md) — WS-01 scope
- Issues #11 (research), #13 (identity semantics), #16 (identity separation), #61 (this
  decision), #5 (WS-01)

## 16. Owner decision record (2026-12-07)

**Owner approval:** [Issue #61 owner-decision record](https://github.com/anotherhale/intelligent-capability-standard/issues/61#issuecomment-7507253212). See [D-018 in the decision record](../../DECISIONS.md).

The owner accepted the following governance directions:

1. **Permanent authority:** An independent, dedicated namespace authority is the target. The founding organization may serve only as a temporary, formally constrained custodian until a qualified independent authority exists.
2. **Succession:** A governed succession process must define triggers, successor eligibility, independent review, public documentation, and narrowly scoped emergency custodianship. Succession transfers custodial authority, not the meanings of identifiers.
3. **Separation of responsibilities:** Namespace authority is distinct from legal ownership of domains/infrastructure and delegated operational control. Domain registration, hosting, or registry operation does not itself confer authority over ICS identifiers.
4. **Interim custody:** Custody must be formally documented, legally reviewed, periodically reviewed, explicitly limited, transferable, and supported by a transition plan. The custodian cannot unilaterally change namespace semantics or allocation policy.
5. **Resolution:** Authoritative identifiers are intended to use a persistent, publicly resolvable HTTPS namespace with human- and machine-readable records, versioned historical records, and continuity across migration or succession. Resolution failure does not invalidate an identifier.
6. **Allocation:** No authoritative identifiers are allocated until the permanent namespace authority is designated. Provisional identifiers must be unmistakable and non-authoritative; conversion requires ratification by the permanent authority.

**Still unresolved:** The original Q3 choice concerning registration of intelligentcapability.org is not selected. This decision does not register that domain or assert legal ownership/control. The full scope and timing of legal review for domain, trademark, liability, privacy, and permanence commitments also remain open. Legal review of the interim custody instrument is required.

**Authority and implementation boundary:** No permanent namespace authority is designated; no authoritative identifier is allocated or published; no registry/resolver implementation is authorized. The accepted directions authorize governance and normative drafting only. Where this section differs from the earlier recorded recommendations, this owner decision controls.

## 17. Provenance and limitations

- **Prepared by:** METIS (planning) with PROMETHEUS (research) input, coordinated by ATHENA.
- **Nature:** informative decision support. It takes no decision, creates no requirement, and
  allocates no identifier. It does not designate an authority, register a domain, or assert
  ownership or control.
- **Evidence:** the current-state table in §2.2 was produced by direct queries during this run
  (RDAP and DNS) and is timestamped. Registry and DNS state can change; the checks must be re-run
  before a decision is recorded. Research citations are drawn from the merged #11 research and
  add no new external factual claim beyond the two dated queries.
- **Limitation — not legal advice.** Nothing here is legal advice. Options involving entity
  formation, registration terms, trademark, liability and succession require qualified review
  (Q4) before they are relied on.
- **Limitation — institutional assumptions.** Q1-B, Q2-A and Q5-A assume the project can form or
  adopt an entity and operate a small service. If it cannot, Q1-D, Q3-B as a holding action and
  Q6-C remain coherent, but #13 cannot be accepted.
- **Limitation — single-harness review.** Any THEMIS or APOLLO pass recorded alongside this brief
  is a same-harness read-only pass unless a separate reviewer is named. That is not arm's-length
  independent review, and it is not certification.
- **Change control:** a decision recorded on #61 supersedes the relevant recommendation here;
  this brief is then retained as decision provenance rather than edited to match the outcome.
