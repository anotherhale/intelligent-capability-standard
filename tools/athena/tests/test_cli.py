import contextlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from athena.cli import main
from athena.config import AthenaConfig
from athena.state import StateStore
from athena.tests import mark_complete


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        (self.repo / ".agents" / "skills").mkdir(parents=True)
        self.state = self.root / "state"

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(
                [
                    "--repo",
                    str(self.repo),
                    "--state-dir",
                    str(self.state),
                    *argv,
                ]
            )
        return code, json.loads(buffer.getvalue())

    def test_schedule_validation_accepts_every_thirty_minutes(self):
        code, payload = self.run_cli(
            "schedule", "--validate", "--expression", "*/30 * * * *"
        )
        self.assertEqual(code, 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["schedule"]["expression"], "*/30 * * * *")
        self.assertIn("next", payload)

    def test_schedule_validation_rejects_a_different_interval(self):
        code, payload = self.run_cli(
            "schedule", "--validate", "--expression", "*/15 * * * *"
        )
        self.assertEqual(code, 2)
        self.assertFalse(payload["ok"])

    def test_task_add_list_and_select(self):
        code, _ = self.run_cli(
            "task",
            "add",
            "--task-id",
            "T1",
            "--description",
            "persist ATHENA",
            "--priority",
            "1",
            "--ready",
        )
        self.assertEqual(code, 0)
        code, listed = self.run_cli("task", "list")
        self.assertEqual(code, 0)
        self.assertEqual([t["task_id"] for t in listed["tasks"]], ["T1"])
        code, selected = self.run_cli("task", "select")
        self.assertEqual(code, 0)
        self.assertEqual(selected["task"]["task_id"], "T1")

    def test_task_reopen_rejects_a_non_terminal_task(self):
        self.run_cli(
            "task", "add", "--task-id", "T1", "--description", "x", "--ready"
        )
        code, payload = self.run_cli(
            "task", "reopen", "--task-id", "T1", "--reason", "not done"
        )
        self.assertEqual(code, 2)
        self.assertIn("not terminal", payload["detail"])

    def test_task_reopen_returns_a_completed_task_to_ready(self):
        self.run_cli(
            "task", "add", "--task-id", "T1", "--description", "x", "--ready"
        )
        config = AthenaConfig.load(
            repo_root=self.repo, state_root=self.state
        )
        store = StateStore(config)
        store.tasks.transition("T1", "IN_PROGRESS")
        mark_complete(store, "T1")
        code, payload = self.run_cli(
            "task",
            "reopen",
            "--task-id",
            "T1",
            "--reason",
            "evidence was self-attested",
            "--next-action",
            "re-review at live SHA",
        )
        self.assertEqual(code, 0)
        task = payload["task"]
        self.assertEqual(task["status"], "READY")
        self.assertEqual(task["reviews"], [])
        self.assertEqual(len(task["reopenings"]), 1)
        self.assertEqual(task["reopenings"][0]["previous_status"], "COMPLETE")

    def test_status_reports_no_current_unit_of_work(self):
        code, payload = self.run_cli("status")
        self.assertEqual(code, 0)
        self.assertIsNone(payload["current"])

    def test_run_rejects_non_positive_budget_with_structured_error(self):
        code, payload = self.run_cli("run", "--budget", "0")
        self.assertNotEqual(code, 0)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error"], "ConfigError")

    def test_run_rejects_negative_budget_with_structured_error(self):
        code, payload = self.run_cli("run", "--budget", "-60")
        self.assertNotEqual(code, 0)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error"], "ConfigError")

    def test_begin_and_finish_round_trip(self):
        code, started = self.run_cli("begin", "--objective", "persist ATHENA")
        self.assertEqual(code, 0)
        self.assertEqual(started["status"], "RUN")
        execution_id = started["execution_id"]
        self.assertGreater(started["remaining_seconds"], 0)

        code, status = self.run_cli("status")
        self.assertEqual(code, 0)
        self.assertEqual(status["current"]["execution_id"], execution_id)
        self.assertEqual(status["current"]["status"], "RUNNING")

        code, finished = self.run_cli("finish", "--reason", "cli test")
        self.assertEqual(code, 0)
        self.assertEqual(finished["status"], "FINISHED")
        self.assertTrue(Path(finished["checkpoint"]).is_file())
        self.assertIn("ATHENA UoW REPORT", finished["report_text"])

    def test_finish_records_every_evidence_item(self):
        code, _ = self.run_cli("begin", "--objective", "evidence list")
        self.assertEqual(code, 0)
        code, finished = self.run_cli(
            "finish",
            "--reason",
            "multi evidence",
            "--evidence",
            "pytest: 247 passed",
            "--evidence",
            "gh pr view 81: draft open",
        )
        self.assertEqual(code, 0)
        checkpoint = Path(finished["checkpoint"]).read_text()
        self.assertIn("- pytest: 247 passed", checkpoint)
        self.assertIn("- gh pr view 81: draft open", checkpoint)
        self.assertIn("- pytest: 247 passed", finished["report_text"])
        self.assertIn("- gh pr view 81: draft open", finished["report_text"])

    def test_cross_process_begin_then_finish_releases_the_lock(self):
        import os
        import subprocess
        import sys

        tools_dir = str(Path(__file__).resolve().parents[2])
        env = dict(os.environ)
        env["PYTHONPATH"] = tools_dir + os.pathsep + env.get("PYTHONPATH", "")

        def run_process(*argv):
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "athena",
                    "--repo",
                    str(self.repo),
                    "--state-dir",
                    str(self.state),
                    *argv,
                ],
                capture_output=True,
                text=True,
                env=env,
                cwd=tools_dir,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)

        started = run_process("begin", "--objective", "cross-process")
        self.assertEqual(started["status"], "RUN")
        lock_file = self.state / "locks" / "ATHENA.lock"
        self.assertEqual(json.loads(lock_file.read_text())["status"], "HELD")

        finished = run_process("finish", "--reason", "cross-process finish")
        self.assertEqual(finished["status"], "FINISHED")
        self.assertTrue(finished["released"])
        self.assertEqual(finished["release"]["status"], "RELEASED")
        self.assertEqual(json.loads(lock_file.read_text())["status"], "RELEASED")

    def test_second_begin_is_deferred_while_the_first_holds_the_lock(self):
        code, _ = self.run_cli("begin")
        self.assertEqual(code, 0)
        code, second = self.run_cli("begin")
        self.assertEqual(code, 0)
        self.assertEqual(second["status"], "DEFERRED")
        self.run_cli("finish")

    def test_authority_check_denies_merge_without_authorization(self):
        code, payload = self.run_cli("authority-check", "--merge")
        self.assertEqual(code, 2)
        self.assertFalse(payload["ok"])
        self.assertIn("OD-10", payload["violation"])

    def test_authority_check_denies_protected_paths(self):
        code, payload = self.run_cli(
            "authority-check", "--paths", "AGENTS.md", "docs/adr/ADR-0001.md"
        )
        self.assertEqual(code, 2)
        self.assertFalse(payload["ok"])
        self.assertIn("owner authorization", payload["violation"])

    def test_authority_check_denies_constitutional_amendments(self):
        code, payload = self.run_cli("authority-check", "--paths", "docs/CONSTITUTION.md")
        self.assertEqual(code, 2)
        self.assertFalse(payload["ok"])
        self.assertIn("constitutional", payload["violation"])


    def test_release_command_reports_absent_lock(self):
        code, payload = self.run_cli("release", "--reason", "cli test")
        self.assertEqual(code, 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["lock"]["status"], "ABSENT")


