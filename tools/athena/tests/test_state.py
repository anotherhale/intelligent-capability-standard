import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena import state as st
from athena.clock import FakeClock
from athena.errors import StateError
from athena.state import StateStore
from athena.tests import make_config, make_task, mark_complete, seed_tasks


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
        mark_complete(self.store, "T1")
        with self.assertRaises(StateError):
            self.store.tasks.transition("T1", st.READY)

    def test_upsert_cannot_reopen_completed_task(self):
        seed_tasks(self.store, make_task("T1", status=st.COMPLETE))
        with self.assertRaises(StateError):
            self.store.tasks.upsert(make_task("T1", status=st.READY))

    def test_upsert_preserves_live_task_status_and_evidence(self):
        review = {"reviewer_skill": "themis-independent-pr-review", "verdict": "PASS"}
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.AWAITING_VERIFICATION,
                artifact_sha="a" * 40,
                reviews=[review],
            ),
        )
        self.store.tasks.upsert(make_task("T1", status=st.READY))
        saved = self.store.tasks.get("T1")
        self.assertEqual(saved.status, st.AWAITING_VERIFICATION)
        self.assertEqual(saved.artifact_sha, "a" * 40)
        self.assertEqual(saved.reviews, [review])

    def test_transition_to_complete_is_rejected_without_durable_evidence(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        with self.assertRaises(StateError):
            self.store.tasks.transition("T1", st.COMPLETE)
        # A caller-supplied dict cannot fabricate records the task does not have.
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1",
                st.COMPLETE,
                artifact_sha="a" * 40,
                completion_evidence={
                    "review": {"artifact_sha": "a" * 40, "verdict": "PASS"},
                    "verification": {"artifact_sha": "a" * 40, "verdict": "PASS"},
                },
            )
        task = mark_complete(self.store, "T1")
        self.assertEqual(task.status, st.COMPLETE)

    def test_completion_requires_themis_reviewer(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        with self.assertRaises(StateError):
            mark_complete(self.store, "T1", reviewer="hephaestus-engineering")
        self.assertNotEqual(self.store.tasks.get("T1").status, st.COMPLETE)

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
        mark_complete(self.store, "DEP")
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
        mark_complete(self.store, "DEP")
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


class LedgerIntegrityTests(unittest.TestCase):
    """AC-08/15/16: raw-JSON recovery and multi-child delegation integrity."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)
        self.clock = FakeClock()

    def tearDown(self):
        self.tmp.cleanup()

    def _delegation(self, child: str) -> st.Delegation:
        return st.Delegation(
            parent_execution_id="E1",
            task_id="T1",
            skill="hephaestus-engineering",
            delegated_at="2026-01-01T00:00:00+00:00",
            deadline="2026-01-01T00:20:00+00:00",
            child_execution_id=child,
        )

    def test_repeated_child_delegation_does_not_duplicate_the_row(self):
        self.store.delegations.add(self._delegation("C1"))
        again = self.store.delegations.add(self._delegation("C1"))
        self.assertEqual(again.child_execution_id, "C1")
        self.assertEqual(len(self.store.delegations.load()), 1)

    def test_pending_sibling_is_not_marked_incorporated(self):
        self.store.delegations.add(self._delegation("C1"))
        self.store.delegations.add(self._delegation("C2"))
        self.store.delegations.record_result(
            "T1", "E1", st.RESULT_SUCCEEDED, child_execution_id="C1", evidence=["c1"]
        )
        marked = self.store.delegations.mark_incorporated("T1", "E1")
        by_child = {row.child_execution_id: row for row in marked}
        self.assertTrue(by_child["C1"].incorporated)
        self.assertFalse(by_child["C2"].incorporated)
        self.assertEqual([row.child_execution_id for row in self.store.delegations.active()], ["C2"])

    def test_delegation_row_without_task_id_survives_load(self):
        self.store.delegations.path.write_text(
            json.dumps(
                {
                    "schema": "athena.delegation-ledger.v1",
                    "delegations": [
                        {
                            "parent_execution_id": "E1",
                            "skill": "themis-independent-pr-review",
                            "delegated_at": "2026-01-01T00:00:00+00:00",
                            "deadline": "2026-01-01T00:20:00+00:00",
                            "child_execution_id": "C1",
                            "result_status": "COMPLETE",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        rows = self.store.delegations.load()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].task_id, "")
        self.assertEqual(rows[0].child_execution_id, "C1")
        self.assertEqual(rows[0].result_status, st.RESULT_SUCCEEDED)

    def test_raw_json_blocker_shapes_survive_recovery(self):
        raw = {
            "schema": "athena.task-ledger.v1",
            "tasks": [
                {
                    "task_id": "T1",
                    "description": "string blocker",
                    "priority": 2,
                    "status": "BLOCKED",
                    "blocker": "needs an owner decision",
                },
                {
                    "task_id": "T2",
                    "description": "structured retry",
                    "priority": 3,
                    "status": "BLOCKED",
                    "blocker": {"reason": "waiting", "retry_after": "2026-01-01T00:05:00+00:00"},
                },
            ],
        }
        self.config.task_ledger_path.write_text(json.dumps(raw))
        loaded = self.store.tasks.load()
        self.assertEqual(loaded["T1"].blocker, {"reason": "needs an owner decision"})
        self.assertEqual(loaded["T2"].blocker["retry_after"], "2026-01-01T00:05:00+00:00")

        revived = self.store.tasks.reconsider_blocked(
            st.parse_time("2026-01-01T00:06:00+00:00")
        )
        self.assertEqual(revived, ["T2"])
        selected = self.store.tasks.select_next(
            st.parse_time("2026-01-01T00:06:00+00:00")
        )
        self.assertEqual(selected.task_id, "T2")



class IndependenceFreezeTests(unittest.TestCase):
    """THEMIS N1: relabelling a started task must not move the author."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def test_transition_cannot_relabel_a_started_task(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="apollo-verification", status=st.READY),
        )
        started = self.store.tasks.transition("T1", st.IN_PROGRESS)
        self.assertEqual(started.author_skill, "apollo-verification")
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1", st.IN_PROGRESS, assigned_skill="hephaestus-engineering"
            )
        task = self.store.tasks.get("T1")
        self.assertEqual(task.assigned_skill, "apollo-verification")
        self.assertEqual(task.author_skill, "apollo-verification")

    def test_upsert_cannot_relabel_a_started_task(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="apollo-verification", status=st.READY),
        )
        self.store.tasks.transition("T1", st.IN_PROGRESS)
        with self.assertRaises(StateError):
            self.store.tasks.upsert(
                make_task(
                    "T1",
                    assigned_skill="hephaestus-engineering",
                    status=st.READY,
                )
            )

    def test_self_verification_after_relabel_attempt_cannot_complete(self):
        seed_tasks(
            self.store,
            make_task("T1", assigned_skill="apollo-verification", status=st.READY),
        )
        self.store.tasks.transition("T1", st.IN_PROGRESS)
        sha = "d" * 40
        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": sha,
                "reviewer_skill": "themis-independent-pr-review",
                "verdict": "PASS",
            },
        )
        self.store.tasks.append_verification(
            "T1",
            {"artifact_sha": sha, "verifier_skill": "apollo-verification", "verdict": "PASS"},
        )
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1",
                st.COMPLETE,
                artifact_sha=sha,
                evidence=["done"],
                completion_evidence={
                    "review": {"artifact_sha": sha, "reviewer_skill": "themis-independent-pr-review", "verdict": "PASS"},
                    "verification": {"artifact_sha": sha, "verifier_skill": "apollo-verification", "verdict": "PASS"},
                },
            )

    def test_unknown_skill_is_rejected_on_add_and_transition(self):
        with self.assertRaises(StateError):
            self.store.tasks.upsert(make_task("F", assigned_skill="not-a-real-skill"))
        seed_tasks(self.store, make_task("T1", status=st.READY))
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1", st.IN_PROGRESS, assigned_skill="not-a-real-skill"
            )

    def test_re_add_preserves_evidence_and_next_action(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        self.store.tasks.transition(
            "T1",
            st.IN_PROGRESS,
            evidence=["investigated"],
            next_action="write the fix",
        )
        self.store.tasks.upsert(make_task("T1", description="edited", status=st.READY))
        task = self.store.tasks.get("T1")
        self.assertIn("investigated", task.evidence)
        self.assertEqual(task.next_action, "write the fix")
        self.assertEqual(task.description, "edited")


if __name__ == "__main__":
    unittest.main()
