"""ATH-AC-123: guard every durable-state write against in-place truncation.

The ATH-AC-121 spliced checkpoint showed what a non-atomic write can do: a
reader observed a partially rewritten file. This test pins the invariant at the
source level (no module may open a state file for in-place writing) and at the
behaviour level (an interrupted or failing write leaves the previous contents
intact and leaves no temp file behind).
"""

from __future__ import annotations

import ast
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from athena import checkpoint as ck
from athena.store import (
    append_jsonl,
    atomic_write_bytes,
    atomic_write_json,
    atomic_write_text,
    read_jsonl,
)
from athena.tests import make_config

ENGINE_DIR = Path(__file__).resolve().parents[1]
WRITE_MODE_CHARS = set("wax+")
SAFE_APPEND_MODES = {"a", "a+", "ab", "ab+"}


def _literal_mode(node: ast.Call) -> str | None:
    """Return the literal mode string of an open() call, or None if dynamic."""
    mode_node = None
    if len(node.args) >= 2:
        mode_node = node.args[1]
    for kw in node.keywords:
        if kw.arg == "mode":
            mode_node = kw.value
    if isinstance(mode_node, ast.Constant) and isinstance(mode_node.value, str):
        return mode_node.value
    return None


def _in_place_writes(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    findings: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
        if name in {"write_text", "write_bytes"}:
            findings.append(f"{path.name}:{node.lineno}:{name}()")
            continue
        if name != "open":
            continue
        mode = _literal_mode(node)
        if mode is None:
            continue
        if mode in SAFE_APPEND_MODES:
            continue
        if set(mode) & {"w", "x"}:
            findings.append(f"{path.name}:{node.lineno}:open(mode={mode!r})")
    return findings


class StateWritePathGuardTest(unittest.TestCase):
    def test_no_module_writes_state_in_place(self):
        offenders: list[str] = []
        for path in sorted(ENGINE_DIR.glob("*.py")):
            # store.py is the single place allowed to create and replace files.
            if path.name == "store.py":
                continue
            offenders.extend(_in_place_writes(path))
        self.assertEqual(
            offenders,
            [],
            "state files must be written through store.atomic_write_*: " + str(offenders),
        )

    def test_atomic_text_write_replaces_and_leaves_no_temp_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "CURRENT.json"
            target.write_text("old contents", encoding="utf-8")
            before = target.stat().st_ino

            atomic_write_text(target, "new contents")

            self.assertEqual(target.read_text(encoding="utf-8"), "new contents")
            self.assertNotEqual(before, target.stat().st_ino, "expected os.replace")
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["CURRENT.json"])

    def test_failed_json_write_preserves_previous_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "TASK-LEDGER.json"
            atomic_write_json(target, {"tasks": []})

            with self.assertRaises(TypeError):
                atomic_write_json(target, {"bad": object()})

            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"tasks": []})
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["TASK-LEDGER.json"])

    def test_atomic_bytes_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "blob.bin"
            atomic_write_bytes(target, b"\x00\x01\x02")
            self.assertEqual(target.read_bytes(), b"\x00\x01\x02")

    def test_jsonl_append_keeps_valid_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "EXECUTION-HISTORY.jsonl"
            append_jsonl(path, {"event": "BEGIN"})
            append_jsonl(path, {"event": "FINISH"})
            self.assertEqual(
                read_jsonl(path), [{"event": "BEGIN"}, {"event": "FINISH"}]
            )

    def test_checkpoint_round_trips(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = make_config(Path(tmp))
            now = datetime(2026, 12, 10, 16, 0, tzinfo=timezone.utc)
            markdown = "# Checkpoint\n\n- objective: guard writes\n"

            path = ck.write_checkpoint(config, "ATHENA-TEST-1", markdown, now)

            self.assertEqual(path.read_text(encoding="utf-8"), markdown)
            self.assertEqual(config.active_plan_path.read_text(encoding="utf-8"), markdown)
            self.assertEqual(ck.latest_checkpoint(config), path)


if __name__ == "__main__":
    unittest.main()
