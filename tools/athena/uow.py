"""The ATHENA Unit of Work lifecycle.

A UoW is a bounded, independently recoverable execution window. ``begin``
acquires the lock, recovers the previous window, checks resources and records
CURRENT. ``finish`` is mandatory and always checkpoints, even when work is
incomplete.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable

from . import state as st
from .adjudication import AdjudicationService
from .authority import AuthorityGuard
from .checkpoint import render_checkpoint, render_report, write_checkpoint, write_report
from .clock import Clock, SystemClock
from .config import AthenaConfig
from .delegation import DelegationContract, DelegationService
from .errors import DeadlineExceeded, StateError
from .ids import execution_id as new_execution_id
from .ids import schedule_slot
from .locks import ExecutionLock
from .observability import Observability
from .recovery import RecoveryService
from .repo import RepoInspector
from .resources import ResourceMonitor
from .scheduler import decide_overlap, record_deferred

RUN = "RUN"
DEFERRED = "DEFERRED"
BLOCKED = "BLOCKED"
FINISHED = "FINISHED"

# ZEUS-20261209T2131Z-db3023: the independence gate proves a distinct delegated
# ledger row, not a separate process. Records state which guarantee they carry.
INDEPENDENCE_BASIS = "distinct-delegated-ledger-row"
INDEPENDENCE_ATTESTATION = "ledger-only"

# Skills that produce assurance verdicts rather than artifacts. A delegation of
# one of these is not an implementer row, so the implementer-identity gate must
# not treat it as one.
ASSURANCE_SKILLS = frozenset(
    {"themis-independent-pr-review", "apollo-verification"}
)

PHASE_RECOVERY = "RECOVERY"
PHASE_PLANNING = "PLANNING"
PHASE_EXECUTION = "EXECUTION"
PHASE_EVALUATION = "EVALUATION"
PHASE_CHECKPOINT = "CHECKPOINT"


def _evidence_items(evidence: Iterable[str] | str | None) -> list[str]:
    if evidence is None:
        return []
    items = [evidence] if isinstance(evidence, str) else [str(item) for item in evidence]
    return [
        item.strip() for item in items if item and item.strip() and item.strip() != "-"
    ]


def _render_evidence(evidence: Iterable[str] | str | None) -> str:
    """Render evidence items for the checkpoint and report without dropping any."""
    items = _evidence_items(evidence)
    if not items:
        return "-"
    if len(items) == 1:
        return items[0]
    return "\n" + "\n".join(f"- {item}" for item in items)


@dataclass
class BeginResult:
    status: str
    execution_id: str
    slot: str
    reason: str
    state: st.CurrentState | None = None
    recovery: dict | None = None
    holder: dict | None = None
    resources: dict | None = None

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "execution_id": self.execution_id,
            "slot": self.slot,
            "reason": self.reason,
            "state": self.state.to_dict() if self.state else None,
            "recovery": self.recovery,
            "holder": self.holder,
            "resources": self.resources,
        }


class UnitOfWork:
    def __init__(
        self,
        config: AthenaConfig,
        clock: Clock | None = None,
        store: st.StateStore | None = None,
        lock: ExecutionLock | None = None,
        resources: ResourceMonitor | None = None,
        repo: RepoInspector | None = None,
    ):
        self.config = config
        self.clock = clock or SystemClock()
        self.store = store or st.StateStore(config, clock=self.clock)
        self.lock = lock or ExecutionLock(
            config.lock_path,
            clock=self.clock,
            lease_seconds=config.lock_lease_seconds,
            stale_grace_seconds=config.stale_lock_grace_seconds,
        )
        self.resources = resources or ResourceMonitor(config)
        self.repo = repo or RepoInspector(config.repo_root)
        self.authority = AuthorityGuard(config)
        self.delegations = DelegationService(config, self.store, self.clock)
        self.recovery = RecoveryService(config, self.store, self.clock, self.repo)
        self.observability = Observability(config, self.clock)
        self.adjudication = AdjudicationService(config, self.clock)
        self.adjudication.on_event = self._adjudication_event
        self.execution_id: str | None = None
        self._finished = False

    def _adjudication_event(self, event: str, **fields) -> None:
        self._emit(event, **fields)

    # -- observability / liveness -----------------------------------------
    def _emit(self, event: str, *, execution_id: str | None = None, **fields) -> None:
        try:
            self.observability.emit(
                event, execution_id=execution_id or self.execution_id, **fields
            )
        except Exception:
            # Telemetry is observation; it must never abort orchestration.
            pass

    def _heartbeat(self) -> None:
        try:
            if self.lock._fd is not None:
                self.lock.heartbeat()
        except Exception:
            pass

    def _live_head(self) -> str | None:
        try:
            state = self.repo.capture()
        except Exception:
            return None
        return state.head_sha if state.is_git and state.head_sha else None

    def _working_tree_dirty(self) -> bool:
        """Whether the live checkout has uncommitted changes.

        Recorded with each review and verification so evidence provenance shows
        whether the assessed tree matched the commit: a dirty tree means the
        reviewer may have seen changes that are not in the artifact SHA.
        """
        try:
            return bool(self.repo.capture().dirty)
        except Exception:
            return False

    def _assert_artifact_is_live_head(self, artifact_sha: str, action: str) -> None:
        """Bind review, verification and completion to the live repository HEAD.

        The gate compares the artifact against the actual repository, not against
        another caller-supplied string, so evidence recorded at commit A cannot be
        reused after HEAD advances to B. When the live HEAD cannot be resolved
        (not a git checkout, git unavailable, or no commit yet) the check fails
        closed: degrading to a no-op would let unverifiable evidence through the
        exact-SHA gate.
        """
        live = self._live_head()
        if live is None:
            raise StateError(
                f"{action} requires an exact-SHA binding, but the live repository "
                "HEAD could not be resolved; refusing to record unverifiable evidence"
            )
        if artifact_sha != live:
            raise StateError(
                f"{action} must bind to the live HEAD {live}; {artifact_sha} is not "
                "the current artifact, so the evidence is stale and must be re-recorded"
            )

    def _require_independent_delegated_execution(
        self,
        skill: str,
        child_execution_id: str | None,
        role: str,
        *,
        task_id: str | None = None,
        evidence: list[str] | None = None,
    ) -> None:
        """ATH-AC-37 / ATH-AC-46 / ATH-AC-61 F1: a verdict must cite a distinct child.

        The enforced guarantee is ledger integrity, not process independence: the
        recording execution cannot be the cited child, and the cited child must be
        a SUCCEEDED delegation of the reviewer/verifier skill for this task under
        the current parent execution. When the delegation recorded result evidence,
        the verdict must cite at least one of those items so it is bound to what
        the child returned.

        A single orchestrator process can write delegation rows, so this gate does
        not prove a separate process produced the verdict (ZEUS-20261209T2131Z-
        db3023). Every review and verification record therefore carries
        ``independence_basis`` and ``attestation: ledger-only`` so no consumer
        reads a COMPLETE task as proof of independent execution.
        """
        if not child_execution_id:
            raise StateError(
                f"{role} execution id is required; {skill} evidence must come from "
                "a delegated child execution, not the orchestrator"
            )
        if child_execution_id == self.execution_id:
            raise StateError(
                f"{role} execution {child_execution_id} is the recording execution; "
                "self-attested evidence is not independent"
            )
        same_child = [
            d
            for d in self.store.delegations.load()
            if d.child_execution_id == child_execution_id
            and d.skill == skill
            and d.result_status == st.RESULT_SUCCEEDED
        ]
        if not same_child:
            raise StateError(
                f"{role} execution {child_execution_id!r} is not traceable to a "
                f"SUCCEEDED delegation of {skill}"
            )
        match = next(
            (
                d
                for d in same_child
                if d.parent_execution_id == self.execution_id
                and (task_id is None or d.task_id == task_id)
            ),
            None,
        )
        if match is None:
            raise StateError(
                f"{role} execution {child_execution_id!r} is not a {skill} delegation "
                f"of task {task_id!r} under parent execution {self.execution_id!r}; "
                "the verdict must be traceable to this task and execution"
            )
        if evidence and match.evidence:
            overlap = set(evidence) & set(match.evidence)
            if not overlap:
                raise StateError(
                    f"{role} evidence for {child_execution_id!r} does not match the "
                    f"delegation's recorded evidence; the verdict must cite what "
                    f"{skill} actually returned"
                )

    def _assert_reviewer_is_not_implementer(
        self,
        task_id: str,
        child_execution_id: str | None,
        author_skill: str | None,
    ) -> None:
        """ATH-AC-105 / ATH-AC-112: the assurer child must not be the author child.

        Independence is enforced on skill names and ledger traceability, but the
        same child execution could be reused as both implementer and reviewer.
        This asserts the identity-level invariant directly. The implementer-child
        set is built from every non-assurance delegation for this task, regardless
        of result status, so a PENDING/FAILED/TIMED_OUT implementer row cannot
        launder a self-review.

        A delegation row that carries no child id contributes no identity to
        compare, so it cannot by itself collide with the cited child. The engine
        records implementer child ids when a child is spawned; when none was
        recorded the ledger simply does not name the author child. That residual
        is bounded by the ledger self-attestation limit documented on
        ``_require_independent_delegated_execution``.
        """
        if not child_execution_id:
            return
        implementer_children = {
            d.child_execution_id
            for d in self.store.delegations.load()
            if d.task_id == task_id
            and d.skill not in ASSURANCE_SKILLS
            and d.child_execution_id
        }
        if child_execution_id in implementer_children:
            raise StateError(
                f"{child_execution_id!r} produced the artifact for {task_id} as "
                f"{author_skill or 'an implementation skill'}; a reviewer or verifier "
                "must be a distinct execution"
            )

    def _assert_assurance_roles_are_distinct(
        self, task_id: str, child_execution_id: str | None, role: str
    ) -> None:
        """ATH-AC-136 / THEMIS F1: one child cannot serve both assurance roles.

        ``record_review`` and ``record_verification`` each compare the cited child
        against the orchestrator and the implementer, but not against the *other*
        assurance child. Without this check a single delegated child can supply
        both the THEMIS and APOLLO verdicts and the task completes, which makes the
        claim of independent review and verification false at the identity level.
        """
        if not child_execution_id:
            return
        task = self.store.tasks.get(task_id)
        if role == "verification":
            other_role = "review"
            other = {
                r.get("reviewer_execution_id")
                for r in task.reviews
                if r.get("reviewer_execution_id")
            }
        else:
            other_role = "verification"
            other = {
                v.get("verifier_execution_id")
                for v in task.verifications
                if v.get("verifier_execution_id")
            }
        if child_execution_id in other:
            raise StateError(
                f"{child_execution_id!r} already produced the {other_role} verdict for "
                f"{task_id}; review and verification require distinct child executions"
            )

    # -- phase / deadline --------------------------------------------------
    def current(self) -> st.CurrentState:
        current = self.store.load_current()
        if current is None:
            raise StateError("no active UoW; call begin() first")
        return current

    def adopt_active_execution(self) -> str | None:
        """Attribute a separate-process command to the durable active UoW.

        ``review``/``verify``/``complete``/``delegate``/``delegation-result`` and
        ``observe`` run in their own process with no in-memory execution identity.
        Without adopting ``CURRENT.execution_id`` the ARGUS events they emit carry
        ``execution_id: null`` and cannot be correlated to the UoW that owns the
        artifact.
        """
        if self.execution_id is None:
            current = self.store.load_current()
            if current is not None and current.status == "RUNNING":
                self.execution_id = current.execution_id
                self.store.execution_id = current.execution_id
        return self.execution_id

    def remaining_seconds(self) -> float:
        current = self.current()
        deadline = datetime.fromisoformat(current.uow_deadline.replace("Z", "+00:00"))
        return (deadline - self.clock.now().astimezone(timezone.utc)).total_seconds()

    def checkpoint_window_open(self) -> bool:
        return self.remaining_seconds() <= self.config.checkpoint_reserve_seconds

    def can_start_work(self, min_seconds: int = 120) -> bool:
        return self.remaining_seconds() > (
            self.config.checkpoint_reserve_seconds + min_seconds
        )

    def assert_can_start_work(self, min_seconds: int = 120) -> None:
        if not self.can_start_work(min_seconds):
            raise DeadlineExceeded(
                "remaining time is inside the checkpoint reserve; persist state and "
                "stop starting new work"
            )

    def phase_for_elapsed(self, elapsed: float) -> str:
        max_uow = self.config.max_uow_seconds
        if elapsed < 0.12 * max_uow:
            return PHASE_RECOVERY
        if elapsed < 0.20 * max_uow:
            return PHASE_PLANNING
        if elapsed < 0.72 * max_uow:
            return PHASE_EXECUTION
        if elapsed < 0.84 * max_uow:
            return PHASE_EVALUATION
        return PHASE_CHECKPOINT

    def refresh_phase(self) -> str:
        current = self.current()
        start = datetime.fromisoformat(current.uow_start.replace("Z", "+00:00"))
        elapsed = (self.clock.now().astimezone(timezone.utc) - start).total_seconds()
        current.phase = self.phase_for_elapsed(elapsed)
        self.store.save_current(current)
        return current.phase

    # -- begin -------------------------------------------------------------
    def begin(self, slot: str | None = None, objective: str = "") -> BeginResult:
        now = self.clock.now().astimezone(timezone.utc)
        slot = slot or schedule_slot(now)
        execution_id = new_execution_id(now)
        lock_result = self.lock.acquire(execution_id, slot)

        if not lock_result.acquired:
            decision = decide_overlap(lock_result)
            record_deferred(
                self.store,
                execution_id=execution_id,
                slot=slot,
                reason=decision.reason,
                holder=decision.holder,
                now=now,
            )
            return BeginResult(
                DEFERRED,
                execution_id,
                slot,
                decision.reason,
                holder=decision.holder,
            )

        self.execution_id = execution_id
        self.store.execution_id = execution_id
        try:
            return self._begin_owned(
                lock_result=lock_result,
                execution_id=execution_id,
                slot=slot,
                objective=objective,
                now=now,
            )
        except BaseException:
            self.lock.release()
            self.execution_id = None
            raise

    def _begin_owned(
        self,
        *,
        lock_result,
        execution_id: str,
        slot: str,
        objective: str,
        now: datetime,
    ) -> BeginResult:
        recovery = self._prepare_recovery(execution_id)
        if lock_result.recovered:
            self.store.append_history(
                {
                    "event": "STALE_LOCK_RECOVERED",
                    "at": now.isoformat(),
                    "execution_id": execution_id,
                    "recovered": lock_result.recovered,
                }
            )

        active_children = len(self.store.delegations.active())
        report = self.resources.check(self.config.repo_root, active_children=active_children)
        deadline = now.timestamp() + self.config.max_uow_seconds
        uow_deadline = datetime.fromtimestamp(deadline, tz=timezone.utc)
        repo_state = self.repo.capture()

        current = st.CurrentState(
            execution_id=execution_id,
            uow_start=now.isoformat(),
            uow_deadline=uow_deadline.isoformat(),
            objective=objective,
            branch=repo_state.branch,
            repository=repo_state.repository,
            start_sha=repo_state.head_sha,
            phase=PHASE_RECOVERY,
            status="RUNNING",
            active_delegations=[
                d.to_dict() for d in self.store.delegations.active()
            ],
        )

        if not report.safe:
            current.status = "BLOCKED"
            current.blockers = [
                {"kind": "RESOURCE", "reason": blocker} for blocker in report.blockers
            ]
            current.next_recommended_action = (
                "free resources, then resume the highest-priority eligible task"
            )
            self.store.save_current(current)
            checkpoint = self._write_checkpoint(
                current, reason="resource threshold exceeded", next_reason="resource blocker"
            )
            current.last_checkpoint = str(checkpoint)
            self.store.save_current(current)
            self.store.append_history(
                {
                    "event": "UOW_BLOCKED",
                    "at": now.isoformat(),
                    "execution_id": execution_id,
                    "slot": slot,
                    "blockers": report.blockers,
                    "checkpoint": str(checkpoint),
                }
            )
            # ARGUS must observe the same block the ledger records; otherwise a
            # blocked UoW is reported healthy.
            self._emit("RESOURCE_BLOCKED", kind="resource", blockers=report.blockers)
            self._emit(
                "UOW_BLOCKED",
                kind="blocked",
                reason="resource threshold exceeded",
                blockers=report.blockers,
            )
            self.lock.release()
            self._finished = True
            return BeginResult(
                BLOCKED,
                execution_id,
                slot,
                "; ".join(report.blockers),
                state=current,
                recovery=recovery,
                resources=report.to_dict(),
            )

        self.store.save_current(current)
        self.store.append_history(
            {
                "event": "UOW_STARTED",
                "at": now.isoformat(),
                "execution_id": execution_id,
                "slot": slot,
                "deadline": uow_deadline.isoformat(),
                "objective": objective,
                "branch": repo_state.branch,
                "start_sha": repo_state.head_sha,
                "recovery": recovery,
                "resources": report.to_dict(),
            }
        )
        return BeginResult(
            RUN,
            execution_id,
            slot,
            "lock acquired",
            state=current,
            recovery=recovery,
            resources=report.to_dict(),
        )

    def _prepare_recovery(self, execution_id: str) -> dict:
        try:
            return self.recovery.prepare_recovery(execution_id)
        except StateError as exc:
            quarantined = self.store.quarantine_corrupt("CURRENT.json")
            self.store.append_history(
                {
                    "event": "STATE_CORRUPT",
                    "at": self.clock.now().astimezone(timezone.utc).isoformat(),
                    "execution_id": execution_id,
                    "error": str(exc),
                    "quarantined": quarantined,
                }
            )
            return self.recovery.prepare_recovery(execution_id)

    # -- planning ----------------------------------------------------------
    def _assert_task_not_held(self, task_id: str, *, action: str) -> None:
        """Refuse to act on a task held by an open or stopping adjudication."""
        pending = self.adjudication.pending_decision(task_id)
        if pending is not None:
            raise StateError(
                f"cannot {action} {task_id}; ZEUS adjudication "
                f"{pending.decision_id} is still PENDING"
            )
        blocking = self.adjudication.blocking_decision(task_id)
        if blocking is not None:
            raise StateError(
                f"cannot {action} {task_id}; ZEUS adjudication "
                f"{blocking.decision_id} decided {blocking.disposition} and holds the task"
            )

    def select_task(self, *, delegatable_only: bool = False) -> st.Task | None:
        return self.store.tasks.select_next(
            self.clock.now(),
            delegatable_only=delegatable_only,
            held_task_ids=self.adjudication.held_task_ids(),
        )

    def adopt_task(self, task_id: str, next_action: str | None = None) -> st.Task:
        current = self.current()
        self.assert_can_start_work()
        self._assert_task_not_held(task_id, action="adopt")
        task = self.store.tasks.get(task_id)
        if task.status == st.DISCOVERED:
            task = self.store.tasks.transition(
                task_id,
                st.READY,
                execution_id=current.execution_id,
                next_action=next_action,
            )
        if task.status == st.READY:
            task = self.store.tasks.transition(
                task_id,
                st.IN_PROGRESS,
                execution_id=current.execution_id,
                next_action=next_action,
            )
        elif task.status in (st.PARTIALLY_COMPLETE, st.DELEGATED):
            task = self.store.tasks.transition(
                task_id,
                st.IN_PROGRESS,
                execution_id=current.execution_id,
                next_action=next_action,
            )
        current.current_task_id = task_id
        current.task_status = task.status
        current.objective = current.objective or task.objective_alignment or task.description
        current.phase = PHASE_EXECUTION
        self.store.save_current(current)
        self._heartbeat()
        self._emit(
            "TASK_ADOPTED",
            task_id=task_id,
            kind="task",
            status=task.status,
        )
        return task

    def set_phase(self, phase: str) -> None:
        current = self.current()
        current.phase = phase
        self.store.save_current(current)

    # -- delegation --------------------------------------------------------
    def delegate(self, contract: DelegationContract, child_execution_id: str | None = None) -> st.Delegation:
        current = self.current()
        self.assert_can_start_work(min_seconds=60)
        self._assert_task_not_held(contract.task_id, action="delegate")
        if contract.paths:
            self.authority.assert_paths_allowed(contract.paths)
        roster = set(self.config.required_skills)
        delegation = self.delegations.delegate(
            contract,
            parent_execution_id=current.execution_id,
            parent_deadline=current.uow_deadline,
            roster=roster,
            child_execution_id=child_execution_id,
        )
        current.active_delegations = [
            d.to_dict() for d in self.store.delegations.active()
        ]
        self.store.save_current(current)
        self.store.append_history(
            {
                "event": "DELEGATED",
                "at": self.clock.now().isoformat(),
                "execution_id": current.execution_id,
                "task_id": contract.task_id,
                "skill": contract.skill,
                "deadline": contract.deadline,
            }
        )
        self._heartbeat()
        self._emit(
            "DELEGATED",
            task_id=contract.task_id,
            kind="delegation",
            skill=contract.skill,
            deadline=contract.deadline,
        )
        return delegation

    def record_delegation_result(
        self,
        task_id: str,
        result_status: str,
        *,
        parent_execution_id: str | None = None,
        **kwargs,
    ) -> st.Delegation:
        if parent_execution_id is None:
            parent_execution_id = self.current().execution_id
        delegation = self.delegations.record_result(
            task_id, parent_execution_id, result_status, **kwargs
        )
        current = self.store.load_current()
        if current is not None:
            current.active_delegations = [
                d.to_dict() for d in self.store.delegations.active()
            ]
            self.store.save_current(current)
        self._heartbeat()
        self._emit(
            "DELEGATION_RESULT",
            execution_id=parent_execution_id,
            task_id=task_id,
            kind="delegation",
            result_status=result_status,
            child_execution_id=delegation.child_execution_id,
        )
        if result_status == st.RESULT_FAILED:
            self._emit(
                "DELEGATION_FAILED",
                execution_id=parent_execution_id,
                task_id=task_id,
                kind="delegation",
                child_execution_id=delegation.child_execution_id,
            )
        return delegation

    # -- evidence-bound review and verification ----------------------------
    def record_review(
        self,
        task_id: str,
        *,
        artifact_sha: str,
        reviewed_sha: str,
        reviewer_skill: str,
        verdict: str,
        evidence: list[str],
        artifact_author_skill: str | None = None,
        reviewer_execution_id: str | None = None,
    ) -> st.Task:
        self._assert_task_not_held(task_id, action="record a review for")
        task = self.store.tasks.get(task_id)
        author = st.authoritative_author(task, artifact_author_skill)
        self.authority.assert_independent_review(
            author, reviewer_skill, artifact_sha, reviewed_sha
        )
        self._assert_artifact_is_live_head(artifact_sha, "review")
        if not evidence:
            raise StateError("review evidence is required")
        self._require_independent_delegated_execution(
            reviewer_skill, reviewer_execution_id, "reviewer", task_id=task_id, evidence=evidence
        )
        self._assert_reviewer_is_not_implementer(task_id, reviewer_execution_id, author)
        self._assert_assurance_roles_are_distinct(task_id, reviewer_execution_id, "review")
        record = {
            "artifact_sha": artifact_sha,
            "reviewed_sha": reviewed_sha,
            "reviewer_skill": reviewer_skill,
            "artifact_author_skill": author,
            "verdict": verdict.upper(),
            "evidence": list(evidence),
            "execution_id": self.execution_id,
            "reviewer_execution_id": reviewer_execution_id,
            "independence_basis": INDEPENDENCE_BASIS,
            "attestation": INDEPENDENCE_ATTESTATION,
            "process_independence_verified": False,
            "working_tree_dirty": self._working_tree_dirty(),
            "recorded_at": self.clock.now().astimezone(timezone.utc).isoformat(),
        }
        self.store.tasks.append_review(task_id, record)
        self._heartbeat()
        self._emit(
            "REVIEW_RECORDED",
            task_id=task_id,
            kind="review",
            artifact_sha=artifact_sha,
            reviewer_skill=reviewer_skill,
            verdict=verdict.upper(),
        )
        if verdict.upper() in st.REVIEW_PASS_VERDICTS:
            return self.store.tasks.transition(
                task_id,
                st.AWAITING_VERIFICATION,
                execution_id=self.execution_id,
                artifact_sha=artifact_sha,
                evidence=evidence,
                next_action="APOLLO verification",
            )
        return self.store.tasks.transition(
            task_id,
            st.IN_PROGRESS,
            execution_id=self.execution_id,
            evidence=evidence,
            next_action=f"address review findings: {verdict}",
        )

    def record_verification(
        self,
        task_id: str,
        *,
        artifact_sha: str,
        verified_sha: str,
        verifier_skill: str,
        verdict: str,
        evidence: list[str],
        completed_criteria: list[str] | None = None,
        verifier_execution_id: str | None = None,
    ) -> st.Task:
        if verifier_skill != "apollo-verification":
            raise StateError("independent verification must be performed by APOLLO")
        self._assert_task_not_held(task_id, action="record a verification for")
        if artifact_sha != verified_sha:
            raise StateError("verified SHA does not match the artifact SHA")
        self._assert_artifact_is_live_head(artifact_sha, "verification")
        if not evidence:
            raise StateError("verification evidence is required")
        task = self.store.tasks.get(task_id)
        author = st.authoritative_author(task)
        if author in st.REVIEW_ONLY_SKILLS:
            raise StateError(
                f"cannot verify {task_id}; {author} is a read-only reviewer and "
                "cannot own completable implementation work"
            )
        if verifier_skill == author:
            raise StateError(
                f"{verifier_skill} cannot verify its own artifact for {task_id}; "
                "the verifier must be independent of the artifact author"
            )
        if task.status != st.AWAITING_VERIFICATION:
            raise StateError(
                f"cannot verify {task_id} from {task.status}; an independent review "
                "bound to the same SHA must be recorded first"
            )
        review = st.latest_review_at(task, artifact_sha)
        if review is None:
            raise StateError(
                f"cannot verify {task_id}; no passing independent review bound to "
                f"{artifact_sha} is recorded (status alone is not review evidence)"
            )
        review_verdict = str(review.get("verdict", "")).upper()
        if review_verdict not in st.REVIEW_PASS_VERDICTS:
            raise StateError(
                f"cannot verify {task_id}; the most recent review bound to "
                f"{artifact_sha} returns {review_verdict}, which does not pass"
            )
        if task.artifact_sha != artifact_sha:
            raise StateError(
                "verification must bind to the same SHA the review approved "
                f"(reviewed {task.artifact_sha}, verifying {artifact_sha})"
            )
        self._require_independent_delegated_execution(
            verifier_skill, verifier_execution_id, "verifier", task_id=task_id, evidence=evidence
        )
        self._assert_reviewer_is_not_implementer(task_id, verifier_execution_id, author)
        self._assert_assurance_roles_are_distinct(
            task_id, verifier_execution_id, "verification"
        )
        record = {
            "artifact_sha": artifact_sha,
            "verified_sha": verified_sha,
            "verifier_skill": verifier_skill,
            "verdict": verdict.upper(),
            "evidence": list(evidence),
            "completed_criteria": list(completed_criteria or []),
            "execution_id": self.execution_id,
            "verifier_execution_id": verifier_execution_id,
            "independence_basis": INDEPENDENCE_BASIS,
            "attestation": INDEPENDENCE_ATTESTATION,
            "process_independence_verified": False,
            "working_tree_dirty": self._working_tree_dirty(),
            "recorded_at": self.clock.now().astimezone(timezone.utc).isoformat(),
        }
        self.store.tasks.append_verification(task_id, record)
        self._heartbeat()
        self._emit(
            "VERIFICATION_RECORDED",
            task_id=task_id,
            kind="verification",
            artifact_sha=artifact_sha,
            verifier_skill=verifier_skill,
            verdict=verdict.upper(),
        )
        if verdict.upper() not in st.VERIFY_PASS_VERDICTS:
            return self.store.tasks.transition(
                task_id,
                st.IN_PROGRESS,
                execution_id=self.execution_id,
                evidence=evidence,
                next_action=f"address verification findings: {verdict}",
            )
        return self.store.tasks.transition(
            task_id,
            st.AWAITING_VERIFICATION,
            execution_id=self.execution_id,
            artifact_sha=artifact_sha,
            evidence=evidence,
            completed_criteria=completed_criteria,
            next_action="record completion with evidence",
        )

    def complete_task(
        self,
        task_id: str,
        *,
        artifact_sha: str,
        evidence: list[str],
    ) -> st.Task:
        task = self.store.tasks.get(task_id)
        if st.authoritative_author(task) in st.REVIEW_ONLY_SKILLS:
            raise StateError(
                f"cannot complete {task_id}; {st.authoritative_author(task)} is a "
                "read-only reviewer and cannot own completable implementation work"
            )
        if not artifact_sha:
            raise StateError("completion requires an exact artifact SHA")
        if not evidence:
            raise StateError("completion requires evidence")
        self._assert_artifact_is_live_head(artifact_sha, "completion")
        if task.status != st.AWAITING_VERIFICATION:
            raise StateError(
                f"cannot complete {task_id} from {task.status}; independent review and "
                "verification must be recorded first"
            )
        remaining = task.remaining_criteria()
        if remaining:
            raise StateError(
                f"cannot complete {task_id}; acceptance criteria unmet: {remaining}"
            )
        review = st.latest_review_at(task, artifact_sha)
        verification = st.latest_verification_at(task, artifact_sha)
        if review is None:
            raise StateError(
                f"cannot complete {task_id}; no passing review is recorded for {artifact_sha}"
            )
        if verification is None:
            raise StateError(
                f"cannot complete {task_id}; no passing APOLLO verification is recorded "
                f"for {artifact_sha}"
            )
        review_verdict = str(review.get("verdict", "")).upper()
        verification_verdict = str(verification.get("verdict", "")).upper()
        if review_verdict not in st.REVIEW_PASS_VERDICTS:
            raise StateError(
                f"cannot complete {task_id}; the most recent review bound to "
                f"{artifact_sha} returns {review_verdict}, which does not pass"
            )
        if verification_verdict not in st.VERIFY_PASS_VERDICTS:
            raise StateError(
                f"cannot complete {task_id}; the most recent verification bound to "
                f"{artifact_sha} returns {verification_verdict}, which does not pass"
            )
        blocking = self.adjudication.blocking_decision(task_id)
        if blocking is not None:
            raise StateError(
                f"cannot complete {task_id}; ZEUS adjudication "
                f"{blocking.decision_id} returns {blocking.disposition}"
            )
        pending = self.adjudication.pending_decision(task_id)
        if pending is not None:
            raise StateError(
                f"cannot complete {task_id}; ZEUS adjudication "
                f"{pending.decision_id} is still PENDING"
            )
        updated = self.store.tasks.apply_completion(
            task_id,
            execution_id=self.execution_id,
            artifact_sha=artifact_sha,
            evidence=evidence,
            completion_evidence={"review": review, "verification": verification},
        )
        for delegation in self.store.delegations.for_execution(self.execution_id or ""):
            if delegation.task_id == task_id and delegation.result_status == st.RESULT_SUCCEEDED:
                self.store.delegations.mark_incorporated(task_id, self.execution_id or "")
        self._heartbeat()
        self._emit(
            "TASK_COMPLETED",
            task_id=task_id,
            kind="task",
            artifact_sha=artifact_sha,
            status=updated.status,
        )
        return updated

    # -- checkpoint / finish ----------------------------------------------
    def _write_checkpoint(
        self,
        current: st.CurrentState,
        *,
        reason: str,
        next_reason: str,
        evidence: str = "-",
    ):
        tasks = self.store.tasks.load()
        delegations = self.store.delegations.for_execution(current.execution_id)
        repo_state = self.repo.capture().to_dict()
        resources = self.resources.check(self.config.repo_root).to_dict()
        next_task = self.store.tasks.select_next(
            self.clock.now(), held_task_ids=self.adjudication.held_task_ids()
        )
        markdown = render_checkpoint(
            current=current,
            tasks=tasks,
            delegations=delegations,
            repo=repo_state,
            resources=resources,
            reason=reason,
            next_task=next_task,
            next_reason=next_reason,
            evidence=evidence,
        )
        self._emit(
            "CHECKPOINT_WRITTEN",
            kind="checkpoint",
            reason=reason,
            next_task=next_task.task_id if next_task else None,
        )
        return write_checkpoint(
            self.config, current.execution_id, markdown, self.clock.now()
        )

    def finish(self, **kwargs) -> dict:
        result: dict | None = None
        try:
            result = self._finish_body(**kwargs)
        finally:
            release = self._release_lock_safely()
            if result is not None:
                result["released"] = release.get("released", False)
                result["release"] = release
        return result

    def _release_lock_safely(self) -> dict:
        if self.execution_id is None:
            # Nothing was begun, so there is no lease this UoW may release.
            self._finished = True
            return {
                "released": False,
                "status": "NO_EXECUTION_ID",
                "reason": "finish ran without an execution identity",
            }
        try:
            release = self.lock.release_owned(self.execution_id)
        except Exception as exc:  # cleanup must not mask the finish result
            release = {"released": False, "status": "ERROR", "reason": repr(exc)}
        self._finished = True
        return release

    def _finish_body(
        self,
        *,
        reason: str = "UoW complete",
        end_sha: str | None = None,
        branch: str | None = None,
        next_action: str | None = None,
        evidence: Iterable[str] | str | None = None,
        themis: str = "not run this UoW",
        apollo: str = "not run this UoW",
        hermes: str = "not run this UoW",
        authority_exceptions: str = "none",
        resource_warnings: str = "none",
    ) -> dict:
        current = self.current()
        # A separate-process finish must adopt the durable execution identity so
        # events and the lock release are attributed to the right execution.
        if self.execution_id is None:
            self.execution_id = current.execution_id
            self.store.execution_id = current.execution_id
        if current.status == FINISHED or self._finished:
            return {
                "status": FINISHED,
                "execution_id": current.execution_id,
                "already_finished": True,
                "checkpoint": current.last_checkpoint,
            }

        now = self.clock.now().astimezone(timezone.utc)
        evidence_items = _evidence_items(evidence)
        evidence = _render_evidence(evidence_items)
        repo_state = self.repo.capture()
        current.phase = PHASE_CHECKPOINT
        current.status = FINISHED
        current.end_sha = end_sha or repo_state.head_sha
        current.branch = branch or repo_state.branch
        if next_action:
            current.next_recommended_action = next_action

        for task_id in self.delegations.expire_overdue(current.execution_id, now):
            self.store.append_history(
                {
                    "event": "DELEGATION_TIMED_OUT",
                    "at": now.isoformat(),
                    "execution_id": current.execution_id,
                    "task_id": task_id,
                }
            )
            self._emit(
                "DELEGATION_FAILED",
                task_id=task_id,
                kind="delegation",
                reason="delegation deadline passed before a result was collected",
            )

        for stale in self.delegations.expire_stale(
            now, exclude_parent=current.execution_id
        ):
            self.store.append_history(
                {
                    "event": "DELEGATION_TIMED_OUT",
                    "at": now.isoformat(),
                    "execution_id": stale.parent_execution_id,
                    "task_id": stale.task_id,
                }
            )
            self._emit(
                "DELEGATION_FAILED",
                task_id=stale.task_id,
                kind="delegation",
                parent_execution_id=stale.parent_execution_id,
                reason="stale pending delegation expired at finish",
            )

        if current.current_task_id:
            try:
                task = self.store.tasks.get(current.current_task_id)
            except StateError:
                task = None
            if task and task.status in (st.IN_PROGRESS, st.DELEGATED):
                task = self.store.tasks.transition(
                    task.task_id,
                    st.PARTIALLY_COMPLETE,
                    execution_id=current.execution_id,
                    next_action=task.next_action
                    or "resume from the last verified checkpoint state",
                )
            if task:
                current.task_status = task.status
                if task.next_action:
                    current.next_recommended_action = task.next_action

        current.active_delegations = [
            d.to_dict() for d in self.store.delegations.active()
        ]
        tasks = self.store.tasks.load()
        next_task = self.store.tasks.select_next(
            now, held_task_ids=self.adjudication.held_task_ids()
        )
        next_reason = self._selection_reason(next_task)
        current.next_recommended_action = (
            current.next_recommended_action
            or (next_task.next_action if next_task and next_task.next_action else None)
            or (f"continue {next_task.task_id}" if next_task else "no eligible work")
        )

        checkpoint = self._write_checkpoint(
            current, reason=reason, next_reason=next_reason, evidence=evidence
        )
        current.last_checkpoint = str(checkpoint)
        current.updated_at = now.isoformat()
        self.store.save_current(current)

        report_text = render_report(
            current=current,
            tasks=tasks,
            delegations=self.store.delegations.for_execution(current.execution_id),
            checkpoint_path=str(checkpoint),
            next_task=next_task,
            next_reason=next_reason,
            themis=themis,
            apollo=apollo,
            hermes=hermes,
            evidence=evidence,
            authority_exceptions=authority_exceptions,
            resource_warnings=resource_warnings,
        )
        report_path = write_report(
            self.config, current.execution_id, report_text, now
        )
        self.store.append_history(
            {
                "event": "UOW_FINISHED",
                "at": now.isoformat(),
                "execution_id": current.execution_id,
                "reason": reason,
                "branch": current.branch,
                "start_sha": current.start_sha,
                "end_sha": current.end_sha,
                "task_status": current.task_status,
                "checkpoint": str(checkpoint),
                "report": str(report_path),
                "evidence": evidence_items,
                "next_task": next_task.task_id if next_task else None,
            }
        )
        return {
            "status": FINISHED,
            "execution_id": current.execution_id,
            "checkpoint": str(checkpoint),
            "report": str(report_path),
            "report_text": report_text,
            "next_task": next_task.task_id if next_task else None,
            "next_reason": next_reason,
            "state": current.to_dict(),
        }

    def _selection_reason(self, task: st.Task | None) -> str:
        if task is None:
            return "no eligible task remains"
        if task.status == st.PARTIALLY_COMPLETE:
            return "resume interrupted work before starting new work"
        if task.status == st.IN_PROGRESS:
            return "continue previously approved work"
        if task.status in (st.AWAITING_REVIEW, st.AWAITING_VERIFICATION, st.DELEGATED):
            return "complete evaluation and verification of delegated work"
        if task.priority == 1:
            return "resolve a blocker preventing higher-priority work"
        if task.assigned_skill == "prometheus-research":
            return "implementation is blocked; prepare a research or decision brief"
        return "newly discovered eligible work"

    # -- ZEUS adjudication -------------------------------------------------
    def request_adjudication(self, **kwargs) -> dict:
        """Record a bounded technical decision request for ZEUS."""
        kwargs.setdefault("requester_execution_id", self.execution_id)
        return self.adjudication.request(**kwargs).to_dict()

    def record_adjudication(self, decision_id: str, **kwargs) -> dict:
        """Record ZEUS's disposition; it never grants integration authority."""
        return self.adjudication.decide(decision_id, **kwargs).to_dict()

    def escalate_to_owner(self, decision_id: str, **kwargs) -> dict:
        return self.adjudication.escalate_owner(decision_id, **kwargs).to_dict()

    def adjudication_blocking_decision(self, task_id: str):
        return self.adjudication.blocking_decision(task_id)

    def adjudication_summary(self) -> dict:
        summary = self.adjudication.summary()
        summary.pop("records", None)
        return summary

    def status(self) -> dict:
        current = self.store.load_current()
        return {
            "current": current.to_dict() if current else None,
            "remaining_seconds": (
                self.remaining_seconds() if current and current.status == "RUNNING" else None
            ),
            "checkpoint_window_open": (
                self.checkpoint_window_open()
                if current and current.status == "RUNNING"
                else None
            ),
            "tasks": [t.to_dict() for t in self.store.tasks.load().values()],
            "delegations": [d.to_dict() for d in self.store.delegations.load()],
            "adjudication": self.adjudication.summary(),
        }
