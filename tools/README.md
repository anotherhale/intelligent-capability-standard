# Tools

Validation and catalog utilities belong here when specifications and schemas are sufficiently stable. Tools implement the standard; they do not define it.

## `tools/athena`

Persistent ATHENA orchestration engine: bounded units of work, durable task and delegation ledgers, checkpoints, recovery, execution locking and authority guards. Operating documentation: `docs/planning/ATHENA-ORCHESTRATION.md`.

```bash
python3 -m unittest discover -s tools/athena/tests -t tools
```
