import tempfile
import unittest
from pathlib import Path

from athena import state as st
from athena.checkpoint import write_checkpoint
from athena.clock import FakeClock
from athena.recovery import RecoveryService
from athena.state import StateStore
from athena.tests import StubRepo, make_config, make_task, seed_tasks


def current_state(clock, execution_id="EXEC-1", **overrides):
    data = {
        "execution_id": execution_id,
        "uow_start": clock.now().isoformat(),
        "uow_deadline": clock.now().isoformat(),
        "status": "RUNNING",
    }
    data.update(overrides)
    return st.CurrentState(**data)


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)
        self.clock = FakeClock()
        self.repo = StubRepo()
        self.service = RecoveryService(self.config, self.store, self.clock, self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def test_brief_on_empty_state(self):
        brief = self.service.brief("E1")
        self.assertIsNone(brief.previous_status)
        self.assertFalse(brief.interrupted)
        self.assertIsNone(brief.next_task_id)
        self.assertIn("Do not blindly repeat", brief.render_markdown())

    def test_brief_detects_repository_head_change(self):
        self.store.save_current(
            current_state(self.clock, status="FINISHED", start_sha="b" * 40)
        )
        brief = self.service.brief("E2")
        self.assertTrue(brief.needs_reconciliation)
        self.assertTrue(any("HEAD differs" in note for note in brief.notes))

    def test_brief_warns_about_uncommitted_work(self):
        self.repo.set(dirty=True)
        brief = self.service.brief("E1")
        self.assertTrue(any("uncommitted" in note for note in brief.notes))

    def test_checkpoint_from_another_execution_is_only_a_hint(self):
        write_checkpoint(
            self.config,
            "EXEC-OTHER",
            "| Execution ID | `EXEC-OTHER` |\n",
            self.clock.now(),
        )
        self.store.save_current(current_state(self.clock, status="FINISHED"))
        brief = self.service.brief("E2")
        self.assertEqual(brief.checkpoint_execution_id, "EXEC-OTHER")
        self.assertTrue(brief.needs_reconciliation)
        self.assertTrue(
            any("different execution" in note for note in brief.notes)
        )

    def test_brief_after_begin_does_not_report_self_as_interrupted(self):
        self.store.save_current(current_state(self.clock, status="FINISHED"))
        brief = self.service.brief(
            "E2", recovery={"interrupted": False, "previous_status": "FINISHED"}
        )
        self.assertFalse(brief.interrupted)
        self.assertEqual(brief.previous_status, "FINISHED")

    def test_brief_without_recovery_on_self_never_claims_interruption(self):
        self.store.save_current(current_state(self.clock, status="RUNNING"))
        brief = self.service.brief("EXEC-1")
        self.assertFalse(brief.interrupted)
        self.assertIsNone(brief.previous_status)

    def test_prepare_recovery_preserves_partial_work(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        self.store.save_current(current_state(self.clock, current_task_id="T1"))
        result = self.service.prepare_recovery("E2")
        self.assertTrue(result["interrupted"])
        self.assertEqual(result["previous_execution_id"], "EXEC-1")
        self.assertEqual(result["previous_status"], "INTERRUPTED")
        self.assertEqual(self.store.tasks.get("T1").status, st.PARTIALLY_COMPLETE)
        self.assertEqual(self.store.load_current().status, "INTERRUPTED")
        events = [row["event"] for row in self.store.history()]
        self.assertIn("UOW_RECOVERED", events)

    def test_prepare_recovery_is_noop_without_a_running_uow(self):
        result = self.service.prepare_recovery("E1")
        self.assertFalse(result["interrupted"])
        self.assertIsNone(result["previous_execution_id"])

    def test_prepare_recovery_invalidates_evidence_at_a_stale_head(self):
        seed_tasks(self.store, make_task("T1", status=st.AWAITING_VERIFICATION))
        sha = "a" * 40
        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": sha,
                "reviewed_sha": sha,
                "reviewer_skill": "themis-independent-pr-review",
                "verdict": "PASS",
                "evidence": ["THEMIS"],
            },
        )
        self.store.tasks.append_verification(
            "T1",
            {
                "artifact_sha": sha,
                "verified_sha": sha,
                "verifier_skill": "apollo-verification",
                "verdict": "PASS",
                "evidence": ["APOLLO"],
            },
        )
        self.repo.set(head_sha="b" * 40)
        self.store.save_current(current_state(self.clock, current_task_id="T1"))

        result = self.service.prepare_recovery("E2")

        self.assertTrue(result["invalidated_evidence"])
        task = self.store.tasks.get("T1")
        self.assertEqual(task.reviews, [])
        self.assertEqual(task.verifications, [])
        self.assertEqual(task.status, st.PARTIALLY_COMPLETE)
        self.assertIn(
            "EVIDENCE_INVALIDATED",
            [row["event"] for row in self.store.history()],
        )

    def test_prepare_recovery_expires_orphaned_delegations(self):
        seed_tasks(self.store, make_task("T1", status=st.DELEGATED))
        self.store.delegations.add(
            st.Delegation(
                parent_execution_id="EXEC-1",
                task_id="T1",
                skill="hephaestus-engineering",
                delegated_at=self.clock.now().isoformat(),
                deadline=self.clock.now().isoformat(),
            )
        )
        self.store.save_current(current_state(self.clock, current_task_id="T1"))
        result = self.service.prepare_recovery("E2")
        self.assertEqual(result["expired_delegations"], ["T1"])
        stored = self.store.delegations.load()[0]
        self.assertEqual(stored.result_status, st.RESULT_TIMED_OUT)


if __name__ == "__main__":
    unittest.main()
