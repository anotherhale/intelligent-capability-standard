"""Checkpoint and report rendering and persistence."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from . import state as st
from .store import atomic_write_text

REPORT_TEMPLATE = """ATHENA UoW REPORT

Execution ID: {execution_id}
Start: {start}
End: {end}
Duration: {duration}

Objective: {objective}
Task selected: {task}

Delegations:
{delegations}

Completed: {completed}
Partially completed: {partial}
Blocked: {blocked}

THEMIS: {themis}
APOLLO: {apollo}
HERMES: {hermes}

Repository: {repository}
Branch: {branch}
Start SHA: {start_sha}
End SHA: {end_sha}

Evidence: {evidence}
Checkpoint: {checkpoint}

Next recommended task: {next_task}
Reason for selection: {reason}

Authority exceptions: {authority_exceptions}
Resource warnings: {resource_warnings}
"""


def _duration(start: str, end: str) -> str:
    try:
        delta = datetime.fromisoformat(end.replace("Z", "+00:00")) - datetime.fromisoformat(
            start.replace("Z", "+00:00")
        )
        minutes, seconds = divmod(int(delta.total_seconds()), 60)
        return f"{minutes}m {seconds}s"
    except (ValueError, TypeError):
        return "unknown"


def render_checkpoint(
    *,
    current: st.CurrentState,
    tasks: dict[str, st.Task],
    delegations: list[st.Delegation],
    repo: dict,
    resources: dict,
    reason: str,
    next_task: st.Task | None,
    next_reason: str,
    evidence: str = "-",
) -> str:
    lines = [
        "# ATHENA UoW Checkpoint",
        "",
        "Durable handoff for the next scheduled invocation. The JSON ledgers under",
        "`state/` are authoritative; this file is the human-readable hint.",
        "",
        "## Execution",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Execution ID | `{current.execution_id}` |",
        f"| Status | {current.status} |",
        f"| Start | {current.uow_start} |",
        f"| Deadline | {current.uow_deadline} |",
        f"| Objective | {current.objective or '(none recorded)'} |",
        f"| Current task | `{current.current_task_id or 'none'}` |",
        f"| Task status | {current.task_status or 'none'} |",
        f"| Branch | `{current.branch or 'unknown'}` |",
        f"| Start SHA | `{current.start_sha or 'unknown'}` |",
        f"| End SHA | `{current.end_sha or 'unknown'}` |",
        f"| Finish reason | {reason} |",
        "",
        "## Repository",
        "",
        f"- Root: `{repo.get('root')}`",
        f"- Branch: `{repo.get('branch')}`",
        f"- HEAD: `{repo.get('head_sha')}`",
        f"- Working tree dirty: {repo.get('dirty')}",
        "",
        "## Delegations this UoW",
        "",
    ]
    if delegations:
        lines += ["| Task | Skill | Result | Incorporated |", "|---|---|---|---|"]
        for d in delegations:
            lines.append(
                f"| {d.task_id} | {d.skill} | {d.result_status} | {d.incorporated} |"
            )
    else:
        lines.append("None.")
    lines += ["", "## Evidence recorded", "", evidence, ""]
    lines += ["## Unfinished work", ""]
    unfinished = [
        t
        for t in tasks.values()
        if t.status not in st.TERMINAL_STATUSES
    ]
    if unfinished:
        for t in sorted(unfinished, key=lambda t: (t.priority, t.task_id)):
            lines.append(
                f"- `{t.task_id}` [{t.status}] P{t.priority} — {t.description}"
            )
            if t.remaining_criteria():
                lines.append(f"  - remaining: {', '.join(t.remaining_criteria())}")
            if t.next_action:
                lines.append(f"  - next: {t.next_action}")
            if t.blocker:
                lines.append(f"  - blocker: {t.blocker}")
    else:
        lines.append("None.")
    lines += ["", "## Resource state", "", "```json", str(resources), "```", ""]
    lines += ["## Next recommended action", ""]
    if next_task:
        lines.append(f"- Task `{next_task.task_id}`: {next_task.description}")
    lines.append(f"- Reason: {next_reason}")
    lines.append("")
    lines.append(
        "Recovery rule: reconcile this checkpoint against the repository and GitHub "
        "before acting. Do not restart interrupted work from scratch."
    )
    lines.append("")
    return "\n".join(lines)


def write_checkpoint(config, execution_id: str, markdown: str, now: datetime) -> Path:
    day = now.astimezone(timezone.utc).strftime("%Y-%m-%d")
    directory = config.checkpoints_dir / day
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"UOW-{execution_id}.md"
    atomic_write_text(path, markdown)
    atomic_write_text(config.active_plan_path, markdown)
    return path


def write_report(config, execution_id: str, text: str, now: datetime) -> Path:
    day = now.astimezone(timezone.utc).strftime("%Y-%m-%d")
    directory = config.reports_dir / day
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"UOW-{execution_id}.md"
    atomic_write_text(path, text)
    return path


def latest_checkpoint(config) -> Path | None:
    files = sorted(config.checkpoints_dir.glob("*/UOW-*.md"))
    return files[-1] if files else None


def render_report(
    *,
    current: st.CurrentState,
    tasks: dict[str, st.Task],
    delegations: list[st.Delegation],
    checkpoint_path: str,
    next_task: st.Task | None,
    next_reason: str,
    themis: str,
    apollo: str,
    hermes: str,
    evidence: str,
    authority_exceptions: str,
    resource_warnings: str,
) -> str:
    completed = [t.task_id for t in tasks.values() if t.status == st.COMPLETE]
    partial = [t.task_id for t in tasks.values() if t.status == st.PARTIALLY_COMPLETE]
    blocked = [t.task_id for t in tasks.values() if t.status == st.BLOCKED]
    delegation_lines = []
    for d in delegations:
        delegation_lines += [
            f"- Skill: {d.skill}",
            f"  Task: {d.task_id}",
            f"  Result: {d.result_status}",
        ]
    if not delegation_lines:
        delegation_lines = ["- None"]
    task_label = (
        f"`{current.current_task_id}` — {tasks[current.current_task_id].description}"
        if current.current_task_id and current.current_task_id in tasks
        else "(none)"
    )
    return REPORT_TEMPLATE.format(
        execution_id=current.execution_id,
        start=current.uow_start,
        end=current.end_sha and current.updated_at or current.updated_at,
        duration=_duration(current.uow_start, current.updated_at),
        objective=current.objective or "(none)",
        task=task_label,
        delegations="\n".join(delegation_lines),
        completed=", ".join(completed) or "None",
        partial=", ".join(partial) or "None",
        blocked=", ".join(blocked) or "None",
        themis=themis,
        apollo=apollo,
        hermes=hermes,
        repository=str(current.repository or current.branch or "unknown"),
        branch=current.branch or "unknown",
        start_sha=current.start_sha or "unknown",
        end_sha=current.end_sha or "unknown",
        evidence=evidence,
        checkpoint=checkpoint_path,
        next_task=next_task.task_id if next_task else "(none)",
        reason=next_reason,
        authority_exceptions=authority_exceptions,
        resource_warnings=resource_warnings,
    )
