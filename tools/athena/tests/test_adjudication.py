"""ZEUS adjudication: bounded decisions, owner escalation, no authority transfer."""

import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena.adjudication import (
    BLOCK,
    DECIDE,
    DEFER,
    OWNER_DECISION_REQUIRED,
    AdjudicationService,
    prohibited_action_vocabulary,
)
from athena.clock import FakeClock
from athena.config import ADJUDICATION_SKILL
from athena.delegation import DelegationContract
from athena.errors import AuthorityViolation, ConfigError, StateError
from athena.resources import ResourceReport
from athena.run import RunController
from athena.state import StateStore
from athena.tests import StubRepo, make_config, make_task, seed_tasks
from athena.uow import UnitOfWork

SHA = "a" * 40


def install_zeus_skill(config, description: str = "Bounded adjudication") -> None:
    path = config.repo_root / ".agents" / "skills" / ADJUDICATION_SKILL / "SKILL.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\nname: {ADJUDICATION_SKILL}\ndescription: {description}\n---\n# ZEUS\n",
        encoding="utf-8",
    )


class _SafeResources:
    def check(self, workspace=None, active_children=0):
        return ResourceReport(
            free_disk_mb=100_000,
            workspace_mb=1,
            memory_percent=10,
            active_children=active_children,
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


class AdjudicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.clock = FakeClock()
        install_zeus_skill(self.config)
        self.service = AdjudicationService(self.config, clock=self.clock)

    def tearDown(self):
        self.tmp.cleanup()

    def _request(self, **overrides):
        data = {
            "question": "Which option satisfies the accepted architecture?",
            "options": ["option-a", "option-b"],
            "evidence": ["ADR-0001"],
            "classification": "architecture",
            "requester_execution_id": "ATHENA-E1",
        }
        data.update(overrides)
        return self.service.request(**data)

    def _decide(self, record, **overrides):
        data = {
            "disposition": DECIDE,
            "adjudicator_execution_id": "ZEUS-E1",
            "rationale": "option-a follows the accepted architecture",
            "selected_option": "option-a",
            "evidence": ["ADR-0001 section 3"],
        }
        data.update(overrides)
        return self.service.decide(record.decision_id, **data)

    def test_missing_skill_fails_closed(self):
        bare = make_config(Path(self.tmp.name) / "bare")
        with self.assertRaises(ConfigError):
            AdjudicationService(bare, clock=self.clock).assert_skill_available()

    def test_undescribed_skill_is_not_dispatchable(self):
        install_zeus_skill(self.config, description="")
        with self.assertRaises(ConfigError):
            self.service.assert_skill_available()

    def test_request_requires_a_question(self):
        with self.assertRaises(StateError):
            self.service.request(question="   ")

    def test_owner_class_requires_reserved_classification(self):
        with self.assertRaises(StateError):
            self.service.request(
                question="merge PR 81?", classification="architecture", authority_class="owner"
            )
        with self.assertRaises(StateError):
            self.service.request(
                question="merge PR 81?", classification="reserved", authority_class="delegated"
            )

    def test_proceeding_decision_requires_option_evidence_and_rationale(self):
        record = self._request()
        with self.assertRaises(StateError):
            self.service.decide(
                record.decision_id,
                disposition=DECIDE,
                adjudicator_execution_id="ZEUS-E1",
            )
        with self.assertRaises(StateError):
            self.service.decide(
                record.decision_id,
                disposition=DECIDE,
                adjudicator_execution_id="ZEUS-E1",
                selected_option="option-a",
                rationale="because",
                evidence=[],
            )
        with self.assertRaises(StateError):
            self.service.decide(
                record.decision_id,
                disposition=DECIDE,
                adjudicator_execution_id="ZEUS-E1",
                selected_option="option-z",
                rationale="because",
                evidence=["ADR-0001"],
            )

    def test_requester_cannot_adjudicate_its_own_request(self):
        record = self._request(requester_execution_id="ATHENA-E1")
        with self.assertRaises(StateError):
            self._decide(record, adjudicator_execution_id="ATHENA-E1")

    def test_decided_adjudication_is_not_silently_rewritten(self):
        record = self._request()
        self._decide(record)
        with self.assertRaises(StateError):
            self._decide(record, disposition=DEFER, rationale="changed my mind")

    def test_decision_confers_no_integration_or_merge_authority(self):
        record = self._request()
        decided = self._decide(record)
        self.assertFalse(decided.confers_integration_authority)
        self.assertFalse(decided.merge_authority_granted)
        summary = self.service.summary()
        self.assertFalse(summary["confers_integration_authority"])
        self.assertFalse(summary["merge_authority_granted"])

    def test_prohibited_authorization_is_rejected(self):
        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, actions=["merge"])

    def test_release_adjacent_authorization_is_rejected(self):
        # ZEUS-20261210T0843Z-6cb22f: publish and tag are release-adjacent.
        for action in ("publish", "tag"):
            with self.subTest(action=action):
                record = self._request()
                with self.assertRaises(AuthorityViolation):
                    self._decide(record, actions=[action])

    def test_bounded_push_authorization_is_permitted(self):
        # ZEUS-20261210T0843Z-6cb22f: PR/feature-branch delivery stays permitted.
        record = self._request(scope=["PR branch feat/athena-persistent-orchestration"])
        decided = self._decide(record, actions=["push"])
        self.assertFalse(decided.confers_integration_authority)
        self.assertFalse(decided.merge_authority_granted)

    def test_push_authorization_to_protected_ref_is_rejected(self):
        # THEMIS F5: the vocabulary screen does not know branch names, so
        # "push to main" was accepted as bounded delivery.
        for scope in (["main"], ["push to main"], ["branch: master"]):
            with self.subTest(scope=scope):
                record = self._request(scope=scope)
                with self.assertRaises(AuthorityViolation):
                    self._decide(record, actions=["push"])

    def test_push_authorization_must_name_its_branch(self):
        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, actions=["push"])

    def test_delegated_request_cannot_scope_protected_artifacts(self):
        # THEMIS F3: scope was only screened at decision time, and only for
        # explicit actions, so a delegated request could take scope over ADRs.
        with self.assertRaises(AuthorityViolation):
            self._request(scope=["docs/adr/0001-example.md"])

    def test_delegated_request_cannot_scope_reserved_actions(self):
        with self.assertRaises(AuthorityViolation):
            self._request(scope=["merge PR 81"])

    def test_owner_request_may_scope_reserved_question(self):
        record = self._request(
            question="should the owner merge PR 81?",
            scope=["merge PR 81"],
            classification="reserved",
            authority_class="owner",
        )
        self.assertEqual(record.authority_class, "owner")

    def test_decision_record_repository_is_not_a_local_path(self):
        # THEMIS F9: provenance must survive a different checkout.
        record = self._request()
        self.assertFalse(record.repository.startswith("/"))
        self.assertNotIn(str(self.config.repo_root), record.repository)

    def test_force_push_authorization_is_rejected(self):
        # ZEUS-20261210T0933Z-a9029c: force-push rewrites shared history and can
        # destroy reviewed work, so it is not bounded delivery.
        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, actions=["force-push"])

    def test_task_bound_request_requires_a_requester(self):
        # ATH-AC-106: without a requester the requester/adjudicator separation
        # cannot fire, so a task-bound request must name who asked.
        with self.assertRaises(StateError):
            self.service.request(
                question="may T1 proceed?",
                options=["yes", "no"],
                evidence=["ADR-0001"],
                task_id="T1",
            )

    def test_prohibited_action_in_question_is_rejected(self):
        # ATH-AC-106: a merge/release/waiver request phrased in prose is not a
        # technical adjudication; it must escalate, not be decided.
        record = self._request(question="should ZEUS authorize the merge of PR 81?")
        with self.assertRaises(AuthorityViolation):
            self._decide(record)

    def test_prohibited_action_in_options_or_follow_ups_is_rejected(self):
        record = self._request(options=["release now", "wait"])
        with self.assertRaises(AuthorityViolation):
            self._decide(record, selected_option="release now")
        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, follow_up=["waive-review for T1"])

    def test_prohibited_action_prose_is_allowed_for_owner_escalation(self):
        # An owner escalation may name the reserved action; only a proceeding
        # disposition is barred from adopting that prose as authorization.
        record = self.service.request(
            question="may ATHENA merge PR 81?",
            classification="reserved",
            authority_class="owner",
            options=["merge", "keep OD-10 open"],
            evidence=["OD-10 is OPEN"],
            requester_execution_id="ATHENA-E1",
        )
        decided = self.service.escalate_owner(
            record.decision_id,
            adjudicator_execution_id="ZEUS-E1",
            rationale="integration authority is owner-reserved",
            recommendation="keep OD-10 open",
            evidence=["docs/planning/OWNER-DECISIONS.md"],
            authority_reason="OD-10 OPEN - no standing merge authority",
        )
        self.assertEqual(decided.disposition, OWNER_DECISION_REQUIRED)
        self.assertFalse(decided.merge_authority_granted)

    def test_prohibited_action_inflections_are_rejected(self):
        # ATH-AC-113: inflected and nominal prose must not evade the screen.
        record = self._request(question="should we proceed with merging PR 81?")
        with self.assertRaises(AuthorityViolation):
            self._decide(record)

        record = self._request(options=["deployment plan for T1", "wait"])
        with self.assertRaises(AuthorityViolation):
            self._decide(record, selected_option="deployment plan for T1")

        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, follow_up=["waiving the review for T1"])

    def test_prohibited_action_in_conditions_rationale_dissent_is_rejected(self):
        # ATH-AC-113: the screen also covers conditions, rationale and dissent.
        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, conditions=["deploy after review"])

        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, rationale="we can publish the outcome")

        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, dissent=["certification is acceptable"])

    def test_prohibited_action_channel_normalises_form(self):
        # ATH-AC-113 / THEMIS LOW-1: the explicit actions channel is normalised
        # the same way as prose, so "force push" or "merging" cannot slip through.
        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, actions=["force push"])

        record = self._request()
        with self.assertRaises(AuthorityViolation):
            self._decide(record, actions=["merging"])

    def test_prohibited_action_vocabulary_respects_identifier_boundaries(self):
        # ATH-AC-132: an underscore is a word boundary, so a prohibited term
        # embedded in an identifier ("pre_deploy_check") is not a prose request.
        self.assertEqual(prohibited_action_vocabulary(["pre_deploy_check"]), [])
        self.assertEqual(prohibited_action_vocabulary(["deploy"]), ["deploy"])
        self.assertEqual(prohibited_action_vocabulary(["we will deploy it"]), ["deploy"])

    def test_screened_actions_are_persisted(self):
        # ATH-AC-113 / THEMIS LOW-1: what was screened is durable on the record.
        record = self._request()
        decided = self._decide(record, actions=["record-evidence", "request-review"])
        reloaded = self.service.get(decided.decision_id)
        self.assertEqual(reloaded.actions, ["record-evidence", "request-review"])

    def test_owner_reserved_request_cannot_be_decided_by_zeus(self):
        record = self.service.request(
            question="adopt a standing merge authority?",
            classification="reserved",
            authority_class="owner",
            options=["adopt", "keep OD-10 open"],
            evidence=["OD-10 is OPEN"],
            requester_execution_id="ATHENA-E1",
        )
        with self.assertRaises(AuthorityViolation):
            self._decide(record)

    def test_owner_escalation_writes_durable_brief(self):
        record = self.service.request(
            question="adopt a standing merge authority?",
            classification="reserved",
            authority_class="owner",
            options=["adopt", "keep OD-10 open"],
            evidence=["OD-10 is OPEN"],
            requester_execution_id="ATHENA-E1",
        )
        decided = self.service.escalate_owner(
            record.decision_id,
            adjudicator_execution_id="ZEUS-E1",
            rationale="integration authority is owner-reserved",
            recommendation="keep OD-10 open",
            evidence=["docs/planning/OWNER-DECISIONS.md"],
            authority_reason="OD-10 OPEN - no standing merge authority",
        )
        self.assertEqual(decided.disposition, OWNER_DECISION_REQUIRED)
        self.assertFalse(decided.confers_integration_authority)
        reference = Path(decided.owner_brief_path)
        self.assertFalse(reference.is_absolute())
        # Anchored at the state root, so it stays meaningful across checkouts.
        self.assertEqual(reference.parts[0], self.config.state_root.name)
        brief = self.config.state_root.parent / reference
        self.assertTrue(brief.is_file())
        text = brief.read_text(encoding="utf-8")
        self.assertIn("OD-10 OPEN - no standing merge authority", text)
        self.assertIn("does not authorize a merge", text)
        self.assertEqual(len(self.service.owner_escalations()), 1)

    def test_records_survive_a_new_service_instance(self):
        record = self._request()
        self._decide(record)
        reloaded = AdjudicationService(self.config, clock=self.clock)
        self.assertEqual(reloaded.get(record.decision_id).disposition, DECIDE)
        rows = [
            json.loads(line)
            for line in self.config.decisions_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertGreaterEqual(len(rows), 2, "append-only history is preserved")

    def test_blocking_disposition_holds_the_task(self):
        record = self._request(task_id="T1")
        self._decide(
            record,
            disposition=BLOCK,
            selected_option=None,
            rationale="the proposal conflicts with an accepted ADR",
        )
        self.assertEqual(self.service.blocking_decision("T1").decision_id, record.decision_id)
        self.assertIsNone(self.service.blocking_decision("T2"))


    def test_stopping_task_ids_matches_blocking_decision(self):
        blocking = self._request(task_id="T1", question="may T1 proceed?")
        self._decide(
            blocking,
            disposition=BLOCK,
            selected_option=None,
            rationale="conflicts with ADR-0001",
        )
        proceeding = self._request(task_id="T2", question="may T2 proceed?")
        self._decide(proceeding)
        self.assertEqual(self.service.stopping_task_ids(), {"T1"})
        self.assertEqual(
            self.service.blocking_decision("T1").decision_id, blocking.decision_id
        )
        self.assertIsNone(self.service.blocking_decision("T2"))

    def test_summary_blocking_excludes_probes_and_superseded_stops(self):
        probe = self._request(question="probe: does this hold anything?")
        self._decide(probe, disposition=BLOCK, selected_option=None,
                     rationale="probe stop")
        superseded = self._request(task_id="T3", question="may T3 proceed?")
        self._decide(superseded, disposition=BLOCK, selected_option=None,
                     rationale="initial stop")
        self.clock.advance(10)
        released = self._request(task_id="T3", question="may T3 proceed now?")
        self._decide(released, selected_option="option-a")
        self.clock.advance(10)
        effective = self._request(task_id="T4", question="may T4 proceed?")
        self._decide(effective, disposition=BLOCK, selected_option=None,
                     rationale="conflicts with ADR-0001")
        summary = self.service.summary()
        self.assertEqual(summary["blocking"], [effective.decision_id])
        self.assertEqual(self.service.stopping_task_ids(), {"T4"})

    def test_owner_escalation_persists_owner_authority_class(self):
        record = self._request(question="may the runtime relax isolation?")
        self.service.escalate_owner(
            record.decision_id,
            adjudicator_execution_id="ZEUS-E1",
            rationale="isolation guarantees are owner-reserved",
            recommendation="option-b",
            evidence=["docs/planning/OWNER-DECISIONS.md"],
            authority_reason="owner reserved",
        )
        reloaded = AdjudicationService(self.config, clock=self.clock).get(
            record.decision_id
        )
        self.assertEqual(reloaded.authority_class, "owner")
        self.assertEqual(reloaded.classification, "reserved")
        self.assertEqual(reloaded.disposition, OWNER_DECISION_REQUIRED)

    def test_owner_escalation_rejects_recommendation_not_offered(self):
        record = self._request(question="may the runtime relax isolation?")
        with self.assertRaises(StateError):
            self.service.escalate_owner(
                record.decision_id,
                adjudicator_execution_id="ZEUS-E1",
                rationale="owner-reserved",
                recommendation="option-z",
                evidence=["docs/planning/OWNER-DECISIONS.md"],
                authority_reason="owner reserved",
            )
        self.assertEqual(self.service.get(record.decision_id).status, "PENDING")


class AdjudicationLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        install_zeus_skill(self.config)
        self.clock = FakeClock()
        self.store = StateStore(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def _uow(self) -> UnitOfWork:
        return UnitOfWork(
            self.config, clock=self.clock, repo=StubRepo(), resources=_SafeResources()
        )

    def test_completion_is_refused_while_zeus_holds_the_task(self):
        seed_tasks(self.store, make_task("T1", status="AWAITING_VERIFICATION"))
        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": SHA,
                "reviewed_sha": SHA,
                "reviewer_skill": "themis-independent-pr-review",
                "verdict": "PASS",
                "evidence": ["review evidence"],
            },
        )
        self.store.tasks.append_verification(
            "T1",
            {
                "artifact_sha": SHA,
                "verified_sha": SHA,
                "verifier_skill": "apollo-verification",
                "verdict": "PASS",
                "evidence": ["verification evidence"],
            },
        )
        uow = self._uow()
        record = uow.request_adjudication(
            question="may T1 proceed?",
            options=["proceed", "hold"],
            evidence=["ADR-0001"],
            task_id="T1",
            requester_execution_id="ATHENA-E1",
        )
        uow.record_adjudication(
            record["decision_id"],
            disposition=BLOCK,
            adjudicator_execution_id="ZEUS-E1",
            rationale="unresolved architecture conflict",
        )
        with self.assertRaises(StateError) as caught:
            uow.complete_task("T1", artifact_sha=SHA, evidence=["done"])
        self.assertIn("ZEUS adjudication", str(caught.exception))
        self.assertNotEqual(self.store.tasks.get("T1").status, "COMPLETE")

    def test_run_reports_adjudication_blocked_and_records_it(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        record = uow.request_adjudication(
            question="may T1 proceed?",
            options=["proceed", "hold"],
            evidence=["ADR-0001"],
            task_id="T1",
            requester_execution_id="ATHENA-E1",
        )
        uow.record_adjudication(
            record["decision_id"],
            disposition=BLOCK,
            adjudicator_execution_id="ZEUS-E1",
            rationale="unresolved architecture conflict",
        )
        controller = RunController(
            self.config, clock=self.clock, uow=uow, reconciler=_FakeReconciler()
        )
        report = controller.run(objective="bounded run", budget_seconds=600)
        self.assertEqual(report["status"], "ADJUDICATION_BLOCKED")
        self.assertEqual(
            report["adjudication_blocked"]["decision_id"], record["decision_id"]
        )
        self.assertEqual(report["adjudication"]["blocking"], [record["decision_id"]])

    def test_pending_adjudication_is_visible_to_the_run(self):
        uow = self._uow()
        uow.request_adjudication(
            question="which option?",
            options=["a", "b"],
            evidence=["ADR-0001"],
            requester_execution_id="ATHENA-E1",
        )
        controller = RunController(
            self.config, clock=self.clock, uow=uow, reconciler=_FakeReconciler()
        )
        seed_tasks(self.store, make_task("T1", status="READY"))
        report = controller.run(objective="bounded run", budget_seconds=600)
        self.assertEqual(report["adjudication"]["pending"], 1)
        kinds = [e.get("event") or e.get("kind") for e in uow.observability.events()]
        self.assertIn("ADJUDICATION_REQUESTED", kinds)


class PendingAdjudicationGatesWorkTests(unittest.TestCase):
    """An open adjudication holds its task: no dispatch, adoption, or completion."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        install_zeus_skill(self.config)
        self.clock = FakeClock()
        self.store = StateStore(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def _uow(self) -> UnitOfWork:
        return UnitOfWork(
            self.config, clock=self.clock, repo=StubRepo(), resources=_SafeResources()
        )

    def _request_for(self, uow, task_id: str) -> dict:
        return uow.request_adjudication(
            question=f"may {task_id} proceed?",
            options=["proceed", "hold"],
            evidence=["ADR-0001"],
            task_id=task_id,
            requester_execution_id="ATHENA-E1",
        )

    def test_pending_adjudication_holds_task_from_selection(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        record = self._request_for(uow, "T1")
        self.assertIsNone(uow.select_task())
        self.assertEqual(uow.adjudication.pending_task_ids(), {"T1"})
        self.assertEqual(
            uow.adjudication.pending_decision("T1").decision_id, record["decision_id"]
        )

    def test_pending_adjudication_blocks_review_and_verification_records(self):
        seed_tasks(
            self.store,
            make_task(
                "T1", status="AWAITING_REVIEW", assigned_skill="hephaestus-engineering"
            ),
        )
        uow = self._uow()
        uow.begin()
        self._request_for(uow, "T1")
        with self.assertRaises(StateError):
            uow.record_review(
                "T1",
                artifact_sha="sha-1",
                reviewed_sha="sha-1",
                reviewer_skill="themis-independent-pr-review",
                verdict="PASS",
                evidence=["THEMIS: no findings"],
                reviewer_execution_id="rev-1",
            )
        with self.assertRaises(StateError):
            uow.record_verification(
                "T1",
                artifact_sha="sha-1",
                verified_sha="sha-1",
                verifier_skill="apollo-verification",
                verdict="PASS",
                evidence=["APOLLO: pass"],
                verifier_execution_id="ver-1",
            )

    def test_pending_adjudication_does_not_hold_other_tasks(self):
        seed_tasks(
            self.store,
            make_task("T1", status="READY", priority=1),
            make_task("T2", status="READY", priority=2),
        )
        uow = self._uow()
        self._request_for(uow, "T1")
        selected = uow.select_task()
        self.assertIsNotNone(selected)
        self.assertEqual(selected.task_id, "T2")

    def test_adoption_is_refused_while_adjudication_is_pending(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        self._request_for(uow, "T1")
        uow.begin()
        with self.assertRaises(StateError) as caught:
            uow.adopt_task("T1")
        self.assertIn("PENDING", str(caught.exception))
        self.assertEqual(self.store.tasks.get("T1").status, "READY")

    def test_run_reports_pending_adjudication_as_blocking(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        record = self._request_for(uow, "T1")
        controller = RunController(
            self.config, clock=self.clock, uow=uow, reconciler=_FakeReconciler()
        )
        report = controller.run(objective="bounded run", budget_seconds=600)
        self.assertEqual(report["status"], "ADJUDICATION_BLOCKED")
        self.assertEqual(report["adjudication_blocked"]["task_id"], "T1")
        self.assertEqual(
            report["adjudication_blocked"]["decision_id"], record["decision_id"]
        )
        self.assertEqual(report["adjudication_blocked"]["disposition"], "PENDING")
        self.assertEqual(report["adjudication_held"], ["T1"])
        self.assertIsNone(report["dispatched"])
        kinds = [e.get("event") or e.get("kind") for e in uow.observability.events()]
        self.assertNotIn("DELEGATED", kinds)
        self.assertIn("ADJUDICATION_HELD", kinds)

    def test_completion_is_refused_while_adjudication_is_pending(self):
        seed_tasks(self.store, make_task("T1", status="AWAITING_VERIFICATION"))
        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": SHA,
                "reviewed_sha": SHA,
                "reviewer_skill": "themis-independent-pr-review",
                "verdict": "PASS",
                "evidence": ["review evidence"],
            },
        )
        self.store.tasks.append_verification(
            "T1",
            {
                "artifact_sha": SHA,
                "verified_sha": SHA,
                "verifier_skill": "apollo-verification",
                "verdict": "PASS",
                "evidence": ["verification evidence"],
            },
        )
        uow = self._uow()
        self._request_for(uow, "T1")
        with self.assertRaises(StateError) as caught:
            uow.complete_task("T1", artifact_sha=SHA, evidence=["done"])
        self.assertIn("PENDING", str(caught.exception))
        self.assertNotEqual(self.store.tasks.get("T1").status, "COMPLETE")

    def test_proceeding_decision_releases_the_task(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        record = self._request_for(uow, "T1")
        uow.record_adjudication(
            record["decision_id"],
            disposition=DECIDE,
            adjudicator_execution_id="ZEUS-E1",
            rationale="proceed under the accepted architecture",
            selected_option="proceed",
            evidence=["ADR-0001 section 3"],
        )
        selected = uow.select_task()
        self.assertIsNotNone(selected)
        self.assertEqual(selected.task_id, "T1")
        self.assertEqual(uow.adjudication.pending_task_ids(), set())


class DecidedStoppingDispositionGatesWorkTests(unittest.TestCase):
    """A decided stopping disposition holds its task everywhere work can start."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        install_zeus_skill(self.config)
        self.clock = FakeClock()
        self.store = StateStore(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def _uow(self) -> UnitOfWork:
        return UnitOfWork(
            self.config, clock=self.clock, repo=StubRepo(), resources=_SafeResources()
        )

    def _hold(self, uow, task_id: str) -> dict:
        record = uow.request_adjudication(
            question=f"may {task_id} proceed?",
            options=["proceed", "hold"],
            evidence=["THEMIS finding"],
            task_id=task_id,
            requester_execution_id="ATHENA-E1",
        )
        uow.record_adjudication(
            record["decision_id"],
            disposition=BLOCK,
            adjudicator_execution_id="ZEUS-E1",
            rationale="blocked pending remediation of the review finding",
            evidence=["THEMIS finding"],
        )
        return record

    def _contract(self, task_id: str) -> DelegationContract:
        return DelegationContract(
            task_id=task_id,
            skill="hephaestus-engineering",
            objective="implement the change",
            scope=["tools/athena"],
            inputs=["task ledger"],
            dependencies=[],
            deliverables=["patch"],
            acceptance_criteria=["tests pass"],
            deadline=(self.clock.now() + timedelta(minutes=10)).isoformat(),
            required_evidence=["test output"],
        )

    def test_stopping_decision_holds_task_out_of_selection(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        record = self._hold(uow, "T1")
        self.assertIsNone(uow.select_task())
        self.assertEqual(uow.adjudication.pending_task_ids(), set())
        self.assertEqual(uow.adjudication.stopping_task_ids(), {"T1"})
        self.assertEqual(uow.adjudication.held_task_ids(), {"T1"})
        self.assertEqual(
            uow.adjudication.blocking_decision("T1").decision_id,
            record["decision_id"],
        )

    def test_stopping_decision_does_not_hold_other_tasks(self):
        seed_tasks(
            self.store,
            make_task("T1", status="READY", priority=1),
            make_task("T2", status="READY", priority=2),
        )
        uow = self._uow()
        self._hold(uow, "T1")
        selected = uow.select_task()
        self.assertIsNotNone(selected)
        self.assertEqual(selected.task_id, "T2")

    def test_adoption_is_refused_after_stopping_decision(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        self._hold(uow, "T1")
        uow.begin()
        with self.assertRaises(StateError) as caught:
            uow.adopt_task("T1")
        self.assertIn(BLOCK, str(caught.exception))
        self.assertEqual(self.store.tasks.get("T1").status, "READY")

    def test_delegation_is_refused_after_stopping_decision(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        self._hold(uow, "T1")
        uow.begin()
        with self.assertRaises(StateError) as caught:
            uow.delegate(self._contract("T1"))
        self.assertIn(BLOCK, str(caught.exception))
        self.assertEqual(self.store.delegations.active(), [])

    def test_completion_is_refused_after_stopping_decision(self):
        seed_tasks(self.store, make_task("T1", status="AWAITING_VERIFICATION"))
        self.store.tasks.append_review(
            "T1",
            {
                "artifact_sha": SHA,
                "reviewed_sha": SHA,
                "reviewer_skill": "themis-independent-pr-review",
                "verdict": "PASS",
                "evidence": ["review evidence"],
            },
        )
        self.store.tasks.append_verification(
            "T1",
            {
                "artifact_sha": SHA,
                "verified_sha": SHA,
                "verifier_skill": "apollo-verification",
                "verdict": "PASS",
                "evidence": ["verification evidence"],
            },
        )
        uow = self._uow()
        self._hold(uow, "T1")
        with self.assertRaises(StateError) as caught:
            uow.complete_task("T1", artifact_sha=SHA, evidence=["done"])
        self.assertIn(BLOCK, str(caught.exception))
        self.assertNotEqual(self.store.tasks.get("T1").status, "COMPLETE")

    def test_run_reports_stopping_disposition_as_blocking(self):
        seed_tasks(self.store, make_task("T1", status="READY"))
        uow = self._uow()
        record = self._hold(uow, "T1")
        controller = RunController(
            self.config, clock=self.clock, uow=uow, reconciler=_FakeReconciler()
        )
        report = controller.run(objective="bounded run", budget_seconds=600)
        self.assertEqual(report["status"], "ADJUDICATION_BLOCKED")
        self.assertEqual(report["adjudication_blocked"]["task_id"], "T1")
        self.assertEqual(
            report["adjudication_blocked"]["decision_id"], record["decision_id"]
        )
        self.assertEqual(report["adjudication_blocked"]["disposition"], BLOCK)
        self.assertEqual(report["adjudication_held"], ["T1"])
        self.assertIsNone(report["dispatched"])
        kinds = [e.get("event") or e.get("kind") for e in uow.observability.events()]
        self.assertNotIn("DELEGATED", kinds)
        self.assertIn("ADJUDICATION_HELD", kinds)
