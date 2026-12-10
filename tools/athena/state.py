"""Durable orchestration state: CURRENT, task ledger, delegation ledger, history.

The state files are the authoritative resume point. A checkpoint is a rendered
hint; the JSON ledgers are what the next invocation recovers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
import re
from typing import Any, Callable, Iterable

from .errors import StateError
from .store import advisory_lock, append_jsonl, atomic_write_json, read_json, read_jsonl

_FULL_SHA = re.compile(r"^[0-9a-f]{40}$")


def validate_artifact_sha(artifact_sha: str) -> str:
    """Return the SHA when it is a full 40-character lowercase hex commit id."""
    if not isinstance(artifact_sha, str) or not _FULL_SHA.match(artifact_sha):
        raise StateError(
            "artifact_sha must be a full 40-character lowercase hex commit SHA, "
            f"got {artifact_sha!r}"
        )
    return artifact_sha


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

# Statuses from which a task may enter DELEGATED. AWAITING_REVIEW and
# AWAITING_VERIFICATION are deliberately excluded: they need an independent
# review or verification, not a repeat of the implementation work.
DELEGATABLE_STATUSES = {
    DISCOVERED,
    READY,
    IN_PROGRESS,
    DELEGATED,
    PARTIALLY_COMPLETE,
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


# The THEMIS reviewer skill returns APPROVE / APPROVE_WITH_NOTES / REQUEST CHANGES;
# APOLLO returns VERIFIED / VERIFIED_WITH_GAPS / NOT_VERIFIED. Each role has its own
# pass vocabulary: a review recorded as VERIFIED, or a verification recorded as
# APPROVE, is a role mismatch and does not pass. PASS and APPROVED are role-neutral
# legacy tokens kept only for records written before the canonical vocabulary was
# adopted. VERIFIED_WITH_GAPS stays out (see ATH-AC-101).
REVIEW_PASS_VERDICTS = frozenset(
    {"APPROVE", "APPROVE_WITH_NOTES", "PASS", "APPROVED"}
)
VERIFY_PASS_VERDICTS = frozenset({"VERIFIED", "PASS", "APPROVED"})
PASS_VERDICTS = REVIEW_PASS_VERDICTS | VERIFY_PASS_VERDICTS


def latest_review_at(task: "Task", artifact_sha: str | None) -> dict[str, Any] | None:
    """Return the most recent review bound to ``artifact_sha``, or ``None``.

    The gate must read the newest verdict, not any verdict: an approval followed
    by a blocking review at the same SHA leaves the artifact rejected.
    """
    if not artifact_sha:
        return None
    for record in reversed(task.reviews):
        if record.get("artifact_sha") == artifact_sha:
            return record
    return None


def latest_verification_at(
    task: "Task", artifact_sha: str | None
) -> dict[str, Any] | None:
    """Return the most recent verification bound to ``artifact_sha``."""
    if not artifact_sha:
        return None
    for record in reversed(task.verifications):
        if record.get("artifact_sha") == artifact_sha:
            return record
    return None


# Read-only reviewer skills. They cannot own completable implementation work, so
# a task attributed to one of them must never be verified or completed.
REVIEW_ONLY_SKILLS = frozenset({"themis-independent-pr-review"})


def effective_author_skill(task: "Task") -> str:
    """Return the immutable skill that owns the artifact.

    ``author_skill`` is frozen the first time work starts. It is never the
    caller-supplied value, so relabelling a task's ``assigned_skill`` cannot
    move the independence boundary. Falls back to the recorded artifact author
    and finally the assigned skill for ledgers written before the freeze.
    """
    return task.author_skill or task.artifact_author_skill or task.assigned_skill


def _author_is_frozen(task: "Task") -> bool:
    """True once a task has started, so its author must not move."""
    return task.author_skill is not None or task.status not in (DISCOVERED, READY)


def authoritative_author(task: "Task", declared: str | None = None) -> str:
    """Return the artifact author the independence gate must use.

    The author is not caller-selectable. A declared author must match the
    frozen author, so neither declaring a different author nor relabelling
    ``assigned_skill`` can turn a self-review into an independent one.
    """
    author = effective_author_skill(task)
    if declared and declared != author:
        raise StateError(
            f"declared artifact author {declared!r} does not match the task's "
            f"author skill {author!r}; the author is not caller-selectable"
        )
    return author


def _assert_completion_evidence(
    task: "Task", artifact_sha: str | None, evidence: dict[str, Any] | None
) -> None:
    """Refuse COMPLETE unless durable review and verification records back it.

    The check reads the task's own append-only records, not its mutable status,
    so ``task transition --status COMPLETE`` cannot manufacture a completion.
    """
    if not artifact_sha:
        raise StateError("completion requires an exact artifact SHA")
    if not isinstance(evidence, dict):
        raise StateError(
            "COMPLETE must be recorded through UnitOfWork.complete_task with durable "
            "review and verification records bound to the artifact SHA"
        )
    review = evidence.get("review")
    verification = evidence.get("verification")
    if review not in task.reviews:
        raise StateError("completion evidence must reference a recorded review")
    if verification not in task.verifications:
        raise StateError("completion evidence must reference a recorded verification")
    if review.get("artifact_sha") != artifact_sha:
        raise StateError("the recorded review is not bound to the artifact SHA")
    if verification.get("artifact_sha") != artifact_sha:
        raise StateError("the recorded verification is not bound to the artifact SHA")
    if latest_review_at(task, artifact_sha) != review:
        raise StateError(
            "a later review bound to the artifact SHA exists; completion must use "
            "the most recent review verdict"
        )
    if latest_verification_at(task, artifact_sha) != verification:
        raise StateError(
            "a later verification bound to the artifact SHA exists; completion must "
            "use the most recent verification verdict"
        )
    if str(review.get("verdict", "")).upper() not in REVIEW_PASS_VERDICTS:
        raise StateError("the recorded review did not pass")
    if str(verification.get("verdict", "")).upper() not in VERIFY_PASS_VERDICTS:
        raise StateError("the recorded verification did not pass")
    reviewer_child = review.get("reviewer_execution_id")
    verifier_child = verification.get("verifier_execution_id")
    if reviewer_child and reviewer_child == verifier_child:
        # ATH-AC-136: a ledger seeded outside UnitOfWork can still present two
        # records that cite one child. Completion re-checks the identity
        # invariant so the record cannot attest two roles from one execution.
        raise StateError(
            "the recorded review and verification cite the same child execution; "
            "THEMIS and APOLLO verdicts must come from distinct executions"
        )
    author = effective_author_skill(task)
    if task.artifact_author_skill and task.artifact_author_skill != author:
        raise StateError(
            "the recorded artifact author does not match the task's assigned skill"
        )
    if review.get("reviewer_skill") == author:
        raise StateError("the reviewer must be independent of the artifact author")
    if review.get("reviewer_skill") != "themis-independent-pr-review":
        raise StateError(
            "completion review must be performed by the independent THEMIS reviewer"
        )
    if verification.get("verifier_skill") == author:
        raise StateError("the verifier must be independent of the artifact author")
    if verification.get("verifier_skill") != "apollo-verification":
        raise StateError("independent verification must be performed by APOLLO")


def _assert_passing_review_bound(task: "Task", artifact_sha: str | None) -> None:
    """Refuse AWAITING_VERIFICATION unless the newest review backs the artifact.

    A status label is not review evidence. The only legitimate edge into
    verification is a recorded review whose verdict passes and whose artifact
    SHA matches, so ``task transition`` cannot carry a rejected artifact past
    the review gate. Only the most recent review at the SHA counts: a blocking
    review recorded after an approval leaves the artifact rejected, so a stale
    approval cannot be reused.
    """
    sha = artifact_sha or task.artifact_sha
    if not sha:
        raise StateError(
            f"cannot move {task.task_id} to {AWAITING_VERIFICATION} without an "
            "artifact SHA and a passing review bound to it"
        )
    review = latest_review_at(task, sha)
    if review is None:
        raise StateError(
            f"cannot move {task.task_id} to {AWAITING_VERIFICATION} without a "
            f"passing review bound to {sha}"
        )
    verdict = str(review.get("verdict", "")).upper()
    if verdict not in REVIEW_PASS_VERDICTS:
        raise StateError(
            f"cannot move {task.task_id} to {AWAITING_VERIFICATION}; the most recent "
            f"review bound to {sha} returns {verdict}, which does not pass"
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
    author_skill: str | None = None
    artifact_author_skill: str | None = None
    reviews: list[dict[str, Any]] = field(default_factory=list)
    verifications: list[dict[str, Any]] = field(default_factory=list)
    reopenings: list[dict[str, Any]] = field(default_factory=list)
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
            "author_skill": self.author_skill,
            "artifact_author_skill": self.artifact_author_skill,
            "reviews": [dict(r) for r in self.reviews],
            "verifications": [dict(v) for v in self.verifications],
            "reopenings": [dict(r) for r in self.reopenings],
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

    def is_eligible(
        self,
        tasks: dict[str, "Task"],
        *,
        held_task_ids: Iterable[str] | None = None,
    ) -> bool:
        if self.status in TERMINAL_STATUSES:
            return False
        if self.status == BLOCKED:
            return False
        # Work under an open or stopping ZEUS adjudication is held until released.
        if held_task_ids is not None and self.task_id in set(held_task_ids):
            return False
        return all(
            dep in tasks and tasks[dep].status == COMPLETE for dep in self.dependencies
        )

    def can_delegate(self) -> bool:
        return self.status in DELEGATABLE_STATUSES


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
    artifact_sha: str | None = None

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
            "artifact_sha": self.artifact_sha,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Delegation":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        fields = {k: v for k, v in data.items() if k in known}
        # Review-only delegations carry no task scope, and older rows used
        # COMPLETE for a settled child. Keep the row and normalize it rather
        # than letting one legacy record break every later state load.
        for name in ("parent_execution_id", "task_id", "skill", "delegated_at", "deadline"):
            fields.setdefault(name, "")
        status = fields.get("result_status")
        if status == "COMPLETE":
            fields["result_status"] = RESULT_SUCCEEDED
        elif status is not None and status not in RESULT_STATUSES:
            fields["result_status"] = RESULT_PENDING
        return cls(**fields)


class TaskLedger:
    def __init__(self, path: Path, roster: Iterable[str] | None = None):
        self.path = Path(path)
        self._lock = self.path.with_suffix(self.path.suffix + ".lock")
        self._roster = tuple(roster) if roster is not None else None
        self.on_event: Callable[..., None] | None = None
        self._announced_quarantine: set[str] = set()

    def _validate_skill(self, skill: str) -> None:
        if self._roster is not None and skill not in self._roster:
            raise StateError(
                f"unknown skill {skill!r}; a task must be assigned to a Pantheon skill"
            )

    def _notify(self, event: str, **fields: Any) -> None:
        if self.on_event is None:
            return
        try:
            self.on_event(event, **fields)
        except Exception:
            # Telemetry is observation; it must never abort a state mutation.
            pass

    QUARANTINE_KIND = "unrecognized_status"

    def _quarantine(
        self, item: dict[str, Any], error: StateError, *, announce: bool
    ) -> Task:
        """Preserve a row whose status is unknown and keep it out of selection.

        ZEUS-20261210T0944Z-5a1ff8: one unreadable row must not abort every
        command, and an unknown status must never become selectable work.
        """
        raw_status = item.get("status")
        known = set(Task.__dataclass_fields__)  # type: ignore[attr-defined]
        fields = {k: v for k, v in item.items() if k in known}
        fields["status"] = BLOCKED
        try:
            task = Task(**fields)
        except (StateError, TypeError) as exc:
            raise StateError(
                f"task row with status {raw_status!r} in {self.path.name} "
                f"cannot be quarantined: {exc}"
            ) from exc
        task.blocker = {
            "kind": self.QUARANTINE_KIND,
            "reason": f"unrecognized status {raw_status!r}: {error}",
            "raw_status": raw_status,
            "unrecognized_fields": {
                k: v for k, v in item.items() if k not in known
            },
        }
        if item.get("blocker"):
            task.blocker["superseded_blocker"] = item["blocker"]
        # load() runs on every command, so only the first observation of a
        # quarantined row is an event; later loads must not flood telemetry.
        if announce and task.task_id not in self._announced_quarantine:
            self._announced_quarantine.add(task.task_id)
            self._notify(
                "task.quarantined",
                task_id=task.task_id,
                raw_status=raw_status,
                reason=str(error),
            )
        return task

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
            try:
                task = Task.from_dict(item)
            except StateError as exc:
                if item.get("status") in TASK_STATUSES:
                    raise StateError(
                        f"task {item.get('task_id')!r} in {self.path.name} is "
                        f"unreadable: {exc}"
                    ) from exc
                blocker = item.get("blocker")
                known_quarantine = (
                    isinstance(blocker, dict)
                    and blocker.get("kind") == self.QUARANTINE_KIND
                )
                task = self._quarantine(item, exc, announce=not known_quarantine)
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
        self._validate_skill(task.assigned_skill)
        tasks = self.load()
        existing = tasks.get(task.task_id)
        if existing:
            task.created_at = existing.created_at
            task.author_skill = existing.author_skill
            if existing.status in TERMINAL_STATUSES and task.status != existing.status:
                raise StateError(
                    f"task {task.task_id} is {existing.status} and cannot be reopened"
                )
            if existing.status not in TERMINAL_STATUSES:
                # Re-adding a live task is an edit, not a reset: keep its
                # lifecycle position and append-only records.
                if (
                    _author_is_frozen(existing)
                    and task.assigned_skill != existing.assigned_skill
                ):
                    raise StateError(
                        f"task {task.task_id} has started as "
                        f"{effective_author_skill(existing)!r}; its assigned skill "
                        "cannot be relabelled without owner authorization"
                    )
                task.status = existing.status
                task.artifact_sha = existing.artifact_sha
                task.artifact_author_skill = existing.artifact_author_skill
                task.reviews = existing.reviews
                task.verifications = existing.verifications
                task.completed_criteria = existing.completed_criteria
                task.attempts = existing.attempts
                task.last_execution_id = existing.last_execution_id
                task.blocker = existing.blocker
                for item in existing.evidence:
                    if item not in task.evidence:
                        task.evidence.append(item)
                if task.next_action is None:
                    task.next_action = existing.next_action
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
        completion_evidence: dict[str, Any] | None = None,
        _allow_complete: bool = False,
    ) -> Task:
        if new_status not in TASK_STATUSES:
            raise StateError(f"unknown task status: {new_status}")
        if assigned_skill:
            self._validate_skill(assigned_skill)
        tasks = self.load()
        if task_id not in tasks:
            raise StateError(f"unknown task: {task_id}")
        task = tasks[task_id]
        previous_status = task.status
        started_before = _author_is_frozen(task)
        if (
            assigned_skill
            and assigned_skill != task.assigned_skill
            and started_before
        ):
            raise StateError(
                f"task {task_id} has started as {effective_author_skill(task)!r}; "
                "its assigned skill cannot be relabelled without owner authorization"
            )
        if new_status == COMPLETE:
            if not _allow_complete:
                raise StateError(
                    "COMPLETE must be recorded through UnitOfWork.complete_task "
                    "(TaskLedger.apply_completion); direct transition to COMPLETE is "
                    "not permitted"
                )
            _assert_completion_evidence(
                task, artifact_sha or task.artifact_sha, completion_evidence
            )
        if new_status == AWAITING_VERIFICATION and new_status != task.status:
            _assert_passing_review_bound(task, artifact_sha)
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
            # Freeze the author at first start, before any artifact exists.
            if task.author_skill is None:
                task.author_skill = task.assigned_skill
        tasks[task_id] = task
        self.save(tasks)
        self._notify(
            "TASK_TRANSITION",
            task_id=task_id,
            kind="task",
            status=new_status,
            previous=previous_status,
            execution_id=execution_id,
        )
        return task

    def apply_completion(
        self,
        task_id: str,
        *,
        artifact_sha: str,
        evidence: Iterable[str] | None = None,
        completion_evidence: dict[str, Any] | None = None,
        execution_id: str | None = None,
        completed_criteria: Iterable[str] | None = None,
    ) -> Task:
        """Record COMPLETE through the dedicated completion path.

        ``transition`` refuses COMPLETE outright. This is the only ledger method
        that may complete a task, and it enforces the durable review/verification
        evidence (bound to the artifact SHA, independent of the author) and the
        unmet-criteria gate before delegating the mutation to ``transition``.
        """
        tasks = self.load()
        task = tasks.get(task_id)
        if task is None:
            raise StateError(f"unknown task: {task_id}")
        if task.status == COMPLETE:
            raise StateError(f"task {task_id} is already complete")
        if not artifact_sha:
            raise StateError("completion requires an exact artifact SHA")
        _assert_completion_evidence(task, artifact_sha, completion_evidence)
        satisfied = set(task.completed_criteria) | set(completed_criteria or ())
        remaining = [c for c in task.acceptance_criteria if c not in satisfied]
        if remaining:
            raise StateError(
                f"cannot complete {task_id}; acceptance criteria unmet: {remaining}"
            )
        return self.transition(
            task_id,
            COMPLETE,
            execution_id=execution_id,
            artifact_sha=artifact_sha,
            evidence=evidence,
            completed_criteria=completed_criteria,
            completion_evidence=completion_evidence,
            _allow_complete=True,
        )

    def reopen(
        self,
        task_id: str,
        *,
        reason: str,
        execution_id: str | None = None,
        artifact_sha: str | None = None,
        evidence: Iterable[str] | None = None,
        next_action: str | None = None,
    ) -> Task:
        """Reopen a terminal task under an audited reason.

        A completed or cancelled task can be reopened so evidence that no longer
        holds (for example, self-attested completion) can be re-established at a
        live SHA. The prior status and its review/verification records move into
        ``reopenings`` (append-only) before the live evidence is cleared, so a
        reopen never silently discards history. Reopening does not by itself
        certify anything: the task returns to READY and must pass the normal
        independent review and verification gates again.
        """
        if not reason or not str(reason).strip():
            raise StateError("reopening a task requires a reason")
        tasks = self.load()
        if task_id not in tasks:
            raise StateError(f"unknown task: {task_id}")
        task = tasks[task_id]
        if task.status not in TERMINAL_STATUSES:
            raise StateError(
                f"task {task_id} is {task.status}, not terminal; only COMPLETE or "
                "CANCELLED tasks can be reopened"
            )
        previous_status = task.status
        task.reopenings.append(
            {
                "reason": str(reason).strip(),
                "previous_status": previous_status,
                "artifact_sha": task.artifact_sha,
                "author_skill": task.author_skill,
                "artifact_author_skill": task.artifact_author_skill,
                "completed_criteria": list(task.completed_criteria),
                "reviews": [dict(r) for r in task.reviews],
                "verifications": [dict(v) for v in task.verifications],
                "execution_id": execution_id,
                "reopened_at": _utc_iso(),
            }
        )
        task.reviews = []
        task.verifications = []
        task.completed_criteria = []
        task.artifact_sha = artifact_sha
        task.blocker = None
        task.status = READY
        task.updated_at = _utc_iso()
        if execution_id:
            task.last_execution_id = execution_id
        for item in evidence or ():
            if item not in task.evidence:
                task.evidence.append(item)
        task.evidence.append(f"reopened from {previous_status}: {reason}")
        if next_action is not None:
            task.next_action = next_action
        tasks[task_id] = task
        self.save(tasks)
        self._notify(
            "TASK_REOPENED",
            task_id=task_id,
            kind="task",
            previous=previous_status,
            status=READY,
            execution_id=execution_id,
        )
        return task

    def append_review(self, task_id: str, record: dict[str, Any]) -> Task:
        tasks = self.load()
        task = tasks[task_id]
        task.reviews.append(dict(record))
        if record.get("artifact_author_skill"):
            task.artifact_author_skill = record["artifact_author_skill"]
        task.updated_at = _utc_iso()
        self.save(tasks)
        self._notify(
            "REVIEW_APPENDED",
            task_id=task_id,
            kind="review",
            artifact_sha=record.get("artifact_sha"),
            reviewer_skill=record.get("reviewer_skill"),
            verdict=record.get("verdict"),
            execution_id=record.get("execution_id"),
        )
        return task

    def append_verification(self, task_id: str, record: dict[str, Any]) -> Task:
        tasks = self.load()
        task = tasks[task_id]
        task.verifications.append(dict(record))
        task.updated_at = _utc_iso()
        self.save(tasks)
        self._notify(
            "VERIFICATION_APPENDED",
            task_id=task_id,
            kind="verification",
            artifact_sha=record.get("artifact_sha"),
            verifier_skill=record.get("verifier_skill"),
            verdict=record.get("verdict"),
            execution_id=record.get("execution_id"),
        )
        return task

    def invalidate_stale_evidence(
        self, head_sha: str, now: datetime
    ) -> list[dict[str, Any]]:
        """Drop review/verification records that no longer bind to the live HEAD.

        A prior verdict is a hint, not standing authority: once the repository has
        advanced past the artifact an in-flight task was reviewed at, that
        evidence must not be able to complete the task. Completed tasks are left
        untouched because their evidence is bound to the artifact they settled at.
        """
        tasks = self.load()
        invalidated: list[dict[str, Any]] = []
        changed = False
        for task in tasks.values():
            if task.status in TERMINAL_STATUSES:
                continue
            stale_reviews = [
                r for r in task.reviews if r.get("artifact_sha") != head_sha
            ]
            stale_verifications = [
                v for v in task.verifications if v.get("artifact_sha") != head_sha
            ]
            if not stale_reviews and not stale_verifications:
                continue
            task.reviews = [
                r for r in task.reviews if r.get("artifact_sha") == head_sha
            ]
            task.verifications = [
                v for v in task.verifications if v.get("artifact_sha") == head_sha
            ]
            if task.status == AWAITING_VERIFICATION and not task.reviews:
                task.status = IN_PROGRESS
            if task.status in (AWAITING_REVIEW, AWAITING_VERIFICATION):
                task.next_action = (
                    "re-review and re-verify at the current HEAD; prior evidence was "
                    "invalidated when the artifact changed"
                )
            task.updated_at = now.isoformat()
            changed = True
            invalidated.append(
                {
                    "task_id": task.task_id,
                    "status": task.status,
                    "stale_reviews": len(stale_reviews),
                    "stale_verifications": len(stale_verifications),
                }
            )
        if changed:
            self.save(tasks)
        return invalidated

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
                    if not since or (dep_task.updated_at or "") >= str(since):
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

    def select_next(
        self,
        now: datetime,
        *,
        delegatable_only: bool = False,
        held_task_ids: Iterable[str] | None = None,
    ) -> Task | None:
        """Choose the highest-priority eligible task.

        Order: resume interrupted work, then resolve blockers, then continue
        approved work, then newly discovered work, then research. Tasks listed
        in ``held_task_ids`` are skipped: an open or stopping adjudication holds
        the work.
        """
        self.reconsider_blocked(now)
        tasks = self.load()
        held = set(held_task_ids or ())
        eligible = [
            t
            for t in tasks.values()
            if t.is_eligible(tasks, held_task_ids=held)
            and (not delegatable_only or t.can_delegate())
        ]

        def rank(task: Task) -> tuple[int, int, str, str]:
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
            return (bucket, task.priority, task.updated_at, task.task_id)

        if not eligible:
            return None
        return sorted(eligible, key=rank)[0]


class DelegationLedger:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = self.path.with_suffix(self.path.suffix + ".lock")
        self.on_event: Callable[..., None] | None = None

    def _notify(self, event: str, **fields: Any) -> None:
        if self.on_event is None:
            return
        try:
            self.on_event(event, **fields)
        except Exception:
            # Telemetry is observation; it must never abort a state mutation.
            pass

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

    @staticmethod
    def _same_delegation(left: Delegation, right: Delegation) -> bool:
        return (
            left.task_id == right.task_id
            and left.parent_execution_id == right.parent_execution_id
            and left.skill == right.skill
            and left.child_execution_id == right.child_execution_id
        )

    def find(
        self,
        task_id: str,
        parent_execution_id: str,
        skill: str,
        child_execution_id: str | None = None,
    ) -> Delegation | None:
        for existing in self.load():
            if (
                existing.task_id == task_id
                and existing.parent_execution_id == parent_execution_id
                and existing.skill == skill
                and existing.child_execution_id == child_execution_id
            ):
                return existing
        return None

    def add(self, delegation: Delegation) -> Delegation:
        items = self.load()
        # Idempotency key is (task_id, parent_execution_id, skill) for the run
        # loop, which delegates without a child id. Distinct child ids remain
        # distinct rows so concurrent children keep their own results.
        for existing in items:
            if self._same_delegation(existing, delegation):
                return existing
        items.append(delegation)
        self.save(items)
        self._notify(
            "DELEGATION_CREATED",
            task_id=delegation.task_id,
            kind="delegation",
            skill=delegation.skill,
            child_execution_id=delegation.child_execution_id,
            execution_id=delegation.parent_execution_id,
        )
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
        artifact_sha: str | None = None,
    ) -> Delegation:
        """Record a child result against its delegation row.

        Selection is deterministic. With ``child_execution_id`` the matching row
        is chosen (legacy rows without a child id bind only when unambiguous).
        Without it, the oldest still-pending delegation (``delegated_at``, then
        child id) is selected so repeated calls are stable; if none are pending
        and more than one row exists the call fails rather than guessing.
        """
        if result_status not in RESULT_STATUSES:
            raise StateError(f"unknown delegation result status: {result_status}")
        if artifact_sha is not None:
            validate_artifact_sha(artifact_sha)
        items = self.load()
        candidates = [
            d
            for d in items
            if d.task_id == task_id and d.parent_execution_id == parent_execution_id
        ]
        if child_execution_id:
            matched = [
                d for d in candidates if d.child_execution_id == child_execution_id
            ]
            if not matched:
                # Legacy rows predate child ids; bind an unambiguous null row.
                legacy = [d for d in candidates if d.child_execution_id is None]
                if len(legacy) == 1:
                    matched = legacy
            candidates = matched
        else:
            pending = [d for d in candidates if d.result_status == RESULT_PENDING]
            if pending:
                # No child id given: select deterministically by oldest pending
                # delegation (delegated_at, then child id) so a repeated call is
                # stable instead of ambiguous.
                candidates = [
                    min(
                        pending,
                        key=lambda d: (d.delegated_at or "", d.child_execution_id or ""),
                    )
                ]
            elif len(candidates) > 1:
                raise StateError(
                    f"{len(candidates)} delegations for task {task_id}; "
                    "pass child_execution_id to select one"
                )
        if not candidates:
            raise StateError(
                f"no delegation for task {task_id} in execution {parent_execution_id}"
                + (f" with child {child_execution_id}" if child_execution_id else "")
            )
        delegation = candidates[0]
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
        if artifact_sha:
            delegation.artifact_sha = artifact_sha
        if notes:
            delegation.notes = notes
        self.save(items)
        self._notify(
            "DELEGATION_RESULT",
            task_id=task_id,
            kind="delegation",
            result_status=result_status,
            child_execution_id=delegation.child_execution_id,
            execution_id=parent_execution_id,
        )
        return delegation

    def mark_timed_out(self, delegation: Delegation) -> Delegation | None:
        """Expire a pending row left behind by an earlier execution.

        Ledger-level only: the task status belongs to the execution that owns the
        task, so a later execution's task is never regressed here.
        """
        items = self.load()
        for existing in items:
            if (
                self._same_delegation(existing, delegation)
                and existing.result_status == RESULT_PENDING
            ):
                existing.result_status = RESULT_TIMED_OUT
                existing.notes = (
                    "expired at finish: deadline passed before a result was collected"
                )
                self.save(items)
                self._notify(
                    "DELEGATION_RESULT",
                    task_id=existing.task_id,
                    kind="delegation",
                    result_status=RESULT_TIMED_OUT,
                    child_execution_id=existing.child_execution_id,
                    execution_id=existing.parent_execution_id,
                )
                return existing
        return None

    def mark_incorporated(self, task_id: str, parent_execution_id: str) -> list[Delegation]:
        """Mark every completed delegation for the task as incorporated.

        Returns all rows that belong to the task so a sibling's finished work is
        never left pending behind the row that happened to be visited last.
        """
        items = self.load()
        marked = [
            delegation
            for delegation in items
            if delegation.task_id == task_id
            and delegation.parent_execution_id == parent_execution_id
        ]
        if not marked:
            raise StateError(f"no delegation for task {task_id}")
        changed = False
        for delegation in marked:
            # A pending sibling has no result to incorporate yet; marking it
            # would silently drop outstanding work.
            if delegation.result_status != RESULT_PENDING and not delegation.incorporated:
                delegation.incorporated = True
                changed = True
        if changed:
            self.save(items)
            self._notify(
                "DELEGATION_INCORPORATED",
                task_id=task_id,
                kind="delegation",
                count=len(marked),
                execution_id=parent_execution_id,
            )
        return marked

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

    def __init__(self, config, clock=None):
        self.config = config
        self.clock = clock
        self.config.ensure_dirs()
        self.execution_id: str | None = None
        self._events_path = Path(config.state_root) / "observability" / "EVENTS.jsonl"
        self.tasks = TaskLedger(config.task_ledger_path, roster=config.required_skills)
        self.delegations = DelegationLedger(config.delegation_ledger_path)
        # Every durable mutation that matters is observable from the ledger that
        # owns it, so ARGUS derives progress from the real lifecycle rather than
        # only from the run entrypoint.
        self.tasks.on_event = self.record_event
        self.delegations.on_event = self.record_event

    def record_event(self, event: str, *, execution_id: str | None = None, **fields: Any) -> dict:
        at = (
            self.clock.now().astimezone(timezone.utc).isoformat()
            if self.clock is not None
            else _utc_iso()
        )
        record: dict[str, Any] = {"event": event, "at": at, "source": "state"}
        execution = execution_id or self.execution_id
        if execution:
            record["execution_id"] = execution
        record.update(fields)
        try:
            append_jsonl(self._events_path, record)
        except OSError:
            pass
        return record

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
