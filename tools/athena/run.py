"""Single bounded run entrypoint.

``RunController.run`` is the one entrypoint the automation invokes. It begins a
UoW, reconciles external state, checks resources, probes dispatch to every
Pantheon skill, dispatches at most one eligible task, and always finishes with a
checkpoint before the watchdog expires.
"""

from __future__ import annotations

from datetime import datetime

from . import state as st
from .clock import SystemClock
from .delegation import DelegationContract
from .errors import AthenaError, ConfigError, DeadlineExceeded
from .observability import Observability
from .reconcile import Reconciler
from .skills import SkillRegistry
from .state_export import export_state, recover_state
from .uow import RUN, UnitOfWork
from .watchdog import Watchdog


class RunController:
    def __init__(
        self,
        config,
        clock=None,
        uow=None,
        observability=None,
        reconciler=None,
        watchdog=None,
    ):
        self.config = config
        self.clock = clock or SystemClock()
        self.uow = uow or UnitOfWork(config, clock=self.clock)
        self.observability = observability or Observability(config, self.clock)
        self.reconciler = reconciler or Reconciler(config, self.clock)
        self.watchdog = watchdog or Watchdog(self.clock, config.harness_budget_seconds)

    def dispatch_probe(self, parent_deadline: str) -> list[dict]:
        """Probe dispatch readiness for every required skill.

        A contract that validates against the roster is necessary but not
        sufficient: a skill whose ``SKILL.md`` was deleted, emptied or lost its
        description cannot actually be dispatched. The probe therefore also
        checks on-disk readiness through the skill registry (ATH-AC-115).
        This proves readiness to dispatch, not invocation of the skill, and it
        persists nothing.
        """
        roster = set(self.config.required_skills)
        registry = SkillRegistry.discover(self.config.repo_root / ".agents" / "skills")
        results: list[dict] = []
        for skill in self.config.required_skills:
            contract = DelegationContract(
                task_id=f"probe::{skill}",
                skill=skill,
                objective="capability probe: validate dispatch contract",
                scope=["probe"],
                inputs=[],
                dependencies=[],
                deliverables=["validated dispatch contract"],
                acceptance_criteria=["contract validates against roster and deadline"],
                deadline=parent_deadline,
                required_evidence=["probe result"],
                reporting_format="json",
            )
            problems = contract.missing()
            if skill not in roster:
                problems.append("skill not in roster")
            installed = registry.skills.get(skill)
            if installed is None:
                problems.append("skill SKILL.md missing on disk")
            else:
                if not installed.description:
                    problems.append("skill has no description")
                if installed.bytes == 0:
                    problems.append("skill is empty")
            results.append(
                {"skill": skill, "dispatchable": not problems, "problems": problems}
            )
        return results

    def _contract_for(
        self,
        task: st.Task,
        parent_deadline: str,
        artifact_sha: str | None = None,
    ) -> DelegationContract:
        objective = task.description
        evidence = ["result report", "artifact reference"]
        if artifact_sha:
            objective = f"{task.description} (artifact {artifact_sha})"
            evidence = [
                f"result report bound to {artifact_sha}",
                f"artifact reference {artifact_sha}",
            ]
        return DelegationContract(
            task_id=task.task_id,
            skill=str(task.assigned_skill or ""),
            objective=objective,
            scope=task.acceptance_criteria or ["bounded task scope"],
            inputs=list(task.dependencies),
            dependencies=list(task.dependencies),
            deliverables=[f"result for {task.task_id}"],
            acceptance_criteria=task.acceptance_criteria or ["task objective met"],
            deadline=parent_deadline,
            required_evidence=evidence,
            reporting_format="markdown",
            artifact_sha=artifact_sha,
        )

    def _child_deadline(self, parent_deadline: str) -> str:
        """Clamp a child deadline to the watchdog budget (THEMIS F11).

        The UoW deadline and the watchdog budget are independent: a run started
        with a short explicit budget can otherwise hand a child a deadline that
        outlives the run, leaving a PENDING delegation behind as an active child.
        """
        candidate = parent_deadline
        budget_deadline = self.watchdog.child_deadline(self.watchdog.remaining_seconds())
        try:
            if datetime.fromisoformat(budget_deadline) < datetime.fromisoformat(
                parent_deadline
            ):
                candidate = budget_deadline
        except (TypeError, ValueError):
            return parent_deadline
        return candidate

    def _recover_durable_state(self) -> dict:
        """Restore missing durable state from the state branch before work starts.

        Local ``.athena/`` is authoritative during a run; recovery only fills
        gaps, so it never overwrites uncommitted state. Failure is recorded, not
        raised: a run with local state is still viable.
        """
        try:
            result = recover_state(self.config)
        except Exception as exc:  # durability is best-effort at the boundary
            self.observability.emit("STATE_RECOVERY_FAILED", error=repr(exc))
            return {"available": False, "error": repr(exc)}
        if result.get("written"):
            self.observability.emit(
                "STATE_RECOVERED",
                branch=result.get("branch"),
                files=len(result["written"]),
            )
        return result

    def _export_durable_state(self, execution_id: str) -> dict:
        """Commit the finished state to the state branch.

        The export writes a local ``athena/state`` ref only; pushing that branch
        is the automation/operator step, because the engine holds no push
        capability (see the guide's durable-state section).
        """
        try:
            result = export_state(
                self.config, message=f"athena: run {execution_id} checkpoint"
            )
        except Exception as exc:
            self.observability.emit("STATE_EXPORT_FAILED", error=repr(exc))
            return {"exported": False, "error": repr(exc)}
        self.observability.emit(
            "STATE_EXPORTED", branch=result.get("branch"), commit=result.get("commit")
        )
        result["exported"] = True
        return result

    def run(
        self,
        *,
        objective: str = "",
        slot: str | None = None,
        budget_seconds: int | None = None,
        pr_number: int = 81,
    ) -> dict:
        if budget_seconds is not None:
            if budget_seconds <= 0:
                raise ConfigError(
                    "watchdog budget must be a positive number of seconds; "
                    f"got {budget_seconds}"
                )
            # A caller-supplied budget must never exceed the harness budget, or
            # a hung run could be reclaimed before it checkpoints.
            self.watchdog = Watchdog(
                self.clock, min(budget_seconds, self.config.harness_budget_seconds)
            )
        self.watchdog.start()
        report: dict = {"status": "UNKNOWN", "objective": objective, "phases": []}
        report["durable_recovery"] = self._recover_durable_state()
        self.observability.emit(
            "RUN_STARTED", objective=objective, budget_seconds=self.watchdog.budget_seconds
        )

        begin = self.uow.begin(slot=slot, objective=objective)
        execution_id = begin.execution_id
        report["execution_id"] = execution_id
        report["begin_status"] = begin.status
        report["phases"].append({"phase": "RECOVERY", "status": begin.status})

        if begin.status != RUN:
            self.observability.emit(
                "RUN_NOT_RUNNABLE",
                execution_id=execution_id,
                status=begin.status,
                reason=begin.reason,
            )
            report.update(
                {
                    "status": begin.status,
                    "reason": begin.reason,
                    "signals": self.observability.signals(
                        execution_id=execution_id, watchdog=self.watchdog
                    ),
                }
            )
            return report

        try:
            return self._execute(
                report=report,
                execution_id=execution_id,
                begin=begin,
                pr_number=pr_number,
            )
        except BaseException as exc:
            if isinstance(exc, DeadlineExceeded):
                self.observability.emit(
                    "RUN_DEADLINE_EXCEEDED",
                    execution_id=execution_id,
                    reason=str(exc),
                )
            self.observability.emit(
                "RUN_ABORTED", execution_id=execution_id, error=repr(exc)
            )
            report["status"] = "ERROR"
            report["error"] = repr(exc)
            report["phases"].append({"phase": "FAILURE", "status": "aborted"})
            try:
                report["finish"] = self.uow.finish(
                    reason=f"aborted on {type(exc).__name__}: {exc}",
                    next_action=(
                        "inspect the recorded failure and resume from the checkpoint"
                    ),
                )
                report["phases"].append({"phase": "CHECKPOINT", "status": "recovered"})
            except Exception as finish_exc:  # recovery must not mask the cause
                report["finish_error"] = repr(finish_exc)
                self.uow.lock.release()
            report["elapsed_seconds"] = round(self.watchdog.elapsed_seconds(), 3)
            report["signals"] = self.observability.signals(
                execution_id=execution_id, watchdog=self.watchdog
            )
            raise

    def _execute(
        self, *, report: dict, execution_id: str, begin, pr_number: int
    ) -> dict:
        try:
            self.watchdog.check("reconciliation")
            reconciliation = self.reconciler.reconcile(pr_number=pr_number)
            self.observability.emit(
                "RECONCILED",
                execution_id=execution_id,
                github_available=reconciliation["github"]["available"],
                open_owner_decisions=reconciliation["owner_decisions"]["open"],
                dirty=reconciliation["repository"]["dirty"],
            )
            report["reconciliation"] = reconciliation
        except DeadlineExceeded as exc:
            report["reconciliation"] = {"skipped": str(exc)}
            self.observability.emit(
                "RUN_DEADLINE_EXCEEDED",
                execution_id=execution_id,
                phase="reconciliation",
                reason=str(exc),
            )
        report["phases"].append({"phase": "PLANNING", "status": "done"})

        resources = self.uow.resources.check(
            self.config.repo_root,
            active_children=len(self.uow.store.delegations.active()),
        ).to_dict()
        report["resources"] = resources
        if resources["blockers"]:
            self.observability.emit(
                "RESOURCE_BLOCKED", execution_id=execution_id, blockers=resources["blockers"]
            )
            self.observability.emit(
                "UOW_BLOCKED",
                execution_id=execution_id,
                kind="blocked",
                reason="resource threshold exceeded mid-run",
                blockers=resources["blockers"],
            )

        adjudication = self.uow.adjudication_summary()
        report["adjudication"] = adjudication
        self.observability.emit(
            "ADJUDICATION_STATE",
            execution_id=execution_id,
            pending=adjudication["pending"],
            owner_decisions_required=adjudication["owner_decisions_required"],
            blocking=adjudication["blocking"],
        )
        if adjudication["owner_decisions_required"]:
            self.observability.emit(
                "OWNER_DECISION_PENDING",
                execution_id=execution_id,
                count=adjudication["owner_decisions_required"],
            )

        probe = self.dispatch_probe(begin.state.uow_deadline)
        report["dispatch_probe"] = probe
        self.observability.emit(
            "DISPATCH_PROBE",
            execution_id=execution_id,
            total=len(probe),
            dispatchable=sum(item["dispatchable"] for item in probe),
        )

        task = self.uow.select_task()
        report["task_selected"] = task.task_id if task else None
        adjudication_blocked: dict | None = None
        # Selection already skips held work. Surface every live hold so a run
        # with nothing else eligible is reported as adjudication-blocked, not
        # idle, while other eligible work still dispatches.
        tasks = self.uow.store.tasks.load()
        held_task_ids = sorted(
            tid
            for tid in self.uow.adjudication.held_task_ids()
            if tid in tasks and tasks[tid].status not in st.TERMINAL_STATUSES
        )
        report["adjudication_held"] = held_task_ids
        if task is None and held_task_ids:
            decision = None
            for tid in held_task_ids:
                decision = (
                    self.uow.adjudication.pending_decision(tid)
                    or self.uow.adjudication.blocking_decision(tid)
                )
                if decision is not None:
                    break
            if decision is not None:
                disposition = (
                    "PENDING" if decision.status == "PENDING" else decision.disposition
                )
                adjudication_blocked = {
                    "task_id": decision.task_id,
                    "decision_id": decision.decision_id,
                    "disposition": disposition,
                }
                report["adjudication_blocked"] = adjudication_blocked
                self.observability.emit(
                    "ADJUDICATION_HELD",
                    execution_id=execution_id,
                    task_id=decision.task_id,
                    decision_id=decision.decision_id,
                    disposition=disposition,
                )
        deferred_for_review: str | None = None
        if task is not None and not task.can_delegate():
            # Review/verification work cannot be re-delegated as implementation.
            # Record it as deferred and look for other delegatable work instead.
            deferred_for_review = task.task_id
            report["deferred_for_review"] = deferred_for_review
            self.observability.emit(
                "DELEGATION_DEFERRED",
                execution_id=execution_id,
                task_id=task.task_id,
                status=task.status,
            )
            task = self.uow.select_task(delegatable_only=True)
            report["dispatch_task"] = task.task_id if task else None
        dispatched: dict | None = None
        dispatch_failed = False
        dispatch_skipped = False
        probe_by_skill = {item["skill"]: item for item in probe}
        if task is not None and not resources["blockers"]:
            readiness = probe_by_skill.get(task.assigned_skill or "")
            if readiness is None or not readiness["dispatchable"]:
                # The probe is a control, not a report: dispatching to a skill it
                # just declared non-dispatchable would make the evidence advisory
                # (THEMIS F2). Fail the dispatch instead of creating the delegation.
                dispatch_failed = True
                reason = "selected skill is not dispatchable"
                if readiness is not None and readiness["problems"]:
                    reason += ": " + "; ".join(readiness["problems"])
                dispatched = {"task_id": task.task_id, "failed": reason}
                self.observability.emit(
                    "DELEGATION_FAILED",
                    execution_id=execution_id,
                    task_id=task.task_id,
                    skill=task.assigned_skill,
                    reason=reason,
                )
        if task is not None and not resources["blockers"] and not dispatch_failed:
            try:
                self.watchdog.check("dispatch")
                self.uow.adopt_task(task.task_id)
                artifact_sha = self.uow.repo.capture().head_sha
                contract = self._contract_for(
                    task, self._child_deadline(begin.state.uow_deadline), artifact_sha
                )
                delegation = self.uow.delegate(contract)
                dispatched = delegation.to_dict()
                self.observability.emit(
                    "DELEGATED",
                    execution_id=execution_id,
                    task_id=task.task_id,
                    skill=contract.skill,
                )
            except DeadlineExceeded as exc:
                dispatch_skipped = True
                dispatched = {"task_id": task.task_id, "skipped": str(exc)}
                self.observability.emit(
                    "DELEGATION_SKIPPED",
                    execution_id=execution_id,
                    task_id=task.task_id,
                    reason=str(exc),
                )
                self.observability.emit(
                    "RUN_DEADLINE_EXCEEDED",
                    execution_id=execution_id,
                    phase="dispatch",
                    reason=str(exc),
                )
            except AthenaError as exc:
                dispatch_failed = True
                dispatched = {"task_id": task.task_id, "failed": str(exc)}
                self.observability.emit(
                    "DELEGATION_FAILED",
                    execution_id=execution_id,
                    task_id=task.task_id,
                    reason=str(exc),
                )
        report["dispatched"] = dispatched
        report["phases"].append({"phase": "EXECUTION", "status": "done"})

        if task is not None:
            next_action = f"collect result for {task.task_id}"
        elif adjudication_blocked:
            next_action = (
                f"resolve ZEUS adjudication "
                f"{adjudication_blocked['decision_id']} before resuming "
                f"{adjudication_blocked['task_id']}"
            )
        elif deferred_for_review:
            next_action = f"obtain independent review for {deferred_for_review}"
        else:
            next_action = "select eligible work"
        finish = self.uow.finish(reason="bounded run complete", next_action=next_action)
        report["finish"] = finish
        report["phases"].append({"phase": "CHECKPOINT", "status": "done"})
        report["durable_export"] = self._export_durable_state(execution_id)
        # The completion verdict must reflect whether the bounded run stayed within
        # its budget. A run whose watchdog expired must never report a productive
        # status (COMPLETE, or even BLOCKED): the deadline breach is the more severe
        # truth. Detect it here, at the single completion point, in addition to the
        # earlier check() calls at reconciliation and dispatch.
        blocked = bool(resources["blockers"])
        if self.watchdog.expired or dispatch_skipped:
            report["status"] = "RUN_DEADLINE_EXCEEDED"
            self.observability.emit(
                "RUN_DEADLINE_EXCEEDED",
                execution_id=execution_id,
                phase="completion",
                reason=(
                    "watchdog expired before the run reported completion"
                    if self.watchdog.expired
                    else "dispatch was skipped because the deadline had passed"
                ),
                elapsed_seconds=round(self.watchdog.elapsed_seconds(), 3),
                budget_seconds=self.watchdog.budget_seconds,
            )
        elif blocked:
            report["status"] = "BLOCKED"
        elif adjudication_blocked:
            report["status"] = "ADJUDICATION_BLOCKED"
        elif dispatch_failed:
            report["status"] = "DISPATCH_FAILED"
        elif deferred_for_review and task is None:
            report["status"] = "AWAITING_REVIEW"
        elif task is None:
            # A bounded run that selected and dispatched no work has not
            # produced anything: reporting COMPLETE would overstate the outcome.
            report["status"] = "IDLE"
        else:
            report["status"] = "COMPLETE"
        report["elapsed_seconds"] = round(self.watchdog.elapsed_seconds(), 3)
        report["signals"] = self.observability.signals(
            execution_id=execution_id, watchdog=self.watchdog
        )
        self.observability.emit(
            "RUN_FINISHED", execution_id=execution_id, status=report["status"]
        )
        return report
