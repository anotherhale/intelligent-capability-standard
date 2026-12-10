"""Command-line interface used by the automation and by tests.

Every command prints a single JSON object to stdout so an agent can consume it
without parsing prose.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import state as st
from .adjudication import (
    PROHIBITED_ACTIONS,
    AdjudicationService,
    prohibited_action_vocabulary,
)
from .authority import AuthorityGuard
from .config import AthenaConfig
from .delegation import DelegationContract
from .errors import AthenaError
from .locks import ExecutionLock
from .observability import Observability
from .reconcile import Reconciler
from .recovery import RecoveryService
from .repo import RepoInspector
from .resources import ResourceMonitor
from .run import RunController
from .scheduler import parse_cron, validate_schedule
from .skills import SkillRegistry
from .store import atomic_write_text
from .uow import UnitOfWork


def _config(args) -> AthenaConfig:
    repo = Path(args.repo).resolve()
    return AthenaConfig.load(
        repo_root=repo,
        state_root=args.state_dir,
    )


def _uow(config: AthenaConfig) -> UnitOfWork:
    uow = UnitOfWork(config)
    uow.adopt_active_execution()
    return uow


def _print(data: dict) -> None:
    print(json.dumps(data, indent=2, sort_keys=True))


def _split_values(values: list[str] | None) -> list[str] | None:
    """Accept repeated flags and comma-separated values interchangeably."""
    if values is None:
        return None
    out: list[str] = []
    for value in values:
        out.extend(part.strip() for part in str(value).split(",") if part.strip())
    return out


def cmd_init(args) -> int:
    config = _config(args)
    config.ensure_dirs()
    config_path = config.repo_root / ".athena" / "config.json"
    if args.write_config and not config_path.exists():
        config_path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(
            config_path,
            json.dumps(config.to_dict(), indent=2, sort_keys=True) + "\n",
        )
    registry = SkillRegistry.discover(config.repo_root / ".agents" / "skills")
    problems = registry.validate(config.required_skills)
    _print(
        {
            "ok": not problems,
            "repo_root": str(config.repo_root),
            "state_root": str(config.state_root),
            "config_path": str(config_path),
            "schedule": config.schedule,
            "skills": registry.names(),
            "skill_problems": problems,
        }
    )
    return 0 if not problems else 1


def cmd_skills(args) -> int:
    config = _config(args)
    skills_root = config.repo_root / ".agents" / "skills"
    registry = SkillRegistry.discover(skills_root)
    problems = registry.validate(config.required_skills)
    adjudication_problems = registry.validate(config.adjudication_skills)
    _print(
        {
            "ok": not problems and not adjudication_problems,
            "required": list(config.required_skills),
            "adjudication": list(config.adjudication_skills),
            "discovered": [s.to_dict() for s in registry.skills.values()],
            "problems": problems,
            "adjudication_problems": adjudication_problems,
        }
    )
    return 0 if not problems and not adjudication_problems else 1


def cmd_schedule(args) -> int:
    schedule = parse_cron(args.expression)
    if args.validate:
        validate_schedule(args.expression)
    _print(
        {
            "ok": True,
            "schedule": schedule.to_dict(),
            "next": schedule.next_occurrence(datetime.now(timezone.utc)).isoformat(),
        }
    )
    return 0


def cmd_begin(args) -> int:
    config = _config(args)
    uow = _uow(config)
    result = uow.begin(slot=args.slot, objective=args.objective or "")
    payload = result.to_dict()
    if result.status == "RUN":
        brief = uow.recovery.brief(result.execution_id, recovery=result.recovery)
        payload["recovery_brief"] = brief.to_dict()
        payload["recovery_brief_markdown"] = brief.render_markdown()
        payload["remaining_seconds"] = uow.remaining_seconds()
        payload["phase"] = uow.current().phase
        _write_active_plan(config, result, brief.render_markdown())
    _print(payload)
    return 0 if result.status in ("RUN", "DEFERRED", "BLOCKED") else 1


def _write_active_plan(config: AthenaConfig, result, brief_markdown: str) -> None:

    state = result.state
    text = "\n".join(
        [
            "# ACTIVE UoW",
            "",
            f"- Execution ID: `{result.execution_id}`",
            f"- Slot: `{result.slot}`",
            f"- Start: {state.uow_start if state else 'unknown'}",
            f"- Deadline: {state.uow_deadline if state else 'unknown'}",
            f"- Objective: {state.objective if state else ''}",
            f"- Phase: {state.phase if state else 'RECOVERY'}",
            "",
            brief_markdown,
            "",
            "## Lifecycle",
            "",
            "1. RECOVERY (0-3 min): acquire lock, recover checkpoint, reconcile repo/GitHub.",
            "2. PLANNING (3-5 min): METIS selects eligible work and bounds the plan.",
            "3. EXECUTION (5-18 min): delegate to specialists within the deadline.",
            "4. EVALUATION (18-21 min): THEMIS and APOLLO bind evidence to the artifact SHA.",
            "5. CHECKPOINT (21-25 min): persist state and release the lock. Mandatory.",
            "",
        ]
    )
    text = "\n".join(line.rstrip() for line in text.splitlines()) + "\n"
    atomic_write_text(config.active_plan_path, text)


def cmd_finish(args) -> int:
    config = _config(args)
    uow = _uow(config)
    result = uow.finish(
        reason=args.reason,
        end_sha=args.end_sha,
        branch=args.branch,
        next_action=args.next_action,
        evidence=args.evidence,
        themis=args.themis,
        apollo=args.apollo,
        hermes=args.hermes,
        authority_exceptions=args.authority_exceptions,
        resource_warnings=args.resource_warnings,
    )
    _print(result)
    return 0


def cmd_release(args) -> int:
    config = _config(args)
    lock = ExecutionLock(
        config.lock_path,
        clock=_clock(),
        lease_seconds=config.lock_lease_seconds,
        stale_grace_seconds=config.stale_lock_grace_seconds,
    )
    info = lock.force_release(reason=args.reason, force=args.force)
    _print({"ok": True, "lock": info})
    return 0


def cmd_status(args) -> int:
    config = _config(args)
    _print(_uow(config).status())
    return 0


def cmd_recover(args) -> int:
    config = _config(args)
    store = st.StateStore(config)
    service = RecoveryService(config, store, _clock(), RepoInspector(config.repo_root))
    brief = service.brief(args.execution_id or "PREVIEW")
    payload = brief.to_dict()
    if args.markdown:
        payload["markdown"] = brief.render_markdown()
    _print(payload)
    return 0


def _clock():
    from .clock import SystemClock

    return SystemClock()


def cmd_task_add(args) -> int:
    config = _config(args)
    store = st.StateStore(config)
    existing = store.tasks.load().get(args.task_id)
    # Re-adding a live task must not silently relabel its author via the CLI default.
    skill = args.skill or (
        existing.assigned_skill if existing else "athena-coordination"
    )
    task = st.Task(
        task_id=args.task_id,
        description=args.description,
        origin=args.origin,
        objective_alignment=args.objective_alignment,
        priority=args.priority,
        dependencies=args.dep or [],
        assigned_skill=skill,
        status=st.READY if args.ready else st.DISCOVERED,
        acceptance_criteria=args.criterion or [],
        next_action=args.next_action,
    )
    store.tasks.upsert(task)
    _print({"ok": True, "task": task.to_dict()})
    return 0


def cmd_task_list(args) -> int:
    config = _config(args)
    store = st.StateStore(config)
    tasks = store.tasks.load()
    if args.status:
        tasks = {k: v for k, v in tasks.items() if v.status == args.status}
    _print({"ok": True, "tasks": [t.to_dict() for t in tasks.values()]})
    return 0


def cmd_task_transition(args) -> int:
    config = _config(args)
    store = st.StateStore(config)
    blocker = json.loads(args.blocker) if args.blocker else None
    task = store.tasks.transition(
        args.task_id,
        args.status,
        execution_id=args.execution_id,
        artifact_sha=args.sha,
        evidence=args.evidence or [],
        blocker=blocker,
        next_action=args.next_action,
        completed_criteria=args.completed_criterion or [],
        assigned_skill=args.skill,
    )
    _print({"ok": True, "task": task.to_dict()})
    return 0


def cmd_task_select(args) -> int:
    config = _config(args)
    task = _uow(config).select_task()
    _print({"ok": True, "task": task.to_dict() if task else None})
    return 0


def cmd_task_reopen(args) -> int:
    config = _config(args)
    store = st.StateStore(config)
    task = store.tasks.reopen(
        args.task_id,
        reason=args.reason,
        execution_id=args.execution_id,
        artifact_sha=args.sha,
        evidence=args.evidence or [],
        next_action=args.next_action,
    )
    _print({"ok": True, "task": task.to_dict()})
    return 0


def cmd_delegate(args) -> int:
    config = _config(args)
    uow = _uow(config)
    contract = DelegationContract(
        task_id=args.task_id,
        skill=args.skill,
        objective=args.objective,
        scope=args.scope or [],
        inputs=args.input or [],
        dependencies=args.dep or [],
        deliverables=args.deliverable or [],
        acceptance_criteria=args.criterion or [],
        deadline=args.deadline,
        required_evidence=args.evidence or [],
        reporting_format=args.reporting_format,
    )
    delegation = uow.delegate(contract, child_execution_id=args.child_execution_id)
    _print({"ok": True, "delegation": delegation.to_dict()})
    return 0


def cmd_delegation_result(args) -> int:
    config = _config(args)
    uow = _uow(config)
    delegation = uow.record_delegation_result(
        args.task_id,
        args.result,
        parent_execution_id=args.parent_execution_id,
        deliverable_refs=args.deliverable or [],
        evidence=args.evidence or [],
        child_execution_id=args.child_execution_id,
        notes=args.notes,
        artifact_sha=args.sha,
    )
    _print({"ok": True, "delegation": delegation.to_dict()})
    return 0


def cmd_review(args) -> int:
    config = _config(args)
    uow = _uow(config)
    task = uow.record_review(
        args.task_id,
        artifact_sha=args.sha,
        reviewed_sha=args.reviewed_sha,
        reviewer_skill=args.skill,
        verdict=args.verdict,
        evidence=args.evidence or [],
        artifact_author_skill=args.author,
        reviewer_execution_id=args.reviewer_execution_id,
    )
    _print({"ok": True, "task": task.to_dict()})
    return 0


def cmd_verify(args) -> int:
    config = _config(args)
    uow = _uow(config)
    task = uow.record_verification(
        args.task_id,
        artifact_sha=args.sha,
        verified_sha=args.verified_sha,
        verifier_skill=args.skill,
        verdict=args.verdict,
        evidence=args.evidence or [],
        completed_criteria=args.completed_criterion or [],
        verifier_execution_id=args.verifier_execution_id,
    )
    _print({"ok": True, "task": task.to_dict()})
    return 0


def cmd_complete(args) -> int:
    config = _config(args)
    uow = _uow(config)
    task = uow.complete_task(args.task_id, artifact_sha=args.sha, evidence=args.evidence or [])
    _print({"ok": True, "task": task.to_dict()})
    return 0


def cmd_run(args) -> int:
    config = _config(args)
    payload = RunController(config).run(
        objective=args.objective or "",
        slot=args.slot,
        budget_seconds=args.budget,
        pr_number=args.pr,
    )
    _print(payload)
    return (
        0
        if payload.get("status") in ("COMPLETE", "DEFERRED", "BLOCKED", "AWAITING_REVIEW")
        else 1
    )


def cmd_observe(args) -> int:
    config = _config(args)
    observability = Observability(config, _clock())
    store = st.StateStore(config)
    current = store.load_current()
    # Default the health view to the current execution so a severe event from an
    # earlier run cannot keep a healthy UoW reported BLOCKED.
    scope = args.execution_id or (current.execution_id if current is not None else None)
    payload = observability.signals(execution_id=scope, current=current)
    # Resource signals are live probes, not event-derived telemetry, so they are
    # added to the CLI view rather than to the derived signal file.
    payload["resources"] = ResourceMonitor(config).check().to_dict()
    if args.events:
        payload["events"] = observability.events(scope)
    _print(payload)
    return 0


def cmd_reconcile(args) -> int:
    config = _config(args)
    result = Reconciler(config, _clock()).reconcile(pr_number=args.pr)
    Observability(config, _clock()).emit(
        "RECONCILED",
        execution_id=_uow(config).execution_id,
        github_available=result["github"]["available"],
        open_owner_decisions=result["owner_decisions"]["open"],
        dirty=result["repository"]["dirty"],
    )
    _print(result)
    return 0


def cmd_state_export(args) -> int:
    from .state_export import export_state

    config = _config(args)
    _print(export_state(config, message=args.message))
    return 0


def cmd_state_recover(args) -> int:
    from .state_export import recover_state

    config = _config(args)
    _print(recover_state(config, overwrite=args.overwrite))
    return 0


def cmd_experiment(args) -> int:
    from .experiments.interruption_recovery import run_experiment

    payload = run_experiment()
    if args.out:
        atomic_write_text(
            Path(args.out), json.dumps(payload, indent=2, sort_keys=True) + "\n"
        )
    _print(payload)
    return 0 if payload.get("passed") else 1


def cmd_authority_check(args) -> int:
    config = _config(args)
    guard = AuthorityGuard(config)
    result: dict = {"ok": True}
    # Every requested probe must be able to report its own violation. Reporting
    # only the last one would let a permitted ZEUS action mask a denied merge
    # (ATH-AC-92).
    violations: list[str] = []
    if args.merge:
        try:
            guard.assert_merge_allowed(None)
        except AthenaError as exc:
            violations.append(str(exc))
    if args.paths:
        try:
            guard.assert_paths_allowed(args.paths)
        except AthenaError as exc:
            violations.append(str(exc))
    if args.zeus_action:
        requested = [a.strip().lower() for a in args.zeus_action]
        # The service screens prose variants ("force push", "merging"); the CLI
        # must apply the same vocabulary or it green-lights an action the service
        # would reject (THEMIS F8).
        prohibited = sorted(
            (set(requested) & set(PROHIBITED_ACTIONS))
            | set(prohibited_action_vocabulary(requested))
        )
        if prohibited:
            violations.append(
                "a ZEUS adjudication cannot authorize or waive: "
                f"{prohibited}; technical adjudication is not integration authority"
            )
        else:
            result["zeus_actions"] = list(args.zeus_action)
            result["note"] = "no prohibited authorization requested"
    if violations:
        result["ok"] = False
        result["violation"] = "; ".join(violations)
        result["violations"] = violations
    _print(result)
    return 0 if result["ok"] else 2


def cmd_zeus_request(args) -> int:
    config = _config(args)
    service = AdjudicationService(config)
    record = service.request(
        question=args.question,
        scope=args.scope or [],
        classification=args.classification,
        authority_class=args.authority_class,
        options=_split_values(args.options) or [],
        governing_sources=args.governing_sources or [],
        evidence=args.evidence or [],
        task_id=args.task,
        pr_number=args.pr,
        artifact_sha=args.artifact_sha,
        requester_execution_id=args.execution_id,
    )
    _print({"ok": True, "decision": record.to_dict()})
    return 0


def cmd_zeus_decide(args) -> int:
    config = _config(args)
    service = AdjudicationService(config)
    record = service.decide(
        args.decision_id,
        disposition=args.disposition,
        adjudicator_execution_id=args.adjudicator,
        rationale=args.rationale or "",
        selected_option=args.option,
        evidence=args.evidence or [],
        conditions=args.conditions or [],
        dissent=args.dissent or [],
        follow_up=args.follow_up or [],
        actions=args.action or [],
    )
    _print({"ok": True, "decision": record.to_dict()})
    return 0


def cmd_zeus_escalate(args) -> int:
    config = _config(args)
    service = AdjudicationService(config)
    record = service.escalate_owner(
        args.decision_id,
        adjudicator_execution_id=args.adjudicator,
        rationale=args.rationale,
        options=_split_values(args.options) or [],
        recommendation=args.recommendation,
        evidence=args.evidence or [],
        authority_reason=args.authority_reason or "",
    )
    _print({"ok": True, "decision": record.to_dict()})
    return 0


def cmd_zeus_list(args) -> int:
    config = _config(args)
    service = AdjudicationService(config)
    if args.decision_id:
        _print({"ok": True, "decision": service.get(args.decision_id).to_dict()})
        return 0
    summary = service.summary()
    if not args.verbose:
        summary.pop("records", None)
    _print({"ok": True, "summary": summary})
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="athena", description="ATHENA orchestration engine")
    parser.add_argument("--repo", default=".", help="repository root (default: cwd)")
    parser.add_argument(
        "--state-dir",
        default=None,
        help="durable state directory (default: $ATHENA_STATE_DIR or <repo>/.athena)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="create durable state directories")
    init.add_argument("--write-config", action="store_true")
    init.set_defaults(func=cmd_init)

    skills = sub.add_parser("skills", help="list and validate Pantheon skills")
    skills.set_defaults(func=cmd_skills)

    schedule = sub.add_parser("schedule", help="validate a cron schedule")
    schedule.add_argument("--expression", default="*/30 * * * *")
    schedule.add_argument("--validate", action="store_true")
    schedule.set_defaults(func=cmd_schedule)

    begin = sub.add_parser("begin", help="begin a unit of work")
    begin.add_argument("--slot", default=None)
    begin.add_argument("--objective", default="")
    begin.set_defaults(func=cmd_begin)

    finish = sub.add_parser("finish", help="checkpoint and release the unit of work")
    finish.add_argument("--reason", default="UoW complete")
    finish.add_argument("--end-sha", default=None)
    finish.add_argument("--branch", default=None)
    finish.add_argument("--next-action", default=None)
    finish.add_argument(
        "--evidence",
        action="append",
        default=None,
        help="evidence obtained this UoW; repeat the flag to record each item",
    )
    finish.add_argument("--themis", default="not run this UoW")
    finish.add_argument("--apollo", default="not run this UoW")
    finish.add_argument("--hermes", default="not run this UoW")
    finish.add_argument("--authority-exceptions", default="none")
    finish.add_argument("--resource-warnings", default="none")
    finish.set_defaults(func=cmd_finish)

    release = sub.add_parser("release", help="release a lock left by a dead invocation")
    release.add_argument("--reason", default="operator release")
    release.add_argument("--force", action="store_true")
    release.set_defaults(func=cmd_release)

    status = sub.add_parser("status", help="show current state")
    status.set_defaults(func=cmd_status)

    recover = sub.add_parser("recover", help="render the recovery brief")
    recover.add_argument("--execution-id", default=None)
    recover.add_argument("--markdown", action="store_true")
    recover.set_defaults(func=cmd_recover)

    task = sub.add_parser("task", help="task ledger operations")
    task_sub = task.add_subparsers(dest="task_command", required=True)
    add = task_sub.add_parser("add")
    add.add_argument("--task-id", required=True)
    add.add_argument("--description", required=True)
    add.add_argument("--origin", default="")
    add.add_argument("--objective-alignment", default="")
    add.add_argument("--priority", type=int, default=3)
    add.add_argument("--dep", action="append")
    add.add_argument("--skill", default=None)
    add.add_argument("--criterion", action="append")
    add.add_argument("--next-action", default=None)
    add.add_argument("--ready", action="store_true")
    add.set_defaults(func=cmd_task_add)

    listing = task_sub.add_parser("list")
    listing.add_argument("--status", default=None)
    listing.set_defaults(func=cmd_task_list)

    transition = task_sub.add_parser("transition")
    transition.add_argument("--task-id", required=True)
    transition.add_argument("--status", required=True, choices=list(st.TASK_STATUSES))
    transition.add_argument("--execution-id", default=None)
    transition.add_argument("--sha", default=None)
    transition.add_argument("--evidence", action="append")
    transition.add_argument("--blocker", default=None, help="JSON blocker object")
    transition.add_argument("--next-action", default=None)
    transition.add_argument("--completed-criterion", action="append")
    transition.add_argument("--skill", default=None)
    transition.set_defaults(func=cmd_task_transition)

    reopen = task_sub.add_parser("reopen")
    reopen.add_argument("--task-id", required=True)
    reopen.add_argument("--reason", required=True)
    reopen.add_argument("--execution-id", default=None)
    reopen.add_argument("--sha", default=None)
    reopen.add_argument("--evidence", action="append")
    reopen.add_argument("--next-action", default=None)
    reopen.set_defaults(func=cmd_task_reopen)

    select = task_sub.add_parser("select")
    select.set_defaults(func=cmd_task_select)

    delegate = sub.add_parser("delegate", help="dispatch a bounded delegation")
    delegate.add_argument("--task-id", required=True)
    delegate.add_argument("--skill", required=True)
    delegate.add_argument("--objective", required=True)
    delegate.add_argument("--scope", action="append")
    delegate.add_argument("--input", action="append")
    delegate.add_argument("--dep", action="append")
    delegate.add_argument("--deliverable", action="append")
    delegate.add_argument("--criterion", action="append")
    delegate.add_argument("--deadline", required=True)
    delegate.add_argument("--evidence", action="append")
    delegate.add_argument("--reporting-format", default="markdown")
    delegate.add_argument("--child-execution-id", default=None)
    delegate.set_defaults(func=cmd_delegate)

    result = sub.add_parser("delegation-result", help="record a child result")
    result.add_argument("--task-id", required=True)
    result.add_argument("--result", required=True, choices=list(st.RESULT_STATUSES))
    result.add_argument("--deliverable", action="append")
    result.add_argument("--evidence", action="append")
    result.add_argument("--child-execution-id", default=None)
    result.add_argument(
        "--parent-execution-id",
        default=None,
        help="owning execution id (default: the current UoW)",
    )
    result.add_argument("--notes", default=None)
    result.add_argument("--sha", default=None)
    result.set_defaults(func=cmd_delegation_result)

    review = sub.add_parser("review", help="record THEMIS review evidence")
    review.add_argument("--task-id", required=True)
    review.add_argument("--sha", required=True)
    review.add_argument("--reviewed-sha", required=True)
    review.add_argument("--skill", default="themis-independent-pr-review")
    review.add_argument("--author", default=None, help="skill that produced the artifact")
    review.add_argument("--verdict", required=True)
    review.add_argument("--evidence", action="append")
    review.add_argument(
        "--reviewer-execution-id",
        required=True,
        help="delegated child execution that produced the review (must be distinct)",
    )
    review.set_defaults(func=cmd_review)

    verify = sub.add_parser("verify", help="record APOLLO verification evidence")
    verify.add_argument("--task-id", required=True)
    verify.add_argument("--sha", required=True)
    verify.add_argument("--verified-sha", required=True)
    verify.add_argument("--skill", default="apollo-verification")
    verify.add_argument("--verdict", required=True)
    verify.add_argument("--evidence", action="append")
    verify.add_argument("--completed-criterion", action="append")
    verify.add_argument(
        "--verifier-execution-id",
        required=True,
        help="delegated child execution that produced the verification (must be distinct)",
    )
    verify.set_defaults(func=cmd_verify)

    complete = sub.add_parser("complete", help="complete a task with evidence")
    complete.add_argument("--task-id", required=True)
    complete.add_argument("--sha", required=True)
    complete.add_argument("--evidence", action="append")
    complete.set_defaults(func=cmd_complete)

    run = sub.add_parser("run", help="single bounded run entrypoint with watchdog")
    run.add_argument("--objective", default="")
    run.add_argument("--slot", default=None)
    run.add_argument("--budget", type=int, default=None, help="watchdog budget seconds")
    run.add_argument("--pr", type=int, default=81)
    run.set_defaults(func=cmd_run)

    observe = sub.add_parser("observe", help="emit ARGUS signals")
    observe.add_argument("--execution-id", default=None)
    observe.add_argument("--events", action="store_true")
    observe.set_defaults(func=cmd_observe)

    reconcile = sub.add_parser("reconcile", help="reconcile GitHub and owner decisions")
    reconcile.add_argument("--pr", type=int, default=81)
    reconcile.set_defaults(func=cmd_reconcile)

    state = sub.add_parser("state", help="export or recover durable state")
    state_sub = state.add_subparsers(dest="state_command", required=True)
    export = state_sub.add_parser("export", help="commit state to the state branch")
    export.add_argument("--message", default=None)
    export.set_defaults(func=cmd_state_export)
    restore = state_sub.add_parser("recover", help="restore state from the state branch")
    restore.add_argument("--overwrite", action="store_true")
    restore.set_defaults(func=cmd_state_recover)

    experiment = sub.add_parser("experiment", help="run the interruption/recovery experiment")
    experiment.add_argument("--out", default=None)
    experiment.set_defaults(func=cmd_experiment)

    authority = sub.add_parser("authority-check", help="probe authority boundaries")
    authority.add_argument("--merge", action="store_true")
    authority.add_argument("--paths", nargs="*")
    authority.add_argument(
        "--zeus-action",
        action="append",
        default=None,
        help="probe whether a ZEUS adjudication may authorize this action",
    )
    authority.set_defaults(func=cmd_authority_check)

    zeus = sub.add_parser("zeus", help="ZEUS adjudication records and workflow")
    zeus_sub = zeus.add_subparsers(dest="zeus_command", required=True)

    zrequest = zeus_sub.add_parser("request", help="open a bounded decision request")
    zrequest.add_argument("--question", required=True)
    zrequest.add_argument("--scope", action="append", default=None)
    zrequest.add_argument(
        "--classification",
        default="architecture",
        help="routine-implementation | architecture | project-direction | "
        "pr-disposition | reserved",
    )
    zrequest.add_argument(
        "--authority-class",
        default="delegated",
        help="delegated (ZEUS may decide) or owner (reserved)",
    )
    zrequest.add_argument("--options", action="append", default=None)
    zrequest.add_argument("--governing-sources", action="append", default=None)
    zrequest.add_argument("--evidence", action="append", default=None)
    zrequest.add_argument("--task", default=None)
    zrequest.add_argument("--pr", type=int, default=None)
    zrequest.add_argument("--artifact-sha", default=None)
    zrequest.add_argument(
        "--execution-id",
        default=None,
        help="requester execution id; required with --task so requester/"
        "adjudicator separation can be enforced",
    )
    zrequest.set_defaults(func=cmd_zeus_request)

    zdecide = zeus_sub.add_parser("decide", help="record a ZEUS disposition")
    zdecide.add_argument("decision_id")
    zdecide.add_argument("--disposition", required=True)
    zdecide.add_argument(
        "--adjudicator",
        required=True,
        help="execution id of the adjudicating ZEUS invocation",
    )
    zdecide.add_argument("--rationale", default="")
    zdecide.add_argument("--option", default=None, help="selected option")
    zdecide.add_argument("--evidence", action="append", default=None)
    zdecide.add_argument("--conditions", action="append", default=None)
    zdecide.add_argument("--dissent", action="append", default=None)
    zdecide.add_argument("--follow-up", action="append", default=None)
    zdecide.add_argument("--action", action="append", default=None)
    zdecide.set_defaults(func=cmd_zeus_decide)

    zescalate = zeus_sub.add_parser(
        "escalate", help="escalate an owner-reserved decision and write a brief"
    )
    zescalate.add_argument("decision_id")
    zescalate.add_argument("--adjudicator", required=True)
    zescalate.add_argument("--rationale", required=True)
    zescalate.add_argument("--options", action="append", default=None)
    zescalate.add_argument("--recommendation", default=None)
    zescalate.add_argument("--evidence", action="append", default=None)
    zescalate.add_argument("--authority-reason", default="")
    zescalate.set_defaults(func=cmd_zeus_escalate)

    zlist = zeus_sub.add_parser("list", help="list adjudications or show one")
    zlist.add_argument("decision_id", nargs="?", default=None)
    zlist.add_argument("--verbose", action="store_true")
    zlist.set_defaults(func=cmd_zeus_list)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except AthenaError as exc:
        _print({"ok": False, "error": type(exc).__name__, "detail": str(exc)})
        return 2


if __name__ == "__main__":
    sys.exit(main())
