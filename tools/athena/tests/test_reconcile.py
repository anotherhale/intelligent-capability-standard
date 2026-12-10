import tempfile
import unittest
from pathlib import Path

from athena.clock import FakeClock
from athena.reconcile import (
    Reconciler,
    owner_decision_contradictions,
    parse_owner_decisions,
)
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

    def test_parse_section_only_decision(self):
        """ATH-AC-116: decisions recorded only as ``## OD-NN`` sections are parsed."""
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "OWNER-DECISIONS.md"
            path.write_text(
                "| ID | Decision area | Issue | Status | Blocks |\n"
                "|---|---|---|---|---|\n"
                "| OD-10 | Merge | #55 | OPEN | integration |\n"
                "\n"
                "## OD-11 — Bounded standing delegation\n"
                "\n"
                "- **Status:** DECIDED — bounded standing delegation approved.\n"
                "- **Owner approval:** [comment](https://example.test/1).\n"
                "- **Blocks:** nothing\n",
                encoding="utf-8",
            )
            decisions = parse_owner_decisions(path)
        by_id = {d.decision_id: d for d in decisions}
        self.assertEqual(sorted(by_id), ["OD-10", "OD-11"])
        self.assertFalse(by_id["OD-10"].resolved)
        self.assertTrue(by_id["OD-11"].resolved)
        self.assertEqual(by_id["OD-11"].area, "Bounded standing delegation")

    def test_table_row_wins_over_section(self):
        """A section must not override the authoritative register-row status."""
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "OWNER-DECISIONS.md"
            path.write_text(
                "| OD-10 | Merge | #55 | OPEN | integration |\n"
                "\n"
                "## OD-10 — Merge authorization\n"
                "\n"
                "- **Status:** DECIDED\n",
                encoding="utf-8",
            )
            decisions = parse_owner_decisions(path)
        self.assertEqual(len(decisions), 1)
        self.assertFalse(decisions[0].resolved)

    def test_conflicting_statuses_are_reported_not_hidden(self):
        """THEMIS F4: a table/section disagreement is surfaced, not silently resolved."""
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "OWNER-DECISIONS.md"
            path.write_text(
                "| OD-10 | Merge | #55 | OPEN — NOT ADOPTED | integration |\n"
                "\n"
                "## OD-10 — Merge authorization\n"
                "\n"
                "- **Status:** DECIDED — OPTION B ADOPTED\n",
                encoding="utf-8",
            )
            contradictions = owner_decision_contradictions(path)
        self.assertEqual(len(contradictions), 1)
        self.assertEqual(contradictions[0]["decision_id"], "OD-10")
        sources = {item["source"] for item in contradictions[0]["occurrences"]}
        self.assertEqual(sources, {"table", "section"})

    def test_agreeing_occurrences_are_not_a_contradiction(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "OWNER-DECISIONS.md"
            path.write_text(
                "| OD-10 | Merge | #55 | DECIDED | integration |\n"
                "\n"
                "## OD-10 — Merge authorization\n"
                "\n"
                "- **Status:** DECIDED\n",
                encoding="utf-8",
            )
            self.assertEqual(owner_decision_contradictions(path), [])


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

    def _fake_gh(self) -> str:
        script = Path(self.tmp.name) / "fake-gh"
        script.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            "args = sys.argv[1:]\n"
            "if args[:2] == ['issue', 'list']:\n"
            "    print(json.dumps([{'number': 7, 'title': 'x', 'labels': []}]))\n"
            "elif args[:2] == ['pr', 'list']:\n"
            "    print(json.dumps([{'number': 81, 'title': 'ATHENA', 'isDraft': True,\n"
            "        'headRefName': 'feat/athena-persistent-orchestration',\n"
            "        'state': 'OPEN'}]))\n"
            "elif args[:2] == ['pr', 'view']:\n"
            "    print(json.dumps({'number': 81, 'title': 'ATHENA', 'state': 'OPEN',\n"
            "        'isDraft': True, 'headRefOid': 'a' * 40, 'mergeable': 'MERGEABLE',\n"
            "        'reviewDecision': ''}))\n"
            "else:\n"
            "    sys.exit(1)\n",
            encoding="utf-8",
        )
        script.chmod(0o755)
        return str(script)

    def test_online_read_back_reports_github_truth(self):
        """THEMIS G1: the success path was untested; prove it reads real JSON."""
        reconciler = Reconciler(
            self.config, FakeClock(), repo=StubRepo(), gh=self._fake_gh()
        )
        report = reconciler.reconcile()
        github = report["github"]
        self.assertTrue(github["available"])
        self.assertEqual(github["errors"], [])
        self.assertEqual(github["focus_pr"]["headRefOid"], "a" * 40)
        self.assertEqual([pr["number"] for pr in github["open_prs"]], [81])
        self.assertEqual([issue["number"] for issue in github["open_issues"]], [7])

    def test_reconcile_escalates_a_register_contradiction(self):
        """THEMIS F4: the conflict reaches the report and the notes."""
        planning = self.config.repo_root / "docs" / "planning"
        (planning / "OWNER-DECISIONS.md").write_text(
            "| OD-10 | Merge | #55 | OPEN — NOT ADOPTED | integration |\n"
            "\n"
            "## OD-10 — Merge authorization\n"
            "\n"
            "- **Status:** DECIDED — OPTION B ADOPTED\n",
            encoding="utf-8",
        )
        report = Reconciler(
            self.config, FakeClock(), repo=StubRepo(), gh="/nonexistent/gh"
        ).reconcile()
        contradictions = report["owner_decisions"]["contradictions"]
        self.assertEqual([item["decision_id"] for item in contradictions], ["OD-10"])
        self.assertIn("OD-10", report["owner_decisions"]["open"])
        self.assertTrue(
            any("contradicts itself" in note for note in report["notes"])
        )
