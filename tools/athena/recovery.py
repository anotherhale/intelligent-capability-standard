"""Recovery protocol for the next scheduled invocation.

A checkpoint is a recovery hint, not an unquestionable source of truth. The
recovery service reconciles the durable state against the repository and marks
a previous invocation that never finished as interrupted, preserving partial
work so the next UoW can resume instead of restarting.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from . import state as st
from .adjudication import AdjudicationService
from .checkpoint import latest_checkpoint
from .repo import RepoInspector


@dataclass
class RecoveryBrief:
    execution_id: str
    previous_status: str | None
    interrupted: bool
    checkpoint_path: str | None
    checkpoint_execution_id: str | None
    current_task_id: str | None
    unfinished: list[dict] = field(default_factory=list)
    blocked: list[dict] = field(default_factory=list)
    completed: list[str] = field(default_factory=list)
    active_delegations: list[dict] = field(default_factory=list)
    next_task_id: str | None = None
    needs_reconciliation: bool = False
    notes: list[str] = field(default_factory=list)
    repo: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "execution_id": self.execution_id,
            "previous_status": self.previous_status,
            "interrupted": self.interrupted,
            "checkpoint_path": self.checkpoint_path,
            "checkpoint_execution_id": self.checkpoint_execution_id,
            "current_task_id": self.current_task_id,
            "unfinished": self.unfinished,
            "blocked": self.blocked,
            "completed": self.completed,
            "active_delegations": self.active_delegations,
            "next_task_id": self.next_task_id,
            "needs_reconciliation": self.needs_reconciliation,
            "notes": self.notes,
            "repo": self.repo,
        }

    def render_markdown(self) -> str:
        lines = [
            "## Recovery brief",
            "",
            f"- Previous UoW status: {self.previous_status or 'none'}",
            f"- Interrupted: {self.interrupted}",
            f"- Checkpoint: `{self.checkpoint_path or 'none'}`",
            f"- Needs reconciliation: {self.needs_reconciliation}",
            f"- Recommended next task: `{self.next_task_id or 'none'}`",
            "",
            "### Unfinished tasks",
        ]
        if self.unfinished:
            for task in self.unfinished:
                lines.append(
                    f"- `{task['task_id']}` [{task['status']}] — {task['description']}"
                )
                if task.get("next_action"):
                    lines.append(f"  - next: {task['next_action']}")
                if task.get("remaining_criteria"):
                    lines.append(
                        f"  - remaining: {', '.join(task['remaining_criteria'])}"
                    )
        else:
            lines.append("None.")
        lines += ["", "### Blocked tasks"]
        if self.blocked:
            for task in self.blocked:
                lines.append(f"- `{task['task_id']}` — {task.get('blocker')}")
        else:
            lines.append("None.")
        lines += ["", "### Active delegations"]
        if self.active_delegations:
            for delegation in self.active_delegations:
                lines.append(
                    f"- `{delegation['task_id']}` -> {delegation['skill']} "
                    f"(deadline {delegation['deadline']})"
                )
        else:
            lines.append("None.")
        if self.notes:
            lines += ["", "### Reconciliation notes"]
            lines += [f"- {note}" for note in self.notes]
        lines.append("")
        lines.append(
            "Reconcile this against GitHub issues, PRs and the working tree before "
            "selecting work. Do not blindly repeat the previous prompt."
        )
        return "\n".join(lines)


class RecoveryService:
    def __init__(self, config, store, clock, repo_inspector: RepoInspector | None = None):
        self.config = config
        self.store = store
        self.clock = clock
        self.repo = repo_inspector or RepoInspector(config.repo_root)

    def brief(self, execution_id: str, recovery: dict | None = None) -> RecoveryBrief:
        """Render the recovery hint for ``execution_id``.

        ``begin`` persists the new window before this runs, so ``CURRENT.json``
        already names ``execution_id``. In that case the previous window survives
        only in the authoritative ``recovery`` result, and reading ``CURRENT.json``
        would report the caller's own RUNNING window as an interruption.
        """
        now = self.clock.now().astimezone(timezone.utc)
        current = self.store.load_current()
        self_started = bool(current and current.execution_id == execution_id)
        tasks = self.store.tasks.load()
        repo_state = self.repo.capture()
        checkpoint = latest_checkpoint(self.config)
        checkpoint_id = None
        if checkpoint:
            for line in checkpoint.read_text(encoding="utf-8").splitlines():
                if line.startswith("| Execution ID |"):
                    checkpoint_id = line.split("|")[2].strip().strip("`")
                    break

        unfinished = [
            {
                "task_id": t.task_id,
                "status": t.status,
                "description": t.description,
                "priority": t.priority,
                "next_action": t.next_action,
                "remaining_criteria": t.remaining_criteria(),
            }
            for t in tasks.values()
            if t.status not in st.TERMINAL_STATUSES
        ]
        blocked = [
            {"task_id": t.task_id, "blocker": t.blocker}
            for t in tasks.values()
            if t.status == st.BLOCKED
        ]
        completed = [t.task_id for t in tasks.values() if t.status == st.COMPLETE]
        held_task_ids = AdjudicationService(self.config, self.clock).held_task_ids()
        next_task = self.store.tasks.select_next(now, held_task_ids=held_task_ids)

        notes: list[str] = []
        needs_reconciliation = False
        if current and current.start_sha and repo_state.head_sha:
            if current.start_sha != repo_state.head_sha:
                needs_reconciliation = True
                notes.append(
                    "repository HEAD differs from the recorded UoW SHA; re-inspect "
                    "the branch before resuming"
                )
        if current and current.end_sha and repo_state.head_sha:
            if current.end_sha != repo_state.head_sha:
                needs_reconciliation = True
                notes.append("repository HEAD differs from the checkpoint end SHA")
        if repo_state.dirty:
            notes.append("working tree has uncommitted changes; preserve them")
        if (
            checkpoint_id
            and current
            and checkpoint_id != current.execution_id
            and not self_started
        ):
            needs_reconciliation = True
            notes.append(
                "latest checkpoint belongs to a different execution than CURRENT.json"
            )

        previous_status = current.status if current else None
        interrupted = bool(current and current.status == "RUNNING")
        if self_started:
            previous_status = (recovery or {}).get("previous_status")
            interrupted = bool((recovery or {}).get("interrupted"))

        return RecoveryBrief(
            execution_id=execution_id,
            previous_status=previous_status,
            interrupted=interrupted,
            checkpoint_path=str(checkpoint) if checkpoint else None,
            checkpoint_execution_id=checkpoint_id,
            current_task_id=current.current_task_id if current else None,
            unfinished=unfinished,
            blocked=blocked,
            completed=completed,
            active_delegations=[
                d.to_dict() for d in self.store.delegations.active()
            ],
            next_task_id=next_task.task_id if next_task else None,
            needs_reconciliation=needs_reconciliation,
            notes=notes,
            repo=repo_state.to_dict(),
        )

    def _invalidate_stale_evidence(self, now: datetime) -> list[dict]:
        """Invalidate task evidence that no longer binds to the live HEAD."""
        try:
            repo_state = self.repo.capture()
        except Exception:
            return []
        if not repo_state.is_git or not repo_state.head_sha:
            return []
        invalidated = self.store.tasks.invalidate_stale_evidence(
            repo_state.head_sha, now
        )
        if invalidated:
            self.store.append_history(
                {
                    "event": "EVIDENCE_INVALIDATED",
                    "at": now.isoformat(),
                    "head_sha": repo_state.head_sha,
                    "invalidated": invalidated,
                }
            )
        return invalidated

    def prepare_recovery(self, execution_id: str) -> dict:
        """Mark a previous unfinished UoW as interrupted and preserve its task."""
        now = self.clock.now().astimezone(timezone.utc)
        current = self.store.load_current()
        invalidated = self._invalidate_stale_evidence(now)
        if not current or current.status != "RUNNING" or current.execution_id == execution_id:
            return {
                "interrupted": False,
                "previous_execution_id": None,
                "previous_status": current.status if current else None,
                "invalidated_evidence": invalidated,
            }

        current.status = "INTERRUPTED"
        current.updated_at = now.isoformat()
        self.store.save_current(current)

        preserved: dict | None = None
        if current.current_task_id:
            try:
                task = self.store.tasks.get(current.current_task_id)
            except st.StateError:
                task = None
            if task and task.status in st.RESUMABLE_STATUSES:
                updated = self.store.tasks.transition(
                    task.task_id,
                    st.PARTIALLY_COMPLETE,
                    execution_id=execution_id,
                    next_action=task.next_action
                    or "resume from the last verified checkpoint state",
                )
                preserved = updated.to_dict()

        expired = []
        for delegation in self.store.delegations.for_execution(current.execution_id):
            if delegation.result_status == st.RESULT_PENDING:
                self.store.delegations.record_result(
                    delegation.task_id,
                    current.execution_id,
                    st.RESULT_TIMED_OUT,
                    notes="parent UoW ended before the child returned a result",
                )
                expired.append(delegation.task_id)

        record = {
            "event": "UOW_RECOVERED",
            "at": now.isoformat(),
            "recovered_execution_id": current.execution_id,
            "new_execution_id": execution_id,
            "preserved_task": preserved,
            "expired_delegations": expired,
        }
        self.store.append_history(record)
        return {
            "interrupted": True,
            "previous_execution_id": current.execution_id,
            "previous_status": "INTERRUPTED",
            "preserved_task": preserved,
            "expired_delegations": expired,
            "invalidated_evidence": invalidated,
        }
