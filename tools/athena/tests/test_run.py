import subprocess
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena import state as st
from athena.clock import FakeClock
from athena.config import PANTHEON_SKILLS
from athena.errors import DeadlineExceeded, DelegationError
from athena.experiments.interruption_recovery import _SafeResources, run_experiment
from athena.resources import ResourceReport
from athena.run import RunController
from athena.state import StateStore
from athena.tests import StubRepo, make_config, make_task, seed_tasks
from athena.uow import UnitOfWork


def install_pantheon_skills(config):
    """Write a minimal SKILL.md for every required skill into the config root."""
    skills_root = Path(config.repo_root) / ".agents" / "skills"
    for name in PANTHEON_SKILLS:
        skill_dir = skills_root / name
        skill_dir.mkdir(parents=True, exist_ok=True)
        (skill_dir / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: {name} test skill\n---\n\n# {name}\n",
            encoding="utf-8",
        )


class _FakeReconciler:
    def reconcile(self, pr_number=81):
        return {
            "generated_at": "test",
            "repository": {"dirty": False},
            "owner_decisions": {"total": 0, "open": [], "decisions": []},
            "github": {"available": False, "errors": ["offline"]},
            "notes": [],
            "authoritative": "working tree and durable state",
        }


class _BrokenReconciler:
    def reconcile(self, pr_number=81):
        raise RuntimeError("github unreachable")


class _LateBlockingResources:
    """Safe at begin(), then blocked for the mid-run check."""

    def __init__(self):
        self.calls = 0

    def check(self, workspace=None, active_children=0):
        self.calls += 1
        return ResourceReport(
            free_disk_mb=100_000,
            workspace_mb=1,
            memory_percent=99,
            active_children=active_children,
            blockers=["memory 99% above limit"] if self.calls > 1 else [],
        )


class _OverrunResources:
    """Safe at begin(), then advances the clock past the budget on the mid-run check.

    Simulates a run whose work overruns its watchdog budget before completion is
    judged, without raising from check(): the deadline verdict must still trip.
    """

    def __init__(self, clock, budget_seconds):
        self.clock = clock
        self.budget_seconds = budget_seconds
        self.calls = 0

    def check(self, workspace=None, active_children=0):
        self.calls += 1
        if self.calls > 1:
            self.clock.advance(self.budget_seconds + 1)
        return ResourceReport(
            free_disk_mb=100_000,
            workspace_mb=1,
            memory_percent=10,
            active_children=active_children,
        )


class _RecordingResources:
    def __init__(self):
        self.active_children: list[int] = []

    def check(self, workspace=None, active_children=0):
        self.active_children.append(active_children)
        return ResourceReport(
            free_disk_mb=100_000,
            workspace_mb=1,
            memory_percent=10,
            active_children=active_children,
        )


class RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        install_pantheon_skills(self.config)
        self.store = StateStore(self.config)
        self.clock = FakeClock()

    def tearDown(self):
        self.tmp.cleanup()

    def _controller(self) -> RunController:
        uow = UnitOfWork(
            self.config, clock=self.clock, repo=StubRepo(), resources=_SafeResources()
        )
        return RunController(
            self.config, clock=self.clock, uow=uow, reconciler=_FakeReconciler()
        )

    def test_default_watchdog_budget_is_the_harness_budget(self):
        controller = self._controller()
        self.assertEqual(
            controller.watchdog.budget_seconds, self.config.harness_budget_seconds
        )
        self.assertGreater(
            controller.watchdog.budget_seconds, self.config.max_uow_seconds
        )

    def test_explicit_budget_is_clamped_to_harness_budget(self):
        controller = self._controller()
        controller.run(objective="oversized budget", budget_seconds=999_999)
        self.assertEqual(
            controller.watchdog.budget_seconds, self.config.harness_budget_seconds
        )

    def test_dispatch_probe_covers_all_nine_skills(self):
        controller = self._controller()
        deadline = (self.clock.now() + timedelta(minutes=10)).isoformat()
        probe = controller.dispatch_probe(deadline)
        self.assertEqual({item["skill"] for item in probe}, set(PANTHEON_SKILLS))
        self.assertTrue(all(item["dispatchable"] for item in probe))

    def test_dispatch_probe_reports_deleted_skill_non_dispatchable(self):
        """ATH-AC-115: a skill whose SKILL.md is gone cannot be dispatched."""
        controller = self._controller()
        deadline = (self.clock.now() + timedelta(minutes=10)).isoformat()
        removed = PANTHEON_SKILLS[0]
        (Path(self.config.repo_root) / ".agents" / "skills" / removed / "SKILL.md").unlink()
        probe = {item["skill"]: item for item in controller.dispatch_probe(deadline)}
        self.assertFalse(probe[removed]["dispatchable"])
        self.assertIn("skill SKILL.md missing on disk", probe[removed]["problems"])
        self.assertTrue(
            all(
                item["dispatchable"]
                for name, item in probe.items()
                if name != removed
            )
        )

    def test_dispatch_contract_binds_artifact_sha(self):
        controller = self._controller()
        task = make_task("T1", assigned_skill="hephaestus-engineering", status="READY")
        deadline = (self.clock.now() + timedelta(minutes=10)).isoformat()
        sha = StubRepo().state.head_sha
        contract = controller._contract_for(task, deadline, sha)
        self.assertIn(sha, contract.objective)
        self.assertTrue(any(sha in item for item in contract.required_evidence))
        self.assertEqual(contract.artifact_sha, sha)

    def test_run_dispatches_selected_task_and_checkpoints(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        report = self._controller().run(objective="bounded run", budget_seconds=600)
        self.assertEqual(report["status"], "COMPLETE")
        self.assertEqual(report["task_selected"], "T1")
        self.assertEqual(report["dispatched"]["skill"], "hephaestus-engineering")
        self.assertTrue(all(item["dispatchable"] for item in report["dispatch_probe"]))
        self.assertTrue(Path(report["finish"]["checkpoint"]).exists())
        self.assertEqual(report["signals"]["health"], "OK")

    def test_non_dispatchable_selected_skill_never_creates_a_delegation(self):
        """THEMIS F2: the dispatch probe is a control, not an advisory report."""
        removed = "hephaestus-engineering"
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill=removed, status="READY"),
        )
        (Path(self.config.repo_root) / ".agents" / "skills" / removed / "SKILL.md").unlink()
        controller = self._controller()
        report = controller.run(objective="bounded run", budget_seconds=600)
        self.assertEqual(report["status"], "DISPATCH_FAILED")
        self.assertIn("not dispatchable", report["dispatched"]["failed"])
        self.assertNotIn("delegation_id", report["dispatched"])
        self.assertEqual(self.store.delegations.for_execution(controller.uow.execution_id), [])
        events = [
            event["event"]
            for event in controller.observability.events(report["execution_id"])
        ]
        self.assertIn("DELEGATION_FAILED", events)
        self.assertNotIn("DELEGATED", events)

    def test_child_deadline_never_outlives_the_watchdog(self):
        """THEMIS F11: a child deadline is clamped to the run's own budget."""
        from athena.watchdog import Watchdog

        controller = self._controller()
        controller.watchdog = Watchdog(self.clock, 120).start()
        uow_deadline = (self.clock.now() + timedelta(minutes=25)).isoformat()
        child = controller._child_deadline(uow_deadline)
        self.assertLess(st.parse_time(child), st.parse_time(uow_deadline))
        budget_deadline = controller.watchdog.child_deadline(
            controller.watchdog.remaining_seconds()
        )
        self.assertLessEqual(st.parse_time(child), st.parse_time(budget_deadline))

    def test_run_records_a_missing_state_branch_without_failing(self):
        """THEMIS F6: recovery runs in the lifecycle and degrades honestly."""
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        report = self._controller().run(objective="bounded run", budget_seconds=600)
        self.assertFalse(report["durable_recovery"]["available"])
        self.assertEqual(report["status"], "COMPLETE")

    def test_run_exports_durable_state_to_the_state_branch(self):
        """THEMIS F6: the checkpoint is persisted, not only written locally."""
        subprocess.run(["git", "init", "-q"], cwd=self.config.repo_root, check=True)
        subprocess.run(
            ["git", "config", "user.email", "athena@example.test"],
            cwd=self.config.repo_root, check=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "ATHENA Test"],
            cwd=self.config.repo_root, check=True,
        )
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        report = self._controller().run(objective="bounded run", budget_seconds=600)
        self.assertTrue(report["durable_export"]["exported"])
        self.assertEqual(report["durable_export"]["branch"], self.config.state_branch)
        listing = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", self.config.state_branch],
            cwd=self.config.repo_root, capture_output=True, text=True, check=True,
        ).stdout
        self.assertIn("CURRENT.json", listing)

    def test_run_emits_deadline_signal_when_the_watchdog_expires(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        controller = self._controller()

        def expired(phase):
            raise DeadlineExceeded(f"no time left for {phase}")

        controller.watchdog.check = expired
        report = controller.run(budget_seconds=None)
        events = [
            event["event"]
            for event in controller.observability.events(report["execution_id"])
        ]
        self.assertIn("RUN_DEADLINE_EXCEEDED", events)
        self.assertEqual(report["signals"]["health"], "BLOCKED")

    def test_deadline_skipped_dispatch_never_reports_complete(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        controller = self._controller()

        def skip(contract, child_execution_id=None):
            raise DeadlineExceeded("deadline passed before dispatch")

        controller.uow.delegate = skip
        report = controller.run(budget_seconds=600)
        events = [
            event["event"]
            for event in controller.observability.events(report["execution_id"])
        ]
        self.assertIn("skipped", report["dispatched"])
        self.assertIn("DELEGATION_SKIPPED", events)
        self.assertIn("RUN_DEADLINE_EXCEEDED", events)
        self.assertEqual(report["status"], "RUN_DEADLINE_EXCEEDED")
        self.assertNotEqual(report["status"], "COMPLETE")

    def test_run_emits_delegation_failed_when_dispatch_fails(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        controller = self._controller()

        def refuse(contract, child_execution_id=None):
            raise DelegationError("worker limit 1 reached")

        controller.uow.delegate = refuse
        report = controller.run(budget_seconds=600)
        events = [
            event["event"]
            for event in controller.observability.events(report["execution_id"])
        ]
        self.assertIn("DELEGATION_FAILED", events)
        self.assertIn("failed", report["dispatched"])
        self.assertEqual(report["status"], "DISPATCH_FAILED")
        self.assertEqual(report["signals"]["health"], "BLOCKED")

    def test_budget_overrun_never_reports_complete(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        budget = 600
        controller = RunController(
            self.config,
            clock=self.clock,
            uow=UnitOfWork(
                self.config,
                clock=self.clock,
                repo=StubRepo(),
                resources=_OverrunResources(self.clock, budget),
            ),
            reconciler=_FakeReconciler(),
        )
        report = controller.run(objective="overrun", budget_seconds=budget)
        self.assertNotEqual(report["status"], "COMPLETE")
        self.assertEqual(report["status"], "RUN_DEADLINE_EXCEEDED")
        self.assertGreaterEqual(report["elapsed_seconds"], budget)
        events = [
            event["event"]
            for event in controller.observability.events(report["execution_id"])
        ]
        self.assertIn("RUN_DEADLINE_EXCEEDED", events)
        self.assertEqual(report["signals"]["health"], "BLOCKED")

    def test_run_defers_when_lock_is_held(self):
        holder = UnitOfWork(
            self.config, clock=self.clock, repo=StubRepo(), resources=_SafeResources()
        )
        first = holder.begin(slot="2026-01-01T00:00Z")
        self.assertEqual(first.status, "RUN")
        try:
            report = self._controller().run(budget_seconds=600)
            self.assertEqual(report["status"], "DEFERRED")
        finally:
            holder.lock.release()

    def test_mid_run_resource_block_prevents_dispatch_and_reports_blocked(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        controller = RunController(
            self.config,
            clock=self.clock,
            uow=UnitOfWork(
                self.config,
                clock=self.clock,
                repo=StubRepo(),
                resources=_LateBlockingResources(),
            ),
            reconciler=_FakeReconciler(),
        )
        report = controller.run(budget_seconds=600)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["dispatched"])
        events = [
            event["event"]
            for event in controller.observability.events(report["execution_id"])
        ]
        self.assertIn("RESOURCE_BLOCKED", events)
        self.assertIn("UOW_BLOCKED", events)
        self.assertEqual(report["signals"]["health"], "BLOCKED")

    def test_resource_check_receives_active_child_count(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        self.store.delegations.add(
            st.Delegation(
                parent_execution_id="EXEC-OLD",
                task_id="T0",
                skill="hephaestus-engineering",
                delegated_at="2026-01-01T00:00:00+00:00",
                deadline="2026-12-31T00:00:00+00:00",
                result_status=st.RESULT_PENDING,
            )
        )
        resources = _RecordingResources()
        controller = RunController(
            self.config,
            clock=self.clock,
            uow=UnitOfWork(
                self.config, clock=self.clock, repo=StubRepo(), resources=resources
            ),
            reconciler=_FakeReconciler(),
        )
        controller.run(budget_seconds=600)
        # begin() -> mid-run check -> finish(); the mid-run check must see the child.
        self.assertGreaterEqual(len(resources.active_children), 2)
        self.assertEqual(resources.active_children[1], 1)

    def test_interruption_recovery_experiment_passes(self):
        self.assertTrue(run_experiment()["passed"])

    def test_interruption_recovery_uses_distinct_child_evidence(self):
        evidence = run_experiment()
        self.assertTrue(evidence["passed"])
        checks = {item["check"]: item["passed"] for item in evidence["checks"]}
        self.assertTrue(
            checks[
                "review with orchestrator execution id is rejected by the "
                "independence gate"
            ]
        )
        self.assertNotEqual(
            evidence["review"]["reviewer_execution_id"],
            evidence["recovered_execution_id"],
        )
        self.assertNotEqual(
            evidence["verification"]["verifier_execution_id"],
            evidence["recovered_execution_id"],
        )

    def test_interruption_recovery_kills_a_real_process(self):
        """ATH-AC-118: SIGKILL a live orchestrator instead of simulating the crash."""
        evidence = run_experiment()
        self.assertTrue(evidence["passed"], evidence["checks"])
        kill = evidence["kill_recovery"]
        self.assertTrue(kill["passed"])
        self.assertLess(kill["child_returncode"], 0, kill["child_returncode"])
        self.assertEqual(
            kill["recovery"]["previous_execution_id"], kill["child_execution_id"]
        )
        self.assertNotEqual(kill["child_execution_id"], kill["recovered_execution_id"])
        self.assertEqual(kill["lease_after_kill"]["pid"], kill["child_pid"])


    def test_failure_still_checkpoints_and_releases_lock(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        controller = RunController(
            self.config,
            clock=self.clock,
            uow=UnitOfWork(
                self.config,
                clock=self.clock,
                repo=StubRepo(),
                resources=_SafeResources(),
            ),
            reconciler=_BrokenReconciler(),
        )
        with self.assertRaises(RuntimeError):
            controller.run(objective="aborted run", budget_seconds=600)

        current = self.store.load_current()
        self.assertEqual(current.status, "FINISHED")
        self.assertEqual(current.phase, "CHECKPOINT")
        self.assertTrue(current.last_checkpoint)
        self.assertTrue(Path(current.last_checkpoint).exists())

        successor = UnitOfWork(
            self.config, clock=self.clock, repo=StubRepo(), resources=_SafeResources()
        )
        self.assertEqual(successor.begin().status, "RUN")
        successor.finish(reason="release after recovery probe")

    def test_discovered_task_is_promoted_and_dispatched(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="DISCOVERED"),
        )
        report = self._controller().run(budget_seconds=600)
        self.assertEqual(report["status"], "COMPLETE")
        self.assertEqual(report["task_selected"], "T1")
        self.assertEqual(report["dispatched"]["skill"], "hephaestus-engineering")

    def test_corrupt_current_state_is_quarantined_and_run_continues(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="hephaestus-engineering", status="READY"),
        )
        self.config.current_path.write_text("{not json", encoding="utf-8")

        report = self._controller().run(budget_seconds=600)

        self.assertEqual(report["status"], "COMPLETE")
        quarantined = list(self.config.state_dir.glob("CURRENT.json.corrupt-*"))
        self.assertEqual(len(quarantined), 1)
        self.assertIn(
            "STATE_CORRUPT", [event["event"] for event in self.store.history()]
        )

    def test_run_with_no_eligible_work_reports_idle_not_complete(self):
        # Empty ledger: nothing is selected, so nothing is dispatched.
        controller = self._controller()
        report = controller.run(budget_seconds=600)
        self.assertEqual(report["status"], "IDLE")
        self.assertNotEqual(report["status"], "COMPLETE")
        self.assertIsNone(report["task_selected"])
        self.assertIsNone(report["dispatched"])
        events = [
            event["event"]
            for event in controller.observability.events(report["execution_id"])
        ]
        self.assertIn("RUN_FINISHED", events)
        self.assertEqual(report["signals"]["health"], "OK")

    def test_review_only_ledger_defers_instead_of_redelegating(self):
        seed_tasks(
            self.store,
            make_task(
                "R1", assigned_skill="hephaestus-engineering", status="AWAITING_REVIEW"
            ),
        )
        controller = self._controller()
        report = controller.run(budget_seconds=600)
        events = [
            event["event"]
            for event in controller.observability.events(report["execution_id"])
        ]
        self.assertEqual(report["status"], "AWAITING_REVIEW")
        self.assertEqual(report["deferred_for_review"], "R1")
        self.assertIsNone(report["dispatched"])
        self.assertIn("DELEGATION_DEFERRED", events)
        self.assertNotIn("DELEGATION_FAILED", events)
        self.assertEqual(controller.uow.store.delegations.active(), [])
        self.assertEqual(report["signals"]["health"], "OK")

    def test_review_task_defers_but_other_work_is_dispatched(self):
        seed_tasks(
            self.store,
            make_task(
                "R1",
                assigned_skill="hephaestus-engineering",
                status="AWAITING_REVIEW",
                priority=1,
            ),
            make_task(
                "T1",
                assigned_skill="hephaestus-engineering",
                status="READY",
                priority=2,
            ),
        )
        controller = self._controller()
        report = controller.run(budget_seconds=600)
        self.assertEqual(report["status"], "COMPLETE")
        self.assertEqual(report["deferred_for_review"], "R1")
        self.assertEqual(report["dispatch_task"], "T1")
        self.assertEqual(report["dispatched"]["task_id"], "T1")
        self.assertEqual(report["signals"]["health"], "OK")

    def test_refused_delegation_transition_leaves_no_orphan_row(self):
        seed_tasks(
            self.store,
            make_task(
                "R1", assigned_skill="hephaestus-engineering", status="AWAITING_REVIEW"
            ),
        )
        controller = self._controller()
        begin = controller.uow.begin(slot="2026-01-01T00:00Z")
        self.assertEqual(begin.status, "RUN")
        task = controller.uow.store.tasks.get("R1")
        contract = controller._contract_for(task, begin.state.uow_deadline)
        with self.assertRaises(st.StateError):
            controller.uow.delegate(contract)
        self.assertEqual(controller.uow.store.delegations.load(), [])
        controller.uow.finish(reason="release after refused delegation")
