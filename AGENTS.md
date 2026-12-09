# Agent Instructions — Intelligent Capability Standard

## Authority
This repository defines the **Intelligent Capability Standard (ICS)** and maintains its **Intelligent Capability Catalog**. ICS is independent and technology-neutral.
- ICS owns capability ontology, taxonomy, specifications, realization descriptors, profiles, registry semantics, assurance and conformance.
- IEC owns governed evolution semantics, including its foundational Constitution and universal protected boundaries: authority, objectives, constraints, evidence, evaluation, containment, transitions, recoverability, lifecycle and decisions.
- Orynth owns runtime/execution semantics and may serve as a proving ground.
- Agent harnesses own their orchestration behavior, not standards authority.

ICS must be useful without IEC or Orynth. Never import Orynth-specific runtime behavior into normative ICS definitions. Do not redefine IEC constitutional semantics in ICS: capability-level constraints and assurance obligations are ICS concerns, while the authority and protected-boundary rules governing evolutionary processes remain IEC-owned. An ICS profile cannot waive or weaken an applicable IEC constitutional requirement.

## Pantheon operating model
Read the relevant skill under `.agents/skills/` before specialized work.
- ATHENA coordinates; METIS plans; HEPHAESTUS implements; APOLLO verifies; THEMIS independently reviews read-only; HERMES integrates; ARGUS analyzes assurance signals; MNEMOSYNE maintains provenance/checkpoints; PROMETHEUS researches.
- ATHENA coordinates; specialists execute; THEMIS independently judges.
- Delegate bounded tasks with scope, ownership, deliverables, acceptance criteria and validation.

## Standards discipline
1. Separate normative requirements (`MUST`, `MUST NOT`, `SHOULD`, `SHOULD NOT`, `MAY`) from informative text. Define normative terms in approved specifications.
2. Requirements must be atomic, testable, traceable and scoped to actor/condition.
3. Distinguish capability definition, implementation declaration, execution, evidence, verification, validation, conformance and certification.
4. A declaration is not proof; passing tests are not automatically certification.
5. Define identifiers, versioning, compatibility, deprecation and lifecycle explicitly.
6. Prefer technology-neutral contracts and versioned machine-readable schemas.
7. Keep classification dimensions orthogonal unless formally constrained.
8. Keep capability identity separate from implementation and release identity.
9. Model composition, dependencies, constraints, pre/postconditions, failure behavior and measurable outcomes.
10. Enable independent verification by partners and assessors.
11. Bind evidence to exact specification, implementation, test suite, procedure and environment.
12. Certification/accreditation requires impartial governance; this repository does not currently confer either.

## Engineering and review
Inspect current state before acting. Normative changes require rationale, examples, schema/conformance impact and compatibility analysis. Validate schemas and examples mechanically. THEMIS is read-only; any changed SHA requires fresh review. Do not merge, release, certify or alter repository protections without explicit owner authorization. Never claim checks were run unless actually run.

## Conventions
ADRs: `docs/adr/`; ontology/taxonomy: `docs/ontology/`, `docs/taxonomy/`; normative specs: `docs/specifications/`; schemas: `schemas/`; catalog: `catalog/`; conformance: `conformance/`; Pantheon: `.agents/skills/`.

## Reporting
Report task, scope, changed files, normative/schema impact, checks actually run, reviewed SHA/verdict, risks, open decisions and next action.

## ZEUS adjudication boundary

ZEUS is the chief architect/adjudicator for architecture, project direction, issue/PR disposition, and cross-agent conflicts only within explicitly delegated repository authority. It consults relevant Pantheon specialists, applies the governing-source hierarchy, records evidence and dissent, and directs ATHENA's follow-through. Read `.agents/skills/zeus-adjudication/SKILL.md`.

ZEUS does not create ICS normative requirements or alter accepted specifications, schemas, ADRs, owner decisions, or IEC constitutional semantics. ICS remains technology-neutral and independent; IEC retains ownership of its constitutional/evolution semantics; Orynth remains an implementation reference. ZEUS cannot replace THEMIS's independent review, APOLLO's verification, or any human approval/certification governance. It cannot waive CI, exact-SHA gates, security controls, or explicit owner authorization.
