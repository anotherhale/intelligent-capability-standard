# Remediation — THEMIS N1 (independence relabel) and N2 (evidence loss)

Status: implementation remediation only. No independent review or verification is
claimed for this change. THEMIS verdict pending; APOLLO verification pending.

## Scope

Base SHA: `03764986af696d62474a78df30f825c35c4f2f35` (PR #81 head).
Branch: `feat/athena-persistent-orchestration`.

The previous THEMIS verdict returned REQUEST_CHANGES with two blocking findings:

- **N1** — the independence boundary could be moved by relabelling
  `assigned_skill` on a task that had already started (THEMIS reproduced A/B/C/D
  against the CLI).
- **N2** — re-adding a live task dropped its `evidence` list and `next_action`.

## Change

`tools/athena/state.py`

1. `TaskLedger` takes an optional `roster` (wired from
   `AthenaConfig.required_skills` in `StateStore`). A task may only be assigned to a
   known Pantheon skill; unknown labels raise `StateError`.
2. `Task.author_skill` is frozen at the first `IN_PROGRESS`/`DELEGATED` transition,
   before any artifact exists. `effective_author_skill()` prefers that frozen value,
   so later relabelling cannot move the author the independence gate compares against.
3. `TaskLedger.transition` refuses an `assigned_skill` change once the task has
   started (`_author_is_frozen`).
4. `TaskLedger.upsert` refuses the same relabel for live tasks and merges the
   existing `evidence` and `next_action` into the re-added task instead of dropping
   them.

`tools/athena/cli.py`

5. `athena task add` no longer defaults `--skill` to `athena-coordination` when the
   task already exists; it keeps the stored skill, so a plain re-add is not an
   accidental relabel.

## Reproduction (before/after)

Replayed THEMIS's sequence against a scratch `ATHENA_STATE_DIR`, task `F` created as
`apollo-verification`:

| Step | Before | After |
|---|---|---|
| A: `task transition F IN_PROGRESS` then `... --skill hephaestus-engineering` | relabel accepted | `StateError: task F has started as 'apollo-verification'` |
| B: `task add F --skill hephaestus-engineering` | relabel accepted | `StateError` (same reason) |
| D: `task add G --skill not-a-skill` | accepted | `StateError: unknown skill` |
| N2: transition with `--evidence` + `--next-action`, then re-add | evidence and next_action lost | both preserved |

Sequence C (completing with a self-verification after a relabel attempt) is covered by
`test_self_verification_after_relabel_attempt_cannot_complete`; the relabel now fails
first, and the author comparison would fail even if it did not.

## Tests

`tools/athena/tests/test_state.py` adds `IndependenceFreezeTests` (5 tests);
`tools/athena/tests/test_authority.py` adds iterable-implementer coverage.

Negative control: the same test module was run in a throwaway copy with only the two
new guards removed. `test_transition_cannot_relabel_a_started_task` and
`test_upsert_cannot_relabel_a_started_task` fail with `AssertionError: StateError not
raised`, so the tests exercise the fix rather than passing trivially.

## Checks actually run

| Check | Command | Result |
|---|---|---|
| Test suite | `python3 -m unittest discover -s tools/athena/tests -t tools` | `Ran 176 tests ... OK` |
| Lint (undefined names/imports) | `ruff check --select F tools/athena` | `All checks passed!` |
| Whitespace | `git diff --check` | exit 0 |
| Negative control | guards stripped in throwaway copy | 2 expected failures |

Not run: THEMIS review, APOLLO verification, full `ruff` rule set (no repository
ruff config exists; only `--select F` is the project baseline).

## Limits

- This document is an implementer report. It is not an independent review and does
  not certify the change.
- Verdicts from `5b7afb4`/`abd4c52` do not transfer; this diff needs a fresh THEMIS
  review and APOLLO verification bound to the new SHA.
- No merge authority exists (OD-10 OPEN). The PR stays draft.
