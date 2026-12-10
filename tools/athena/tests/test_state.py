import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena import state as st
from athena.clock import FakeClock
from athena.errors import StateError
from athena.experiments.interruption_recovery import _SafeResources
from athena.recovery import RecoveryService
from athena.run import RunController
from athena.state import StateStore
from athena.tests import StubRepo, make_config, make_task, mark_complete, seed_tasks
from athena.uow import UnitOfWork


class _OfflineReconciler:
    """Reconciler stub: no GitHub, no owner decisions, deterministic output."""

    def reconcile(self, pr_number=81):
        return {
            "generated_at": "test",
            "repository": {"dirty": False},
            "owner_decisions": {"total": 0, "open": [], "decisions": []},
            "github": {"available": False, "errors": ["offline"]},
            "notes": [],
            "authoritative": "working tree and durable state",
        }


class ArtifactShaValidationTests(unittest.TestCase):
    SHA = "3979984c265132eafe20b6ba2b55ba912e806bf1"

    def test_full_lowercase_sha_is_returned(self):
        self.assertEqual(st.validate_artifact_sha(self.SHA), self.SHA)

    def test_short_and_uppercase_shas_are_rejected(self):
        for value in ("3979984", self.SHA.upper()):
            with self.subTest(value=value):
                with self.assertRaises(StateError):
                    st.validate_artifact_sha(value)

    def test_non_string_values_raise_state_error_not_type_error(self):
        for value in (None, 5, ["sha"]):
            with self.subTest(value=value):
                with self.assertRaises(StateError):
                    st.validate_artifact_sha(value)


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

    def test_reopen_requires_a_reason(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        mark_complete(self.store, "T1")
        with self.assertRaises(StateError):
            self.store.tasks.reopen("T1", reason="  ")

    def test_reopen_rejects_a_non_terminal_task(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        with self.assertRaises(StateError):
            self.store.tasks.reopen("T1", reason="not done")

    def test_reopen_archives_completion_evidence_and_returns_to_ready(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        mark_complete(self.store, "T1")
        task = self.store.tasks.reopen(
            "T1",
            reason="completion evidence was self-attested",
            execution_id="E2",
            next_action="re-review at live SHA",
        )
        self.assertEqual(task.status, st.READY)
        self.assertEqual(task.reviews, [])
        self.assertEqual(task.verifications, [])
        self.assertIsNone(task.artifact_sha)
        self.assertEqual(len(task.reopenings), 1)
        archived = task.reopenings[0]
        self.assertEqual(archived["previous_status"], st.COMPLETE)
        self.assertEqual(archived["artifact_sha"], "a" * 40)
        self.assertEqual(len(archived["reviews"]), 1)
        self.assertEqual(len(archived["verifications"]), 1)
        self.assertEqual(archived["execution_id"], "E2")
        self.assertTrue(task.can_delegate())

    def test_reopened_task_survives_reload_with_its_audit_trail(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        mark_complete(self.store, "T1")
        self.store.tasks.reopen("T1", reason="audit")
        reloaded = StateStore(self.config).tasks.get("T1")
        self.assertEqual(reloaded.status, st.READY)
        self.assertEqual(len(reloaded.reopenings), 1)
        self.assertEqual(reloaded.reopenings[0]["previous_status"], st.COMPLETE)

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

    def test_transition_to_complete_is_rejected_even_with_valid_evidence(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        sha = "a" * 40
        review = {
            "artifact_sha": sha,
            "reviewer_skill": "themis-independent-pr-review",
            "verdict": "PASS",
        }
        verification = {
            "artifact_sha": sha,
            "verifier_skill": "apollo-verification",
            "verdict": "PASS",
        }
        self.store.tasks.append_review("T1", review)
        self.store.tasks.append_verification("T1", verification)
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1",
                st.COMPLETE,
                artifact_sha=sha,
                completion_evidence={"review": review, "verification": verification},
            )
        self.assertNotEqual(self.store.tasks.get("T1").status, st.COMPLETE)
        task = self.store.tasks.apply_completion(
            "T1",
            artifact_sha=sha,
            evidence=["completion evidence"],
            completion_evidence={"review": review, "verification": verification},
        )
        self.assertEqual(task.status, st.COMPLETE)

    def test_apply_completion_refuses_unmet_acceptance_criteria(self):
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.AWAITING_VERIFICATION,
                acceptance_criteria=["A", "B"],
            ),
        )
        sha = "a" * 40
        review = {
            "artifact_sha": sha,
            "reviewer_skill": "themis-independent-pr-review",
            "verdict": "PASS",
        }
        verification = {
            "artifact_sha": sha,
            "verifier_skill": "apollo-verification",
            "verdict": "PASS",
        }
        self.store.tasks.append_review("T1", review)
        self.store.tasks.append_verification("T1", verification)
        with self.assertRaises(StateError):
            self.store.tasks.apply_completion(
                "T1",
                artifact_sha=sha,
                evidence=["completion evidence"],
                completion_evidence={"review": review, "verification": verification},
            )
        self.assertNotEqual(self.store.tasks.get("T1").status, st.COMPLETE)

    def test_completion_requires_themis_reviewer(self):
        seed_tasks(self.store, make_task("T1", status=st.IN_PROGRESS))
        with self.assertRaises(StateError):
            mark_complete(self.store, "T1", reviewer="hephaestus-engineering")
        self.assertNotEqual(self.store.tasks.get("T1").status, st.COMPLETE)

    def test_completion_refuses_one_child_for_both_assurance_roles(self):
        """ATH-AC-136 / THEMIS F1: a ledger seeded outside UnitOfWork is re-checked."""
        sha = "a" * 40
        seed_tasks(self.store, make_task("T1", status=st.AWAITING_VERIFICATION))
        review = {
            "artifact_sha": sha,
            "reviewed_sha": sha,
            "reviewer_skill": "themis-independent-pr-review",
            "verdict": "PASS",
            "reviewer_execution_id": "shared-child",
        }
        verification = {
            "artifact_sha": sha,
            "verified_sha": sha,
            "verifier_skill": "apollo-verification",
            "verdict": "PASS",
            "verifier_execution_id": "shared-child",
        }
        self.store.tasks.append_review("T1", review)
        self.store.tasks.append_verification("T1", verification)
        with self.assertRaises(StateError):
            self.store.tasks.apply_completion(
                "T1",
                artifact_sha=sha,
                evidence=["completion evidence"],
                completion_evidence={"review": review, "verification": verification},
            )
        self.assertNotEqual(self.store.tasks.get("T1").status, st.COMPLETE)

        verification["verifier_execution_id"] = "apollo-child"
        self.store.tasks.append_verification("T1", verification)
        task = self.store.tasks.apply_completion(
            "T1",
            artifact_sha=sha,
            evidence=["completion evidence"],
            completion_evidence={"review": review, "verification": verification},
        )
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


class ReviewGateTests(unittest.TestCase):
    """ATH-AC-85: a non-passing verdict cannot unlock verification or completion."""

    SHA = "a" * 40

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def _awaiting_review(self, verdict: str | None = None, sha: str | None = None) -> None:
        seed_tasks(
            self.store,
            make_task("T1", status=st.AWAITING_REVIEW, artifact_sha=sha or self.SHA),
        )
        if verdict is not None:
            self.store.tasks.append_review(
                "T1",
                {
                    "artifact_sha": sha or self.SHA,
                    "reviewed_sha": sha or self.SHA,
                    "reviewer_skill": "themis-independent-pr-review",
                    "verdict": verdict,
                },
            )

    def test_transition_to_verification_without_a_review_is_refused(self):
        self._awaiting_review()
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1", st.AWAITING_VERIFICATION, artifact_sha=self.SHA
            )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_REVIEW)

    def test_non_passing_verdict_cannot_unlock_verification(self):
        for verdict in ("REJECT", "CHANGES_REQUESTED", "FAIL"):
            with self.subTest(verdict=verdict):
                self._awaiting_review(verdict=verdict)
                with self.assertRaises(StateError):
                    self.store.tasks.transition(
                        "T1", st.AWAITING_VERIFICATION, artifact_sha=self.SHA
                    )
                self.assertEqual(
                    self.store.tasks.get("T1").status, st.AWAITING_REVIEW
                )

    def test_review_bound_to_a_different_sha_cannot_unlock_verification(self):
        self._awaiting_review(verdict="PASS", sha="b" * 40)
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1", st.AWAITING_VERIFICATION, artifact_sha=self.SHA
            )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_REVIEW)

    def test_passing_review_bound_to_the_artifact_unlocks_verification(self):
        for verdict in ("PASS", "APPROVE_WITH_NOTES"):
            with self.subTest(verdict=verdict):
                self._awaiting_review(verdict=verdict)
                task = self.store.tasks.transition(
                    "T1", st.AWAITING_VERIFICATION, artifact_sha=self.SHA
                )
                self.assertEqual(task.status, st.AWAITING_VERIFICATION)


