# Owner Decision Brief — OD-10 authority contradiction (ATH-AC-59)

- Decision: `ZEUS-20261209T2020Z-5570f3`
- Task: `ATH-AC-59`
- Artifact SHA: `efc17ac03c11fd7a25e063eeea1795d056c88e0f`
- Classification: reserved
- Authority: owner

This brief is published from a ZEUS adjudication. ZEUS classified the question as
owner-reserved and did not resolve it. ATHENA did not decide it, and no agent action
in this change adopts either reading.

## Decision required

Which authority statement governs ICS PR integration: the OD-10 register row
(`OPEN — NOT ADOPTED`) or the OD-10/OD-11 detailed sections plus
`docs/DECISIONS.md` D-023/D-024 recording an adopted standing delegation?

## Why existing authority is insufficient

Owner-reserved decision. Integration authority is an owner-reserved matter, so ZEUS
cannot resolve the contradiction under its delegated technical authority.

## Options

1. Keep OD-10 OPEN and correct the detailed sections plus D-023/D-024.
2. Adopt a bounded standing delegation and update the register row to match.
3. Other owner-directed resolution.

## Evidence

- `docs/planning/OWNER-DECISIONS.md` — register row OD-10 reads `OPEN — NOT ADOPTED`;
  the OD-10 and OD-11 detailed sections describe a bounded standing delegation.
- `docs/DECISIONS.md` — D-023/D-024 record the adopted delegation.
- The ATHENA engine stays fail-closed: it holds no merge authority regardless of how
  this is resolved.

## ZEUS rationale

The contradiction concerns owner-reserved integration authority, so ZEUS cannot
resolve it. Recommendation (non-binding): keep OD-10 OPEN and correct the detailed
sections plus D-023/D-024, preserving the engine's fail-closed posture.

## Scope of authorization requested

Only the decision above. This brief does not authorize a merge, release,
certification, deployment, or governance change.
