"""Shared fixtures for ATHENA engine tests."""

from __future__ import annotations

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = TOOLS_DIR.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from athena.clock import FakeClock  # noqa: E402
from athena.config import AthenaConfig  # noqa: E402
from athena.repo import RepoState  # noqa: E402
from athena.state import Task  # noqa: E402


def make_config(tmp: Path, **overrides) -> AthenaConfig:
    repo = tmp / "repo"
    repo.mkdir(parents=True, exist_ok=True)
    (repo / ".agents" / "skills").mkdir(parents=True, exist_ok=True)
    config = AthenaConfig(
        repo_root=repo, state_root=tmp / "state", **overrides
    )
    config.ensure_dirs()
    return config


def make_task(task_id: str, **overrides) -> Task:
    data = {
        "task_id": task_id,
        "description": overrides.pop("description", f"task {task_id}"),
        "priority": overrides.pop("priority", 3),
        "assigned_skill": overrides.pop("assigned_skill", "hephaestus-engineering"),
        "status": overrides.pop("status", "READY"),
    }
    data.update(overrides)
    return Task(**data)


class StubRepo:
    def __init__(self, head_sha: str = "a" * 40, branch: str = "main", dirty: bool = False):
        self.state = RepoState(
            root="/stub",
            is_git=True,
            branch=branch,
            head_sha=head_sha,
            upstream_sha=head_sha,
            dirty=dirty,
        )

    def capture(self) -> RepoState:
        return self.state

    def changed_since(self, base_sha: str) -> list[str]:
        return []

    def set(self, **kwargs) -> None:
        for key, value in kwargs.items():
            setattr(self.state, key, value)


def seed_tasks(store, *tasks: Task) -> None:
    ledger = store.tasks.load()
    for task in tasks:
        ledger[task.task_id] = task
    store.tasks.save(ledger)


def fixed_clock() -> FakeClock:
    return FakeClock()


def mark_complete(store, task_id: str, sha: str = "a" * 40, reviewer: str = "themis-independent-pr-review"):
    """Record durable review and verification, then complete the task."""
    from athena import state as st

    review = {
        "artifact_sha": sha,
        "reviewed_sha": sha,
        "reviewer_skill": reviewer,
        "verdict": "PASS",
        "evidence": ["review evidence"],
        "execution_id": "E1",
        "recorded_at": "2026-01-01T00:00:00+00:00",
    }
    verification = {
        "artifact_sha": sha,
        "verified_sha": sha,
        "verifier_skill": "apollo-verification",
        "verdict": "PASS",
        "evidence": ["verification evidence"],
        "completed_criteria": [],
        "execution_id": "E1",
        "recorded_at": "2026-01-01T00:00:00+00:00",
    }
    store.tasks.append_review(task_id, review)
    store.tasks.append_verification(task_id, verification)
    return store.tasks.transition(
        task_id,
        st.COMPLETE,
        artifact_sha=sha,
        evidence=["completion evidence"],
        completion_evidence={"review": review, "verification": verification},
    )