class QuarantinedStatusTests(unittest.TestCase):
    """ATH-AC-96: one unknown status must not abort every state load."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)
        self.clock = FakeClock()

    def tearDown(self):
        self.tmp.cleanup()

    def _write_ledger(self, *rows):
        self.store.tasks.path.write_text(
            json.dumps({"schema": "athena.task-ledger.v1", "tasks": list(rows)})
        )

    def _row(self, task_id, status, **extra):
        row = {
            "task_id": task_id,
            "description": task_id,
            "assigned_skill": "hephaestus-engineering",
            "status": status,
        }
        row.update(extra)
        return row

    def test_unknown_status_does_not_abort_load_and_is_reported(self):
        self._write_ledger(
            self._row("BAD", "NEEDS_ADJUDICATION", hand_written_field="keep me"),
            self._row("OK", st.READY),
        )
        tasks = self.store.tasks.load()

        self.assertEqual(set(tasks), {"BAD", "OK"})
        quarantined = tasks["BAD"]
        self.assertEqual(quarantined.status, st.BLOCKED)
        self.assertEqual(quarantined.blocker["kind"], st.TaskLedger.QUARANTINE_KIND)
        self.assertEqual(quarantined.blocker["raw_status"], "NEEDS_ADJUDICATION")
        self.assertEqual(
            quarantined.blocker["unrecognized_fields"],
            {"hand_written_field": "keep me"},
        )
        self.assertEqual(tasks["OK"].status, st.READY)

    def test_quarantined_row_is_never_selected(self):
        self._write_ledger(
            self._row("BAD", "NEEDS_ADJUDICATION", priority=1),
            self._row("OK", st.READY, priority=5),
        )
        selected = self.store.tasks.select_next(self.clock.now())
        self.assertEqual(selected.task_id, "OK")

    def test_quarantine_emits_an_observable_event(self):
        events = []
        self.store.tasks.on_event = lambda event, **fields: events.append((event, fields))
        self._write_ledger(self._row("BAD", "NEEDS_ADJUDICATION"))
        self.store.tasks.load()
        self.assertEqual([e[0] for e in events], ["task.quarantined"])
        self.assertEqual(events[0][1]["raw_status"], "NEEDS_ADJUDICATION")

    def test_quarantine_survives_save_and_reload(self):
        self._write_ledger(self._row("BAD", "NEEDS_ADJUDICATION"))
        self.store.tasks.save(self.store.tasks.load())

        reloaded = self.store.tasks.load()["BAD"]
        self.assertEqual(reloaded.status, st.BLOCKED)
        self.assertEqual(reloaded.blocker["raw_status"], "NEEDS_ADJUDICATION")

    def test_quarantine_keeps_the_blocker_it_superseded(self):
        row = self._row("BAD", "NEEDS_ADJUDICATION")
        row["blocker"] = "waiting on the owner"
        self._write_ledger(row)

        task = self.store.tasks.load()["BAD"]
        self.assertEqual(task.blocker["kind"], st.TaskLedger.QUARANTINE_KIND)
        self.assertEqual(task.blocker["superseded_blocker"], "waiting on the owner")

    def test_repeated_loads_do_not_repeat_the_quarantine_event(self):
        events = []
        self.store.tasks.on_event = lambda event, **fields: events.append(event)
        self._write_ledger(self._row("BAD", "NEEDS_ADJUDICATION"))

        self.store.tasks.load()
        self.store.tasks.save(self.store.tasks.load())
        for _ in range(3):
            self.store.tasks.load()

        self.assertEqual(events.count("task.quarantined"), 1)

    def test_other_unreadable_row_still_fails_closed_and_names_the_task(self):
        self._write_ledger(self._row("BROKEN", st.READY, priority=99))
        with self.assertRaises(StateError) as ctx:
            self.store.tasks.load()
        self.assertIn("BROKEN", str(ctx.exception))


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

    def test_result_records_the_artifact_sha(self):
        sha = "6bd2b4f52070ed6e1d3f41a1b04e96d13b305c44"
        self.store.delegations.add(
            st.Delegation(
                parent_execution_id="E1",
                task_id="T1",
                skill="themis-independent-pr-review",
                delegated_at="2026-01-01T00:00:00+00:00",
                deadline="2026-01-01T00:20:00+00:00",
            )
        )
        self.store.delegations.record_result(
            "T1", "E1", st.RESULT_SUCCEEDED, evidence=["verdict: PASS"], artifact_sha=sha
        )
        self.assertEqual(self.store.delegations.load()[0].artifact_sha, sha)

    def test_result_rejects_a_short_artifact_sha(self):
        self.store.delegations.add(
            st.Delegation(
                parent_execution_id="E1",
                task_id="T1",
                skill="themis-independent-pr-review",
                delegated_at="2026-01-01T00:00:00+00:00",
                deadline="2026-01-01T00:20:00+00:00",
            )
        )
        with self.assertRaises(st.StateError) as raised:
            self.store.delegations.record_result(
                "T1", "E1", st.RESULT_SUCCEEDED, artifact_sha="6bd2b4f"
            )
        self.assertIn("40-character", str(raised.exception))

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

    def test_no_selector_records_result_on_the_oldest_pending_delegation(self):
        older = self._delegation("C1")
        older.delegated_at = "2026-01-01T00:00:00+00:00"
        newer = self._delegation("C2")
        newer.delegated_at = "2026-01-01T00:05:00+00:00"
        self.store.delegations.add(newer)
        self.store.delegations.add(older)
        chosen = self.store.delegations.record_result(
            "T1", "E1", st.RESULT_SUCCEEDED, evidence=["oldest"]
        )
        self.assertEqual(chosen.child_execution_id, "C1")
        self.assertEqual(chosen.result_status, st.RESULT_SUCCEEDED)
        remaining = [r.child_execution_id for r in self.store.delegations.active()]
        self.assertEqual(remaining, ["C2"])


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
                {
                    "task_id": "T3",
                    "description": "integer blocker",
                    "priority": 4,
                    "status": "BLOCKED",
                    "blocker": 17,
                },
                {
                    "task_id": "T4",
                    "description": "list blocker",
                    "priority": 5,
                    "status": "BLOCKED",
                    "blocker": ["a", "b"],
                },
            ],
        }
        self.config.task_ledger_path.write_text(json.dumps(raw))
        loaded = self.store.tasks.load()
        self.assertEqual(loaded["T1"].blocker, {"reason": "needs an owner decision"})
        self.assertEqual(loaded["T2"].blocker["retry_after"], "2026-01-01T00:05:00+00:00")
        self.assertEqual(loaded["T3"].blocker, {"reason": "17"})
        self.assertEqual(loaded["T4"].blocker, {"reason": "['a', 'b']"})

        # Recovery brief must tolerate every raw shape without raising.
        brief = RecoveryService(
            self.config, self.store, FakeClock()
        ).brief("E1")
        self.assertEqual({b["task_id"] for b in brief.blocked}, {"T1", "T2", "T3", "T4"})

        revived = self.store.tasks.reconsider_blocked(
            st.parse_time("2026-01-01T00:06:00+00:00")
        )
        self.assertEqual(revived, ["T2"])
        selected = self.store.tasks.select_next(
            st.parse_time("2026-01-01T00:06:00+00:00")
        )
        self.assertEqual(selected.task_id, "T2")

        # A full run over the recovered ledger must not raise.
        controller = RunController(
            self.config,
            clock=FakeClock(),
            uow=UnitOfWork(
                self.config,
                clock=FakeClock(),
                repo=StubRepo(),
                resources=_SafeResources(),
            ),
            reconciler=_OfflineReconciler(),
        )
        report = controller.run(budget_seconds=600)
        self.assertIn("status", report)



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


class VerdictVocabularyTests(unittest.TestCase):
    """The gate must accept the reviewer skill's own canonical vocabulary."""

    def test_themis_approve_with_notes_passes(self):
        self.assertIn("APPROVE_WITH_NOTES", st.PASS_VERDICTS)

    def test_themis_canonical_approve_passes(self):
        """`APPROVE` is the THEMIS skill's plain approval and must not be inverted."""
        self.assertIn("APPROVE", st.PASS_VERDICTS)

    def test_blocking_themis_verdicts_do_not_pass(self):
        for verdict in ("REQUEST_CHANGES", "REJECT", "BLOCKED", "NOT_VERIFIED"):
            self.assertNotIn(verdict, st.PASS_VERDICTS)

    def test_gap_bearing_verification_does_not_pass(self):
        """A verification that could not verify every criterion is not a pass.

        `VERIFIED_WITH_GAPS` records what APOLLO could not verify. Admitting it to
        `PASS_VERDICTS` would let disclosed gaps skip remediation, so it stays out
        until the gaps are closed, or the criteria are narrowed and re-verified (see
        the ATH-AC-101 ZEUS decision record under `docs/planning/athena-evidence/`).
        """
        self.assertNotIn("VERIFIED_WITH_GAPS", st.PASS_VERDICTS)


