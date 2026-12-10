import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena import state as st
from athena.clock import FakeClock
from athena.delegation import DelegationContract, DelegationService
from athena.errors import DeadlineExceeded, DelegationError
from athena.state import StateStore
from athena.tests import make_config, make_task, seed_tasks

ROSTER = {
    "athena-coordination",
    "themis-independent-pr-review",
    "hephaestus-engineering",
    "apollo-verification",
    "metis-planning",
    "hermes-integration",
    "argus-observability",
    "mnemosyne-memory",
    "prometheus-research",
}


def contract(task_id: str, deadline: str, **overrides) -> DelegationContract:
    data = {
        "task_id": task_id,
        "skill": "hephaestus-engineering",
        "objective": "implement the change",
        "scope": ["tools/athena"],
        "inputs": ["docs/planning/BACKLOG.md"],
        "dependencies": [],
        "deliverables": ["commit"],
        "acceptance_criteria": ["tests pass"],
        "deadline": deadline,
        "required_evidence": ["pytest output"],
        "reporting_format": "markdown",
    }
    data.update(overrides)
    return DelegationContract(**data)


class DelegationContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name), max_concurrent_workers=2)
        self.store = StateStore(self.config)
        self.clock = FakeClock()
        self.service = DelegationService(self.config, self.store, self.clock)
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY),
            make_task("T2", status=st.READY),
            make_task("T3", status=st.READY),
        )

    def tearDown(self):
        self.tmp.cleanup()

    def parent_deadline(self, minutes: int = 20) -> str:
        return (self.clock.now() + timedelta(minutes=minutes)).isoformat()

    def test_missing_contract_fields_are_rejected(self):
        bad = contract("T1", self.parent_deadline(), scope=[])
        with self.assertRaises(DelegationError):
            self.service.delegate(bad, "E1", self.parent_deadline(), ROSTER)

    def test_unknown_skill_is_rejected(self):
        bad = contract("T1", self.parent_deadline(), skill="zeus")
        with self.assertRaises(DelegationError):
            self.service.delegate(bad, "E1", self.parent_deadline(), ROSTER)

    def test_deadline_beyond_parent_is_rejected(self):
        bad = contract("T1", self.parent_deadline(30))
        with self.assertRaises(DelegationError):
            self.service.delegate(bad, "E1", self.parent_deadline(20), ROSTER)

    def test_expired_deadline_is_rejected(self):
        past = (self.clock.now() - timedelta(minutes=1)).isoformat()
        with self.assertRaises(DeadlineExceeded):
            self.service.delegate(contract("T1", past), "E1", self.parent_deadline(), ROSTER)

    def test_worker_limit_is_enforced(self):
        self.service.delegate(contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER)
        self.service.delegate(contract("T2", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER)
        with self.assertRaises(DelegationError):
            self.service.delegate(contract("T3", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER)

    def test_successful_result_moves_task_to_review(self):
        self.service.delegate(contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER)
        self.service.record_result(
            "T1",
            "E1",
            st.RESULT_SUCCEEDED,
            evidence=["pytest: 12 passed"],
            deliverable_refs=["commit:abc123"],
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
        )
        task = self.store.tasks.get("T1")
        self.assertEqual(task.status, st.AWAITING_REVIEW)
        self.assertEqual(task.artifact_sha, "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d")
        self.assertIn("pytest: 12 passed", task.evidence)

    def test_assurance_delegation_on_awaiting_review_task_keeps_author_and_status(self):
        seed_tasks(
            self.store,
            make_task(
                "R1",
                status=st.AWAITING_REVIEW,
                assigned_skill="hephaestus-engineering",
                author_skill="hephaestus-engineering",
            ),
        )
        review = contract(
            "R1",
            self.parent_deadline(),
            skill="themis-independent-pr-review",
            objective="independently review the artifact",
        )
        delegation = self.service.delegate(
            review, "E1", self.parent_deadline(), ROSTER
        )
        self.assertEqual(delegation.skill, "themis-independent-pr-review")
        task = self.store.tasks.get("R1")
        self.assertEqual(task.status, st.AWAITING_REVIEW)
        self.assertEqual(task.assigned_skill, "hephaestus-engineering")
        self.assertEqual(task.author_skill, "hephaestus-engineering")

    def test_assurance_delegation_on_started_task_does_not_trip_frozen_author(self):
        self.service.delegate(
            contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        self.assertEqual(
            self.store.tasks.get("T1").author_skill, "hephaestus-engineering"
        )
        verify = contract(
            "T1",
            self.parent_deadline(),
            skill="apollo-verification",
            objective="independently verify the artifact",
        )
        delegation = self.service.delegate(
            verify, "E1", self.parent_deadline(), ROSTER
        )
        self.assertEqual(delegation.skill, "apollo-verification")
        task = self.store.tasks.get("T1")
        self.assertEqual(task.status, st.DELEGATED)
        self.assertEqual(task.assigned_skill, "hephaestus-engineering")
        self.assertEqual(task.author_skill, "hephaestus-engineering")

    def test_assurance_delegation_on_unstarted_task_is_refused(self):
        seed_tasks(self.store, make_task("D1", status=st.DISCOVERED))
        review = contract(
            "D1",
            self.parent_deadline(),
            skill="themis-independent-pr-review",
            objective="review an artifact that does not exist",
        )
        with self.assertRaises(DelegationError):
            self.service.delegate(review, "E1", self.parent_deadline(), ROSTER)
        self.assertFalse(
            [
                d
                for d in self.store.delegations.load()
                if d.task_id == "D1"
            ]
        )

    def test_assurance_result_requires_recorded_evidence(self):
        seed_tasks(
            self.store,
            make_task(
                "R2",
                status=st.AWAITING_REVIEW,
                assigned_skill="hephaestus-engineering",
                author_skill="hephaestus-engineering",
            ),
        )
        review = contract(
            "R2",
            self.parent_deadline(),
            skill="themis-independent-pr-review",
            objective="independently review the artifact",
        )
        self.service.delegate(review, "E1", self.parent_deadline(), ROSTER)
        with self.assertRaises(DelegationError):
            self.service.record_result("R2", "E1", st.RESULT_SUCCEEDED)
        recorded = self.service.record_result(
            "R2",
            "E1",
            st.RESULT_SUCCEEDED,
            evidence=["THEMIS: no blocking findings"],
        )
        self.assertEqual(recorded.result_status, st.RESULT_SUCCEEDED)
        self.assertEqual(
            recorded.evidence, ["THEMIS: no blocking findings"]
        )

    def test_result_forwards_artifact_sha_to_the_ledger(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        self.service.delegate(
            contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        sha = "a" * 40
        recorded = self.service.record_result(
            "T1", "E1", st.RESULT_SUCCEEDED, evidence=["done"], artifact_sha=sha
        )
        self.assertEqual(recorded.artifact_sha, sha)
        self.assertEqual(self.store.delegations.load()[0].artifact_sha, sha)

    def test_result_rejects_malformed_artifact_sha(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        self.service.delegate(
            contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        with self.assertRaises(st.StateError):
            self.service.record_result(
                "T1", "E1", st.RESULT_SUCCEEDED, evidence=["done"], artifact_sha="abc123"
            )
        self.assertIsNone(self.store.delegations.load()[0].artifact_sha)

    def test_delegate_rejects_malformed_artifact_sha_in_the_contract(self):
        # ATH-AC-94: the SHA is validated before dispatch, so a malformed value
        # cannot reach a reviewer in the brief.
        seed_tasks(self.store, make_task("T1", status=st.READY))
        for bad in ("abc123", "A" * 40, "a" * 39, "a" * 41, "g" * 40):
            with self.subTest(sha=bad):
                with self.assertRaises(st.StateError):
                    self.service.delegate(
                        contract("T1", self.parent_deadline(), artifact_sha=bad),
                        "E1",
                        self.parent_deadline(),
                        ROSTER,
                    )
        self.assertEqual(self.store.delegations.load(), [])

    def test_delegate_persists_a_valid_artifact_sha(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        sha = "a" * 40
        self.service.delegate(
            contract("T1", self.parent_deadline(), artifact_sha=sha),
            "E1",
            self.parent_deadline(),
            ROSTER,
        )
        self.assertEqual(self.store.delegations.load()[0].artifact_sha, sha)

    def test_failed_worker_is_preserved_as_blocked(self):
        self.service.delegate(contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER)
        self.service.record_result("T1", "E1", st.RESULT_FAILED, notes="compile error")
        task = self.store.tasks.get("T1")
        self.assertEqual(task.status, st.BLOCKED)
        self.assertEqual(task.blocker["reason"], "compile error")

    def test_partial_results_survive_another_worker_failure(self):
        self.service.delegate(contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER)
        self.service.delegate(contract("T2", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER)
        self.service.record_result("T1", "E1", st.RESULT_SUCCEEDED, evidence=["done"])
        self.service.record_result("T2", "E1", st.RESULT_FAILED, notes="boom")
        summary = self.service.reconcile("E1")
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["succeeded"], 1)
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_REVIEW)
        self.assertEqual(self.store.tasks.get("T2").status, st.BLOCKED)

    def test_overdue_delegation_times_out_and_preserves_work(self):
        deadline = (self.clock.now() + timedelta(minutes=5)).isoformat()
        self.service.delegate(contract("T1", deadline), "E1", self.parent_deadline(), ROSTER)
        self.clock.advance(600)
        expired = self.service.expire_overdue("E1", self.clock.now())
        self.assertEqual(expired, ["T1"])
        self.assertEqual(self.store.delegations.load()[0].result_status, st.RESULT_TIMED_OUT)
        self.assertEqual(self.store.tasks.get("T1").status, st.PARTIALLY_COMPLETE)


class MultiChildResultTests(unittest.TestCase):
    """AC-08/15: concurrent children keep independent, non-regressing results."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name), max_concurrent_workers=2)
        self.store = StateStore(self.config)
        self.clock = FakeClock()
        self.service = DelegationService(self.config, self.store, self.clock)
        seed_tasks(self.store, make_task("T1", status=st.READY))

    def tearDown(self):
        self.tmp.cleanup()

    def parent_deadline(self, minutes: int = 20) -> str:
        return (self.clock.now() + timedelta(minutes=minutes)).isoformat()

    def _two_children(self):
        for child in ("C1", "C2"):
            self.service.delegate(
                contract("T1", self.parent_deadline()),
                "E1",
                self.parent_deadline(),
                ROSTER,
                child_execution_id=child,
            )

    def test_two_children_keep_their_own_results(self):
        self._two_children()
        self.service.record_result(
            "T1", "E1", st.RESULT_SUCCEEDED, child_execution_id="C1", evidence=["c1"]
        )
        self.service.record_result(
            "T1", "E1", st.RESULT_FAILED, child_execution_id="C2", notes="boom"
        )
        rows = {d.child_execution_id: d for d in self.store.delegations.load()}
        self.assertEqual(rows["C1"].result_status, st.RESULT_SUCCEEDED)
        self.assertEqual(rows["C1"].evidence, ["c1"])
        self.assertEqual(rows["C2"].result_status, st.RESULT_FAILED)
        self.assertEqual(rows["C2"].notes, "boom")
        self.assertEqual(rows["C2"].evidence, [])

    def test_late_sibling_result_does_not_regress_task_status(self):
        self._two_children()
        self.service.record_result(
            "T1", "E1", st.RESULT_SUCCEEDED, child_execution_id="C1", evidence=["c1"]
        )
        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": "a" * 40,
                "reviewed_sha": "a" * 40,
                "reviewer_skill": "themis-independent-pr-review",
                "verdict": "PASS",
            },
        )
        self.store.tasks.transition("T1", st.AWAITING_VERIFICATION, artifact_sha="a" * 40)
        self.service.record_result(
            "T1", "E1", st.RESULT_FAILED, child_execution_id="C2", notes="boom"
        )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_VERIFICATION)


class DelegationIdempotencyTests(unittest.TestCase):
    """B-2: repeated dispatch is idempotent and results target the owning run."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name), max_concurrent_workers=2)
        self.store = StateStore(self.config)
        self.clock = FakeClock()
        self.service = DelegationService(self.config, self.store, self.clock)
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY),
            make_task("T2", status=st.READY),
            make_task("T3", status=st.READY),
        )

    def tearDown(self):
        self.tmp.cleanup()

    def parent_deadline(self, minutes: int = 20) -> str:
        return (self.clock.now() + timedelta(minutes=minutes)).isoformat()

    def test_repeat_delegation_returns_the_same_row(self):
        first = self.service.delegate(
            contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        second = self.service.delegate(
            contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        self.assertEqual(first.delegated_at, second.delegated_at)
        rows = [d for d in self.store.delegations.load() if d.task_id == "T1"]
        self.assertEqual(len(rows), 1)

    def test_repeat_delegation_at_capacity_does_not_raise(self):
        self.service.delegate(
            contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        self.service.delegate(
            contract("T2", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        again = self.service.delegate(
            contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        self.assertEqual(again.task_id, "T1")
        with self.assertRaises(DelegationError):
            self.service.delegate(
                contract("T3", self.parent_deadline()),
                "E1",
                self.parent_deadline(),
                ROSTER,
            )

    def test_result_targets_the_owning_execution(self):
        self.service.delegate(
            contract("T1", self.parent_deadline()), "E1", self.parent_deadline(), ROSTER
        )
        self.service.delegate(
            contract("T1", self.parent_deadline()), "E2", self.parent_deadline(), ROSTER
        )
        self.service.record_result("T1", "E1", st.RESULT_SUCCEEDED, evidence=["e1"])
        rows = {
            d.parent_execution_id: d
            for d in self.store.delegations.load()
            if d.task_id == "T1"
        }
        self.assertEqual(rows["E1"].result_status, st.RESULT_SUCCEEDED)
        self.assertEqual(rows["E2"].result_status, st.RESULT_PENDING)

    def test_stale_pending_row_is_expired_without_regressing_the_task(self):
        deadline = (self.clock.now() + timedelta(minutes=5)).isoformat()
        self.service.delegate(
            contract("T1", deadline), "E1", self.parent_deadline(), ROSTER
        )
        self.clock.advance(600)
        expired = self.service.expire_stale(self.clock.now(), exclude_parent="E2")
        self.assertEqual([d.task_id for d in expired], ["T1"])
        self.assertEqual(self.store.delegations.load()[0].result_status, st.RESULT_TIMED_OUT)
        self.assertEqual(self.store.tasks.get("T1").status, st.DELEGATED)

    def test_stale_pending_row_with_empty_deadline_is_expired_not_fatal(self):
        # Legacy rows normalize a missing deadline to "". Expiring them at
        # finish must not raise and abort checkpointing.
        self.store.delegations.add(
            st.Delegation(
                parent_execution_id="E0",
                task_id="T1",
                skill="apollo-verification",
                delegated_at=self.clock.now().isoformat(),
                deadline="",
            )
        )
        expired = self.service.expire_stale(self.clock.now(), exclude_parent="E2")
        self.assertEqual([d.task_id for d in expired], ["T1"])
        self.assertEqual(
            self.store.delegations.load()[0].result_status, st.RESULT_TIMED_OUT
        )


if __name__ == "__main__":
    unittest.main()