class StandaloneAttributionTests(unittest.TestCase):
    """B-1: separate-process commands attribute ARGUS events to the active UoW."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        (self.repo / ".agents" / "skills").mkdir(parents=True)
        self.state = self.root / "state"

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(
                ["--repo", str(self.repo), "--state-dir", str(self.state), *argv]
            )
        return code, json.loads(buffer.getvalue())

    def events(self, name):
        path = self.state / "observability" / "EVENTS.jsonl"
        rows = [
            json.loads(line) for line in path.read_text().splitlines() if line.strip()
        ]
        return [row for row in rows if row.get("event") == name]

    def deadline(self, minutes=10):
        return (datetime.now(timezone.utc) + timedelta(minutes=minutes)).isoformat()

    def delegate(self, deadline):
        return self.run_cli(
            "delegate",
            "--task-id",
            "T1",
            "--skill",
            "hephaestus-engineering",
            "--objective",
            "implement",
            "--scope",
            "tools/athena",
            "--deliverable",
            "commit",
            "--criterion",
            "tests pass",
            "--deadline",
            deadline,
            "--evidence",
            "pytest",
        )

    def test_delegation_result_attributes_to_the_active_uow(self):
        code, begun = self.run_cli("begin", "--objective", "attribution")
        self.assertEqual(code, 0)
        execution_id = begun["execution_id"]
        self.run_cli("task", "add", "--task-id", "T1", "--description", "t", "--ready")
        self.assertEqual(self.delegate(self.deadline())[0], 0)
        code, _ = self.run_cli(
            "delegation-result",
            "--task-id",
            "T1",
            "--result",
            "SUCCEEDED",
            "--evidence",
            "pytest: 12 passed",
        )
        self.assertEqual(code, 0)
        events = self.events("DELEGATION_RESULT")
        self.assertTrue(events)
        self.assertEqual(events[-1].get("execution_id"), execution_id)

    def test_delegation_result_forwards_artifact_sha_to_the_ledger(self):
        self.assertEqual(self.run_cli("begin", "--objective", "sha forwarding")[0], 0)
        self.run_cli("task", "add", "--task-id", "T1", "--description", "t", "--ready")
        self.assertEqual(self.delegate(self.deadline())[0], 0)
        sha = "b" * 40
        code, payload = self.run_cli(
            "delegation-result",
            "--task-id",
            "T1",
            "--result",
            "SUCCEEDED",
            "--evidence",
            "pytest: 12 passed",
            "--sha",
            sha,
        )
        self.assertEqual(code, 0)
        self.assertEqual(payload["delegation"]["artifact_sha"], sha)
        ledger = json.loads((self.state / "state" / "DELEGATION-LEDGER.json").read_text())
        self.assertEqual(ledger["delegations"][0]["artifact_sha"], sha)

    def test_delegation_result_rejects_malformed_artifact_sha(self):
        self.assertEqual(self.run_cli("begin", "--objective", "sha rejection")[0], 0)
        self.run_cli("task", "add", "--task-id", "T1", "--description", "t", "--ready")
        self.assertEqual(self.delegate(self.deadline())[0], 0)
        code, payload = self.run_cli(
            "delegation-result",
            "--task-id",
            "T1",
            "--result",
            "SUCCEEDED",
            "--evidence",
            "pytest: 12 passed",
            "--sha",
            "abc123",
        )
        self.assertEqual(code, 2)
        self.assertEqual(payload["error"], "StateError")
        ledger = json.loads((self.state / "state" / "DELEGATION-LEDGER.json").read_text())
        self.assertIsNone(ledger["delegations"][0]["artifact_sha"])

    def test_delegation_result_can_target_the_owning_execution(self):
        _, first = self.run_cli("begin", "--objective", "first")
        owner = first["execution_id"]
        self.run_cli("task", "add", "--task-id", "T1", "--description", "t", "--ready")
        self.assertEqual(self.delegate(self.deadline())[0], 0)
        self.assertEqual(self.run_cli("finish")[0], 0)
        _, second = self.run_cli("begin", "--objective", "second")
        self.assertNotEqual(second["execution_id"], owner)
        code, payload = self.run_cli(
            "delegation-result",
            "--task-id",
            "T1",
            "--result",
            "SUCCEEDED",
            "--parent-execution-id",
            owner,
        )
        self.assertEqual(code, 0)
        self.assertEqual(payload["delegation"]["parent_execution_id"], owner)

    def test_observe_defaults_health_to_current_execution(self):
        _, current = self.run_cli("begin", "--objective", "current")
        execution_id = current["execution_id"]
        events_path = self.state / "observability" / "EVENTS.jsonl"
        events_path.parent.mkdir(parents=True, exist_ok=True)
        rows = [
            {
                "event": "UOW_BLOCKED",
                "at": datetime.now(timezone.utc).isoformat(),
                "execution_id": "E_HISTORICAL",
                "reason": "earlier run",
            },
            {
                "event": "RUN_STARTED",
                "at": datetime.now(timezone.utc).isoformat(),
                "execution_id": execution_id,
            },
        ]
        with events_path.open("a") as handle:
            for row in rows:
                handle.write(json.dumps(row) + "\n")
        code, payload = self.run_cli("observe")
        self.assertEqual(code, 0)
        self.assertEqual(payload["execution_id"], execution_id)
        self.assertEqual(payload["health"], "OK")
        self.assertNotIn("UOW_BLOCKED", payload["severe_events"])
        resources = payload["resources"]
        self.assertIn("free_disk_mb", resources)
        self.assertIn("blockers", resources)
        self.assertEqual(resources["active_children"], 0)


    def test_zeus_request_decide_list_round_trip(self):
        skill = self.repo / ".agents" / "skills" / "zeus-adjudication" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text(
            "---\nname: zeus-adjudication\ndescription: bounded adjudication\n---\n",
            encoding="utf-8",
        )
        code, payload = self.run_cli(
            "zeus",
            "request",
            "--question",
            "which option?",
            "--options",
            "a",
            "--options",
            "b",
            "--evidence",
            "ADR-0001",
            "--task",
            "T1",
            "--execution-id",
            "ATHENA-E1",
        )
        self.assertEqual(code, 0)
        decision_id = payload["decision"]["decision_id"]

        code, payload = self.run_cli(
            "zeus",
            "decide",
            decision_id,
            "--disposition",
            "DECIDE",
            "--adjudicator",
            "ZEUS-E1",
            "--option",
            "a",
            "--rationale",
            "a matches ADR-0001",
            "--evidence",
            "ADR-0001",
        )
        self.assertEqual(code, 0)
        self.assertFalse(payload["decision"]["confers_integration_authority"])

        code, payload = self.run_cli("zeus", "list", decision_id)
        self.assertEqual(code, 0)
        self.assertEqual(payload["decision"]["disposition"], "DECIDE")

        code, payload = self.run_cli("zeus", "list")
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["decided"], 1)
        self.assertFalse(payload["summary"]["merge_authority_granted"])

    def test_zeus_comma_separated_options_are_decidable_and_listed(self):
        skill = self.repo / ".agents" / "skills" / "zeus-adjudication" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text(
            "---\nname: zeus-adjudication\ndescription: bounded adjudication\n---\n",
            encoding="utf-8",
        )
        code, payload = self.run_cli(
            "zeus",
            "request",
            "--question",
            "clamp or reject?",
            "--options",
            "clamp,reject",
            "--classification",
            "routine-implementation",
            "--execution-id",
            "ATHENA-E2",
        )
        self.assertEqual(code, 0)
        decision = payload["decision"]
        self.assertEqual(decision["options"], ["clamp", "reject"])
        decision_id = decision["decision_id"]

        code, payload = self.run_cli(
            "zeus",
            "decide",
            decision_id,
            "--disposition",
            "DECIDE",
            "--adjudicator",
            "ZEUS-E2",
            "--option",
            "clamp",
            "--rationale",
            "clamp preserves the budget contract",
            "--evidence",
            "probe",
        )
        self.assertEqual(code, 0)
        self.assertEqual(payload["decision"]["selected_option"], "clamp")
        self.assertFalse(payload["decision"]["confers_integration_authority"])

        code, payload = self.run_cli("zeus", "list")
        self.assertEqual(code, 0)
        rows = payload["summary"]["decisions"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["decision_id"], decision_id)
        self.assertEqual(rows[0]["status"], "DECIDED")
        self.assertEqual(rows[0]["disposition"], "DECIDE")
        self.assertEqual(rows[0]["selected_option"], "clamp")
        self.assertNotIn("records", payload["summary"])

    def test_zeus_request_fails_closed_without_the_skill(self):
        code, payload = self.run_cli(
            "zeus", "request", "--question", "which option?", "--options", "a"
        )
        self.assertEqual(code, 2)
        self.assertIn("zeus-adjudication", payload["detail"])

    def test_authority_check_rejects_zeus_authorized_merge(self):
        code, payload = self.run_cli(
            "authority-check", "--zeus-action", "merge"
        )
        self.assertEqual(code, 2)
        self.assertFalse(payload["ok"])
        code, payload = self.run_cli(
            "authority-check", "--zeus-action", "revise-proposal"
        )
        self.assertEqual(code, 0)
        self.assertTrue(payload["ok"])

    def test_authority_check_rejects_release_adjacent_zeus_actions(self):
        # ZEUS-20261210T0843Z-6cb22f: publish/tag join the prohibited set.
        for action in ("publish", "tag"):
            with self.subTest(action=action):
                code, payload = self.run_cli(
                    "authority-check", "--zeus-action", action
                )
                self.assertEqual(code, 2)
                self.assertFalse(payload["ok"])
                self.assertIn(action, payload["violation"])

    def test_authority_check_rejects_force_push_zeus_action(self):
        # ZEUS-20261210T0933Z-a9029c: force-push is not bounded delivery.
        code, payload = self.run_cli(
            "authority-check", "--zeus-action", "force-push"
        )
        self.assertEqual(code, 2)
        self.assertFalse(payload["ok"])
        self.assertIn("force-push", payload["violation"])

    def test_authority_check_screens_prohibited_prose_variants(self):
        # THEMIS F8: the CLI only matched exact hyphenated names, so
        # "force push" / "merging" passed a check the service would reject.
        for action in ("force push", "merging", "waive the review"):
            with self.subTest(action=action):
                code, payload = self.run_cli(
                    "authority-check", "--zeus-action", action
                )
                self.assertEqual(code, 2)
                self.assertFalse(payload["ok"])

    def test_authority_check_permits_bounded_push_delivery(self):
        # ZEUS-20261210T0843Z-6cb22f: PR-branch delivery is execution, not authority.
        code, payload = self.run_cli("authority-check", "--zeus-action", "push")
        self.assertEqual(code, 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["zeus_actions"], ["push"])

    def test_authority_check_reports_merge_violation_despite_permitted_zeus_action(self):
        # ATH-AC-92: a permitted ZEUS action must not mask a denied merge.
        code, payload = self.run_cli(
            "authority-check", "--merge", "--zeus-action", "push"
        )
        self.assertEqual(code, 2)
        self.assertFalse(payload["ok"])
        self.assertIn("OD-10", payload["violation"])
        self.assertEqual(len(payload["violations"]), 1)

    def test_skills_reports_adjudication_roster(self):
        code, payload = self.run_cli("skills")
        self.assertEqual(code, 1)
        self.assertEqual(payload["adjudication"], ["zeus-adjudication"])
        self.assertTrue(
            any("zeus-adjudication" in p for p in payload["adjudication_problems"])
        )


if __name__ == "__main__":
    unittest.main()
