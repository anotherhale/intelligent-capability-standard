"""Delegation contracts, worker limits and result reconciliation.

A delegation is a bounded task with an explicit contract. The contract is
validated before dispatch, and the result is persisted even when the child
fails, so completed work is never lost because another worker failed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from . import state as st
from .errors import DeadlineExceeded, DelegationError

REQUIRED_FIELDS = (
    "task_id",
    "skill",
    "objective",
    "scope",
    "inputs",
    "dependencies",
    "deliverables",
    "acceptance_criteria",
    "deadline",
    "required_evidence",
    "reporting_format",
)

# Fields that must be declared but may legitimately be empty ("no dependencies").
MAY_BE_EMPTY = {"dependencies", "inputs"}

# Skills that produce assurance evidence about an artifact that already exists.
# Delegating one is not implementation work: it must attach the delegation row
# without moving the task back to DELEGATED or relabelling its frozen author,
# which would otherwise trip the author-relabel guard or an illegal transition
# for a task already awaiting review (ATH-AC-48).
ASSURANCE_SKILLS = frozenset({"themis-independent-pr-review", "apollo-verification"})


def _parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(
        timezone.utc
    )


def _parse_iso_opt(value: str) -> datetime | None:
    """Parse a persisted deadline, returning None when it is empty or malformed.

    Legacy delegation rows normalize a missing deadline to ``""``. A stale row
    must be expireable at finish time, not abort checkpointing.
    """
    try:
        return _parse_iso(value)
    except (TypeError, ValueError):
        return None


@dataclass
class DelegationContract:
    task_id: str
    skill: str
    objective: str
    scope: list[str]
    inputs: list[str]
    dependencies: list[str]
    deliverables: list[str]
    acceptance_criteria: list[str]
    deadline: str
    required_evidence: list[str]
    reporting_format: str = "markdown"
    paths: list[str] = field(default_factory=list)
    artifact_sha: str | None = None

    def missing(self) -> list[str]:
        problems = []
        for name in REQUIRED_FIELDS:
            value = getattr(self, name)
            if value is None:
                problems.append(name)
            elif name not in MAY_BE_EMPTY and isinstance(value, (str, list)) and len(value) == 0:
                problems.append(name)
        return problems

    def validate(self, parent_deadline: str, roster: set[str]) -> None:
        problems = self.missing()
        if problems:
            raise DelegationError(
                "delegation contract is missing: " + ", ".join(problems)
            )
        if self.artifact_sha is not None:
            # A delegation that names the artifact it is about must name a real
            # commit. Checking here stops a malformed SHA from reaching a
            # reviewer in the brief, where it cannot be caught (ATH-AC-94).
            st.validate_artifact_sha(self.artifact_sha)
        if self.skill not in roster:
            raise DelegationError(
                f"unknown skill {self.skill!r}; roster is {sorted(roster)}"
            )
        if _parse_iso(self.deadline) > _parse_iso(parent_deadline):
            raise DelegationError(
                "delegation deadline must not exceed the parent UoW deadline"
            )


class DelegationService:
    def __init__(self, config, store, clock):
        self.config = config
        self.store = store
        self.clock = clock

    def _active(self, parent_execution_id: str) -> list[st.Delegation]:
        return [
            d
            for d in self.store.delegations.for_execution(parent_execution_id)
            if d.result_status == st.RESULT_PENDING
        ]

    def delegate(
        self,
        contract: DelegationContract,
        parent_execution_id: str,
        parent_deadline: str,
        roster: set[str],
        child_execution_id: str | None = None,
    ) -> st.Delegation:
        contract.validate(parent_deadline, roster)
        now = self.clock.now()
        if _parse_iso(contract.deadline) <= now.astimezone(timezone.utc):
            raise DeadlineExceeded("delegation deadline has already passed")
        # A repeated dispatch of the same bounded work must return the row that
        # already owns the result slot, even at worker capacity, so a retry never
        # raises or creates an unrecordable duplicate.
        existing = self.store.delegations.find(
            contract.task_id, parent_execution_id, contract.skill, child_execution_id
        )
        if existing is not None:
            return existing
        if len(self._active(parent_execution_id)) >= self.config.max_concurrent_workers:
            raise DelegationError(
                f"worker limit {self.config.max_concurrent_workers} reached for "
                f"{parent_execution_id}"
            )
        delegation = st.Delegation(
            parent_execution_id=parent_execution_id,
            task_id=contract.task_id,
            skill=contract.skill,
            delegated_at=now.astimezone(timezone.utc).isoformat(),
            deadline=contract.deadline,
            objective=contract.objective,
            child_execution_id=child_execution_id,
            artifact_sha=contract.artifact_sha,
        )
        task = self.store.tasks.get(contract.task_id)
        if contract.skill in ASSURANCE_SKILLS:
            # Review and verification attach to an artifact an implementation
            # task already produced. They neither own nor relabel that work, so
            # the task keeps its status and its frozen author. A task that has
            # not started has nothing to assure, so attaching there would create
            # an assurance row with no artifact to bind to (ATH-AC-49).
            if task.status in (st.DISCOVERED, st.READY):
                raise DelegationError(
                    f"{contract.skill} is an assurance skill; task {contract.task_id} "
                    "has not started, so there is no artifact to review or verify"
                )
        elif task.status not in st.TERMINAL_STATUSES:
            self.store.tasks.transition(
                contract.task_id,
                st.DELEGATED,
                execution_id=parent_execution_id,
                assigned_skill=contract.skill,
                next_action=f"await result from {contract.skill}",
            )
        # Record the delegation only after the task has accepted DELEGATED, so a
        # refused transition cannot leave an orphan PENDING row behind.
        self.store.delegations.add(delegation)
        return delegation

    def record_result(
        self,
        task_id: str,
        parent_execution_id: str,
        result_status: str,
        *,
        deliverable_refs: list[str] | None = None,
        evidence: list[str] | None = None,
        child_execution_id: str | None = None,
        notes: str | None = None,
        artifact_sha: str | None = None,
    ) -> st.Delegation:
        if artifact_sha is not None:
            st.validate_artifact_sha(artifact_sha)
        if result_status == st.RESULT_SUCCEEDED and not evidence:
            rows = [
                d
                for d in self.store.delegations.load()
                if d.task_id == task_id
                and d.parent_execution_id == parent_execution_id
            ]
            if child_execution_id:
                rows = [
                    d for d in rows if d.child_execution_id == child_execution_id
                ] or [d for d in rows if d.child_execution_id is None]
            else:
                pending = [d for d in rows if d.result_status == st.RESULT_PENDING]
                if pending:
                    rows = pending
            if any(d.skill in ASSURANCE_SKILLS for d in rows):
                # A review or verification that records no evidence cannot be
                # checked against what the child returned, so the verdict would
                # be unbound. Require the assurance skill to report evidence
                # (ATH-AC-49).
                raise DelegationError(
                    "an assurance delegation must record the evidence its child "
                    "returned; a SUCCEEDED result with no evidence is unbound"
                )
        delegation = self.store.delegations.record_result(
            task_id,
            parent_execution_id,
            result_status,
            deliverable_refs=deliverable_refs,
            evidence=evidence,
            child_execution_id=child_execution_id,
            notes=notes,
            artifact_sha=artifact_sha,
        )
        task = self.store.tasks.get(task_id)
        if task.status in st.TERMINAL_STATUSES:
            return delegation
        # A task already past review is settled; a late sibling cannot regress it.
        if task.status in (st.AWAITING_VERIFICATION, st.COMPLETE):
            return delegation
        siblings = [
            row
            for row in self.store.delegations.load()
            if row.task_id == task_id and row.parent_execution_id == parent_execution_id
        ]
        statuses = [row.result_status for row in siblings]
        # Aggregate every child result: a later sibling must never clobber the
        # status a sibling's outcome earned.
        if st.RESULT_SUCCEEDED in statuses:
            new_status = st.AWAITING_REVIEW
        elif st.RESULT_PENDING in statuses:
            new_status = None
        elif statuses and all(status == st.RESULT_FAILED for status in statuses):
            new_status = st.BLOCKED
        elif statuses:
            new_status = st.PARTIALLY_COMPLETE
        else:
            new_status = None
        if new_status is None or new_status == task.status:
            return delegation
        blocker = None
        if new_status == st.BLOCKED:
            blocker = {
                "reason": notes or f"{delegation.skill} reported failure",
                "since": self.clock.now().astimezone(timezone.utc).isoformat(),
                "attempts": task.attempts,
            }
        path = [new_status]
        if task.status == st.BLOCKED and new_status != st.PARTIALLY_COMPLETE:
            path.insert(0, st.PARTIALLY_COMPLETE)
        for status in path:
            task = self.store.tasks.transition(
                task_id,
                status,
                execution_id=parent_execution_id,
                artifact_sha=artifact_sha,
                evidence=evidence,
                blocker=blocker if status == st.BLOCKED else None,
                next_action=notes if status == new_status else None,
            )
        return delegation

    def reconcile(self, parent_execution_id: str) -> dict:
        delegations = self.store.delegations.for_execution(parent_execution_id)
        return {
            "total": len(delegations),
            "pending": sum(d.result_status == st.RESULT_PENDING for d in delegations),
            "succeeded": sum(d.result_status == st.RESULT_SUCCEEDED for d in delegations),
            "failed": sum(d.result_status == st.RESULT_FAILED for d in delegations),
            "partial": sum(d.result_status == st.RESULT_PARTIAL for d in delegations),
            "cancelled": sum(d.result_status == st.RESULT_CANCELLED for d in delegations),
            "timed_out": sum(d.result_status == st.RESULT_TIMED_OUT for d in delegations),
            "incorporated": sum(d.incorporated for d in delegations),
            "items": [d.to_dict() for d in delegations],
        }

    def expire_overdue(self, parent_execution_id: str, now: datetime) -> list[str]:
        """Mark pending delegations whose deadline passed as TIMED_OUT.

        The result is recorded rather than discarded, and the task is kept as
        PARTIALLY_COMPLETE so the next invocation can resume it.
        """
        expired = []
        for delegation in self._active(parent_execution_id):
            deadline = _parse_iso_opt(delegation.deadline)
            if deadline is None or deadline <= now.astimezone(timezone.utc):
                self.record_result(
                    delegation.task_id,
                    parent_execution_id,
                    st.RESULT_TIMED_OUT,
                    child_execution_id=delegation.child_execution_id,
                    notes="delegation deadline passed before a result was collected",
                )
                expired.append(delegation.task_id)
        return expired

    def expire_stale(
        self, now: datetime, exclude_parent: str | None = None
    ) -> list[st.Delegation]:
        """Expire overdue pending rows left by other executions.

        Rows owned by the finishing execution are handled by ``expire_overdue``
        so its task can move to PARTIALLY_COMPLETE. Rows from an earlier
        execution whose deadline has passed are expired at the ledger level only,
        so a newer execution's task status is never regressed.
        """
        expired: list[st.Delegation] = []
        for delegation in self.store.delegations.load():
            if delegation.result_status != st.RESULT_PENDING:
                continue
            if (
                exclude_parent is not None
                and delegation.parent_execution_id == exclude_parent
            ):
                continue
            deadline = _parse_iso_opt(delegation.deadline)
            if deadline is None or deadline <= now.astimezone(timezone.utc):
                marked = self.store.delegations.mark_timed_out(delegation)
                if marked is not None:
                    expired.append(marked)
        return expired
