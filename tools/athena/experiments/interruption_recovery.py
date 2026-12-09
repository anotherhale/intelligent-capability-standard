"""Controlled interruption/recovery experiment.

Runs a real UoW, simulates an abrupt process death that leaves the lock lease
behind, advances the clock past the lease, and verifies that the next
invocation reclaims the lock, marks the previous UoW interrupted, preserves the
partial task, expires the orphaned delegation, and does not repeat completed
work. Writes a machine-readable evidence file.

Run:
    python3 -m athena.experiments.interruption_recovery --out <path.json>
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .. import state as st
from ..clock import FakeClock
from ..config import AthenaConfig
from ..delegation import DelegationContract
from ..repo import RepoState
from ..resources import ResourceReport
from ..state import StateStore, Task
from ..uow import UnitOfWork

try:  # pragma: no cover - POSIX only
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None  # type: ignore[assignment]


class _StubRepo:
    def __init__(self, sha: str = "a" * 40, branch: str = "experiment"):
        self.state = RepoState(
            root="/experiment",
            is_git=True,
            branch=branch,
            head_sha=sha,
            upstream_sha=sha,
        )

    def capture(self) -> RepoState:
        return self.state

    def changed_since(self, base_sha: str) -> list[str]:
        return []


class _SafeResources:
    def check(self, workspace=None, active_children: int = 0) -> ResourceReport:
        return ResourceReport(
            free_disk_mb=100_000,
            workspace_mb=1,
            memory_percent=10,
            active_children=active_children,
        )


def _make_config(tmp: Path) -> AthenaConfig:
    repo = tmp / "repo"
    repo.mkdir(parents=True, exist_ok=True)
    config = AthenaConfig(
        repo_root=repo,
        state_root=tmp / "state",
        max_uow_seconds=600,
        target_uow_seconds=600,
        checkpoint_reserve_seconds=300,
        lock_lease_seconds=900,
        stale_lock_grace_seconds=60,
    )
    config.ensure_dirs()
    return config


def _simulate_crash(uow: UnitOfWork) -> None:
    """Release the OS flock without writing RELEASED, leaving the lease behind."""
    lock = uow.lock
    if lock._fd is not None:
        if fcntl is not None:
            fcntl.flock(lock._fd, fcntl.LOCK_UN)
        os.close(lock._fd)
        lock._fd = None
        lock._unregister()


def run_experiment() -> dict:
    checks: list[dict] = []

    def check(name: str, passed: bool, detail=None) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    with tempfile.TemporaryDirectory() as raw_tmp:
        tmp = Path(raw_tmp)
        config = _make_config(tmp)
        store = StateStore(config)
        clock = FakeClock(start=datetime(2026, 1, 1, tzinfo=timezone.utc))

        store.tasks.upsert(
            Task(
                task_id="EXP-1",
                description="interrupted task preserved across recovery",
                status=st.READY,
                assigned_skill="hephaestus-engineering",
                acceptance_criteria=["evidence recorded"],
            )
        )
        store.tasks.upsert(
            Task(
                task_id="EXP-DONE",
                description="already completed task must not repeat",
                status=st.COMPLETE,
                assigned_skill="hephaestus-engineering",
            )
        )

        first = UnitOfWork(
            config, clock=clock, repo=_StubRepo(), resources=_SafeResources()
        )
        begin = first.begin(slot="2026-01-01T00:00Z", objective="interruption experiment")
        check("first invocation acquires the lock", begin.status == "RUN", begin.status)

        first.adopt_task("EXP-1")
        first.delegate(
            DelegationContract(
                task_id="EXP-1",
                skill="hephaestus-engineering",
                objective="work that will be interrupted",
                scope=["experiment"],
                inputs=[],
                dependencies=[],
                deliverables=["partial artifact"],
                acceptance_criteria=["evidence recorded"],
                deadline=begin.state.uow_deadline,
                required_evidence=["partial result"],
                reporting_format="markdown",
            )
        )
        crashed_execution = begin.execution_id
        check(
            "task is delegated before the crash",
            store.tasks.get("EXP-1").status == st.DELEGATED,
            store.tasks.get("EXP-1").status,
        )

        _simulate_crash(first)
        lease_after_crash = store.lock_state()
        check(
            "crashed lease is left behind as HELD",
            lease_after_crash.get("status") == "HELD",
            lease_after_crash.get("status"),
        )

        clock.advance(config.lock_lease_seconds + config.stale_lock_grace_seconds + 5)
        second = UnitOfWork(
            config, clock=clock, repo=_StubRepo(), resources=_SafeResources()
        )
        recovered = second.begin(slot="2026-01-01T00:30Z", objective="recovery")
        check("recovery invocation acquires the lock", recovered.status == "RUN", recovered.status)
        check(
            "previous UoW is marked interrupted",
            bool(recovered.recovery and recovered.recovery.get("interrupted")),
            recovered.recovery,
        )
        check(
            "partial task is preserved, not restarted",
            store.tasks.get("EXP-1").status == st.PARTIALLY_COMPLETE,
            store.tasks.get("EXP-1").status,
        )
        orphaned = [
            d
            for d in store.delegations.for_execution(crashed_execution)
            if d.result_status == st.RESULT_TIMED_OUT
        ]
        check("orphaned delegation is expired, not lost", len(orphaned) == 1, len(orphaned))
        selected = store.tasks.select_next(clock.now())
        check(
            "completed task is not selected",
            selected is not None and selected.task_id == "EXP-1",
            selected.task_id if selected else None,
        )

        finished = second.finish(reason="recovery experiment complete")
        check(
            "recovery checkpoint is written",
            bool(finished.get("checkpoint")) and Path(finished["checkpoint"]).exists(),
            finished.get("checkpoint"),
        )

        sha = "b" * 40
        recorded_at = clock.now().astimezone(timezone.utc).isoformat()
        review = {
            "artifact_sha": sha,
            "reviewed_sha": sha,
            "reviewer_skill": "themis-independent-pr-review",
            "verdict": "PASS",
            "evidence": ["experiment review"],
            "execution_id": recovered.execution_id,
            "recorded_at": recorded_at,
        }
        verification = {
            "artifact_sha": sha,
            "verified_sha": sha,
            "verifier_skill": "apollo-verification",
            "verdict": "PASS",
            "evidence": ["experiment verification"],
            "completed_criteria": [],
            "execution_id": recovered.execution_id,
            "recorded_at": recorded_at,
        }
        store.tasks.append_review("EXP-1", review)
        store.tasks.append_verification("EXP-1", verification)
        store.tasks.apply_completion(
            "EXP-1",
            artifact_sha=sha,
            evidence=["experiment evidence"],
            completion_evidence={"review": review, "verification": verification},
            completed_criteria=["evidence recorded"],
        )
        check(
            "completed task is not repeated",
            store.tasks.select_next(clock.now()) is None,
            store.tasks.select_next(clock.now()),
        )

        evidence = {
            "experiment": "interruption-recovery",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "crashed_execution_id": crashed_execution,
            "recovered_execution_id": recovered.execution_id,
            "recovery": recovered.recovery,
            "lease_after_crash": lease_after_crash,
            "checks": checks,
            "passed": all(item["passed"] for item in checks),
            "checkpoint": finished.get("checkpoint"),
            "report": finished.get("report"),
        }
        return evidence


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ATHENA interruption/recovery experiment")
    parser.add_argument("--out", default=None, help="write evidence JSON to this path")
    args = parser.parse_args(argv)
    evidence = run_experiment()
    text = json.dumps(evidence, indent=2, sort_keys=True)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if evidence["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