class LatestVerdictGateTests(unittest.TestCase):
    """THEMIS F1: the newest verdict at the SHA decides; a stale pass cannot win."""

    SHA = "c" * 40

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def _seed(self, *verdicts):
        seed_tasks(
            self.store,
            make_task("T1", status=st.AWAITING_REVIEW, artifact_sha=self.SHA),
        )
        for verdict in verdicts:
            self.store.tasks.append_review(
                "T1",
                {
                    "artifact_sha": self.SHA,
                    "reviewed_sha": self.SHA,
                    "reviewer_skill": "themis-independent-pr-review",
                    "verdict": verdict,
                },
            )

    def test_later_blocking_review_overrides_earlier_approval(self):
        self._seed("APPROVE", "REQUEST_CHANGES")
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1", st.AWAITING_VERIFICATION, artifact_sha=self.SHA
            )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_REVIEW)

    def test_later_approval_after_blocking_review_unlocks(self):
        self._seed("REQUEST_CHANGES", "APPROVE")
        task = self.store.tasks.transition(
            "T1", st.AWAITING_VERIFICATION, artifact_sha=self.SHA
        )
        self.assertEqual(task.status, st.AWAITING_VERIFICATION)

    def test_completion_refuses_a_stale_approval(self):
        self._seed("APPROVE")
        stale = dict(self.store.tasks.get("T1").reviews[-1])
        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": self.SHA,
                "reviewed_sha": self.SHA,
                "reviewer_skill": "themis-independent-pr-review",
                "verdict": "REQUEST_CHANGES",
            },
        )
        self.store.tasks.append_verification(
            "T1",
            {
                "artifact_sha": self.SHA,
                "verifier_skill": "apollo-verification",
                "verdict": "VERIFIED",
            },
        )
        with self.assertRaises(StateError):
            self.store.tasks.apply_completion(
                "T1",
                artifact_sha=self.SHA,
                evidence=["done"],
                completion_evidence={
                    "review": stale,
                    "verification": dict(self.store.tasks.get("T1").verifications[-1]),
                },
            )

    def test_role_mismatched_verdicts_do_not_pass(self):
        self.assertNotIn("VERIFIED", st.REVIEW_PASS_VERDICTS)
        self.assertNotIn("APPROVE", st.VERIFY_PASS_VERDICTS)
        self._seed("VERIFIED")
        with self.assertRaises(StateError):
            self.store.tasks.transition(
                "T1", st.AWAITING_VERIFICATION, artifact_sha=self.SHA
            )


if __name__ == "__main__":
    unittest.main()
