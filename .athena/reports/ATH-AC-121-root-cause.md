# ATH-AC-121 — corrupt 2026-12-09 checkpoint: root-cause investigation

- Investigated by: ATHENA (read-only analysis), UoW `ATHENA-ICS-20261210T1502Z-44b18b`
- Artifact examined: `.athena/checkpoints/2026-12-09/UOW-ATHENA-ICS-20261209T0231Z-9b94db.md` (2611 bytes)
- State branch history: single commit `fa036b2` touches this file, so the corruption was present in the working copy **before** the state export — it was not introduced by git.
- Status: investigation complete; guard test deferred (see Follow-up).

## Observed defect

- The file does not decode as UTF-8: `UnicodeDecodeError` at byte offset 1875–1876.
- Bytes 1700–2100 contain 76 occurrences of `- Branc` fragments (`- Branc`, `- Branch`, `- Branhe`, `- Brank`, `- Branki`, `- Branp`, `- Brante`) packed into a single byte range.
- The garbled span runs from offset 1023 to 1888 and begins immediately after a well-formed line ending in
  ``…/intelligent-capability-standard` `` followed by `- Branch- Branch- Branch- Brstent- Branch- Bran…`.
- Fragments `- Brstent` and `- Brpendent` are interleavings of `- Branch…` with the word `independent`.
- The truncation is mid-character: `\xe2\x80` with the final continuation byte missing (a truncated U+2014 em dash).
- The file still contains exactly one well-formed `| Branch | \`feat/athena-persistent-orchestration\` |` row and no other execution id.

## Root cause

The byte pattern is the signature of **two writers writing different documents to the same path at the same file
offset without truncation**, plus a write that ended mid-character:

1. `- Branch: \`feat/athena-persistent-orchestration\`` was written at a fixed offset; later writes of the shorter
   string `- Branch` overwrote its prefix in place, leaving `- Branch- Branch- Branch- …` remnants.
2. `- Brstent` / `- Brpendent` show a second, concurrent writer placing the word `independent` at overlapping offsets.
3. `\xe2\x80` shows a write truncated mid-character, so the writer sliced bytes rather than writing a complete string.

In-place overwrite without truncation (seek/`r+` semantics) is the only mechanism that leaves stale tail bytes and
produces this fragment pattern.

## Why the engine is not the source

- Every state write goes through `tools/athena/store.py`: `atomic_write_text` / `atomic_write_bytes` write to a
  `tempfile.mkstemp` file in the same directory, `flush` + `os.fsync`, then `os.replace` — atomic on POSIX, so a
  reader sees either the old or the new file, never an interleaving, and the file is never opened in place.
- `tools/athena/checkpoint.py` uses only `store.atomic_write_text` for the checkpoint, the active plan and the report
  (lines 145–160). No engine module opens a state file for writing outside `store`; the only other `os.open` calls are
  the lock file (`locks.py`) and the directory fsync in `store._fsync_dir`.
- Read-modify-write cycles over the JSON/JSONL ledgers take `store.advisory_lock` (an `fcntl.flock` on a separate lock
  file) so two processes cannot interleave a ledger update.
- Therefore a non-atomic external writer mutated the checkpoint in place. The realistic source is an ad-hoc
  agent-driven shell edit (for example a heredoc/`python -c` that opened the path with `r+`, or two agent sessions
  editing the same file) — not `athena finish`, whose output cannot contain a mid-character truncation.

## Residual risk

`atomic_write_text` protects a single file per write, but nothing prevents a future *external* writer from editing
`.athena` in place, and nothing detects a file that has already been corrupted. Two hardening items follow.

## Follow-up (recorded, not yet implemented)

- `ATH-AC-123` (new): static guard test asserting every `.athena` state write path uses `store.atomic_*` and that a
  checkpoint round-trips UTF-8 byte-for-byte; plus a read-time integrity check that refuses to export a state file
  that does not decode as UTF-8.
- Sequence after `ATH-AC-122` so both land in one commit and are re-assured together at the resulting SHA.
