import os
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena import state as st
from athena.clock import FakeClock
from athena.delegation import DelegationContract
from athena.errors import AuthorityViolation, DeadlineExceeded, StateError
from athena.state import StateStore
from athena.tests import StubRepo, make_config, make_task, seed_tasks
from athena.uow import UnitOfWork

REVIEW = "themis-independent-pr-review"
VERIFY = "apollo-verification"


def make_uow(config, clock, repo=None) -> UnitOfWork:
    return UnitOfWork(config, clock=clock, repo=repo or StubRepo())


def contract(clock, task_id="T1", minutes=10, **overrides) -> DelegationContract:
    data = {
        "task_id": task_id,
        "skill": "hephaestus-engineering",
        "objective": "implement the engine",
        "scope": ["tools/athena"],
        "inputs": ["docs/planning/BACKLOG.md"],
        "dependencies": [],
        "deliverables": ["commit"],
        "acceptance_criteria": ["tests pass"],
        "deadline": (clock.now() + timedelta(minutes=minutes)).isoformat(),
        "required_evidence": ["pytest output"],
        "reporting_format": "markdown",
    }
    data.update(overrides)
    return DelegationContract(**data)


def seed_succeeded_delegation(store, execution_id, task_id, skill, child):
    """Record a SUCCEEDED child delegation so review/verification has a source."""
    store.delegations.add(
        st.Delegation(
            parent_execution_id=execution_id,
            task_id=task_id,
            skill=skill,
            delegated_at="2026-01-01T00:00:00+00:00",
            deadline="2026-01-01T01:00:00+00:00",
            child_execution_id=child,
            result_status=st.RESULT_SUCCEEDED,
        )
    )


class UnitOfWorkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)
        self.clock = FakeClock()

    def tearDown(self):
        self.tmp.cleanup()

    def test_begin_and_finish_write_current_checkpoint_and_report(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        result = uow.begin(objective="advance ATHENA")
        self.assertEqual(result.status, "RUN")
        current = self.store.load_current()
        self.assertEqual(current.status, "RUNNING")
        self.assertEqual(current.execution_id, result.execution_id)
        self.assertEqual(current.phase, "RECOVERY")

        start = st.parse_time(current.uow_start)
        deadline = st.parse_time(current.uow_deadline)
        self.assertEqual((deadline - start).total_seconds(), 1500)

        uow.adopt_task("T1", next_action="write the engine")
        finished = uow.finish(reason="window closed")
        self.assertEqual(finished["status"], "FINISHED")
        self.assertTrue(Path(finished["checkpoint"]).is_file())
        self.assertTrue(Path(finished["report"]).is_file())
        self.assertIn("ATHENA UoW REPORT", finished["report_text"])
        self.assertIn("Next recommended task", finished["report_text"])
        self.assertIn("Start SHA", finished["report_text"])

        saved = self.store.load_current()
        self.assertEqual(saved.status, "FINISHED")
        self.assertEqual(saved.task_status, st.PARTIALLY_COMPLETE)
        events = [row["event"] for row in self.store.history()]
        self.assertIn("UOW_STARTED", events)
        self.assertIn("UOW_FINISHED", events)
        self.assertEqual(self.config.lock_path.exists(), True)
        self.assertEqual(self.store.lock_state()["status"], "RELEASED")

    def test_finish_persists_every_evidence_item_in_execution_history(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.finish(evidence=["pytest: 251 passed", "experiment: 13/13 passed"])
        finished = [
            row for row in self.store.history() if row["event"] == "UOW_FINISHED"
        ][-1]
        self.assertEqual(
            finished["evidence"],
            ["pytest: 251 passed", "experiment: 13/13 passed"],
        )

    def test_incomplete_task_is_preserved_not_completed(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.adopt_task("T1")
        uow.finish()
        self.assertEqual(self.store.tasks.get("T1").status, st.PARTIALLY_COMPLETE)

    def test_recovery_brief_after_clean_finish_does_not_claim_interruption(self):
        uow = make_uow(self.config, self.clock)
        first = uow.begin(slot="2026-01-01T00:00Z", objective="first")
        self.assertEqual(first.status, "RUN")
        uow.finish(reason="idle", evidence="ev1")

        second = make_uow(self.config, self.clock)
        begun = second.begin(slot="2026-01-01T00:30Z", objective="second")
        self.assertEqual(begun.status, "RUN")
        self.assertFalse(begun.recovery["interrupted"])
        brief = second.recovery.brief(begun.execution_id, recovery=begun.recovery)
        self.assertFalse(brief.interrupted)
        self.assertEqual(brief.previous_status, "FINISHED")
        self.assertNotIn("- Interrupted: True", brief.render_markdown())

    def test_duplicate_invocation_is_deferred_not_competing(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        first = make_uow(self.config, self.clock)
        first.begin()
        second = make_uow(self.config, self.clock)
        deferred = second.begin()
        self.assertEqual(deferred.status, "DEFERRED")
        self.assertIn("execution lock", deferred.reason)
        rows = self.store.deferred()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["event"], "UOW_DEFERRED")
        self.assertIn("next_opportunity", rows[0])
        first.finish()

    def test_stale_lock_is_recovered_on_begin(self):
        from athena.store import atomic_write_json

        self.config.lock_path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_json(
            self.config.lock_path,
            {
                "execution_id": "ATHENA-ICS-20260101T0000Z-stale0",
                "pid": 424242,
                "hostname": "some-other-host",
                "lease_expires_at": "2025-12-31T23:00:00+00:00",
                "status": "HELD",
            },
        )
        uow = make_uow(self.config, self.clock)
        result = uow.begin()
        self.assertEqual(result.status, "RUN")
        events = [row["event"] for row in self.store.history()]
        self.assertIn("STALE_LOCK_RECOVERED", events)
        uow.finish()

    def test_crash_then_next_invocation_recovers_interrupted_task(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        crashed = make_uow(self.config, self.clock)
        begin = crashed.begin(objective="persist ATHENA")
        crashed.adopt_task("T1", next_action="write the engine")
        first_execution = begin.execution_id

        os.close(crashed.lock._fd)
        crashed.lock._fd = None

        resumed = make_uow(self.config, self.clock)
        result = resumed.begin(objective="persist ATHENA")
        self.assertEqual(result.status, "RUN")
        self.assertEqual(result.recovery["previous_execution_id"], first_execution)
        self.assertEqual(result.recovery["previous_status"], "INTERRUPTED")
        self.assertEqual(self.store.tasks.get("T1").status, st.PARTIALLY_COMPLETE)
        self.assertEqual(self.store.tasks.select_next(self.clock.now()).task_id, "T1")
        resumed.adopt_task("T1")
        finished = resumed.finish()
        self.assertEqual(finished["status"], "FINISHED")

    def test_resource_exhaustion_blocks_and_checkpoints(self):
        config = make_config(Path(self.tmp.name) / "exhausted", min_free_disk_mb=10**9)
        store = StateStore(config)
        seed_tasks(store, make_task("T1", status=st.READY))
        uow = make_uow(config, self.clock)
        result = uow.begin()
        self.assertEqual(result.status, "BLOCKED")
        self.assertTrue(result.state.blockers)
        self.assertTrue(Path(result.state.last_checkpoint).is_file())
        self.assertEqual(store.lock_state()["status"], "RELEASED")
        events = [row["event"] for row in store.history()]
        self.assertIn("UOW_BLOCKED", events)
        # ARGUS must not report a blocked UoW as healthy.
        signals = uow.observability.signals(execution_id=result.execution_id)
        self.assertEqual(signals["health"], "BLOCKED")
        self.assertIn("UOW_BLOCKED", signals["severe_events"])
        self.assertIn("RESOURCE_BLOCKED", signals["severe_events"])

    def test_finish_reports_the_real_release_outcome(self):
        uow = make_uow(self.config, self.clock)
        uow.begin()
        # A live holder in this process keeps the advisory lock; the finish must
        # not claim it released a lease it could not.
        live = UnitOfWork(self.config, clock=self.clock, repo=StubRepo())
        live.execution_id = uow.execution_id
        release = live._release_lock_safely()
        self.assertFalse(release["released"])
        self.assertEqual(release["status"], "HELD_BY_LIVE_PROCESS")
        finished = uow.finish()
        self.assertTrue(finished["released"])
        self.assertEqual(finished["release"]["status"], "RELEASED")

    def test_failed_child_result_emits_delegation_failed(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_FAILED, notes="child crashed")
        events = [event["event"] for event in uow.observability.events(uow.execution_id)]
        self.assertIn("DELEGATION_FAILED", events)
        uow.finish()

    def test_deadline_enforcement_and_phase_progression(self):
        uow = make_uow(self.config, self.clock)
        uow.begin()
        self.assertTrue(uow.can_start_work())
        self.clock.advance(self.config.max_uow_seconds - 100)
        self.assertTrue(uow.checkpoint_window_open())
        self.assertFalse(uow.can_start_work())
        with self.assertRaises(DeadlineExceeded):
            uow.assert_can_start_work()
        self.assertEqual(uow.refresh_phase(), "CHECKPOINT")
        uow.finish(reason="deadline reached")

    def test_phase_progression_across_lifecycle(self):
        uow = make_uow(self.config, self.clock)
        uow.begin()
        self.assertEqual(uow.refresh_phase(), "RECOVERY")
        # 1500s UoW: recovery <180s, planning <300s, execution <1080s,
        # evaluation <1260s, checkpoint to the deadline.
        self.clock.advance(200)
        self.assertEqual(uow.refresh_phase(), "PLANNING")
        self.clock.advance(200)
        self.assertEqual(uow.refresh_phase(), "EXECUTION")
        self.clock.advance(700)
        self.assertEqual(uow.refresh_phase(), "EVALUATION")
        self.clock.advance(200)
        self.assertEqual(uow.refresh_phase(), "CHECKPOINT")
        uow.finish()

    def test_delegation_rejects_protected_scope_paths(self):
        uow = make_uow(self.config, self.clock)
        uow.begin()
        with self.assertRaises(AuthorityViolation):
            uow.delegate(
                contract(
                    self.clock,
                    paths=["docs/specifications/ICS-1.md", "tools/athena/uow.py"],
                )
            )

    def test_delegation_review_verification_and_completion(self):
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.READY,
                acceptance_criteria=["tests pass"],
                assigned_skill="hephaestus-engineering",
            ),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"))
        uow.begin()
        uow.adopt_task("T1")
        delegation = uow.delegate(contract(self.clock))
        self.assertEqual(delegation.result_status, st.RESULT_PENDING)
        uow.record_delegation_result(
            "T1", st.RESULT_SUCCEEDED, evidence=["pytest: 40 passed"], artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_REVIEW)

        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-1")
        uow.record_review(
            "T1",
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: no blocking findings"],
            reviewer_execution_id="rev-1",
        )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_VERIFICATION)

        with self.assertRaises(StateError):
            uow.complete_task("T1", artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d", evidence=["ok"])

        uow.record_verification(
            "T1",
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            verified_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            verifier_skill=VERIFY,
            verdict="PASS",
            evidence=["APOLLO: 40 tests pass"],
            completed_criteria=["tests pass"],
            verifier_execution_id="ver-1",
        )
        task = uow.complete_task("T1", artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d", evidence=["verified"])
        self.assertEqual(task.status, st.COMPLETE)
        finished = uow.finish(themis="PASS sha-1", apollo="PASS sha-1")
        self.assertIsNone(finished["next_task"])

    def test_blocking_review_after_approval_blocks_verification_and_completion(self):
        """THEMIS F1: a later blocking review invalidates an earlier approval."""
        sha = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.READY,
                acceptance_criteria=["tests pass"],
                assigned_skill="hephaestus-engineering",
            ),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha=sha))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result(
            "T1", st.RESULT_SUCCEEDED, evidence=["pytest: 40 passed"], artifact_sha=sha
        )
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-1")
        uow.record_review(
            "T1",
            artifact_sha=sha,
            reviewed_sha=sha,
            reviewer_skill=REVIEW,
            verdict="APPROVE",
            evidence=["THEMIS: approved"],
            reviewer_execution_id="rev-1",
        )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_VERIFICATION)

        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": sha,
                "reviewed_sha": sha,
                "reviewer_skill": REVIEW,
                "verdict": "REQUEST_CHANGES",
            },
        )
        with self.assertRaises(StateError):
            uow.record_verification(
                "T1",
                artifact_sha=sha,
                verified_sha=sha,
                verifier_skill=VERIFY,
                verdict="VERIFIED",
                evidence=["APOLLO: 40 tests pass"],
                completed_criteria=["tests pass"],
                verifier_execution_id="ver-1",
            )
        with self.assertRaises(StateError):
            uow.complete_task("T1", artifact_sha=sha, evidence=["verified"])
        self.assertNotEqual(self.store.tasks.get("T1").status, st.COMPLETE)

    def test_approve_with_notes_review_reaches_verification_and_completion(self):
        sha = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.READY,
                acceptance_criteria=["tests pass"],
                assigned_skill="hephaestus-engineering",
            ),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha=sha))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result(
            "T1", st.RESULT_SUCCEEDED, evidence=["pytest: 40 passed"], artifact_sha=sha
        )
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-1")
        uow.record_review(
            "T1",
            artifact_sha=sha,
            reviewed_sha=sha,
            reviewer_skill=REVIEW,
            verdict="APPROVE_WITH_NOTES",
            evidence=["THEMIS: no blocking findings"],
            reviewer_execution_id="rev-1",
        )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_VERIFICATION)
        uow.record_verification(
            "T1",
            artifact_sha=sha,
            verified_sha=sha,
            verifier_skill=VERIFY,
            verdict="PASS",
            evidence=["APOLLO: 40 tests pass"],
            completed_criteria=["tests pass"],
            verifier_execution_id="ver-1",
        )
        task = uow.complete_task("T1", artifact_sha=sha, evidence=["verified"])
        self.assertEqual(task.status, st.COMPLETE)

    def test_canonical_approve_review_reaches_verification_and_completion(self):
        """THEMIS's plain APPROVE must count as a pass, not be inverted to a block."""
        sha = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.READY,
                acceptance_criteria=["tests pass"],
                assigned_skill="hephaestus-engineering",
            ),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha=sha))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result(
            "T1", st.RESULT_SUCCEEDED, evidence=["pytest: 40 passed"], artifact_sha=sha
        )
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-1")
        uow.record_review(
            "T1",
            artifact_sha=sha,
            reviewed_sha=sha,
            reviewer_skill=REVIEW,
            verdict="APPROVE",
            evidence=["THEMIS: no blocking findings"],
            reviewer_execution_id="rev-1",
        )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_VERIFICATION)
        uow.record_verification(
            "T1",
            artifact_sha=sha,
            verified_sha=sha,
            verifier_skill=VERIFY,
            verdict="VERIFIED",
            evidence=["APOLLO: 40 tests pass"],
            completed_criteria=["tests pass"],
            verifier_execution_id="ver-1",
        )
        task = uow.complete_task("T1", artifact_sha=sha, evidence=["verified"])
        self.assertEqual(task.status, st.COMPLETE)

    def test_review_fails_closed_when_live_head_is_unresolvable(self):
        """An unresolvable HEAD must refuse evidence, not silently skip the gate."""
        sha = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        repo = StubRepo(head_sha=sha)
        uow = make_uow(self.config, self.clock, repo=repo)
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result(
            "T1", st.RESULT_SUCCEEDED, evidence=["pytest: 40 passed"], artifact_sha=sha
        )
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")

        for unresolvable in ({"is_git": False, "head_sha": None}, {"head_sha": None}):
            repo.set(**unresolvable)
            with self.assertRaises(StateError):
                uow.record_review(
                    "T1",
                    artifact_sha=sha,
                    reviewed_sha=sha,
                    reviewer_skill=REVIEW,
                    verdict="APPROVE",
                    evidence=["THEMIS: no blocking findings"],
                    reviewer_execution_id="rev-1",
                )

    def test_request_changes_review_keeps_task_in_progress_and_blocks_verification(self):
        sha = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.READY,
                acceptance_criteria=["tests pass"],
                assigned_skill="hephaestus-engineering",
            ),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha=sha))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result(
            "T1", st.RESULT_SUCCEEDED, evidence=["pytest: 40 passed"], artifact_sha=sha
        )
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-1")
        uow.record_review(
            "T1",
            artifact_sha=sha,
            reviewed_sha=sha,
            reviewer_skill=REVIEW,
            verdict="REQUEST_CHANGES",
            evidence=["THEMIS: blocking finding"],
            reviewer_execution_id="rev-1",
        )
        self.assertEqual(self.store.tasks.get("T1").status, st.IN_PROGRESS)
        with self.assertRaises(StateError):
            uow.record_verification(
                "T1",
                artifact_sha=sha,
                verified_sha=sha,
                verifier_skill=VERIFY,
                verdict="PASS",
                evidence=["APOLLO: 40 tests pass"],
                completed_criteria=["tests pass"],
                verifier_execution_id="ver-1",
            )

    def test_review_and_verification_records_declare_ledger_only_independence(self):
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.READY,
                acceptance_criteria=["tests pass"],
                assigned_skill="hephaestus-engineering",
            ),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result(
            "T1", st.RESULT_SUCCEEDED, evidence=["pytest: 1 passed"], artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        )
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-1")
        uow.record_review(
            "T1",
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: no blocking findings"],
            reviewer_execution_id="rev-1",
        )
        uow.record_verification(
            "T1",
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            verified_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            verifier_skill=VERIFY,
            verdict="PASS",
            evidence=["APOLLO: 1 test passes"],
            completed_criteria=["tests pass"],
            verifier_execution_id="ver-1",
        )
        task = self.store.tasks.get("T1")
        for record in (task.reviews[-1], task.verifications[-1]):
            self.assertEqual(record["independence_basis"], "distinct-delegated-ledger-row")
            self.assertEqual(record["attestation"], "ledger-only")
            self.assertFalse(record["process_independence_verified"])

    def test_review_requires_distinct_delegated_execution(self):
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d")

        review_kwargs = dict(
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: pass"],
        )
        # ATH-AC-37: no execution id -> self-attestation is refused.
        with self.assertRaises(StateError):
            uow.record_review("T1", **review_kwargs)
        # The recording (orchestrator) execution cannot supply the verdict.
        with self.assertRaises(StateError):
            uow.record_review(
                "T1", reviewer_execution_id=uow.execution_id, **review_kwargs
            )
        # A child id with no SUCCEEDED delegation is not traceable.
        with self.assertRaises(StateError):
            uow.record_review("T1", reviewer_execution_id="ghost", **review_kwargs)
        # A distinct, delegation-backed child is accepted.
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-9")
        uow.record_review("T1", reviewer_execution_id="rev-9", **review_kwargs)
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_VERIFICATION)
        uow.finish()

    def test_reviewer_and_verifier_cannot_be_the_artifact_implementer(self):
        """ATH-AC-105: identity independence, not just skill-name independence."""
        sha = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha=sha))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha=sha)
        # The artifact was produced by delegated child impl-1.
        seed_succeeded_delegation(
            self.store, uow.execution_id, "T1", "hephaestus-engineering", "impl-1"
        )
        review_kwargs = dict(
            artifact_sha=sha,
            reviewed_sha=sha,
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: pass"],
        )
        # Reusing the implementer child as reviewer is refused even though a
        # REVIEW delegation row exists for that child.
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "impl-1")
        with self.assertRaises(StateError):
            uow.record_review("T1", reviewer_execution_id="impl-1", **review_kwargs)
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-2")
        uow.record_review("T1", reviewer_execution_id="rev-2", **review_kwargs)
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_VERIFICATION)

        verify_kwargs = dict(
            artifact_sha=sha,
            verified_sha=sha,
            verifier_skill=VERIFY,
            verdict="VERIFIED",
            evidence=["APOLLO: pass"],
            completed_criteria=["tests pass"],
        )
        # The same identity invariant holds for verification.
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "impl-1")
        with self.assertRaises(StateError):
            uow.record_verification("T1", verifier_execution_id="impl-1", **verify_kwargs)
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-2")
        uow.record_verification("T1", verifier_execution_id="ver-2", **verify_kwargs)
        uow.finish()

    def test_one_child_cannot_serve_both_assurance_roles(self):
        """ATH-AC-136 / THEMIS F1: one child cannot supply both verdicts."""
        sha = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha=sha))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha=sha)
        review_kwargs = dict(
            artifact_sha=sha,
            reviewed_sha=sha,
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: pass"],
        )
        verify_kwargs = dict(
            artifact_sha=sha,
            verified_sha=sha,
            verifier_skill=VERIFY,
            verdict="VERIFIED",
            evidence=["APOLLO: pass"],
            completed_criteria=["tests pass"],
        )
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "shared-child")
        uow.record_review("T1", reviewer_execution_id="shared-child", **review_kwargs)
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "shared-child")
        with self.assertRaises(StateError):
            uow.record_verification(
                "T1", verifier_execution_id="shared-child", **verify_kwargs
            )
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "apollo-child")
        uow.record_verification(
            "T1", verifier_execution_id="apollo-child", **verify_kwargs
        )
        # The reverse direction holds too: a verifier cannot become the reviewer.
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "apollo-child")
        with self.assertRaises(StateError):
            uow.record_review("T1", reviewer_execution_id="apollo-child", **review_kwargs)
        uow.finish()

    def test_reviewer_cannot_reuse_nonsucceeded_implementer_child(self):
        """ATH-AC-112: identity independence holds for non-SUCCEEDED implementer rows.

        THEMIS MEDIUM-1: filtering implementer delegations to SUCCEEDED let a
        PENDING/FAILED/TIMED_OUT implementer child be re-cited as the reviewer.
        A childless implementer row (from ``uow.delegate``) is present throughout,
        proving it does not disable the identity check.
        """
        sha = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha=sha))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha=sha)
        for child, status in (
            ("impl-pending", st.RESULT_PENDING),
            ("impl-failed", st.RESULT_FAILED),
            ("impl-timedout", st.RESULT_TIMED_OUT),
        ):
            self.store.delegations.add(
                st.Delegation(
                    parent_execution_id=uow.execution_id,
                    task_id="T1",
                    skill="hephaestus-engineering",
                    delegated_at="2026-01-01T00:00:00+00:00",
                    deadline="2026-01-01T01:00:00+00:00",
                    child_execution_id=child,
                    result_status=status,
                )
            )
        review_kwargs = dict(
            artifact_sha=sha,
            reviewed_sha=sha,
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: pass"],
        )
        for child in ("impl-pending", "impl-failed", "impl-timedout"):
            with self.subTest(child=child):
                seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, child)
                with self.assertRaises(StateError):
                    uow.record_review("T1", reviewer_execution_id=child, **review_kwargs)
        uow.finish()

    def _seed_delegation(self, parent, task_id, skill, child, evidence=None):
        self.store.delegations.add(
            st.Delegation(
                parent_execution_id=parent,
                task_id=task_id,
                skill=skill,
                delegated_at="2026-01-01T00:00:00+00:00",
                deadline="2026-01-01T01:00:00+00:00",
                child_execution_id=child,
                result_status=st.RESULT_SUCCEEDED,
                evidence=list(evidence or []),
            )
        )

    def test_review_rejects_delegation_bound_to_another_task(self):
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d")
        self._seed_delegation(uow.execution_id, "T2", REVIEW, "rev-2")
        with self.assertRaises(StateError):
            uow.record_review(
                "T1",
                artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                reviewer_skill=REVIEW,
                verdict="PASS",
                evidence=["THEMIS: pass"],
                reviewer_execution_id="rev-2",
            )
        uow.finish()

    def test_review_rejects_delegation_from_another_execution(self):
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d")
        self._seed_delegation("other-execution", "T1", REVIEW, "rev-3")
        with self.assertRaises(StateError):
            uow.record_review(
                "T1",
                artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                reviewer_skill=REVIEW,
                verdict="PASS",
                evidence=["THEMIS: pass"],
                reviewer_execution_id="rev-3",
            )
        uow.finish()

    def test_review_rejects_evidence_absent_from_delegation_result(self):
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d")
        self._seed_delegation(
            uow.execution_id, "T1", REVIEW, "rev-4", evidence=["THEMIS: returned finding F1"]
        )
        with self.assertRaises(StateError):
            uow.record_review(
                "T1",
                artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                reviewer_skill=REVIEW,
                verdict="PASS",
                evidence=["THEMIS: pass"],
                reviewer_execution_id="rev-4",
            )
        uow.record_review(
            "T1",
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: returned finding F1"],
            reviewer_execution_id="rev-4",
        )
        self.assertEqual(self.store.tasks.get("T1").status, st.AWAITING_VERIFICATION)
        uow.finish()

    def test_completion_rejects_stale_sha_after_head_moves(self):
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        repo = StubRepo(head_sha="a" * 40)
        uow = make_uow(self.config, self.clock, repo=repo)
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha="a" * 40)
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-1")
        uow.record_review(
            "T1",
            artifact_sha="a" * 40,
            reviewed_sha="a" * 40,
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: pass at a"],
            reviewer_execution_id="rev-1",
        )
        uow.record_verification(
            "T1",
            artifact_sha="a" * 40,
            verified_sha="a" * 40,
            verifier_skill=VERIFY,
            verdict="PASS",
            evidence=["APOLLO: pass at a"],
            verifier_execution_id="ver-1",
        )
        # A new commit lands after the evidence was recorded at "a".
        repo.set(head_sha="b" * 40)
        with self.assertRaises(StateError):
            uow.complete_task("T1", artifact_sha="a" * 40, evidence=["stale"])
        self.assertNotEqual(self.store.tasks.get("T1").status, st.COMPLETE)
        uow.finish()

    def test_review_must_bind_to_the_live_head(self):
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha="a" * 40))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha="b" * 40)
        with self.assertRaises(StateError):
            uow.record_review(
                "T1",
                artifact_sha="b" * 40,
                reviewed_sha="b" * 40,
                reviewer_skill=REVIEW,
                verdict="PASS",
                evidence=["THEMIS: reviewed an artifact that is not HEAD"],
            )
        uow.finish()

    def test_changed_artifact_invalidates_review(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d")
        with self.assertRaises(Exception):
            uow.record_review(
                "T1",
                artifact_sha="sha-2",
                reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                reviewer_skill=REVIEW,
                verdict="PASS",
                evidence=["reviewed the old artifact"],
            )
        uow.finish()

    def test_completion_requires_all_acceptance_criteria(self):
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.READY,
                acceptance_criteria=["a", "b"],
            ),
        )
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d"))
        uow.begin()
        uow.adopt_task("T1")
        uow.delegate(contract(self.clock))
        uow.record_delegation_result("T1", st.RESULT_SUCCEEDED, artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", VERIFY, "ver-1")
        uow.record_review(
            "T1",
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewed_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["THEMIS: pass"],
            reviewer_execution_id="rev-1",
        )
        uow.record_verification(
            "T1",
            artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            verified_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            verifier_skill=VERIFY,
            verdict="PASS",
            evidence=["verified a only"],
            completed_criteria=["a"],
            verifier_execution_id="ver-1",
        )
        with self.assertRaises(StateError):
            uow.complete_task("T1", artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d", evidence=["partial"])
        uow.finish()

    def test_verification_requires_prior_review(self):
        seed_tasks(
            self.store,
            make_task("T1", status=st.READY, assigned_skill="hephaestus-engineering"),
        )
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.adopt_task("T1")
        with self.assertRaises(StateError):
            uow.record_verification(
                "T1",
                artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                verified_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                verifier_skill=VERIFY,
                verdict="PASS",
                evidence=["no review recorded"],
            )
        uow.finish()

    def test_assignee_cannot_verify_own_task(self):
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.AWAITING_VERIFICATION,
                assigned_skill=VERIFY,
                artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
            ),
        )
        uow = make_uow(self.config, self.clock)
        uow.begin()
        with self.assertRaises(StateError):
            uow.record_verification(
                "T1",
                artifact_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                verified_sha="1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d",
                verifier_skill=VERIFY,
                verdict="PASS",
                evidence=["self verification"],
            )
        uow.finish()

    def test_review_only_themis_task_cannot_be_verified(self):
        sha = "a" * 40
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.AWAITING_VERIFICATION,
                assigned_skill=REVIEW,
                artifact_sha=sha,
                reviews=[
                    {
                        "artifact_sha": sha,
                        "reviewer_skill": REVIEW,
                        "verdict": "PASS",
                    }
                ],
            ),
        )
        uow = make_uow(self.config, self.clock)
        uow.begin()
        with self.assertRaises(StateError) as ctx:
            uow.record_verification(
                "T1",
                artifact_sha=sha,
                verified_sha=sha,
                verifier_skill=VERIFY,
                verdict="PASS",
                evidence=["themis task is read-only"],
            )
        self.assertIn("read-only reviewer", str(ctx.exception))
        uow.finish()

    def test_declared_author_cannot_bypass_assignee_independence(self):
        head = "a" * 40
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.AWAITING_VERIFICATION,
                assigned_skill=VERIFY,
                artifact_sha=head,
            ),
        )
        uow = make_uow(self.config, self.clock)
        uow.begin()
        # A caller-declared author must not let APOLLO review its own task.
        with self.assertRaises(StateError):
            uow.record_review(
                "T1",
                artifact_sha=head,
                reviewed_sha=head,
                reviewer_skill=REVIEW,
                verdict="PASS",
                evidence=["forged author"],
                artifact_author_skill="hephaestus-engineering",
            )
        uow.finish()

    def test_themis_assigned_task_cannot_review_itself(self):
        head = "a" * 40
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.AWAITING_VERIFICATION,
                assigned_skill=REVIEW,
                artifact_sha=head,
            ),
        )
        uow = make_uow(self.config, self.clock)
        uow.begin()
        with self.assertRaises(StateError):
            uow.record_review(
                "T1",
                artifact_sha=head,
                reviewed_sha=head,
                reviewer_skill=REVIEW,
                verdict="PASS",
                evidence=["forged author"],
                artifact_author_skill="hephaestus-engineering",
            )
        uow.finish()

    def test_legacy_forged_author_cannot_unlock_verification(self):
        head = "a" * 40
        seed_tasks(
            self.store,
            make_task(
                "T1",
                status=st.AWAITING_VERIFICATION,
                assigned_skill=VERIFY,
                artifact_sha=head,
                artifact_author_skill="hephaestus-engineering",
            ),
        )
        uow = make_uow(self.config, self.clock)
        uow.begin()
        with self.assertRaises(StateError):
            uow.record_verification(
                "T1",
                artifact_sha=head,
                verified_sha=head,
                verifier_skill=VERIFY,
                verdict="PASS",
                evidence=["self verification"],
            )
        uow.finish()

    def test_sibling_delegations_record_independently(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.adopt_task("T1")
        first = uow.delegate(contract(self.clock), child_execution_id="child-1")
        second = uow.delegate(contract(self.clock), child_execution_id="child-2")
        self.assertNotEqual(first.child_execution_id, second.child_execution_id)
        uow.record_delegation_result(
            "T1", st.RESULT_SUCCEEDED, child_execution_id=first.child_execution_id
        )
        uow.record_delegation_result(
            "T1", st.RESULT_FAILED, child_execution_id=second.child_execution_id
        )
        rows = {
            d.child_execution_id: d.result_status
            for d in self.store.delegations.for_execution(uow.execution_id)
        }
        self.assertEqual(rows[first.child_execution_id], st.RESULT_SUCCEEDED)
        self.assertEqual(rows[second.child_execution_id], st.RESULT_FAILED)
        uow.finish()

    def test_finish_expires_stale_pending_delegations_from_earlier_executions(self):
        from athena.delegation import DelegationService

        seed_tasks(self.store, make_task("T1", status=st.READY))
        service = DelegationService(self.config, self.store, self.clock)
        service.delegate(
            contract(self.clock, minutes=5),
            "E1",
            (self.clock.now() + timedelta(minutes=20)).isoformat(),
            set(self.config.required_skills),
        )
        self.clock.advance(600)
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.finish()
        rows = [
            d for d in self.store.delegations.load() if d.parent_execution_id == "E1"
        ]
        self.assertEqual(rows[0].result_status, st.RESULT_TIMED_OUT)

    def test_finish_tolerates_legacy_pending_row_with_empty_deadline(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        self.store.delegations.add(
            st.Delegation(
                parent_execution_id="E0",
                task_id="T1",
                skill="apollo-verification",
                delegated_at=self.clock.now().isoformat(),
                deadline="",
            )
        )
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.finish()
        self.assertEqual(self.store.load_current().status, "FINISHED")
        rows = [
            d for d in self.store.delegations.load() if d.parent_execution_id == "E0"
        ]
        self.assertEqual(rows[0].result_status, st.RESULT_TIMED_OUT)

    def test_finish_is_idempotent(self):
        uow = make_uow(self.config, self.clock)
        uow.begin()
        first = uow.finish()
        second = uow.finish()
        self.assertTrue(second["already_finished"])
        self.assertEqual(first["checkpoint"], second["checkpoint"])

    def test_finish_without_begin_is_refused(self):
        uow = make_uow(self.config, self.clock)
        with self.assertRaises(StateError):
            uow.finish()


class IndependentGateTests(unittest.TestCase):
    """AC-12..14/17: completion gates, lock release and lease renewal."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.store = StateStore(self.config)
        self.clock = FakeClock()

    def tearDown(self):
        self.tmp.cleanup()

    def _awaiting_verification(self, sha: str = "a" * 40) -> UnitOfWork:
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.adopt_task("T1")
        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": sha,
                "reviewed_sha": sha,
                "reviewer_skill": REVIEW,
                "verdict": "PASS",
            },
        )
        self.store.tasks.transition(
            "T1", st.AWAITING_VERIFICATION, execution_id=uow.execution_id, artifact_sha=sha
        )
        return uow

    def test_verification_requires_a_recorded_passing_review(self):
        # A status label alone is not review evidence: seed the status directly,
        # bypassing the transition gate, and prove record_verification refuses.
        sha = "a" * 40
        seed_tasks(
            self.store,
            make_task("T1", status=st.AWAITING_VERIFICATION, artifact_sha=sha),
        )
        uow = make_uow(self.config, self.clock)
        uow.begin()
        with self.assertRaises(StateError):
            uow.record_verification(
                "T1",
                artifact_sha=sha,
                verified_sha=sha,
                verifier_skill=VERIFY,
                verdict="PASS",
                evidence=["pytest: 128 passed"],
            )
        uow.finish()

    def test_completion_requires_a_recorded_verification(self):
        sha = "b" * 40
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock, repo=StubRepo(head_sha=sha))
        uow.begin()
        uow.adopt_task("T1")
        seed_succeeded_delegation(self.store, uow.execution_id, "T1", REVIEW, "rev-1")
        uow.record_review(
            "T1",
            artifact_sha=sha,
            reviewed_sha=sha,
            reviewer_skill=REVIEW,
            verdict="PASS",
            evidence=["themis review"],
            reviewer_execution_id="rev-1",
        )
        with self.assertRaises(StateError):
            uow.complete_task("T1", artifact_sha=sha, evidence=["done"])
        uow.finish()

    def test_finish_releases_lock_when_checkpoint_write_fails(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        uow.begin()
        uow.adopt_task("T1")

        def explode(*args, **kwargs):
            raise OSError("disk full")

        uow._write_checkpoint = explode  # type: ignore[method-assign]
        with self.assertRaises(OSError):
            uow.finish()
        self.assertEqual(self.store.lock_state()["status"], "RELEASED")

        successor = make_uow(self.config, self.clock)
        self.assertEqual(successor.begin().status, "RUN")
        successor.finish()

    def test_adopt_extends_the_lock_lease(self):
        seed_tasks(self.store, make_task("T1", status=st.READY))
        uow = make_uow(self.config, self.clock)
        uow.begin()
        before = uow.lock.holder()["lease_expires_at"]
        self.clock.advance(600)
        uow.adopt_task("T1")
        after = uow.lock.holder()["lease_expires_at"]
        self.assertNotEqual(before, after)
        uow.finish()


if __name__ == "__main__":
    unittest.main()
