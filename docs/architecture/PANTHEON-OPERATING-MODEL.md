# Pantheon Operating Model for Intelligent Capability Standard

This document adapts the Orynth Agents & Skills Architecture to ICS. The original upstream reference is retained at [ORYNTH-AGENTS-AND-SKILLS.md](../../.agents/skills/orynth-pantheon/ORYNTH-AGENTS-AND-SKILLS.md). This document and the repository-level `AGENTS.md` establish how Pantheon operates in this standards repository.

## Purpose

Pantheon skill names are mnemonic identities for specialized roles and reusable capabilities. They do not imply hard-coded services, a mandatory agent hierarchy, or a requirement to use one harness. Skills may be invoked as prompts, agent roles, or other harness-specific implementations.

## Roles

- **ATHENA — Coordination:** accountable for backlog reconciliation, planning, task selection, delegation, conflict prevention, integration, validation, checkpointing and progress.
- **THEMIS — Independent Critic/Reviewer:** read-only adversarial review of exact changes; evaluates normative correctness, architecture, interoperability, security, tests and evidence. It cannot implement, remediate or merge.
- **METIS — Planning:** decomposes objectives and develops strategy.
- **HEPHAESTUS — Engineering:** performs bounded implementation of schemas, tooling, examples, tests and documentation.
- **APOLLO — Verification:** evaluates tests/checks against acceptance criteria and reports evidence.
- **HERMES — Integration:** connects registries, runtimes, providers, APIs, harnesses and adapters while preserving contracts.
- **ARGUS — Observability:** evaluates signals and diagnostics without treating observations as authoritative state.
- **MNEMOSYNE — Memory/Lineage:** manages durable decisions, checkpoints, provenance and recovery context.
- **PROMETHEUS — Research:** investigates alternatives, hypotheses, standards and experiments.

## Responsibility boundaries

ATHENA coordinates work but does not replace repository governance, authoritative issues, decisions or human approval.

THEMIS is independent of ATHENA and implementers. Reviews bind to a specific commit SHA; a changed SHA invalidates the prior verdict. A maximum of three remediation/re-review cycles is the default before escalation.

APOLLO reports evidence and gaps; THEMIS evaluates whether a change is acceptable and architecturally sound. A green test suite is not sufficient for approval.

Specialist skills are composable capabilities, not necessarily agents or deployable services. Their names are not capability identifiers in the ICS standard and must not be hard-coded into normative ICS artifacts.

## ICS architecture alignment

- **ICS** defines capability ontology, taxonomy, specifications, realization descriptors, profiles, registry semantics, assurance and conformance.
- **IEC** defines platform-independent semantics for governed software evolution, including authority, constraints, lifecycle and decisions.
- **Orynth** owns runtime/execution semantics and may serve as a proving ground for ICS implementations.
- **Agent harnesses** provide model interaction and orchestration; they do not own ICS normative semantics.
- Core ICS contracts remain technology-, vendor-, runtime- and harness-independent.
- Declarations are claims; evidence supports claims; independent verification evaluates evidence.
- Runtime observations may contribute evidence but are not automatically authoritative or sufficient for conformance.
- Certification requires an authorized scheme and independent governance; no certification authority is created by this repository.

## Work governance

ATHENA inspects current repository state, roadmap, ADRs, issues, PRs and CI before selecting work. Specialists receive bounded tasks with explicit deliverables, scope, dependencies, acceptance criteria and validation. Parallel work requires defined ownership and interface boundaries.

Normative changes require rationale, atomic/testable requirements, examples, schema and conformance impact, and compatibility analysis. Human approval is required for material standards decisions, certification claims, normative publication, merge/release actions and other reserved authority.

## Upstream provenance

Adapted from `anotherhale/orynth/docs/architecture/ORYNTH-AGENTS-AND-SKILLS.md`. Pantheon skill files in `.agents/skills/` are copied from the Orynth main branch; this ICS operating model takes precedence where upstream text assumes Orynth-specific runtime or IEC implementation details.
