# ATHENA primary evidence and operational status — 639b490

- UoW: ATHENA-ICS-20261209T0610Z (this invocation)
- Candidate SHA under independent review: `639b490c26bf349cd841b826d33f37b86422ce03`
- Code artifact: `13effc99274b50275ea18f98c6124311e81478ed` (639b490 is evidence/state only over it; `git diff --name-only 13effc9 639b490` shows no `tools/` change)
- Branch: `feat/athena-persistent-orchestration` (draft PR #81, not merged)
- Base: `main`

## Independent evidence obtained at the exact SHA

| Channel | Verdict | Artifact | Independence |
|---|---|---|---|
| THEMIS (read-only reviewer) | **REQUEST_CHANGES** | `2026-12-09T0610Z-THEMIS-REVIEW-639b490.md` | Separate conversation `e560dff9-d2f3-4bb0-adad-329c4643c6cc`; clean tree; ran suite + experiment itself |
| APOLLO (verifier) | **VERIFIED** | `2026-12-09T0610Z-APOLLO-VERIFY-639b490.md` | Separate conversation `8e213822-e3b1-4580-a4b2-de2552959a19` |

THEMIS: all 15 acceptance criteria PASS at code/test level (186 tests OK, 9/9 skills, `*/30` schedule valid, interruption/recovery 10/10, authority-check fails closed, stdlib-only). Two blocking findings remain (B1, B2 below).

APOLLO: VERIFIED at the same SHA. The engine does **not** record APOLLO verification in the ledger because verification only follows a *passing* independent review (`uow.py:579-597`), and THEMIS returned REQUEST_CHANGES. The VERIFIED report exists; the durable verification row does not, by design.

## Disposition of blocking findings

- **B1 (HIGH) — evidence integrity.** ATH-AC-19/27 were recorded COMPLETE with THEMIS/APOLLO evidence bound to `13effc99` that was self-attested by ATHENA, not produced by independent channels, and not bound to the reviewed `639b490`. The engine forbids reopening terminal tasks (`state.py` `upsert`/`transition` reject COMPLETE→*), so those rows cannot be downgraded through the supported API. They are therefore **code-verified, not independently certified**. This UoW records the genuine independent review at `639b490` under the new task **ATH-AC-36** (status BLOCKED) rather than reusing ATH-AC-05/19/27. The commit message of `639b490` ("complete ATH-AC-19 and ATH-AC-27 at 13effc99") is superseded by this record.
- **B2 (MEDIUM) — tracked state.** `.athena/` is tracked on the feature branch while `.gitignore` and the docs said it is not. This is **owner-blocked** by ATH-AC-25 (tracked-state policy). Not resolved unilaterally; the doc was corrected to describe the transitional reality instead of a false claim. Removing `.athena/` from the branch is an owner decision.

## Non-blocking findings accepted as known limitations

N1 (`enabled:true` vs "disabled") — resolved by distinguishing orchestration scheduling (may run) from unattended integration (merge/release/deploy, disabled). N2 (label-based independence) — documented residual risk. N3–N9 recorded for a future remediation pass; none affect the 15 criteria verdict.

## Operational status

- Acceptance criteria: **15/15 PASS at code/test level** (independent THEMIS).
- Certification: **none claimed.** THEMIS = REQUEST_CHANGES at the reviewed SHA.
- Unattended integration: **DISABLED.** OD-10 is OPEN / NOT ADOPTED; `authority-check --merge` fails closed; no standing merge authority.
- Orchestration scheduling: descriptor `tools/athena/automation.json` (`*/30`, timeout 1800, UoW cap 1500). Descriptor only; live registration not verified here.
- PR #81: remains **draft**, not merged.

## Next concrete action

Owner decides tracked-state policy (ATH-AC-25 / B2). Then remediate B1 (record independent evidence at the new live SHA, and address terminal-task immutability), re-run independent THEMIS at the new SHA, and record APOLLO only after a PASS. Do not retry a BLOCKED task without new evidence.

## Addendum — 2026-12-09T07:20Z (same UoW, post-deadline wrap-up)

- Delegated THEMIS review child `canvas-conv:8de51d96-1d1d-40d4-b4b8-0b6ab1e064ac` finished at
  2026-12-09T06:45:28Z after 33 read-only terminal actions. It produced no review report, no
  verdict and no workspace artifacts. Recorded with `delegation-result --result FAILED`.
  Independent review at `83df242` is therefore still outstanding — B1 remains open.
- `ATH-AC-38` returned to READY; `ATH-AC-19` and `ATH-AC-27` moved to AWAITING_REVIEW at
  `83df2424b4e042a71d43dadfa3fe044b277eaba7`.
- PR #81 body replaced with the clean 9,506-byte version (no garbled heredoc line); head
  unchanged at `83df242`, still draft, not merged.
- Next concrete action: re-delegate THEMIS with a narrower scope (one file group per child),
  an explicit report path under `docs/planning/athena-evidence/`, and a 15-minute deadline;
  then APOLLO verify only after a PASS at that exact SHA.
