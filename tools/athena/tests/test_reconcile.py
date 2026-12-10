import tempfile
import unittest
from pathlib import Path

from athena.clock import FakeClock
from athena.reconcile import Reconciler, parse_owner_decisions
from athena.tests import StubRepo, make_config


class OwnerDecisionTests(unittest.TestCase):
    def test_parse_register_rows(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "OWNER-DECISIONS.md"
            path.write_text(
                "| ID | Decision area | Issue | Status | Blocks |\n"
                "|---|---|---|---|---|\n"
                "| OD-01 | Area | #1 | DECIDED | none |\n"
                "| OD-10 | Merge | #55 | OPEN | integration |\n",
                encoding="utf-8",
            )
            decisions = parse_owner_decisions(path)
        self.assertEqual([d.decision_id for d in decisions], ["OD-01", "OD-10"])
        self.assertTrue(decisions[0].resolved)
        self.assertFalse(decisions[1].resolved)

    def test_missing_register_is_empty(self):
        self.assertEqual(parse_owner_decisions("/nonexistent/OWNER-DECISIONS.md"), [])


class ReconcilerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        planning = self.config.repo_root / "docs" / "planning"
        planning.mkdir(parents=True, exist_ok=True)
        (planning / "OWNER-DECISIONS.md").write_text(
            "| OD-10 | Merge | #55 | OPEN | integration |\n", encoding="utf-8"
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_offline_degrades_without_mutating(self):
        reconciler = Reconciler(
            self.config, FakeClock(), repo=StubRepo(), gh="/nonexistent/gh"
        )
        report = reconciler.reconcile()
        self.assertFalse(report["github"]["available"])
        self.assertIn("OD-10", report["owner_decisions"]["open"])
        self.assertTrue(report["notes"])
        self.assertIn("working tree", report["authoritative"])
