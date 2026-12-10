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
import subprocess
import sys
import tempfile
import time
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


_KILL_CHILD_SCRIPT = r'''
import sys, time
from pathlib import Path

from athena.config import AthenaConfig
from athena.repo import RepoState
from athena.resources import ResourceReport
from athena.uow import UnitOfWork


class _Repo:
    def __init__(self, sha):
        self.state = RepoState(
            root="/experiment", is_git=True, branch="experiment",
            head_sha=sha, upstream_sha=sha,
        )

    def capture(self):
        return self.state

    def changed_since(self, base_sha):
        return []


class _Res:
    def check(self, workspace=None, active_children=0):
        return ResourceReport(
            free_disk_mb=100000, workspace_mb=1,
            memory_percent=10, active_children=active_children,
        )


repo, state, ready = sys.argv[1:4]
config = AthenaConfig.load(repo_root=Path(repo), state_root=Path(state))
uow = UnitOfWork(config, repo=_Repo("b" * 40), resources=_Res())
result = uow.begin(slot="2026-01-01T01:00Z", objective="kill experiment")
holder = uow.lock.holder() or {}
Path(ready).write_text(
    "\n".join([result.execution_id, str(result.status), str(holder.get("pid"))]),
    encoding="utf-8",
)
sys.stdout.flush()
time.sleep(300)
'''


