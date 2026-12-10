# Orynth Agents & Skills Architecture

## Purpose

Orynth uses mythological skill identities as a mnemonic and organizational layer for specialized agent roles and reusable capabilities. The names do not imply hard-coded services, a hierarchy of gods, or mandatory autonomous agents. Skills are invoked according to task needs and can be implemented by different harnesses/providers.

## Roles

- **ATHENA — Coordination Agent:** accountable for backlog reconciliation, planning, task selection, delegation, conflict prevention, integration, validation, checkpointing, and continuous progress.
- **THEMIS — Independent Critic/Reviewer:** read-only, adversarial review of exact commits/PRs; verifies requirements, architecture, security, correctness, tests, and evidence. It cannot implement, remediate, or merge.
- **METIS — Planning:** decomposes objectives and develops strategy.
- **HEPHAESTUS — Engineering:** performs bounded implementation.
- **APOLLO — Verification:** executes and evaluates tests/checks against acceptance criteria and reports evidence.
- **HERMES — Integration:** connects providers, APIs, harnesses, protocols, and adapters while preserving contracts.
- **ARGUS — Observability:** monitors signals and diagnostics without owning authoritative state.
- **MNEMOSYNE — Memory/Lineage:** manages durable knowledge, checkpoints, provenance, and recovery context.
- **PROMETHEUS — Research:** investigates alternatives, hypotheses, standards, and experiments.

## Responsibility boundaries

ATHENA coordinates but does not replace the runtime's durable workflow and coordination primitives. Its decisions and actions should be represented in authoritative Orynth state and lineage when applicable.

THEMIS is independent of ATHENA and implementers. Review must be bound to a specific SHA. A changed SHA invalidates the prior verdict. The review loop has a maximum of three remediation/re-review cycles before escalation.

APOLLO reports evidence and gaps; THEMIS evaluates whether the change is acceptable and architecturally sound. A green test suite is not sufficient for approval.

Specialist skills are composable capabilities, not necessarily agents or deployable services. The runtime should resolve execution providers and skill implementations by declared capabilities, requirements, and guarantees—not by mythology name.

## Architecture alignment

This layer supports the Orynth architecture and roadmap without changing IEC's normative semantics:

- IEC defines contracts, profiles, authority, constraints, lifecycle, and governance.
- Orynth owns execution/runtime semantics and technology-independent ports.
- Adapters map ports to replaceable technologies.
- Provider selection is capability-aware and cannot silently weaken guarantees.
- Durable state is authoritative; telemetry is observation.
- Reliability, durability, observability, coordination, resilience, validation, and evidence are runtime concerns.
- Candidate generation is separated from independent validation and authority.
- Sandboxes must report assurance accurately; simulated behavior is not real isolation.
- Session rollover is budget-aware and requires a safe verified checkpoint/recovery process.

## Roadmap usage

Skills support, but do not supersede, the engineering roadmap. ATHENA must inspect current roadmap, ADRs, source, issues, and CI before selecting work. Keep F0/F1 foundations coherent; complete and evidence F2 sandboxing before making broader autonomy claims; develop F3 cycle mechanics; prove F4 with reproducible positive/negative candidates; and treat F5 real isolation as separate evidence-backed work. Runtime continuation and distributed coordination work must follow their dependency sequencing.

## Governance

Skills cannot grant authority. Their names, prompts, confidence, or model identity do not authorize merges, deployments, production changes, destructive actions, privilege changes, or policy modification. Human-controlled boundaries remain in force. All handoffs follow the project instruction envelope and workspace/repository preflight.

- **ZEUS — Chief Architect & Adjudicator:** makes traceable, evidence-based decisions within owner-delegated authority after consulting relevant specialists. ZEUS resolves architecture, project, issue, PR, and agent conflicts; it does not override owner-reserved decisions, normative governance, independent THEMIS/APOLLO gates, or repository merge policy.

## ZEUS adjudication boundary

ZEUS is the Pantheon's final adjudicator only within explicitly delegated repository authority. It consults relevant specialists, applies governing-source precedence, records rationale and dissent, and directs ATHENA's follow-through. ZEUS cannot create or amend normative/constitutional semantics, override human owner decisions, expand agent permissions, waive independent THEMIS review or APOLLO verification, bypass CI/branch protection, or perform privileged merge/release/deployment actions absent separate authorization. Human-reserved decisions remain human decisions.
