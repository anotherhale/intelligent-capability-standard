"""Durable orchestration state: CURRENT, task ledger, delegation ledger, history.

The state files are the authoritative resume point. A checkpoint is a rendered
hint; the JSON ledgers are what the next invocation recovers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .errors import StateError
from .store import advisory_lock, append_jsonl, atomic_write_json, read_json, read_jsonl

# -- task status -----------------------------------------------------------
DISCOVERED = "DISCOVERED"
READY = "READY"
IN_PROGRESS = "IN_PROGRESS"
DELEGATED = "DELEGATED"
PARTIALLY_COMPLETE = "PARTIALLY_COMPLETE"
BLOCKED = "BLOCKED"
AWAITING_REVIEW = "AWAITING_REVIEW"
AWAITING_VERIFICATION = "AWAITING_VERIFICATION"
COMPLETE = "COMPLETE"
CANCELLED = "CANCELLED"

TASK_STATUSES = (
    DISCOVERED,
    READY,
    IN_PROGRESS,
    DELEGATED,
    PARTIALLY_COMPLETE,
    BLOCKED,
    AWAITING_REVIEW,
    AWAITING_VERIFICATION,
    COMPLETE,
    CANCELLED,
)

TERMINAL_STATUSES = {COMPLETE, CANCELLED}
RESUMABLE_STATUSES = {
    PARTIALLY_COMPLETE,
    IN_PROGRESS,
    DELEGATED,
    AWAITING_REVIEW,
    AWAITING_VERIFICATION,
}

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    DISCOVERED: {READY, BLOCKED, CANCELLED},
    READY: {IN_PROGRESS, DELEGATED, BLOCKED, CANCELLED},
    IN_PROGRESS: {
        DELEGATED,
        PARTIALLY_COMPLETE,
        BLOCKED,
        AWAITING_REVIEW,
        AWAITING_VERIFICATION,
        COMPLETE,
        CANCELLED,
    },
    DELEGATED: {
        IN_PROGRESS,
        PARTIALLY_COMPLETE,
        BLOCKED,
        AWAITING_REVIEW,
        AWAITING_VERIFICATION,
        COMPLETE,
        CANCELLED,
    },
    PARTIALLY_COMPLETE: {
        IN_PROGRESS,
        DELEGATED,
        BLOCKED,
        AWAITING_REVIEW,
        AWAITING_VERIFICATION,
        COMPLETE,
        CANCELLED,
    },
    BLOCKED: {READY, IN_PROGRESS, PARTIALLY_COMPLETE, CANCELLED},
    AWAITING_REVIEW: {
        IN_PROGRESS,
        AWAITING_VERIFICATION,
        PARTIALLY_COMPLETE,
        BLOCKED,
        COMPLETE,
        CANCELLED,
    },
    AWAITING_VERIFICATION: {
        IN_PROGRESS,
        COMPLETE,
        PARTIALLY_COMPLETE,
        BLOCKED,
        CANCELLED,
    },
    COMPLETE: set(),
    CANCELLED: set(),
}

# Delegation result statuses
RESULT_PENDING = "PENDING"
RESULT_SUCCEEDED = "SUCCEEDED"
RESULT_FAILED = "FAILED"
RESULT_PARTIAL = "PARTIAL"
RESULT_CANCELLED = "CANCELLED"
RESULT_TIMED_OUT = "TIMED_OUT"
RESULT_STATUSES = (
    RESULT_PENDING,
    RESULT_SUCCEEDED,
    RESULT_FAILED,
    RESULT_PARTIAL,
    RESULT_CANCELLED,
    RESULT_TIMED_OUT,
)


def _utc_iso(value: datetime | str | None = None) -> str:
    if isinstance(value, str):
        return value
    return (value or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat()


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(
        timezone.utc
    )


@dataclass
class Task:
    task_id: str
    description: str
    origin: str = ""
    objective_alignment: str = ""
    priority: int = 3
    dependencies: list[str] = field(default_factory=list)
    assigned_skill: str = "athena-coordination"
    status: str = DISCOVERED
    acceptance_criteria: list[str] = field(default_factory=list)
    completed_criteria: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)
    artifact_sha: str | None = None
    blocker: dict[str, Any] | None = None
    next_action: str | None = None
    last_execution_id: str | None = None
    attempts: int = 0
    created_at: str = field(default_factory=lambda: _utc_iso())
    updated_at: str = field(default_factory=lambda: _utc_iso())

    def __post_init__(self) -> None:
        if self.status not in TASK_STATUSES:
            raise StateError(f"unknown task status: {self.status}")
        if not (1 <= self.priority <= 5):
            raise StateError("priority must be between 1 (highest) and 5")
        # Older or hand-edited ledgers may store a blocker as a bare string.
        # Normalize on load so every consumer can treat blocker as a mapping.
        if self.blocker is not None and not isinstance(self.blocker, dict):
            self.blocker = {"reason": str(self.blocker)}

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "description": self.description,
            "origin": self.origin,
            "objective_alignment": self.objective_alignment,
            "priority": self.priority,
            "dependencies": list(self.dependencies),
            "assigned_skill": self.assigned_skill,
            "status": self.status,
            "acceptance_criteria": list(self.acceptance_criteria),
            "completed_criteria": list(self.completed_criteria),
            "evidence": list(self.evidence),
            "artifact_sha": self.artifact_sha,
            "blocker": self.blocker,
            "next_action": self.next_action,
            "last_execution_id": self.last_execution_id,
            "attempts": self.attempts,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in data.items() if k in known})

    def remaining_criteria(self) -> list[str]:
        return [c for c in self.acceptance_criteria if c not in self.completed_criteria]

    def is_eligible(self, tasks: dict[str, "Task"]) -> bool:
        if self.status in TERMINAL_STATUSES:
            return False
        if self.status == BLOCKED:
            return False
        return all(
            dep in tasks and tasks[dep].status == COMPLETE for dep in self.dependencies
        )


@dataclass
class Delegation:
    parent_execution_id: str
    task_id: str
    skill: str
    delegated_at: str
    deadline: str
    objective: str = ""
    child_execution_id: str | None = None
    result_status: str = RESULT_PENDING
    deliverable_refs: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)
    incorporated: bool = False
    notes: str | None = None

    def __post_init__(self) -> None:
        if self.result_status not in RESULT_STATUSES:
            raise StateError(f"unknown delegation result status: {self.result_status}")

    def to_dict(self) -> dict[str, Any]:
        return {
            "parent_execution_id": self.parent_execution_id,
            "task_id": self.task_id,
            "skill": self.skill,
            "delegated_at": self.delegated_at,
            "deadline": self.deadline,
            "objective": self.objective,
            "child_execution_id": self.child_execution_id,
            "result_status": self.result_status,
            "deliverable_refs": list(self.deliverable_refs),
            "evidence": list(self.evidence),
            "incorporated": self.incorporated,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Delegation":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in data.items() if k in known})


class TaskLedger:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = self.path.with_suffix(self.path.suffix + ".lock")

    def load(self) -> dict[str, Task]:
        try:
            with advisory_lock(self._lock):
                data = read_json(self.path, default={"tasks": []}) or {"tasks": []}
        except StateError:
            stamp = _utc_iso().replace(":", "").replace("-", "").replace(".", "")
            self.path.replace(self.path.with_name(f"{self.path.name}.corrupt-{stamp}"))
            data = {"tasks": []}
        tasks: dict[str, Task] = {}
        for item in data.get("tasks", []):
            task = Task.from_dict(item)
            tasks[task.task_id] = task
        return tasks

    def save(self, tasks: dict[str, Task]) -> None:
        with advisory_lock(self._lock):
            atomic_write_json(
                self.path,
                {
                    "schema": "athena.task-ledger.v1",
                    "updated_at": _utc_iso(),
                    "tasks": [t.to_dict() for t in sorted(tasks.values(), key=lambda t: t.task_id)],
                },
            )

    def upsert(self, task: Task) -> Task:
        tasks = self.load()
        existing = tasks.get(task.task_id)
        if existing:
            task.created_at = existing.created_at
            if existing.status in TERMINAL_STATUSES and task.status != existing.status:
                raise StateError(
                    f"task {task.task_id} is {existing.status} and cannot be reopened"
                )
        task.updated_at = _utc_iso()
        tasks[task.task_id] = task
        self.save(tasks)
        return task

    def get(self, task_id: str) -> Task:
        tasks = self.load()
        if task_id not in tasks:
            raise StateError(f"unknown task: {task_id}")
        return tasks[task_id]

    def transition(
        self,
        task_id: str,
        new_status: str,
        *,
        execution_id: str | None = None,
        artifact_sha: str | None = None,
        evidence: Iterable[str] | None = None,
        blocker: dict[str, Any] | None = None,
        next_action: str | None = None,
        completed_criteria: Iterable[str] | None = None,
        assigned_skill: str | None = None,
        completion_gate: bool = False,
    ) -> Task:
        if new_status not in TASK_STATUSES:
            raise StateError(f"unknown task status: {new_status}")
        if new_status == COMPLETE and not completion_gate:
            raise StateError(
                "COMPLETE must be recorded through UnitOfWork.complete_task, which "
                "requires an independent review and verification bound to the artifact SHA"
            )
        tasks = self.load()
        if task_id not in tasks:
            raise StateError(f"unknown task: {task_id}")
        task = tasks[task_id]
        if new_status != task.status and new_status not in ALLOWED_TRANSITIONS[task.status]:
            raise StateError(
                f"illegal transition for {task_id}: {task.status} -> {new_status}"
            )
        task.status = new_status
        task.updated_at = _utc_iso()
        if execution_id:
            task.last_execution_id = execution_id
        if artifact_sha:
            task.artifact_sha = artifact_sha
        if evidence:
            for item in evidence:
                if item not in task.evidence:
                    task.evidence.append(item)
        if completed_criteria:
            for item in completed_criteria:
                if item not in task.completed_criteria:
                    task.completed_criteria.append(item)
        if assigned_skill:
            task.assigned_skill = assigned_skill
        if new_status == BLOCKED:
            task.blocker = blocker or task.blocker or {"reason": "unspecified"}
        elif new_status != BLOCKED:
            task.blocker = None
        if next_action is not None:
            task.next_action = next_action
        if new_status in (IN_PROGRESS, DELEGATED):
            task.attempts += 1
        tasks[task_id] = task
        self.save(tasks)
        return task

    def reconsider_blocked(self, now: datetime) -> list[str]:
        """Move BLOCKED tasks back to READY when their retry condition is met.

        A blocked task is retried only with new evidence or changed conditions:
        either ``retry_after`` has passed, or a dependency completed after the
        task was blocked, or the blocker was explicitly cleared.
        """
        tasks = self.load()
        revived: list[str] = []
        changed = False
        for task in tasks.values():
            if task.status != BLOCKED or not task.blocker:
                continue
            blocker = task.blocker if isinstance(task.blocker, dict) else {
                "reason": str(task.blocker)
            }
            eligible = bool(blocker.get("cleared"))
            retry_after = blocker.get("retry_after")
            if retry_after:
                try:
                    if now >= datetime.fromisoformat(str(retry_after).replace("Z", "+00:00")):
                        eligible = True
                except ValueError:
                    pass
            since = blocker.get("since")
            for dep in task.dependencies:
                dep_task = tasks.get(dep)
                if dep_task and dep_task.status == COMPLETE:
                    if not since or dep_task.updated_at >= str(since):
                        eligible = True
            if eligible:
                task.status = READY
                task.blocker = None
                task.updated_at = _utc_iso()
                changed = True
                revived.append(task.task_id)
        if changed:
            self.save(tasks)
        return revived

    def select_next(self, now: datetime) -> Task | None:
        """Choose the highest-priority eligible task.

        Order: resume interrupted work, then resolve blockers, then continue
        approved work, then newly discovered work, then research.
        """
        self.reconsider_blocked(now)
        tasks = self.load()
        eligible = [t for t in tasks.values() if t.is_eligible(tasks)]

        def rank(task: Task) -> tuple[int, int, str]:
            if task.status == PARTIALLY_COMPLETE:
                bucket = 0
            elif task.status == IN_PROGRESS:
                bucket = 1
            elif task.status in (DELEGATED, AWAITING_REVIEW, AWAITING_VERIFICATION):
                bucket = 2
            elif task.status == READY and task.priority == 1:
                bucket = 3
            elif task.status == READY:
                bucket = 4
            elif task.assigned_skill == "prometheus-research":
                bucket = 5
            else:
                bucket = 6
            return (bucket, task.priority, task.updated_at)

        if not eligible:
            return None
        return sorted(eligible, key=rank)[0]


class DelegationLedger:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = self.path.with_suffix(self.path.suffix + ".lock")

    def load(self) -> list[Delegation]:
        with advisory_lock(self._lock):
            data = read_json(self.path, default={"delegations": []}) or {"delegations": []}
        return [Delegation.from_dict(item) for item in data.get("delegations", [])]

    def save(self, delegations: list[Delegation]) -> None:
        with advisory_lock(self._lock):
            atomic_write_json(
                self.path,
                {
                    "schema": "athena.delegation-ledger.v1",
                    "updated_at": _utc_iso(),
                    "delegations": [d.to_dict() for d in delegations],
                },
            )

    def add(self, delegation: Delegation) -> Delegation:
        items = self.load()
        items.append(delegation)
        self.save(items)
        return delegation

    def record_result(
        self,
        task_id: str,
        parent_execution_id: str,
        result_status: str,
        *,
        deliverable_refs: Iterable[str] | None = None,
        evidence: Iterable[str] | None = None,
        child_execution_id: str | None = None,
        notes: str | None = None,
    ) -> Delegation:
        if result_status not in RESULT_STATUSES:
            raise StateError(f"unknown delegation result status: {result_status}")
        items = self.load()
        candidates = [
            d
            for d in items
            if d.task_id == task_id and d.parent_execution_id == parent_execution_id
        ]
        if child_execution_id:
            candidates = [
                d for d in candidates if d.child_execution_id == child_execution_id
            ]
        else:
            # Without an explicit selector, target the oldest still-pending child
            # so recording one result never clobbers a sibling's completed row.
            pending = [d for d in candidates if d.result_status == RESULT_PENDING]
            candidates = pending or candidates
        if not candidates:
            raise StateError(
                f"no delegation for task {task_id} in execution {parent_execution_id}"
                + (f" with child {child_execution_id}" if child_execution_id else "")
            )
        delegation = candidates[-1]
        delegation.result_status = result_status
        if deliverable_refs:
            delegation.deliverable_refs.extend(
                ref for ref in deliverable_refs if ref not in delegation.deliverable_refs
            )
        if evidence:
            delegation.evidence.extend(
                item for item in evidence if item not in delegation.evidence
            )
        if child_execution_id:
            delegation.child_execution_id = child_execution_id
        if notes:
            delegation.notes = notes
        self.save(items)
        return delegation

    def mark_incorporated(self, task_id: str, parent_execution_id: str) -> Delegation:
        items = self.load()
        for delegation in reversed(items):
            if (
                delegation.task_id == task_id
                and delegation.parent_execution_id == parent_execution_id
            ):
                delegation.incorporated = True
                self.save(items)
                return delegation
        raise StateError(f"no delegation for task {task_id}")

    def for_execution(self, execution_id: str) -> list[Delegation]:
        return [d for d in self.load() if d.parent_execution_id == execution_id]

    def active(self) -> list[Delegation]:
        return [d for d in self.load() if d.result_status == RESULT_PENDING]


@dataclass
class CurrentState:
    execution_id: str
    uow_start: str
    uow_deadline: str
    objective: str = ""
    current_task_id: str | None = None
    task_status: str | None = None
    branch: str | None = None
    repository: str | None = None
    start_sha: str | None = None
    end_sha: str | None = None
    phase: str = "RECOVERY"
    status: str = "RUNNING"
    active_delegations: list[dict[str, Any]] = field(default_factory=list)
    last_checkpoint: str | None = None
    next_recommended_action: str | None = None
    blockers: list[dict[str, Any]] = field(default_factory=list)
    updated_at: str = field(default_factory=lambda: _utc_iso())

    def to_dict(self) -> dict[str, Any]:
        return {
            "execution_id": self.execution_id,
            "uow_start": self.uow_start,
            "uow_deadline": self.uow_deadline,
            "objective": self.objective,
            "current_task_id": self.current_task_id,
            "task_status": self.task_status,
            "branch": self.branch,
            "repository": self.repository,
            "start_sha": self.start_sha,
            "end_sha": self.end_sha,
            "phase": self.phase,
            "status": self.status,
            "active_delegations": self.active_delegations,
            "last_checkpoint": self.last_checkpoint,
            "next_recommended_action": self.next_recommended_action,
            "blockers": self.blockers,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CurrentState":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in data.items() if k in known})


class StateStore:
    """Facade over the durable state files."""

    def __init__(self, config):
        self.config = config
        self.config.ensure_dirs()
        self.tasks = TaskLedger(config.task_ledger_path)
        self.delegations = DelegationLedger(config.delegation_ledger_path)

    def load_current(self) -> CurrentState | None:
        data = read_json(self.config.current_path)
        return CurrentState.from_dict(data) if data else None

    def quarantine_corrupt(self, name: str) -> str | None:
        path = self.config.state_dir / name
        if not path.exists():
            return None
        stamp = _utc_iso().replace(":", "").replace("-", "").replace(".", "")
        target = path.with_name(f"{path.name}.corrupt-{stamp}")
        path.replace(target)
        return str(target)

    def save_current(self, state: CurrentState) -> None:
        state.updated_at = _utc_iso()
        atomic_write_json(self.config.current_path, state.to_dict())

    def append_history(self, record: dict[str, Any]) -> None:
        append_jsonl(self.config.history_path, record)

    def history(self) -> list[dict[str, Any]]:
        return read_jsonl(self.config.history_path)

    def append_deferred(self, record: dict[str, Any]) -> None:
        append_jsonl(self.config.deferred_path, record)

    def deferred(self) -> list[dict[str, Any]]:
        return read_jsonl(self.config.deferred_path)

    def lock_state(self) -> dict[str, Any]:
        return read_json(self.config.lock_path, default={}) or {}
