# ATHENA Coordination Checkpoint

Durable handoff for the continuous ATHENA coordination agent. This file is operational state, not a normative artifact. It must never contain credentials, tokens or secrets.

## Latest run

- **Run ID:** `ATHENA-ICS-2026-12-07T18:10Z`
- **Timestamp:** 2026-12-07T18:10Z (ICS-only coordination run)
- **Scope:** ICS — deliver the OD-07 (#45) profile-semantics decision brief and gate it; refresh this checkpoint. No normative drafting, no merge, no owner decision taken.
- **Repository:** `anotherhale/intelligent-capability-standard`
- **Main SHA:** `d83e78e533dcfcf1dd6a4ce5cfa8a1809957b00b` (unchanged; ATHENA merged nothing)
- **Active branch:** `docs/od07-profile-semantics-brief` (head `6d03d687ad49ec7e304338c040247373ba12a34e`); `docs/athena-checkpoint` (this file)
- **Open PRs and heads after this run:**
  - **#72** `docs/od07-profile-semantics-brief` @ `6d03d687ad49ec7e304338c040247373ba12a34e` — **NEW**; OD-07 brief for #45 + register update; THEMIS APPROVE_WITH_NOTES + APOLLO PASS (brief) / #45 criteria NOT MET, both at this SHA; **not merged**
  - **#71** `docs/od06-schema-designation-brief` @ `765d9725c477953656697d64bb4fe4d887070986` — OD-06 brief; gated; not merged
  - **#70** `docs/ws05-profile-composition-prior-art` @ `257770a59c6db25cf5e9250a35cf39eb24ecbc13` — WS-05 research for #39; gated; not merged
  - **#69** `docs/od05-vocabulary-governance-brief` @ `9e5a2731b87a012766c0ce55d2e20ac51e982e2d` — OD-05 brief; gated; not merged
  - **#68** `docs/ws04-realization-declaration-prior-art` @ `8613e81` — WS-04 research for #32; gated; not merged
  - **#67** `docs/ws03-spec-schema-prior-art` @ `93571e2` — WS-03 research for #25; gated; not merged
  - **#66** `docs/ws06-assurance-prior-art` @ `a1573a3` — WS-06 research for #46; gated; not merged
  - **#65** `docs/od02-identity-decision-brief` @ `5ed47be` — OD-02 brief; gated; not merged
  - **#57** `docs/ics-v0.1-backlog` @ `2ae769a` — backlog docs; gated; not merged
  - **#58** `docs/athena-checkpoint` (this PR) @ current head — checkpoint; not merged
- **Merged this run:** none
- **Checkpoint location:** this file; run summary mirrored on ICS #55
- **Checkpoint persistence:** branch `docs/athena-checkpoint` + PR #58; **not on `main`** (merge awaits OD-10)
- **Previous run:** `ATHENA-ICS-2026-12-07T17:40Z` (snapshot immediately below)

## Previous run snapshot — ATHENA-ICS-2026-12-07T17:40Z (OD-06 brief, PR #71)

- **Run ID:** `ATHENA-ICS-2026-12-07T17:40Z`
- **Timestamp:** 2026-12-07T17:40Z (ICS-only coordination run)
- **Scope:** ICS — deliver the OD-06 (#31) decision brief and gate it; refresh this checkpoint. No new normative drafting, no merge.
- **Repository:** `anotherhale/intelligent-capability-standard`
- **Main SHA:** `d83e78e533dcfcf1dd6a4ce5cfa8a1809957b00b` (unchanged; ATHENA merged nothing)
- **Active branch:** `docs/od06-schema-designation-brief` (work, committed `765d972`); `docs/athena-checkpoint` (this file)
- **Open PRs and heads after this run:**
  - **#71** `docs/od06-schema-designation-brief` @ `765d9725c477953656697d64bb4fe4d887070986` — **NEW**; OD-06 brief for #31 + register update; THEMIS APPROVE_WITH_NOTES + APOLLO VERIFIED_WITH_GAPS at this SHA; **not merged**
  - **#70** `docs/ws05-profile-composition-prior-art` @ `257770a59c6db25cf5e9250a35cf39eb24ecbc13` — WS-05 research for #39; gated; not merged
  - **#69** `docs/od05-vocabulary-governance-brief` @ `9e5a2731b87a012766c0ce55d2e20ac51e982e2d` — OD-05 brief + register; gated; not merged
  - **#68** `docs/ws04-realization-declaration-prior-art` @ `8613e81` — WS-04 research for #32; gated; not merged
  - **#67** `docs/ws03-spec-schema-prior-art` @ `93571e2` — WS-03 research for #25; gated; not merged
  - **#66** `docs/ws06-assurance-prior-art` @ `a1573a3` — WS-06 research for #46; gated; not merged
  - **#65** `docs/od02-identity-decision-brief` @ `5ed47be` — OD-02 brief; gated; not merged
  - **#57** `docs/ics-v0.1-backlog` @ `2ae769a` — backlog docs; gated; not merged
  - **#58** `docs/athena-checkpoint` (this PR) @ current head — checkpoint; not merged
- **Merged this run:** none
- **Checkpoint location:** this file; run summary mirrored on ICS #55
- **Checkpoint persistence:** branch `docs/athena-checkpoint` + PR #58; **not on `main`** (merge awaits OD-10)
- **Previous run:** `ATHENA-ICS-2026-12-07T00:11Z` (snapshot below; full report further down)

## Previous run snapshot — `ATHENA-ICS-2026-12-06T23:41Z`

- **Main SHA:** `d83e78e533dcfcf1dd6a4ce5cfa8a1809957b00b`
- **Work branch:** `docs/od05-vocabulary-governance-brief`
- **Delivered:** PR #69 (OD-05 decision brief + OWNER-DECISIONS register update) gated THEMIS APPROVE_WITH_NOTES / APOLLO VERIFIED_WITH_GAPS at `9e5a273`. Not merged.

## Run report — `ATHENA-ICS-2026-12-07T18:10Z`

**Recovery.** `main` at `d83e78e`, unchanged. Read this checkpoint from branch `docs/athena-checkpoint` (head `e8914a9`) and reconciled against GitHub: #72 did not exist; #57/#58/#65-#71 open and unmerged; owner has still not answered OD-02 (#13), OD-03 (#61), OD-06 (#31), OD-07 (#45) or OD-10 (merge authorization). No coordination lock file present; recorded `run_id=ATHENA-ICS-2026-12-07T18:10Z`.

**UOW selected and completed.** Issue #45 / OD-07 (WS-05) — the next unstarted mandated owner-decision brief, and the one the prior run named as recommended. Dependency-safe: informative only, grounded in WS-05 research (#39, PR #70).

**Delivered. PR #72** (`docs/od07-profile-semantics-brief`, head `6d03d68`):
- `docs/planning/decision-briefs/OD-07-profile-semantics.md` — new, informative, 391 lines, 16 sections, 23 option blocks. Six sub-decisions: Q1 inheritance/extension, Q2 conflict-resolution authority, Q3 partial-profile validity, Q4 composition semantics, Q5 standards/runtime boundary, Q6 profile identity.
- `docs/planning/OWNER-DECISIONS.md` — OD-07 `OPEN` -> `OPTIONS PREPARED`; brief linked; recommendations recorded; change-log row.

**Remediation during the run.** THEMIS-style read of the first commit (`915868c`) found the brief overstated prior art (attributed first-class profile identity/version to H.264 and XSD; research §1 attributes it to FHIR and OGC). Corrected, plus an explicit Q1-A/Q3-B reconciliation sentence; amended and force-pushed to `6d03d68`. Both gates were then run against `6d03d68`; the `915868c` state was never gated.

**Gates at `6d03d68`** (same-harness read-only; not arm's-length): THEMIS `APPROVE_WITH_NOTES`, 0 blocking (N1: who may declare a precedence rule — tie to OD-03; N2: "relaxation" wording in Q2-B; N3: restate Q1-A/Q3-B together in the ADR). APOLLO `PASS` for the brief / `#45 criteria NOT MET` (diff 2 files, diff-check clean, 16 sections, 23 options, 0 uppercase RFC 2119, 0 `ICS-*-NNN`, 0 Orynth/IEC mentions, 14/14 relative links, register updated). No CI exists; none claimed.

**GitHub state updated.** #45 decision-request comment with the six options and couplings; #9 WS-05 parent sync (all children blocked, nothing complete).

**Unfinished / blocked.** No partial work. #45 awaits the owner decision; ADR-0010 not started by design. All nine prior PRs plus #72 remain gated on OD-10. Risk: checkpoint still lives only on PR #58, not `main`.

**Next eligible UOW.** OD-08 (#52) certification-scheme governance is the next unstarted mandated brief; it must state plainly that no certification scheme or authority exists. Alternative: OD-09 (#48) is already `OPTIONS PREPARED`, so no rework there.

**Restart.** `git fetch origin`, read this file, verify against GitHub, then take OD-08 (#52). Checkpoint persisted on `docs/athena-checkpoint` (PR #58).

## Run report — `ATHENA-ICS-2026-12-07T17:40Z`

**Recovery.** `main` at `d83e78e`, unchanged. Read this checkpoint from branch `docs/athena-checkpoint` (head `fccd0d7`) and reconciled against GitHub: #71 did not exist; #57/#58/#65-#70 open and unmerged; issue #61 (namespace authority) open; owner has not answered OD-02 (#13), OD-03 (#61), OD-06 (#31) or OD-10 (merge authorization). No coordination lock file present; created `run_id=ATHENA-ICS-2026-12-07T17:40Z` and released at end of run.

**UOW selected and completed.** Issue #31 / OD-06 (WS-03) — the only open owner-decision issue whose mandated brief had not yet been prepared (OD-02/OD-03/OD-05 briefs already delivered; OD-07/OD-08/OD-09 also open). Not blocked by any dependency: the brief is informative and depends only on prior-art research, which exists (#25, PR #67).

**Delivered. PR #71** (`docs/od06-schema-designation-brief`, head `765d972`):
- `docs/planning/decision-briefs/OD-06-schema-designation.md` — new, informative, 16 sections, 22 option blocks. Six sub-decisions (Q1 normative status, Q2 canonical serialization, Q3 schema language, Q4 prose/schema relationship, Q5 extension and compatibility, Q6 validation reproducibility) with options and recorded recommendations.
- `docs/planning/OWNER-DECISIONS.md` — OD-06 `OPEN` -> `OPTIONS PREPARED`; brief linked; recommendations recorded; change-log row.

**Gates at `765d972`** (same-harness read-only; not arm's-length): THEMIS APPROVE_WITH_NOTES (0 blocking; notes: independence limitation, unmerged #25 source, Q3 conditional on #26, Q5 must reconcile with OD-05, Q4 depends on OD-04); APOLLO VERIFIED_WITH_GAPS (diff 2 files, diff-check clean, 16 sections, 22 options, 0 uppercase RFC 2119, 0 ICS ids, relative links resolve; gaps: no arm's-length review, no CI, #25 unmerged with `(verify)` dates).

**Unfinished / blocked.** Nothing partial in this run. OD-06 awaits an owner decision on #31. All prior PRs remain gated on OD-10.

**Next eligible UOW.** Next unstarted owner-decision brief: OD-07 (#45 profiles), OD-08 (#52 certification governance) or OD-09; else the next unstarted WS research issue. Recommended: OD-07 (#45), since WS-05 research (#39, PR #70) now grounds it.

**Restart.** `git fetch origin`, read this file, verify against GitHub, then select the next unstarted decision brief. Checkpoint persisted on `docs/athena-checkpoint` (PR #58).

## Run report — `ATHENA-ICS-2026-12-07T00:11Z`

**Recovery.** `main` at `d83e78e`, unchanged. Read this checkpoint from branch `docs/athena-checkpoint` (head `609fe6e`) and reconciled against GitHub: #70 did not exist; #57/#58/#65/#66/#67/#68/#69 open and unmerged; no PR touched `docs/research/profile-composition-prior-art.md` or `docs/profiles/README.md`. No coordination lock file was present at start, so this run created it (`run_id=ATHENA-ICS-2026-12-07T00:11Z`) and released it at end of run. The owner has still not answered OD-02 (#13), OD-03 (#61) or OD-10 (merge authorization).

**UOW selected and completed.** Issue #39 (WS-05 research) — unstarted, dependency-free ("may start immediately"), and the prerequisite for #40, #42 and the OD-07 (#45) brief. WS-05 had no artifacts at all, so this advances a workstream with zero prior work rather than adding to an already-queued review backlog.

**Delivered. PR #70** (`docs/ws05-profile-composition-prior-art`, head `257770a`):
- `docs/research/profile-composition-prior-art.md` — new, 221 lines, informative. Six comparison areas (profiles as constrained subsets; capability selection; feature models and constraint composition; dependency resolution and conflict detection; operational/context/autonomy/assurance profiles; composition semantics), each with an Observation and a Disconfirming-evidence paragraph. Plus 8 cross-cutting failure modes, implications for #40–#45, 6 owner questions, a 37-row source register and a non-transfer statement.
- `docs/profiles/README.md` — "Research inputs" link (+4).
- #39 and #9 comments — delivery, verdicts, acceptance-criteria status, workstream sync.

**Gates (same-harness, not arm's-length; both at exact head `257770a`).**
- THEMIS: APPROVE_WITH_NOTES, 0 blocking. Notes: 16 `(verify)` citations stay marked; §5 is interpretation; the OSGi comparison depends on OD-02; the conflict-strategy choice belongs to OD-07.
- APOLLO: VERIFIED_WITH_GAPS. 12/12 mechanical checks pass (below). Gaps: 16 unverified dates/editions; no arm's-length review; no CI; no source-tier column.

**Validation actually run at `257770a`.** Diff limited to 2 declared files; 221 lines; 12 `##` sections; 7 tables; 6/6 Observation and 6/6 Disconfirming-evidence paragraphs; 37 source rows; 16 `(verify)` marks disclosed; 0 uppercase RFC 2119 keywords; 0 `ICS-*-NNN` identifiers; 1/1 relative link resolves; `git diff --check` clean. No CI exists (no `.github/workflows`) and `main` has no branch protection, so no CI result is claimed.

**PR body incident (ARGUS).** The first `gh pr create` body was corrupted by shell/heredoc mangling (repeated fragments), the same failure that affected PR #68 on 2026-12-06. The body was rewritten from a file created outside the shell and replaced with `gh pr edit`; the file content itself was never affected. **Next invocation: write PR/issue bodies with the file editor, not shell heredocs, then `gh ... --body-file`.**

**Not done, deliberately.** Nothing merged (OD-10 open). #39 not closed (citation-currency pass and arm's-length review outstanding). #9 not closed (children #40–#45 unstarted). No profile class, inheritance rule, conflict strategy, schema or resolver adopted. No owner question in §9 answered.

**Next eligible UOW.** (a) OD-06 (#31) brief assembled from the #25 research register; (b) OD-08 (#52) brief assembled from the #46 research; (c) citation-currency pass on the #25/#32/#39/#46 registers; (d) OD-07 (#45) brief can now be drafted from #39 §4/§6/§9 once the owner is ready to decide; (e) owner action on OD-02, OD-03 and OD-10 remains the highest-leverage unblock.

## Run report — `ATHENA-ICS-2026-12-06T23:41Z`

**Recovery.** `main` at `d83e78e`, unchanged. Read this checkpoint from branch `docs/athena-checkpoint` and reconciled against GitHub: #56 merged; #57/#58/#65/#66/#67/#68 open and unmerged; no PR yet for OD-05. The coordination lock held at start was stale (an idle leftover PID from a prior workspace shell, not an active ATHENA); this run took it over as `ATHENA-ICS-2026-12-06T23:41Z`. Owner has still not answered OD-02 (#13) or OD-10 (merge authorization).

**UOW selected and completed.** Prepare the mandated OD-05 decision brief (#21) — the last dependency-eligible owner decision with no brief (OD-06/07/08 also lack briefs; OD-07 needs the unstarted WS-05 #39 research; OD-06/08 depend on #25/#46 which are themselves open, so a brief can be assembled but the OD-05 brief is the cleanest bounded unit). Directive §6 requires a brief for every unresolved decision; OD-05 was `OPEN`.

**Delivered. PR #69** (`docs/od05-vocabulary-governance-brief`, head `9e5a273`):
- `docs/planning/decision-briefs/OD-05-vocabulary-governance.md` — new, 285 lines, informative. Six sub-decisions (Q1 open/closed, Q2 extension namespaces, Q3 deprecation, Q4 versioning, Q5 external mapping, Q6 dimension-set mutability), 3 options each with a recorded recommendation; interoperability/compatibility and reversibility/migration impacts; downstream work; deferral consequence; explicit owner-approval request. Built on merged #19 research + ADR-0002; no new external factual claim.
- `docs/planning/OWNER-DECISIONS.md` — OD-05 `OPEN` → `OPTIONS PREPARED`, brief linked, recommendations recorded; OD-10 context reconciled to the merged state; change-log row added.

**Gates (same-harness, not arm's-length; both at exact head `9e5a273`).**
- THEMIS: APPROVE_WITH_NOTES, 0 blocking. Notes: independence limitation disclosed in §16; OD-10 wording lacks PR number; Q2-A deliberately independent of OD-03 (#61) and must reconcile if URI extensions chosen; Q4-B "machine-readable" constrained by OD-06 (#31). Brief takes no decision, allocates no identifiers, imports no Orynth/IEC/runtime behaviour, does not contradict ADR-0002.
- APOLLO: VERIFIED_WITH_GAPS. Diff limited to 2 files (+317/−21); `git diff --check` clean; 0 uppercase RFC 2119 keywords; 0 `ICS-*-NNN` identifiers; 16 `##` sections; 18 option blocks (6×3); relative links resolve. Gaps: no arm's-length review; no CI (no `.github/workflows`); register snapshot is point-in-time.

**Coordination lock.** Stale lock taken over at start (run_id `ATHENA-ICS-2026-12-06T23:41Z`, PID 36259); released at end of run.

**Not done, deliberately.** Nothing merged (OD-10 open). #21 not closed (owner decision + #20 dependency). No normative text, schema, catalog, registry or runtime work. No owner question answered.

**Next eligible UOW.** (a) OD-06 (#31) brief assembled from merged #25 research; (b) OD-08 (#52) brief assembled from merged #46 research; (c) OD-07 (#45) blocked on unstarted WS-05 #39 research; (d) citation-currency pass on the #25/#32/#46 registers; (e) owner action on OD-02 and OD-10 remains the highest-leverage unblock.

## Run report — `ATHENA-ICS-2026-12-06T23:12Z`

**Recovery.** `main` at `d83e78e`, unchanged. Read this checkpoint from branch `docs/athena-checkpoint` and reconciled against GitHub: #56 MERGED; #57/#58/#65/#66/#67/#68 open and unmerged. No coordination lock file was present at start, so this run created and held it. The owner has not answered OD-02 (#13) or OD-10 (merge authorization).

**UOW selected and completed.** Review-gate the backlog artifact (PR #57) — the top "next eligible" item from the 22:40Z run. This adds no new WIP and closes a real review gap on the artifact that #55 depends on.

**Delivered.**
- PR #57 remediation: removed 13 trailing-whitespace lines across `docs/backlog/ICS-V0.1-BACKLOG.md` and `docs/backlog/COORDINATION-REPORT.md` with no content change. New head `2ae769a0c9c6bacce20a39195efff397de6c3ce5` (was `4225fd21`).
- PR #57 gates posted at `2ae769a`, both bound to that exact SHA:
  - THEMIS: APPROVE_WITH_NOTES, 0 blocking. Notes: in-report THEMIS record is same-run and not independent; §2 pins a historical `main`; one process-level `MUST NOT`; WS-06 index ordering.
  - APOLLO: VERIFIED_WITH_GAPS. Structural checks pass; gaps are the unverifiable snapshot hash, no arm's-length review, unresolved owner decisions, no CI.
- PR #68 body repaired (the description contained duplicated/corrupted sentences; the document itself was clean).

**Validation actually run at `2ae769a`.** `gh pr diff --name-only` = 2 added files; `git diff --check` clean; 50 dependency-map entries; 73 blocked-by edges; 0 cycles (DFS); 0 duplicate keys; issues #11–#54 all referenced (44 subordinate; 43 open + #17 closed); milestone = 51 issues (50 + #55); required issue sections present (#20, #39); anchor targets exist; 0 `ICS-*-NNN` identifiers; 1 process-level `MUST NOT`. No CI exists (no `.github/workflows`) and `main` has no branch protection (API 404), so no CI result is claimed.

**Not done, deliberately.** Nothing merged (OD-10 owner merge authorization still open). #57 and #58 not closed. No new research started. No owner question answered. #13 remains blocked on OD-02.

**Next eligible UOW.** (a) Citation-currency pass on the #25/#32/#46 registers, removing `(verify)` only where confirmed; (b) WS-05 #39 prior-art research (still unstarted, dependency-free); (c) decision briefs for OD-05 (#21), OD-06 (#31), OD-07 (#45), OD-08 (#52); (d) owner action on OD-02 and OD-10 is the highest-leverage unblock.

## Run report — `ATHENA-ICS-2026-12-06T22:40Z`

**Recovery.** `main` at `d83e78e`, unchanged. Read this checkpoint from branch `docs/athena-checkpoint` and reconciled against GitHub: #56 MERGED; #57/#58/#65/#66/#67 open and unmerged; #68 did not exist. No coordination lock file was present at start (the prior run released it), so this run created and held the lock. The owner has not yet answered OD-02 (#13) or OD-10 (merge authorization).

**UOW selected and completed.** Issue #32 (WS-04 research, "may start immediately", dependency-free, unstarted). It advances an entirely unstarted workstream and unblocks #33. No open PR touched `docs/research/realization-declaration-prior-art.md` or `docs/implementation-models/README.md`.

**Delivered. PR #68** (`docs/ws04-realization-declaration-prior-art`, head `8613e81`):
- `docs/research/realization-declaration-prior-art.md` — 206 lines, informative. Six comparison sections (supplier/conformity declarations; attestation and provenance frameworks; SBOM and component identity; model/system/capability documentation; signature/transparency/revocation; agent/tool/skill manifests), each with an Observation and a Disconfirming-evidence paragraph. §7 nine cross-cutting failure modes; §8 implications for #33–#38; §9 six owner questions; §10 a 35-source register; §11 non-transfer statement.
- `docs/implementation-models/README.md` — "Research inputs" link (+4).

**Gates (same-harness, not arm's-length; both at exact head `8613e81`).**
- THEMIS: APPROVE_WITH_NOTES, 0 blocking. Conditions: 35 `(verify)` marks must stay until confirmed; source dates/editions need APOLLO confirmation before #32 acceptance; non-transfer statement present.
- APOLLO: VERIFIED_WITH_GAPS. Mechanical checks all pass (below). Gaps: source dates/editions not re-fetched; no arm's-length review; no CI.

**Validation actually run at `8613e81`.** 206 lines; 12 `##` sections; 6 comparison tables; 6/6 Observation and 6/6 Disconfirming-evidence paragraphs; 35 source rows; 35 `(verify)` marks disclosed; 0 uppercase RFC 2119 keywords; 0 `ICS-*-NNN` identifiers; 0 broken relative links; `git diff --check` clean; PR files limited to the two declared paths. No CI exists and `main` has no branch protection.

**Coordination lock.** No lock file existed at start. This run created it (`run_id=ATHENA-ICS-2026-12-06T22:40Z`) and released it at end of run.

**Not done, deliberately.** Nothing merged (OD-10 owner merge authorization still open). #32 not closed (citation-currency pass and arm's-length review outstanding). #8 not closed (child issues #33–#38 remain). No declaration, attestation or BOM format adopted. No owner question in §9 answered. #57 and #58 still ungated.

**Next eligible UOW.** (a) Gate PR #57 (backlog) and #58 (checkpoint) with THEMIS/APOLLO; (b) citation-currency pass on the #25/#32/#46 registers, removing `(verify)` only where confirmed; (c) WS-05 #39 prior-art research (still unstarted, dependency-free); (d) OD-06 (#31) brief assembled from #25 §9; (e) nothing in WS-04 may become normative until #33 prerequisites and owner decisions are recorded.

## Run report — `ATHENA-ICS-2026-12-06T22:16Z`

**Recovery.** `main` at `d83e78e`, unchanged. Read this checkpoint from branch
`docs/athena-checkpoint` and reconciled against GitHub: #56 MERGED, #57/#58/#65/#66 open and
unmerged, #67 did not exist. Work branch `docs/ws03-spec-schema-prior-art` carried one uncommitted
research draft from the previous invocation; that draft was the restart point.

**UOW selected and completed.** Issue #25 (WS-03 research, "may start immediately",
dependency-free). The prior invocation had already drafted
`docs/research/specification-schema-prior-art.md` but had not committed it. This run verified,
corrected, committed and delivered it rather than restarting the work.

**Delivered. PR #67** (`docs/ws03-spec-schema-prior-art`, head `93571e2`):
- `docs/research/specification-schema-prior-art.md` — 209 lines, informative. Sections: scope and
  method; service/API descriptor formats (OpenAPI 3.1, AsyncAPI, WSDL 2.0, TOSCA 2.0,
  Protobuf/gRPC, RAML); interface and interaction contracts (abstract WSDL, OpenAPI operations,
  CloudEvents, OWL-S/SAWSDL IOPE, OSLC, MCP tool definitions); documentation conventions (Model
  Cards, Datasheets, FactSheets, ISO/IEC/IEEE 42010, CycloneDX/SPDX); schema languages and
  validation (JSON Schema 2020-12, XSD 1.1, SHACL, CDDL, LinkML); versioning, compatibility and
  extension practice; quality-attribute and measurable-outcome models; seven cross-cutting failure
  modes; §8 implications for #26–#31; §9 seven owner questions; §10 a 35-source register; §11
  non-transfer statement. Six comparison sections each carry an Observation and a
  Disconfirming-evidence paragraph.
- `docs/specifications/README.md` — "Research inputs" link (+4).
- **#25 and #7 comments** — delivery, gate verdicts and remaining acceptance criteria.

**Gates (same-harness, not arm's-length; both at exact head `93571e2`).**
- THEMIS: APPROVE_WITH_CONDITIONS, 0 blocking. T-1 (31 `(verify)` citations must stay marked until
  confirmed), T-2 (source register needs a primary/secondary/vendor tier column) are conditions on
  later normative reuse, not merge blockers. T-3–T-5 accepted with flags; T-6 resolved in-run.
- APOLLO: VERIFIED_WITH_ONE_GAP. 10/10 mechanical checks pass. Gap: citation currency — 31 of 35
  register entries not re-fetched.

**Remediation applied in-run.** Head `cc61774` contained an unsourced empirical claim ("studies of
published model cards report frequent omission"). It was replaced with a mechanism statement that
requires no citation, the commit amended, and the branch force-pushed to `93571e2` before either
gate ran. Both verdicts bind only to `93571e2`.

**Validation actually run at `93571e2`.** PR head re-confirmed equal to reviewed SHA after the
force-push; `git diff --cached --check` clean; diff limited to the two declared files (+213/−0);
0 uppercase RFC 2119 keywords; 0 `ICS-*-NNN` identifiers; 12 sections; 6 comparison tables; 6/6
Observation and 6/6 Disconfirming-evidence paragraphs; 35 source rows; 31 `(verify)` marks
disclosed; 0 broken relative links in both changed files. No CI exists and `main` has no branch
protection, so no CI result is claimed.

**Coordination lock (ARGUS finding).** `~/.openhands/agent-canvas/maintenance/athena-coordination.lock` still held the 20:14Z run's entry (PID 66255) when this run started. That PID was dead, and the 21:14Z and 22:00Z runs neither reclaimed nor released it. This run took over the stale lock, recorded itself in it, and released it at end of run. Next invocation must treat a dead-PID lock as stale and take over rather than skip work.

**Not done, deliberately.** Nothing merged (OD-10 owner merge authorization still open). #25 not
closed (citation-currency pass and arm's-length review outstanding). #7 not closed (child issues
#26–#31 remain). No schema, serialization policy, dialect or tooling adopted. No owner question in
§9 answered.

**Next eligible UOW.** (a) Citation-currency pass on #25's register plus the #66 and #67 registers,
then remove `(verify)` only where confirmed; (b) WS-04 #32 and WS-05 #39 prior-art research, both
still unstarted and dependency-free; (c) OD-06 (#31) brief can now be assembled from #25 §9 plus
the WS-03 research; (d) gate #57 (backlog) which has no review verdicts; (e) nothing in WS-06 may
proceed to requirements until OD-09/F1 is decided.

## Run report — `ATHENA-ICS-2026-12-06T22:00Z`

**Recovery.** `main` at `d83e78e`. Read the prior checkpoint (from branch `docs/athena-checkpoint`),
reconciled against GitHub: PR #56 is already MERGED (directive §8 priority satisfied by owner
action), and #57, #58, #65 remain open and unmerged. No checkpoint exists on `main`. Issue #13
remains open pending the owner's Q1–Q4 decision on OD-02 (PR #65).

**UOW selected.** Issue #46 (WS-06 research), explicitly marked "may start immediately" and
dependency-free. It advances an entirely unstarted workstream and unblocks #47–#54. No open PR
touched `docs/research/assurance-certification-prior-art.md` or `docs/assurance/README.md`.

**Delivered.** **PR #66** (`docs/ws06-assurance-prior-art`, head `a1573a3`):
- `docs/research/assurance-certification-prior-art.md` — 218 lines, informative. Seven comparison
  sections (conformity-assessment chain; certification scheme design; graded assurance levels;
  structured assurance cases; independence/impartiality; self-declaration and failure modes; AI
  frameworks), each with an Observation and a Disconfirming-evidence paragraph; §8 implications for
  WS-06; §9 owner questions Q1–Q7; §10 a 28-source register; §11 non-transfer statement.
- `docs/assurance/README.md` — "Research inputs" link.
- **#46 comment** — delivery, gate verdicts and remaining acceptance criteria.

**Gates (same-harness, not arm's-length — both at exact head `a1573a3`).**
- THEMIS: APPROVE_WITH_NOTES, 0 blocking. T1 (22 `(verify)` dates disclosed), T2 (EAL
  characterisation), T3 (EU AI Act non-transfer conclusion) all LOW non-blocking.
- APOLLO: VERIFIED_WITH_GAPS, 12/12 mechanical checks pass, 0 fail. Gaps: source dates not
  re-fetched, no arm's-length review, no CI.

**Validation actually run at `a1573a3`.** PR head re-confirmed equals reviewed SHA after final
push; `git diff --check main...HEAD` clean; diff limited to the two declared files (+222/−0);
0 broken relative links; 0 uppercase RFC 2119 keywords; 0 `ICS-*-NNN` identifiers; 12 sections;
7 comparison sections with 7/7 Observation and 7/7 Disconfirming paragraphs; 28 source rows;
22 `(verify)` marks disclosed. No CI exists and `main` has no branch protection.

**Not done, deliberately.** Nothing merged (no owner merge authorization). #46 not closed (source
dates and arm's-length review outstanding). #57 and #58 still ungated. No assurance level, scheme or
owner decision adopted.

**Next eligible UOW.** (a) Gate PR #57 (backlog) and #58 (checkpoint) with THEMIS/APOLLO; (b) once
the owner records Q1–Q4 on #13, draft normative `docs/ontology/identity.md`; (c) WS-02 #20
classification dimensions is eligible after #19 (merged); (d) #47 WS-06 normative model is now
partially unblocked by #46 research but still awaits owner decisions.

## Run report — `ATHENA-ICS-2026-12-06T21:14Z`

**Recovery.** `main` at `d83e78e`. Owner had merged #56/#59/#60/#62/#63/#64; #57 and #58 remain
open and ungated. The directive's §8 priority (gate PR #56) is already satisfied by owner action.
Issue #13 is still open because OD-02 had no decision brief, so the owner had nothing to decide
against.

**UOW selected.** Prepare the OD-02 decision brief (METIS/PROMETHEUS), which §6 explicitly
requires for every unresolved decision and which unblocks the foundational #13. Dependency-eligible
and conflict-free: no open PR touches `docs/planning/decision-briefs/` or `OWNER-DECISIONS.md`.

**Delivered.**
- **PR #65** (`docs/od02-identity-decision-brief`, head `5ed47be`):
  - `docs/planning/decision-briefs/OD-02-capability-identity-semantics.md` — informative brief
    with four sub-decisions (Q1 identifier grammar, Q2 version identity, Q3 alias/resolution, Q4
    identity-coupled relationships), each with options, a recorded recommendation, rationale,
    interoperability and reversibility impact; plus downstream work, deferral consequence and an
    explicit owner-approval request.
  - `docs/planning/OWNER-DECISIONS.md` — OD-02 `OPEN` → `OPTIONS PREPARED`, brief linked,
    recommendation recorded, change-log row added.
- **#13 comment** — owner decision request with the option table and link to the brief.

**Gates (same-harness, not arm's-length — both at exact head `5ed47be`).**
- THEMIS: APPROVE_WITH_NOTES, 0 blocking. T1 (MEDIUM, time-ordered token metadata leak) and T3
  (LOW, supersession overlap with #14) remediated in `5ed47be`; T2/T4/T5 non-blocking.
- APOLLO: VERIFIED_WITH_GAPS, 12/12 mechanical checks pass, 0 fail. Gaps: no arm's-length review,
  no owner decision, no CI.

**Validation actually run at `5ed47be`.** `git diff --check` clean; diff limited to the two
declared files (+320/−6); 0 broken relative links (5 brief links + 1 register link); 0 uppercase
RFC 2119 keywords in the brief; 0 new `ICS-*-NNN` identifiers (only `ICS-ONT-009`/`010`
references); 14/14 sections and all 9 required brief elements present; PR head re-confirmed equals
the reviewed SHA after the final push. No CI exists and `main` has no branch protection.

**Not done, deliberately.** Nothing merged (no owner merge authorization for #65; #57/#58 still
ungated). No owner decision taken. #13, #12, #17 not closed. ADR-0006/ADR-0007 remain Proposed.
No normative `docs/ontology/identity.md` drafted (gated on the owner's Q1–Q4 choice).

**Next eligible UOW.** (a) Gate PR #57 (backlog) and #58 (checkpoint) with THEMIS/APOLLO and merge
if owner-authorized; (b) once the owner records Q1–Q4 on #13, draft the normative
`docs/ontology/identity.md`; (c) #46 WS-06 research is eligible if the identity path stays blocked.

## Run report — `ATHENA-ICS-2026-12-06T20:49Z`

**Recovery.** `main` at start `7e02171` (#56/#59/#63/#64 already merged by owner). Read the
prior checkpoint, reconciled local tracking refs against GitHub PR heads (explicit
`git fetch origin 'refs/heads/*:refs/remotes/origin/*'`; the default refspec had left
`origin/docs/*` stale), and confirmed #60 `fd1f66b` and #62 `d5df93f` both MERGEABLE.

**UOW.** Integration + review recovery: run THEMIS/APOLLO gates at exact SHAs, merge #60 then
#62 under expected-head-SHA protection.

**Delivered.**
- **#60** gates posted at `fd1f66b` (THEMIS APPROVE non-blocking, APOLLO VERIFIED). Merged with
  `--match-head-commit fd1f66b`; main → `93f976c`.
- **#62** reconciled against new main: merged `main` into branch, resolved
  `docs/ontology/README.md` conflict keeping the #59 prior-art link, #60 terminology/traceability
  links and #62's definition/examples links; corrected stale merge-state references (PR #59/#60
  now on `main`; ADR-0007 still Proposed so identifiers provisional). Pushed `913a780`.
- **#62** gates posted at `913a780` (THEMIS APPROVE non-blocking, APOLLO VERIFIED). Merged with
  `--match-head-commit 913a780`; main → `d83e78e`.

**Gates (self-review, not arm's-length — recorded as such).** APOLLO mechanical at each exact
SHA: 0 broken relative links; #60 10 unique `ICS-XC` ids / 10 verification lines; #62 12 unique
`ICS-ONT` ids / 12 verification lines; `git diff --check` clean; diffs limited to declared files.
THEMIS: requirements atomic, actor/condition-scoped, each with verification + trace; normative
separated from informative; no owner decision taken on the owner's behalf; open granularity and
DOMAIN-MODEL outcome-count conflicts recorded, not settled.

**Not done, deliberately.** #58 and #57 left unmerged (no THEMIS/APOLLO gates run; not authorized
this run). #12, #17, #13 not closed. OD-01..OD-04 remain open owner decisions. No branch
protection or governance changes.

**Next eligible UOW.** (a) Gate PR #57 (backlog docs) and #58 (checkpoint) with THEMIS/APOLLO,
then merge if approved; or (b) draft next WS-01 normative item that does not prejudge OD-02 —
candidate #16 (separate capability identity from implementation/release identity), depending on
merged ADR-0006. Confirm no open PR touches target files first.

## Run report — `ATHENA-ICS-2026-12-06T21:40Z`

**Recovery.** `main` advanced from `f97917e` to `7e02171` by **owner** merges: #56 (ADR-0006
namespace strategy, merged by @anotherhale 20:25Z), #59 (ontology prior art), #63 (owner-decision
register), #64 (taxonomy prior art). ATHENA merged nothing. The directive's §8 priority (gate PR
#56) is therefore satisfied by owner action; #13 remains open because the full normative identity
model is still unfinished (ADR-0006 stays Proposed).

**UOW selected.** Integration: both remaining WS-01 PRs (#62, #60) were `CONFLICTING` with
`main` solely on `docs/ontology/README.md` — a trivial index conflict. Rebasing/merging them is
bounded, dependency-free ATHENA work and unblocks the two open WS-01 normative deliverables.

**Delivered.**
- **PR #62** → `d5df93f`: merged `main` into the branch; resolved the README conflict by keeping
  main's prior-art line plus the branch's two #12 links. Diff vs `main` remains exactly the three
  declared files (366 insertions).
- **PR #60** → `fd1f66b`: merged `main`; same README resolution with the #17 links; then fixed a
  merge-induced staleness — the ADR index said ADR-0006 was "proposed in PR #56", but #56 has
  merged, so ADR-0006 now appears in the index as Proposed and the stale sentence is removed.
  Diff vs `main` remains the five declared files (368 insertions).

**Gates (self-review, not arm's-length — both at the exact PR heads above).**
- APOLLO-equivalent mechanical: `git diff --check` clean on both; diffs limited to declared
  files; PR #62 0 broken relative links, 12 unique `ICS-ONT` ids each with one Verification
  line; PR #60 0 broken relative links, 43 table rows in `TERMINOLOGY.md`, ADR-0007 Status
  "Proposed (owner approval pending)". No CI exists and `main` has no branch protection.
- THEMIS-equivalent: no blocking finding in the rebased content; the only new issue found was
  the ADR-0006 index staleness, remediated in `fd1f66b`. Both verdicts are same-harness
  read-only passes and are recorded as such; they do not substitute for independent review.

**Not done, deliberately.** Nothing merged (#62/#60/#58/#57 all await OD-10 owner merge
authorization). #12, #17, #13 not closed. OD-01/OD-02/OD-03/OD-04 remain open owner decisions.

**Next eligible UOW.** Either (a) independent THEMIS/APOLLO review of #62 and #60 at the SHAs
above, or (b) draft the next WS-01 normative item that does not prejudge OD-02 — candidate
#16 (separate capability identity from implementation/release identity), which depends on the
now-merged ADR-0006. Confirm no open PR touches the target files first.

## Run report — `ATHENA-ICS-2026-12-06T20:14Z`

**UOW selected.** Issue #19 (`tax.research`) — the only WS-02 work that is dependency-eligible
today, because #20 and #21 both wait on it and on owner decisions. No open PR touched
`docs/research/taxonomy-prior-art.md` or `docs/taxonomy/README.md`, so the UOW was conflict-free.

**Delivered.** PR **#64** (`docs/ws02-taxonomy-prior-art`, head `c9878b19`, base `main` @
`f97917e`):

- `docs/research/taxonomy-prior-art.md` — 213 lines, informative. Six comparison sections
  (faceted classification; controlled-vocabulary standards; enterprise capability frameworks;
  AI risk/system classifications; extension-versioning-mapping-deprecation practice; failure
  modes of exclusive type hierarchies), each with an Observation and a Disconfirming-evidence
  paragraph, plus §7 implications for #20/#21, §8 owner questions Q1–Q6, §9 a 31-source
  register with confidence and `(verify)` marks, and §10 a non-transfer statement.
- `docs/taxonomy/README.md` — adds a "Research inputs" link.

**Gates (both at exact SHA `c9878b19`):**

| Gate | Verdict | Detail |
|---|---|---|
| THEMIS | APPROVE_WITH_NOTES | 0 blocking. T1 MEDIUM (uncited S31 ISO/IEC 11179) remediated before the PR opened in `c9878b1`; T2–T4 LOW non-blocking (section-4 heading breadth, lowercase "should", one variant row in §1) |
| APOLLO | VERIFIED_WITH_GAPS | 8/10 criteria pass, 2 partial (unconfirmed citation dates; gate independence), 0 fail |

Both gates were run by the coordinating harness in separate read-only passes — **not
arm's-length**. The limitation is stated in both verdicts and in #19's remaining criteria.

**Remediation in-run (HEPHAESTUS).** `5d3cf36` → `c9878b1`: added the ISO/IEC 11179-2 row to
§2 and re-pointed source S31, removing an uncited register entry.

**Validation actually run at `c9878b19`.** `git diff --check` clean; diff touches only the two
declared files; 18 relative links tree-wide, 0 broken; 0 uppercase RFC 2119 keywords; 0
`ICS-*-NNN` identifiers; 6/6 comparison sections with >= 3 data rows; 6 Observation + 6
Disconfirming-evidence paragraphs; 31 register rows, 23 `(verify)` marks disclosed. No CI
exists on the repository and `main` has no branch protection.

**Coordination defect found and fixed in-run.** The first push ran inside a heredoc command that
the terminal mangled; the PR was created while the remote branch still pointed at `5d3cf36`, so
the two gate comments (bound to `c9878b19`) briefly referenced a SHA that was not the PR head.
Re-pushing fixed it: PR #64 head is now `c9878b19`, matching both verdicts. Lesson: confirm
`gh pr view <n> --json headRefOid` equals the reviewed SHA *after* the final push, before
recording verdicts. Long heredocs are unreliable in this terminal; use file writes instead.

**Not done, deliberately.** No ICS dimension, value, governance rule or external taxonomy is
adopted; #19 is not closed; nothing merged. OD-05 (#21) stays open and now has research input.

**Elapsed.** ~35 minutes including a terminal-pager recovery and the push defect. Over the
25-minute target; stopped at a safe boundary with no dirty worktree and no half-written file.

## Run report — `ATHENA-ICS-2026-12-06T19:40Z`

**Task.** The directive (§6) requires one consolidated register of owner decisions, each with
question, constraints, options, recommendation, rationale, interoperability impact,
reversibility, downstream work, deferral consequence and an explicit approval request. Those
fields existed scattered across #12 §4.1, #61, ADR-0007 and the `17:15Z` reconciliation
findings. No open PR touched `docs/planning/OWNER-DECISIONS.md`, so the UOW was
dependency-free and conflict-free.

**Delivered.** `docs/planning/OWNER-DECISIONS.md` — OD-01..OD-10, informative, no decision
taken, no requirement or identifier allocated. Opened as PR #63 at `eb2b61b`, remediated to
`da56f00` after three self-review findings.

| ID | Decision | Issue | Status |
|---|---|---|---|
| OD-01 | Canonical capability granularity | #12, #13 | OPTIONS PREPARED |
| OD-02 | Remaining identity semantics | #13 | OPEN |
| OD-03 | Namespace authority and prerequisites | #61 | OPEN |
| OD-04 | Requirement identifier scheme | #17 | OPTIONS PREPARED |
| OD-05 | Vocabulary governance | #21 | OPEN |
| OD-06 | Normative schema designation | #31 | OPEN |
| OD-07 | Profile composition semantics | #45 | OPEN |
| OD-08 | Certification governance | #52 | OPEN |
| OD-09 | Conformance-requirement authority | F1, #48 | OPTIONS PREPARED |
| OD-10 | Merge authorization for open PRs | #55 | OPEN |

**Gates.** THEMIS `da56f00`: APPROVE_WITH_NOTES, no blocking findings. APOLLO `da56f00`:
VERIFIED, 14/14 mechanical checks. Both posted to PR #63. Both were run by the coordinating
harness in separate read-only passes — **not arm's-length**; that limitation is recorded in
each verdict.

**Remediations applied in-run.** OD-10 labelled an authorization gate rather than a standards
decision; OD-02 blocking relation made precise; ARGUS/MNEMOSYNE reconciliation duty named so
the register cannot silently drift from issue state.

**Not done, deliberately.** No decision recorded; no brief manufactured for OD-02/OD-05/OD-06/
OD-07/OD-08 (the research they depend on — #19, #25, #39, #46 — is unstarted). PR #62 was not
touched this run; its `3d0b943` verdicts remain valid and unmerged.

**Elapsed.** ~20 minutes. Stopped at a safe boundary: PR #63 pushed with both verdicts at one
SHA, nothing dirty in any worktree.

**Correction carried out in-run (MNEMOSYNE duty).** The previous checkpoint said PR #56's
verdicts were stale at `18ea1c8`. That was wrong: #56 was re-reviewed at `2e01f396` at 18:14Z
with THEMIS APPROVE_WITH_NOTES and APOLLO VERIFIED_WITH_GAPS (13/13). This run re-checked the
claim against GitHub, found the stale statement, and corrected it here and in the #55 report.
A supplementary mechanical pass at `2e01f39` (0 broken relative links across the whole tree,
clean whitespace, no stale version-identity phrasing, `#61` prerequisite tracking present)
found no defect. Lesson for the next run: verify each PR's verdict SHA against the PR head
rather than trusting the previous checkpoint's summary row.

## Run report — `ATHENA-ICS-2026-12-06T19:10Z`

Ran both gates on PR #62 at `a5d0954`, remediated every blocking finding, and re-ran both gates
at the resulting SHA `3d0b943`. Merged nothing; closed nothing.

- **Gates (all at one SHA each, verdicts posted as PR comments):**
  - THEMIS `a5d0954` → **CHANGES_REQUESTED** (3 blocking, 6 non-blocking).
    Blocking: (B1) the document cited `docs/research/capability-ontology-prior-art.md`,
    `docs/TRACEABILITY.md`, `docs/ontology/TERMINOLOGY.md` and ADR-0007, none of which exist at
    that commit or on `main` (they live on PR #59 `e0f1390` and PR #60 `814ae6c`), and §6.3
    claimed alignment with an unpublished register; (B2) ONT-007 admitted a single-outcome
    workflow as a primitive via an ONT-009 exception while §3 said the opposite; (B3) ONT-005's
    verification justified rejecting an artifact by "fails ONT-004", which is false for
    substitutable artifacts, and the flaw was load-bearing through ONT-011's admission test.
  - APOLLO `a5d0954` → **NOT_VERIFIED** (7/13 criteria pass, 3 partial, 3 fail).
  - THEMIS `3d0b943` → **APPROVE_WITH_NOTES** (0 blocking; N7 §3 row 3 circularity, N8 §6.2
    self-referential gate listing).
  - APOLLO `3d0b943` → **VERIFIED_WITH_GAPS** (9/13 pass, 2 partial, 2 unmet: terminology
    reconciliation and identifier-scheme ratification, both owned by #17).
- **Remediation committed (HEPHAESTUS):**
  - `92c1dc9` — ONT-005 rationale replaced with the ONT-001/002/009 test and the WS-04
    permission moved to informative rationale; ONT-007 exception removed and workflow
    prohibition stated plainly; ONT-008 and ONT-012 reduced to one obligation each; ONT-006
    actor widened to "capability author and delivery publisher"; §3 row precedence fixed;
    §5 identifiers marked provisional with the #17/PR #60 dependency stated; §6 rewritten to
    record the incomplete terminology reconciliation, the `DOMAIN-MODEL.md` plural-outcome
    conflict, the undefined `offering`/`deployment`/`delivery form` terms and the WS-03
    contract dependency as open, not resolved.
  - `3d0b943` — ICS-ONT-007 `Level` aligned with its statement (`MUST NOT`).
  - Net effect on `a5d0954..3d0b943`: one file, 32 insertions / 22 deletions.
- **Verification actually run at `3d0b943`:** `git diff --check` clean; 12 unique
  `ICS-ONT-001..012`; 12 statements; only ONT-009 and ONT-011 carry two normative keywords
  (rule plus consequence, accepted); the only normative keyword occurrence outside §2 is the
  §1 RFC 2119 boilerplate; 0 broken relative links across the three changed files; worktree
  clean. No CI exists on the repository and `main` has no branch protection, so nothing is
  continuously enforced.
- **Work left unfinished:** owner decision on the canonical granularity level (§4.1, options
  a/b/c); owner authorization for merge order (#59 → #60 → #62); arm's-length review by a party
  outside this harness. #12 stays open; #13 stays gated.
- **Blockers:** canonical granularity (owner); identifier scheme ratification (#17, PR #60);
  terminology register (#17, PR #60); prior-art research (#11, PR #59) is informative only.
- **Owner decisions requested:** (1) canonical granularity level for #12; (2) merge
  authorization and order for #59, #60, #62; (3) unchanged and still open: #61 namespace
  authority/domain/legal, #21, #31, #45, #52, F1 conformance authority.
- **Next eligible task:** if the owner answers §4.1, apply the chosen level and re-run the gates
  at the new SHA. Otherwise the highest-value unblocked work is #16 (identity separation) or a
  research issue (#19, #25, #32, #39, #46), none of which depend on #12's pending decision.
- **Restart point:** `git fetch origin docs/ws01-capability-definition && git checkout
  docs/ws01-capability-definition`; confirm `HEAD` is `3d0b943` and the worktree is clean. Read
  the four gate comments on PR #62 and this report before changing anything. Do not re-open
  findings B2, B3, N1, N4, N6 — they are closed at `3d0b943`.
- **Risks:** six documentation PRs open (#56, #57, #58, #59, #60, #62) and review debt is now the
  main constraint; #60 and #62 both edit `docs/ontology/README.md`, so a trivial conflict is
  likely when #60 lands first, which is the recommended order. Two of the four gates were run by
  the same harness that wrote the text, so assurance is weaker than the verdicts imply.

## Run report — `ATHENA-ICS-2026-12-06T18:41Z`

Executed the next eligible WS-01 UOW identified by the prior run: issue **#12**. Opened one PR;
merged nothing; closed nothing.

- **Work completed:**
  - PR **#62** (`docs/ws01-capability-definition`, head `a5d0954`, base `main` @ `f97917e`):
    - `docs/ontology/capability-definition.md` — proposed normative definition, boundary test
      against tool/product/service/workflow/implementation/release/offering/deployment, and
      granularity rules. 12 requirements `ICS-ONT-001`..`ICS-ONT-012`, each with level, actor,
      condition, verification strategy, trace and status `proposed`.
    - `docs/ontology/examples/capability-boundaries.md` — informative positive, negative and
      counterexamples plus one capability with multiple realizations.
    - `docs/ontology/README.md` — links both documents.
  - **Owner decision brief** for the canonical granularity level (options a/b/c) is embedded in
    §4.1 of the definition; no option selected.
  - Issue **#12** and parent **#5** commented with the deliverable path and gate status.
- **Verification actually run (exact SHA `a5d0954`):**
  - APOLLO-equivalent mechanical: `git diff --check` clean; 12/12 requirement headings match
    `^ICS-ONT-[0-9]{3}$` and are unique; 12/12 carry one RFC 2119 level, actor, condition,
    verification and status `proposed`; relative-link check 0 broken.
  - THEMIS self-review (authoring agent — **not independent**): found and fixed two findings in
    the same commit — an ONT-002 ("at least one outcome") vs ONT-009 ("exactly one outcome")
    tension, and a sentence that could appear to prejudge the granularity decision. No blocking
    findings remain, but arm's-length review is still required.
- **Work left unfinished:** independent THEMIS and APOLLO review of PR #62 at `a5d0954`; owner
  decision on the canonical granularity level. Issue #12 stays open.
- **Blockers:** canonical granularity is an owner decision (blocks finalization, not drafting).
  #13 remains gated on #12 acceptance and the granularity decision. #61 administrative
  prerequisites remain owner-blocked.
- **Owner decisions requested:** canonical granularity level (a/b/c) — see PR #62 §4.1.
  Still open: #61 namespace authority/domain/legal, #21, #31, #45, #52, and F1 (conformance
  authority).
- **Next eligible task:** arm's-length THEMIS then APOLLO review of PR #62; then #16 (identity
  separation) or #13 identity drafting using the #12 definition, provided the granularity
  decision or a clearly scoped draft is acceptable. Research issues #19/#25/#32/#39/#46 remain
  dependency-free.
- **Restart point:** `git checkout docs/ws01-capability-definition` and confirm `HEAD` is
  `a5d0954`; read the PR #62 description and this report before any further change. Worktree is
  clean.
- **Risks:** six documentation PRs are now open (#56, #57, #58, #59, #60, #62), accumulating
  review debt; #60 and #62 both edit `docs/ontology/README.md`, so a trivial conflict is likely
  at merge time. Nothing may be merged without owner authorization.

## Run report — `ATHENA-ICS-2026-12-06T11:10Z`

Remediated the THEMIS findings on ICS PR #56, created the missing prerequisite tracker, and
re-ran both gates against one SHA. Merged nothing; closed nothing.

- **Work completed:**
  - Issue **#61** created — `Governance: designate ICS namespace authority and complete
    domain and legal prerequisites` (labels `standards-development`, `needs-owner-decision`,
    `ws-01`). Carries the owner-decision list and acceptance criteria for namespace authority
    designation and succession, domain registration and legal ownership, legal review, and
    resolution/preservation arrangements.
  - ICS PR **#56** commit `2e01f39`:
    - D-013 heading → `(direction accepted; normative specification pending)`.
    - D-013 and ADR-0006 now reference #61 as the prerequisite tracker.
    - New `### Prerequisite tracking` subsection in ADR-0006; adds no RFC 2119 requirement.
    - Version-identity terminology unified to "capability version identity syntax,
      immutability and compatibility" in `ARCHITECTURE.md`, D-013 and ADR-0006.
  - PR #56 description updated; issue #13 commented with gate results and unmet criteria.
- **Verdicts (both at exact SHA `2e01f39`, base `f97917e`):**
  - THEMIS: **APPROVE_WITH_NOTES** — no blocking findings; MEDIUM prerequisite-tracking
    finding remediated; requirement-identifier LOW accepted as deferred to #17/ADR-0007.
    Independence limitation recorded: reviewer was the coordinating agent, not arm's length.
  - APOLLO: **VERIFIED_WITH_GAPS** — 13/13 mechanical checks pass (scope, status, links,
    `git diff --check`, no new normative text, no implementation artifacts).
- **Unfinished:** `docs/ontology/identity.md` and `docs/ontology/examples/identity.md` are
  still unwritten. Issue #13 stays open.
- **Blockers:** #12 (capability granularity, owner decision) is unstarted and gates final
  identity semantics; #61 owner decisions outstanding. PR #56 must not be merged by the agent.
- **Owner decisions requested:** #61 — designate the namespace authority and succession,
  confirm domain registration and legal ownership, approve legal review, and choose the
  resolution/preservation arrangement.
- **Next eligible task:** WS-01 identity drafting preparation — METIS/PROMETHEUS decision
  brief for #12 granularity, which does not prejudge the #61 administrative answers. #17
  remains dependency-free if drafting work is preferred.
- **Restart point:** worktree clean; `git checkout docs/accept-capability-identity-namespace`
  and confirm `git rev-parse HEAD` is `2e01f39`, then read the THEMIS and APOLLO comments on
  PR #56 before any further change.

## Run report — `ATHENA-IEC-ORYNTH-2026-12-06T17:45Z`

The conformance stream (A–E) stays **held** on F1. This run advanced IEC #18, the
explicitly-authorized non-contested parallel track, and opened one PR; it merged nothing.

- **Work completed:**
  - IEC PR **#30** (`docs/manual-reference-cycle-mrc-001`, head `076d03ca9`, base IEC `main`
    @ `4e8ce99`) adds `docs/prototype/MRC-001-manual-reference-cycle.md` and one
    `docs/INDEX.md` row: one hand-run governed evolution cycle using only repository-native
    records — offline `records-lint` subject with content-addressed baseline/candidate, fixed
    experiment profile, six pre-approved machine-checkable acceptance criteria, seven durable
    records (AUTH, EXEC, EVID, VALID, DECISION, LINEAGE), reconstruction test, runbook.
  - **Definition increment only.** Execution, independent validation and the decision are
    human-gated (A0); no conformance claim is made.
- **Verification (exact SHA `076d03ca9`):**
  - APOLLO-equivalent: `./scripts/validate.sh` clean (whitespace; lychee 175 links, 0 errors,
    10 excluded). PR #30 CI: both checks pass; MERGEABLE; not draft.
  - THEMIS: **not yet performed** — self-review only (non-independent). Independent review of
    `076d03ca9` requested.
- **Work left unfinished:** #18 execution (needs owner AUTH + a separate validator). None of
  #18's nine acceptance criteria are claimed complete.
- **Blocked:** A (#19), B (#27), C (Orynth #80), D (#81) — pending F1.
- **PRs and SHAs:** IEC #30 @ `076d03ca9`; IEC #29 @ `a9331cc3` (held); IEC
  `hold/conformance-requirements-a2` @ `24e291b` (held, no PR).
- **Owner decisions requested:** F1 (IEC vs ICS conformance-requirement authority) — see
  `ATHENA-2026-12-06T17:15Z` finding below. No new decision is requested by this run.
- **Next eligible task:** #18 execution (human-gated); otherwise another IEC
  evolution-governance item that does not touch conformance requirements.
- **Restart point:** IEC PR #30 open, needs arm's-length review; no worktree dirty.

## Run report — `ATHENA-2026-12-06T17:41Z`

This run advanced issue #17 (dependency-free, unblocks stable requirement IDs for all
workstreams). It opened one PR and merged nothing.

- **Work completed:**
  - PR **#60** (`docs/ws01-terminology-traceability`, head **`814ae6c`**, base `main` @ `f97917e`)
    proposes the first #17 artifacts:
    - `docs/ontology/TERMINOLOGY.md` — cross-workstream term register, 26 candidate terms with
      definition, status, owner and source.
    - `docs/TRACEABILITY.md` — `ICS-<AREA>-<NNN>` identifier scheme, requirement record fields,
      traceability matrix, and milestone-exit check `ICS-XC-010`.
    - `docs/adr/0007-requirement-identifiers-and-traceability.md` — **Proposed** ADR.
    - ADR index added to `docs/adr/README.md` (pre-existing gap); new docs linked from
      `docs/ontology/README.md`.
- **Verification (exact SHA `814ae6c`):**
  - APOLLO: **VERIFIED_WITH_GAPS** — `git diff --check` clean; 0 broken relative links; 10/10
    requirement IDs match `^ICS-[A-Z]{2,3}-[0-9]{3}$` and are unique; ADR status `Proposed`;
    no vendor/runtime normative content; no catalog/registry/validator/runtime work.
  - THEMIS: **APPROVE_WITH_NOTES** — no blocking findings; independence caveat recorded (same
    agent as author); notes: ADR number provisional pending PR #56, bootstrap circularity
    disclosed, no CI enforcement yet.
- **Work left unfinished:** each WS-01..WS-06 must contribute its terms; owner approval of the
  identifier format and numbering authority is required; arm's-length THEMIS confirmation
  still needed. Issue #17 stays open.
- **Issues progressed:** #17 (in progress). #55 updated with this report.
- **Blocked:** none for #17. WS-06 items #52/#53/#54 still need owner decisions.
- **PRs and SHAs:** #60 @ `814ae6c`; #56 @ `18ea1c8`; #58 (this checkpoint); #59 @ `e0f1390`;
  #57 @ `4225fd2`.
- **Owner decisions requested:** approve/amend/reject `ICS-<AREA>-<NNN>` and the ICS numbering
  authority (ADR-0007). Also still open: F1 dual-track (IEC vs ICS conformance authority).
- **Next eligible task:** have workstreams contribute terms to the register, or start #12
  (capability/boundary/granularity) once #13's namespace direction is accepted; #52/#53/#54
  remain owner-blocked.
- **Restart point:** PR #60 is open and needs arm's-length review; no worktree is dirty.

## Reconciliation findings (run `ATHENA-2026-12-06T17:15Z`)

This run performed state reconciliation only. It opened no PR, merged nothing and changed
no normative artifact. It records three findings that change the plan.

### F1 — Dual-track divergence between IEC and ICS (requires owner decision)

`anotherhale/intelligent-evolution-computing` (IEC) and this repository both carry
candidate normative conformance material:

- **IEC:** `main` @ `4e8ce99`. Open PR #29 (`docs/conformance-requirements-v0.1`,
  head `a9331cc3fdbb747a4d8980b1955a132e7f595d15`, MERGEABLE, all checks green) adds
  `docs/standards/IEC-CONFORMANCE-REQUIREMENTS-v0.1.md` — a requirement record model,
  identifier/versioning scheme, vocabulary, traceability chain and a requirement inventory
  across ten areas, with 7 requirements fully specified.
- **ICS:** issue #48 (WS-06) proposes `docs/conformance/conformance-requirements.md` as an
  independent deliverable. `docs/conformance/` on `main` currently holds only a README.

Two inventories of "conformance requirements" would create competing normative authority.
**Owner decision required** — pick one:

- **(a)** Port the IEC requirement inventory into ICS as input to #48, and retire IEC PR #29
  (close without merging) so ICS is the single conformance authority.
- **(b)** Keep IEC as the conformance-requirements authority and scope ICS #48 to reference
  it rather than restate it.
- **(c)** Keep both deliberately, with an explicit written boundary between them.

Recommendation: **(a)**. It matches ADR-0001 (independent standard and catalog) and the
migration this repository already represents, and it avoids maintaining two requirement
vocabularies. It is not an agent decision: it moves normative authority between repositories.

### F2 — Unpushed IEC work product (preserved, not lost)

The run that produced this checkpoint also completed an IEC **A2 increment** before the
repository migration was discovered. It fully specifies the remaining 23 requirements
(`PS` 3, `AU-003/004`, `EL` 3, `EV` 3, `IV` 3, `DS` 2, `FR` 3, `CD` 2, `IO` 2), bringing
the inventory to **30 requirements**, each with all twelve record fields, an objective
acceptance criterion, a technology-neutral test specification (`IEC-TS-*`), and a
requirement-to-test index. `PS-002` and `AU-002` are marked `provisional` on Q-A5 rather
than silently settled.

- **Location:** `anotherhale/intelligent-evolution-computing`, branch
  **`hold/conformance-requirements-a2` @ `24e291b`** — a preservation branch with **no pull
  request**, so it cannot be mistaken for an active change proposal. The working copy is also
  in the automation workspace under `iec/`.
- **State:** committed and pushed to the hold branch only. Deliberately not pushed to
  `docs/conformance-requirements-v0.1` (PR #29), because that would entrench the dual track
  before F1 is decided.
- **Validation actually run:** `./scripts/validate.sh` → whitespace clean; lychee 176 links,
  0 errors; programmatic check confirming 30/30 records carry all twelve fields.
- **Disposition:** if the owner selects (a), replay this content into
  `docs/conformance/conformance-requirements.md` under #48. If (b) or (c), fast-forward PR #29
  to `24e291b`. Delete the hold branch once either lands.

### F3 — Concurrent invocation overlap (coordination defect, self-fixable)

This invocation started at 17:15Z while run `17:11Z` was still active, because the two runs
resolve different lock paths: this one used
`~/.openhands/agent-canvas/maintenance/athena-iec-orynth.lock`; the ICS run used none
observed in-repo. Overlap is prohibited by the directive.

- **Mitigation taken:** this run touched no file owned by the other run, dispatched no
  specialist, and produced only this checkpoint update plus a report comment.
- **Fix:** adopt one canonical lock path for every ATHENA invocation regardless of
  repository, and record it here so later runs check the same file. Proposed:
  `~/.openhands/agent-canvas/maintenance/athena-coordination.lock`, containing
  `<pid> <iso8601> <run-id>`; a run skips if the PID is alive and the timestamp is within
  30 minutes.

## Execution state

- **Active UOW at end of run:** none. PR #64 is pushed with both verdicts at `c9878b19`; no
  worktree is dirty, so nothing is left half-finished.
- **Active branches:** `docs/owner-decision-register` @ `da56f00` (PR #63),
  `docs/ws01-capability-definition` @ `3d0b943` (PR #62),
  `docs/ws01-terminology-traceability` @ `814ae6c` (PR #60),
  `docs/research-capability-ontology-prior-art` @ `e0f1390` (PR #59),
  `docs/ics-v0.1-backlog` @ `4225fd2` (PR #57),
  `docs/accept-capability-identity-namespace` @ `2e01f39` (PR #56), and this checkpoint
  branch (PR #58).
- **Elapsed:** ~20 minutes (19:40Z–20:00Z). Stopped at a safe boundary.
- **Execution lock:** canonical path `~/.openhands/agent-canvas/maintenance/athena-coordination.lock`
  (`<pid> <iso8601> <run-id>`). No lock existed at run start; this run acquired it at 19:48Z
  and released it at run end.

## Completed by run `ATHENA-2026-12-06T17:11Z` (previous run log)

1. **State recovery.** Confirmed `main` @ `f97917e`; read the checkpoint on `docs/athena-checkpoint`; listed open PRs (#56, #57, #58) and issues (#11, #12, #13, #52, #53, #54, #55).
2. **Completed the interrupted #11 deliverable.** Prior run left branch `docs/research-capability-ontology-prior-art` pushed with no PR. Wrote `docs/research/capability-ontology-prior-art.md` (259 lines) and linked it from `docs/ontology/README.md`.
3. **Opened PR #59** — "Add capability ontology prior-art research (#11)", head `e0f1390`.
4. **Removed the one uppercase RFC 2119 keyword** from the informative doc so it cannot be read as normative (amended commit `e0f1390`).
5. **In-run THEMIS pass** at `e0f1390`: APPROVE_WITH_NOTES, no blocking findings. Posted to PR #59.
6. **In-run APOLLO pass** at `e0f1390`: VERIFIED_WITH_GAPS, 12/12 mechanical checks pass. Posted to PR #59.
7. **Posted #11 status comment** recording the deliverable, verdicts, remaining gaps and dependency effect.
8. **Updated this checkpoint.**

## In progress / not finished

- **No arm's-length review exists for any open PR.** Every verdict on record
  (#56, #59, #60, #62, #63) was produced by the coordinating harness in a separate read-only
  pass. All five are bound to the current head SHA, so none is stale — the gap is independence,
  not freshness.
- **Five owner-decision briefs are still unwritten** (OD-02 #13, OD-05 #21, OD-06 #31,
  OD-07 #45, OD-08 #52). Their prerequisite research (#19, #25, #39, #46) is unstarted, so no
  WS-02..WS-06 normative work is eligible.
- **Citation dates unverified.** Rows marked `(verify)` in the #11 source register (e.g. S4
  DoDAF 2.02, S7 SFIA 8, S25 in-toto 1.0, S26 SLSA 1.0, S28 SCITT, S33 A2A, S36 WoT TD 1.1)
  need primary-source confirmation. #11 acceptance depends on this.
- **No canonical URLs** in the #11 source register; citations are name+edition only.
- **Administrative prerequisites for #13 untracked** (domain registration, legal review,
  namespace-authority designation/succession) — recorded as OD-03 but with no owner action yet.

## Active PRs and exact SHAs

Verified via `gh pr list` at 2026-12-06T19:47Z. Nothing merged; `main` remains `f97917e`.

| PR | Head SHA | State | Notes |
|---|---|---|---|
| #56 | `2e01f396` | OPEN, MERGEABLE | Identity namespace direction. THEMIS APPROVE_WITH_NOTES + APOLLO VERIFIED_WITH_GAPS (13/13) **at this exact SHA** (18:14Z re-review). Current and valid; no commits since. |
| #57 | `4225fd21` | OPEN, MERGEABLE | Backlog + coordination report. Refs #55. |
| #58 | `0d0f9c65` | OPEN, MERGEABLE | This checkpoint. Advanced again by this run. |
| #59 | `e0f13900` | OPEN, MERGEABLE | #11 prior-art research. Verdicts at `e0f1390` (in-run, not independent). |
| #60 | `814ae6cd` | OPEN, MERGEABLE | #17 terminology + requirement identifiers. Verdicts at `814ae6c` (in-run). |
| #62 | `3d0b9437` | OPEN, MERGEABLE | #12 capability definition. THEMIS APPROVE_WITH_NOTES + APOLLO at `3d0b943` (in-run). |
| #63 | `da56f00f` | OPEN | Owner decision register. THEMIS APPROVE_WITH_NOTES + APOLLO VERIFIED (14/14) at `da56f00`. |
| #64 | `c9878b19` | OPEN | #19 taxonomy research. THEMIS APPROVE_WITH_NOTES + APOLLO VERIFIED_WITH_GAPS (8/10) at `c9878b19` (in-run, not independent). |

Merge order recommended in OD-10: #59 → #60 → #62 → #56 (both #60 and #62 edit
`docs/ontology/README.md`; #60 establishes the identifier convention #62 cites). PR #63 and
#58 both create files in `docs/planning/` with no path collision.

## Validation performed and results (PR #59, SHA e0f1390)

- Deliverable exists at declared path and is linked from `docs/ontology/README.md`: PASS.
- Diff touches only the two declared files (`docs/ontology/README.md`, `docs/research/capability-ontology-prior-art.md`): PASS.
- Relative markdown link resolution across whole tree: 0 broken.
- `git diff --check origin/main...HEAD`: clean.
- Uppercase RFC 2119 keywords in the doc: 0.
- Models compared per section: §1=7, §2=10, §3=8, §4=7, §5=8, §6=7, §7=3 (all >= 3).
- Disconfirming-evidence paragraphs: 7/7 comparison sections. Non-transfer statement: present.
- No Orynth/runtime/vendor behavior imported: PASS.
- No CI workflows configured; no CI results to report.

## Owner decisions and approval state

**Canonical index:** `docs/planning/OWNER-DECISIONS.md` (PR #63, `da56f00`) — OD-01..OD-10,
each with question, constraints, options, recommendation, impacts, reversibility, downstream
work, deferral consequence and approval request. Read it before assuming any decision is open
or closed. It records no decision itself.

- **D-013 (identifier direction):** owner-approved 2026-12-06.
- **OD-01 granularity:** options a/b/c recorded (recommendation b) — awaiting owner.
- **OD-04 identifier scheme:** approve/amend/reject ADR-0007 — awaiting owner.
- **OD-09 F1 conformance authority:** options a/b/c recorded (recommendation a) — awaiting owner.
- **OD-02, OD-03, OD-05, OD-06, OD-07, OD-08, OD-10:** open; no brief exists for OD-02/05/06/07/08.
- **Still open under #13:** relationship semantics, version semantics, exact identifier
  grammar, alias/resolution behavior, namespace authority and succession, domain
  registration/legal ownership, operational resolution/migration.
- **New open questions from #11 research (Q1–Q6):** definition boundary, identity form,
  version scheme, relationship semantics, provenance stance, prior-model follow-up.

## Blockers and dependencies

- #11 -> #12 -> #13 chain: #12 is the next normative step and is not started.
- #17 requirement-identifier convention blocks stable requirement IDs.
- Independent THEMIS/APOLLO confirmation required before #11 acceptance.
- WS-02..WS-06 remain dependency-gated; only research is eligible in parallel.

## Risks and outstanding questions

- `intelligentcapability.org` remains provisional; no in-repo evidence of registration or legal control.
- Four documentation-only PRs (#56, #57, #58, #59) will accumulate review debt; merging needs owner authorization.
- In-run verdicts are self-review; independent confirmation is required.
- `docs/adr/README.md` has no ADR index (pre-existing gap).

## Next eligible task

**Current (run `22:16Z`):** see "Next eligible UOW" in the latest run report above — citation
currency pass (#25/#66/#67 registers), WS-04 #32 and WS-05 #39 research, the OD-06 (#31) brief,
and gating PR #57. The 20:14Z list below is retained as history; items 1, 3 and 5 there are now
partly discharged (#25 and #46 research exist in PR #67 and #66).

**Update after run `20:14Z`:** #19 now has a deliverable (PR #64) and no longer blocks research
for #21's brief. The remaining unstarted research issues are #25 (WS-03), #32 (WS-04), #39
(WS-05) and #46 (WS-06); each is dependency-free and each feeds a missing owner-decision brief
(OD-06, OD-07, OD-08). Recommended next UOW: **#46** (conformance/assurance/certification
research) because OD-08 (#52) and OD-09/F1 are the highest-risk open decisions and #46 is the
only research that informs both. Do not draft conformance requirements while F1 is undecided.

**Blocking decision first: OD-09 / F1.** Until the owner chooses (a), (b) or (c), do not create
or extend a conformance-requirements document in either repository.

Then, in order:

1. **Owner decisions** — OD-01, OD-04 and OD-09 already have briefs; the cheapest owner action
   is to answer those three. OD-10 (merge order) unblocks integration of six PRs.
2. **Confirm PR #56 needs no new gate.** Its verdicts are already at the current head
   `2e01f396` (18:14Z). Re-run only if the head moves. The `19:40Z` run re-checked it
   mechanically (0 broken links tree-wide, clean whitespace, no stale terminology) and found
   nothing new.
3. **Prepare the missing briefs** for OD-05 (#21), OD-06 (#31), OD-07 (#45), OD-08 (#52) and
   OD-02 (#13), starting the parallel research (#19, #25, #39, #46) each depends on. These are
   the only WS-02..WS-06 work that is dependency-eligible today.
4. Independent THEMIS + APOLLO review of PR #56, #59, #60, #62 and #63 by a party other than
   the coordinating harness; all five currently carry in-run verdicts only.
5. Add canonical URLs to the #11 source register and confirm the `(verify)` citation dates.
6. Add an ADR index to `docs/adr/README.md` (main has ADR-0001–0005; ADR-0006 is in PR #56,
   ADR-0007 in PR #60).

## Recovery instructions for the next conversation

1. Read this file from branch `docs/athena-checkpoint`, or the run report comment on #55 if
   unavailable.
2. Verify against GitHub: `git fetch`, `git rev-parse origin/main`, `gh pr list --state open`,
   `gh pr view 63 --json headRefOid,state`.
3. Read `docs/planning/OWNER-DECISIONS.md` on branch `docs/owner-decision-register` (PR #63).
   That is the current decision state. Do not re-derive it from issue threads.
4. **Check OD-09 / F1 first.** If undecided, do not write conformance requirements anywhere.
5. PR #56's verdicts are current at `2e01f396`. Do not re-gate unless its head moves; if it
   does, re-run THEMIS then APOLLO per the issue #13 order.
6. Do not merge PRs #56–#67 and do not close #11, #12, #13, #17, #25, #46 or #55 without explicit
   owner authorization (OD-10). #56 is already merged; the open set is #57, #58, #65, #66, #67.
7. Check `~/.openhands/agent-canvas/maintenance/athena-coordination.lock` before starting; the
   run `19:40Z` released it at end of run. If present and its PID is dead, take over and note
   it.
8. Resume at the next eligible task above; update this checkpoint and the #55 report at end of
   run, and reconcile the register's statuses against issue state (ARGUS duty).
