import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena.clock import FakeClock
from athena.config import PANTHEON_SKILLS
from athena.errors import DeadlineExceeded, DelegationError
from athena.experiments.interruption_recovery import _SafeResources, run_experiment
from athena.run import RunController
from athena.state import StateStore
from athena.tests import StubRepo, make_config, make_task, seed_tasks
from athena.uow import UnitOfWork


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


class RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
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

    def test_dispatch_probe_covers_all_nine_skills(self):
        controller = self._controller()
        deadline = (self.clock.now() + timedelta(minutes=10)).isoformat()
        probe = controller.dispatch_probe(deadline)
        self.assertEqual({item["skill"] for item in probe}, set(PANTHEON_SKILLS))
        self.assertTrue(all(item["dispatchable"] for item in probe))

    def test_dispatch_contract_binds_artifact_sha(self):
        controller = self._controller()
        task = make_task("T1", assigned_skill="hephaestus-engineering", status="READY")
        deadline = (self.clock.now() + timedelta(minutes=10)).isoformat()
        sha = StubRepo().state.head_sha
        contract = controller._contract_for(task, deadline, sha)
        self.assertIn(sha, contract.objective)
        self.assertTrue(any(sha in item for item in contract.required_evidence))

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

    def test_interruption_recovery_experiment_passes(self):
        self.assertTrue(run_experiment()["passed"])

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

