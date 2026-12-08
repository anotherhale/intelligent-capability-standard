import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena import state as st
from athena.clock import FakeClock
from athena.errors import StateError
from athena.state import StateStore
from athena.tests import make_config, make_task, seed_tasks


class TaskTransitionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def test_legal_transition(self):
        seed_tasks(self.store, make_task("T1"))
        task = self.store.tasks.transition("T1", st.IN_PROGRESS, execution_id="E1")
        self.assertEqual(task.status, st.IN_PROGRESS)
        self.assertEqual(task.last_execution_id, "E1")

    def test_illegal_transition_is_rejected(self):
        seed_tasks(self.store, make_task("T1", status=st.DISCOVERED))
        with self.assertRaises(StateError):
            self.store.tasks.transition("T1", st.COMPLETE)

    def test_completed_task_cannot_be_reopened(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        self.store.tasks.transition("T1", st.COMPLETE, completion_gate=True)
        with self.assertRaises(StateError):
            self.store.tasks.transition("T1", st.READY)

    def test_upsert_cannot_reopen_completed_task(self):
        seed_tasks(self.store, make_task("T1", status=st.COMPLETE))
        with self.assertRaises(StateError):
            self.store.tasks.upsert(make_task("T1", status=st.READY))

    def test_transition_to_complete_is_rejected_without_completion_gate(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        with self.assertRaises(StateError):
            self.store.tasks.transition("T1", st.COMPLETE)
        task = self.store.tasks.transition("T1", st.COMPLETE, completion_gate=True)
        self.assertEqual(task.status, st.COMPLETE)

    def test_string_blocker_is_normalized_and_reconsidered(self):
        seed_tasks(
            self.store,
            make_task("B", status=st.BLOCKED, blocker="waiting on owner"),
        )
        self.assertEqual(
            self.store.tasks.get("B").blocker, {"reason": "waiting on owner"}
        )
        self.assertEqual(self.store.tasks.reconsider_blocked(FakeClock().now()), [])
        self.assertIsNone(self.store.tasks.select_next(FakeClock().now()))

    def test_unknown_status_is_rejected(self):
        with self.assertRaises(StateError):
            make_task("T1", status="DONE")


class EligibilityAndSelectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)
        self.clock = FakeClock()

    def tearDown(self):
        self.tmp.cleanup()

    def test_dependency_must_be_complete(self):
        seed_tasks(
            self.store,
            make_task("DEP", status=st.IN_PROGRESS),
            make_task("CHILD", dependencies=["DEP"]),
        )
        selected = self.store.tasks.select_next(self.clock.now())
        self.assertEqual(selected.task_id, "DEP")
        self.store.tasks.transition("DEP", st.COMPLETE, completion_gate=True)
        selected = self.store.tasks.select_next(self.clock.now())
        self.assertEqual(selected.task_id, "CHILD")

    def test_interrupted_work_is_resumed_first(self):
        seed_tasks(
            self.store,
            make_task("NEW", priority=1, status=st.READY),
            make_task("PARTIAL", priority=5, status=st.PARTIALLY_COMPLETE),
        )
        selected = self.store.tasks.select_next(self.clock.now())
        self.assertEqual(selected.task_id, "PARTIAL")

    def test_priority_one_ready_beats_lower_priority_ready(self):
        seed_tasks(
            self.store,
            make_task("LOW", priority=4, status=st.READY),
            make_task("HIGH", priority=1, status=st.READY),
        )
        selected = self.store.tasks.select_next(self.clock.now())
        self.assertEqual(selected.task_id, "HIGH")

    def test_completed_task_is_not_selected_again(self):
        seed_tasks(self.store, make_task("DONE", status=st.COMPLETE))
        self.assertIsNone(self.store.tasks.select_next(self.clock.now()))

    def test_blocked_task_is_preserved_and_reconsidered_on_retry_after(self):
        now = self.clock.now()
        blocked = make_task(
            "BLOCKED",
            status=st.BLOCKED,
            blocker={
                "reason": "waiting on owner decision",
                "since": now.isoformat(),
                "retry_after": (now + timedelta(minutes=10)).isoformat(),
            },
        )
        seed_tasks(self.store, blocked)
        self.assertIsNone(self.store.tasks.select_next(now))
        self.clock.advance(600)
        selected = self.store.tasks.select_next(self.clock.now())
        self.assertEqual(selected.task_id, "BLOCKED")
        self.assertEqual(selected.status, st.READY)

    def test_blocked_task_revives_when_dependency_completes(self):
        now = self.clock.now()
        seed_tasks(
            self.store,
            make_task("DEP", status=st.IN_PROGRESS),
            make_task(
                "WAITER",
                status=st.BLOCKED,
                dependencies=["DEP"],
                blocker={"reason": "dependency incomplete", "since": now.isoformat()},
            ),
        )
        self.clock.advance(60)
        self.store.tasks.transition("DEP", st.COMPLETE, completion_gate=True)
        revived = self.store.tasks.reconsider_blocked(self.clock.now())
        self.assertIn("WAITER", revived)

    def test_blocked_task_without_change_is_not_retried(self):
        now = self.clock.now()
        seed_tasks(
            self.store,
            make_task(
                "BLOCKED",
                status=st.BLOCKED,
                blocker={"reason": "no new evidence", "since": now.isoformat()},
            ),
        )
        for _ in range(5):
            self.clock.advance(600)
            self.assertIsNone(self.store.tasks.select_next(self.clock.now()))


class DelegationLedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def test_result_is_persisted_and_reconciled(self):
        self.store.delegations.add(
            st.Delegation(
                parent_execution_id="E1",
                task_id="T1",
                skill="hephaestus-engineering",
                delegated_at="2026-01-01T00:00:00+00:00",
                deadline="2026-01-01T00:20:00+00:00",
            )
        )
        self.store.delegations.record_result(
            "T1", "E1", st.RESULT_SUCCEEDED, evidence=["pytest: 12 passed"]
        )
        items = self.store.delegations.load()
        self.assertEqual(items[0].result_status, st.RESULT_SUCCEEDED)
        self.assertEqual(items[0].evidence, ["pytest: 12 passed"])
        self.assertFalse(items[0].incorporated)


if __name__ == "__main__":
    unittest.main()