def _run_kill_phase(tmp: Path, check) -> dict:
    """SIGKILL a real orchestrator process mid-UoW and recover in a new one."""
    repo = tmp / "repo"
    state = tmp / "state"
    repo.mkdir(parents=True, exist_ok=True)
    state.mkdir(parents=True, exist_ok=True)
    ready = tmp / "ready.txt"
    tools_dir = Path(__file__).resolve().parents[2]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(tools_dir) + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
    )

    proc = subprocess.Popen(
        [sys.executable, "-c", _KILL_CHILD_SCRIPT, str(repo), str(state), str(ready)],
        cwd=str(tmp),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if ready.exists() and ready.read_text(encoding="utf-8").strip():
                break
            if proc.poll() is not None:
                break
            time.sleep(0.05)
        if not ready.exists() or not ready.read_text(encoding="utf-8").strip():
            stderr = proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
            check("child orchestrator starts and holds the lock", False, stderr[-2000:])
            return {"passed": False, "stderr": stderr[-2000:]}

        lines = ready.read_text(encoding="utf-8").splitlines()
        child_execution, child_status, holder_pid = lines[0], lines[1], int(lines[2])
        check(
            "child orchestrator starts and holds the lock",
            child_status == "RUN" and holder_pid == proc.pid,
            {"status": child_status, "holder_pid": holder_pid, "child_pid": proc.pid},
        )

        proc.kill()  # SIGKILL: no cleanup handler can run
        proc.wait(timeout=30)
        check(
            "child is killed by an uncatchable signal",
            proc.returncode is not None and proc.returncode < 0,
            {"returncode": proc.returncode},
        )

        lease_after_kill = json.loads((state / "locks" / "ATHENA.lock").read_text("utf-8"))
        config = AthenaConfig.load(repo_root=repo, state_root=state)
        survivor = UnitOfWork(config, repo=_StubRepo(), resources=_SafeResources())
        recovered = survivor.begin(slot="2026-01-01T02:00Z", objective="post-kill recovery")
        check(
            "survivor reclaims the lock without waiting for the lease",
            recovered.status == "RUN",
            recovered.status,
        )
        check(
            "killed execution is reported interrupted",
            (recovered.recovery or {}).get("previous_execution_id") == child_execution,
            recovered.recovery,
        )
        check(
            "survivor holds the lock under a different pid",
            (survivor.lock.holder() or {}).get("pid") == os.getpid(),
            survivor.lock.holder(),
        )
        archived = list((state / "locks").rglob("*"))
        check(
            "stale lock metadata is archived, not discarded",
            any(path.is_file() and path.name != "ATHENA.lock" for path in archived),
            [str(path) for path in archived],
        )
        survivor.finish(reason="post-kill recovery experiment complete")
        return {
            "passed": True,
            "child_execution_id": child_execution,
            "child_pid": proc.pid,
            "child_returncode": proc.returncode,
            "lease_after_kill": lease_after_kill,
            "recovered_execution_id": recovered.execution_id,
            "recovery": recovered.recovery,
        }
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=30)
        if proc.stderr is not None:
            proc.stderr.close()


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
                author_skill="hephaestus-engineering",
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

        # Model the real evidence invariant: THEMIS review and APOLLO
        # verification must come from distinct delegated children, not the
        # orchestrator. Seed the two completed child delegations, then drive the
        # review/verification/completion path through the gated UnitOfWork so the
        # distinct-child gate is actually exercised, not bypassed.
        artifact_sha = second.repo.capture().head_sha
        parent_deadline = recovered.state.uow_deadline
        for skill, child, evidence_item in (
            (
                "themis-independent-pr-review",
                "themis-child-0001",
                "themis review from a distinct child",
            ),
            (
                "apollo-verification",
                "apollo-child-0001",
                "apollo verification from a distinct child",
            ),
        ):
            store.delegations.add(
                st.Delegation(
                    parent_execution_id=recovered.execution_id,
                    task_id="EXP-1",
                    skill=skill,
                    delegated_at=clock.now().astimezone(timezone.utc).isoformat(),
                    deadline=parent_deadline,
                    objective=f"{skill} independent evidence",
                    child_execution_id=child,
                )
            )
            store.delegations.record_result(
                "EXP-1",
                recovered.execution_id,
                st.RESULT_SUCCEEDED,
                child_execution_id=child,
                evidence=[evidence_item],
                deliverable_refs=[f"{skill}-report"],
            )

        rejected = False
        try:
            second.record_review(
                "EXP-1",
                artifact_sha=artifact_sha,
                reviewed_sha=artifact_sha,
                reviewer_skill="themis-independent-pr-review",
                verdict="PASS",
                evidence=["self-attested attempt"],
                reviewer_execution_id=recovered.execution_id,
            )
        except st.StateError:
            rejected = True
        check(
            "review with orchestrator execution id is rejected by the independence gate",
            rejected,
            rejected,
        )

        second.record_review(
            "EXP-1",
            artifact_sha=artifact_sha,
            reviewed_sha=artifact_sha,
            reviewer_skill="themis-independent-pr-review",
            verdict="PASS",
            evidence=["themis review from a distinct child"],
            reviewer_execution_id="themis-child-0001",
        )
        check(
            "review is recorded from a distinct THEMIS child",
            store.tasks.get("EXP-1").status == st.AWAITING_VERIFICATION,
            store.tasks.get("EXP-1").status,
        )

        second.record_verification(
            "EXP-1",
            artifact_sha=artifact_sha,
            verified_sha=artifact_sha,
            verifier_skill="apollo-verification",
            verdict="PASS",
            evidence=["apollo verification from a distinct child"],
            completed_criteria=["evidence recorded"],
            verifier_execution_id="apollo-child-0001",
        )
        completed = second.complete_task(
            "EXP-1",
            artifact_sha=artifact_sha,
            evidence=["experiment evidence"],
        )
        check(
            "task completes through the gated evidence path",
            completed.status == st.COMPLETE,
            completed.status,
        )
        check(
            "completed task is not repeated",
            store.tasks.select_next(clock.now()) is None,
            store.tasks.select_next(clock.now()),
        )

        task = store.tasks.get("EXP-1")
        review = task.reviews[-1]
        verification = task.verifications[-1]

        finished = second.finish(reason="recovery experiment complete")
        check(
            "recovery checkpoint is written",
            bool(finished.get("checkpoint")) and Path(finished["checkpoint"]).exists(),
            finished.get("checkpoint"),
        )

        with tempfile.TemporaryDirectory() as raw_kill:
            kill = _run_kill_phase(Path(raw_kill), check)
        check("real-process kill phase passed", bool(kill.get("passed")), kill)

        evidence = {
            "experiment": "interruption-recovery",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "crashed_execution_id": crashed_execution,
            "recovered_execution_id": recovered.execution_id,
            "review": review,
            "verification": verification,
            "recovery": recovered.recovery,
            "lease_after_crash": lease_after_crash,
            "kill_recovery": kill,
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
