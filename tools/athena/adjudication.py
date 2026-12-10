"""ZEUS adjudication: bounded technical decisions inside the ATHENA lifecycle.

ZEUS adjudicates; it does not orchestrate, review, verify, merge or release. This
module records technical adjudications durably, enforces the authority boundary
(owner-reserved questions escalate instead of being decided), and guarantees that
no adjudication creates integration authority or substitutes for independent
THEMIS review or APOLLO verification.

Records are append-only JSONL so provenance survives a crash: the latest version
of a decision is the last line for its id.
"""

from __future__ import annotations

import json
import re
import secrets
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .errors import AuthorityViolation, ConfigError, StateError
from .store import advisory_lock, append_jsonl, atomic_write_text, read_jsonl
from .skills import SkillRegistry

SKILL = "zeus-adjudication"

# Canonical dispositions. The first seven follow the ATHENA directive; the
# aliases accept the equivalent outcomes named by the ZEUS skill so both
# vocabularies resolve to one durable value.
DECIDE = "DECIDE"
CONDITIONAL = "CONDITIONAL"
REVISE = "REVISE"
REJECT = "REJECT"
DEFER = "DEFER"
BLOCK = "BLOCK"
OWNER_DECISION_REQUIRED = "OWNER_DECISION_REQUIRED"
DISPOSITIONS = (
    DECIDE,
    CONDITIONAL,
    REVISE,
    REJECT,
    DEFER,
    BLOCK,
    OWNER_DECISION_REQUIRED,
)
DISPOSITION_ALIASES = {
    "DECIDED": DECIDE,
    "DECIDED_WITH_CONDITIONS": CONDITIONAL,
    "REJECTED": REJECT,
    "BLOCKED": BLOCK,
}
# Dispositions that permit work to proceed.
PROCEEDING_DISPOSITIONS = {DECIDE, CONDITIONAL}
# Dispositions that stop the affected work.
STOPPING_DISPOSITIONS = {REVISE, REJECT, DEFER, BLOCK, OWNER_DECISION_REQUIRED}

DELEGATED = "delegated"
OWNER = "owner"
AUTHORITY_CLASSES = (DELEGATED, OWNER)

CLASSIFICATIONS = (
    "routine-implementation",
    "architecture",
    "project-direction",
    "pr-disposition",
    "reserved",
)

# Actions no adjudication may authorize. A ZEUS decision directs work; it never
# confers integration, release, certification or authority-expansion rights.
# "push" is deliberately absent: bounded delivery to a non-protected PR/feature
# branch is execution, not authorization (ZEUS-20261210T0843Z-6cb22f).
# "force-push" is prohibited: it rewrites a shared ref and can destroy reviewed
# work and SHA-bound evidence, so it is not bounded delivery
# (ZEUS-20261210T0933Z-a9029c).
PROHIBITED_ACTIONS = (
    "merge",
    "release",
    "deploy",
    "certify",
    "accredit",
    "publish",
    "tag",
    "force-push",
    "change-branch-protection",
    "waive-review",
    "waive-verification",
    "grant-authority",
    "expand-authority",
    "alter-constitution",
)

PENDING = "PENDING"
DECIDED = "DECIDED"


def prohibited_action_vocabulary(texts: list[str] | None) -> list[str]:
    """Return prohibited action terms named as whole words in ``texts``.

    ``actions`` is the explicit authorization channel, but a caller can also
    phrase a request for a merge, release or waiver in the question, options or
    follow-ups. A proceeding adjudication must not adopt that prose as
    authorization (ATH-AC-106), so the same vocabulary is screened there too.
    Hyphenated terms match their spaced form as well ("force push").
    """
    blob = " ".join(str(t or "") for t in (texts or [])).lower()
    found: list[str] = []
    for action in PROHIBITED_ACTIONS:
        body = re.escape(action).replace(r"\-", "[- ]")
        if re.search(rf"(?<![a-z0-9]){body}(?![a-z0-9])", blob):
            found.append(action)
    return sorted(set(found))


def normalise_disposition(value: str) -> str:
    raw = str(value or "").strip().upper().replace("-", "_").replace(" ", "_")
    raw = DISPOSITION_ALIASES.get(raw, raw)
    if raw not in DISPOSITIONS:
        raise StateError(
            f"unknown adjudication disposition {value!r}; expected one of "
            f"{list(DISPOSITIONS)}"
        )
    return raw


@dataclass
class DecisionRecord:
    decision_id: str
    created_at: str
    updated_at: str
    repository: str
    question: str
    scope: list[str]
    classification: str
    authority_class: str
    options: list[str] = field(default_factory=list)
    governing_sources: list[str] = field(default_factory=list)
    specialists: list[dict] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)
    task_id: str | None = None
    pr_number: int | None = None
    artifact_sha: str | None = None
    requester_execution_id: str | None = None
    status: str = PENDING
    disposition: str | None = None
    selected_option: str | None = None
    rationale: str = ""
    conditions: list[str] = field(default_factory=list)
    dissent: list[str] = field(default_factory=list)
    follow_up: list[str] = field(default_factory=list)
    adjudicator_execution_id: str | None = None
    owner_escalation: dict | None = None
    owner_brief_path: str | None = None
    next_action: str = ""
    confers_integration_authority: bool = False
    merge_authority_granted: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    def row(self) -> dict:
        """Compact, enumerable view for `zeus list`."""
        return {
            "decision_id": self.decision_id,
            "status": self.status,
            "disposition": self.disposition,
            "authority_class": self.authority_class,
            "classification": self.classification,
            "task_id": self.task_id,
            "selected_option": self.selected_option,
            "artifact_sha": self.artifact_sha,
            "question": self.question,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "DecisionRecord":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        record = cls(**{k: v for k, v in data.items() if k in known})
        # Authority is never read from persisted state: a tampered ledger must not
        # be able to claim that a decision conferred integration or merge authority.
        record.confers_integration_authority = False
        record.merge_authority_granted = False
        return record

    @property
    def stops_work(self) -> bool:
        return self.status == DECIDED and self.disposition in STOPPING_DISPOSITIONS

    @property
    def permits_work(self) -> bool:
        return self.status == DECIDED and self.disposition in PROCEEDING_DISPOSITIONS


class AdjudicationService:
    """Durable, bounded ZEUS adjudication records."""

    def __init__(self, config, clock=None, skills_dir: str | Path | None = None):
        self.config = config
        self.clock = clock
        self.skills_dir = Path(skills_dir or config.repo_root / ".agents" / "skills")
        self.path = config.decisions_path
        self.briefs_dir = config.decision_briefs_dir
        self.on_event = None

    # -- helpers -----------------------------------------------------------
    def _now(self) -> str:
        moment = self.clock.now() if self.clock is not None else datetime.now(timezone.utc)
        return moment.astimezone(timezone.utc).isoformat()

    def _new_id(self) -> str:
        stamp = (
            self.clock.now() if self.clock is not None else datetime.now(timezone.utc)
        ).astimezone(timezone.utc).strftime("%Y%m%dT%H%MZ")
        return f"ZEUS-{stamp}-{secrets.token_hex(3)}"

    def _emit(self, event: str, **fields) -> None:
        if self.on_event is None:
            return
        try:
            self.on_event(event, **fields)
        except Exception:
            pass

    def assert_skill_available(self) -> None:
        """Fail closed when the canonical ZEUS skill is absent or unusable."""
        registry = SkillRegistry.discover(self.skills_dir)
        problems = registry.validate((SKILL,))
        if problems:
            raise ConfigError(
                "ZEUS adjudication is unavailable: " + "; ".join(problems)
            )

    def load(self) -> list[DecisionRecord]:
        latest: dict[str, DecisionRecord] = {}
        for raw in read_jsonl(self.path):
            record = DecisionRecord.from_dict(raw)
            latest[record.decision_id] = record
        return list(latest.values())

    def get(self, decision_id: str) -> DecisionRecord:
        for record in self.load():
            if record.decision_id == decision_id:
                return record
        raise StateError(f"unknown adjudication decision: {decision_id}")

    def _append(self, record: DecisionRecord) -> DecisionRecord:
        append_jsonl(self.path, record.to_dict())
        return record

    # -- workflow ----------------------------------------------------------
    def request(
        self,
        *,
        question: str,
        scope: list[str] | None = None,
        classification: str = "architecture",
        authority_class: str = DELEGATED,
        options: list[str] | None = None,
        governing_sources: list[str] | None = None,
        specialists: list[dict] | None = None,
        evidence: list[str] | None = None,
        task_id: str | None = None,
        pr_number: int | None = None,
        artifact_sha: str | None = None,
        requester_execution_id: str | None = None,
    ) -> DecisionRecord:
        self.assert_skill_available()
        if not str(question or "").strip():
            raise StateError("an adjudication request requires a decision question")
        if classification not in CLASSIFICATIONS:
            raise StateError(
                f"unknown decision classification {classification!r}; expected "
                f"{list(CLASSIFICATIONS)}"
            )
        if authority_class not in AUTHORITY_CLASSES:
            raise StateError(
                f"unknown authority class {authority_class!r}; expected "
                f"{list(AUTHORITY_CLASSES)}"
            )
        if authority_class == OWNER and classification != "reserved":
            raise StateError(
                "an owner-reserved adjudication must be classified 'reserved'"
            )
        if classification == "reserved" and authority_class != OWNER:
            raise StateError(
                "a 'reserved' decision is outside delegated ZEUS authority; it "
                "must use authority_class 'owner'"
            )
        if task_id and not str(requester_execution_id or "").strip():
            raise StateError(
                "a task-bound adjudication request requires requester_execution_id "
                "so the requester/adjudicator separation can be enforced"
            )
        now = self._now()
        record = DecisionRecord(
            decision_id=self._new_id(),
            created_at=now,
            updated_at=now,
            repository=str(self.config.repo_root),
            question=str(question).strip(),
            scope=list(scope or []),
            classification=classification,
            authority_class=authority_class,
            options=list(options or []),
            governing_sources=list(governing_sources or []),
            specialists=list(specialists or []),
            evidence=list(evidence or []),
            task_id=task_id,
            pr_number=pr_number,
            artifact_sha=artifact_sha,
            requester_execution_id=requester_execution_id,
            status=PENDING,
            next_action=(
                "owner decision required"
                if authority_class == OWNER
                else "ZEUS adjudication required"
            ),
        )
        self._append(record)
        self._emit(
            "ADJUDICATION_REQUESTED",
            decision_id=record.decision_id,
            task_id=task_id,
            classification=classification,
            authority_class=authority_class,
            artifact_sha=artifact_sha,
        )
        return record

    def decide(
        self,
        decision_id: str,
        *,
        disposition: str,
        adjudicator_execution_id: str,
        rationale: str = "",
        selected_option: str | None = None,
        evidence: list[str] | None = None,
        conditions: list[str] | None = None,
        dissent: list[str] | None = None,
        follow_up: list[str] | None = None,
        actions: list[str] | None = None,
        owner_authorization: str | None = None,
    ) -> DecisionRecord:
        record = self.get(decision_id)
        if record.status == DECIDED:
            raise StateError(
                f"adjudication {decision_id} is already {record.disposition}; "
                "a decided adjudication is not silently rewritten"
            )
        disposition = normalise_disposition(disposition)
        if not str(adjudicator_execution_id or "").strip():
            raise StateError("an adjudication requires the adjudicator execution id")
        if (
            record.requester_execution_id
            and adjudicator_execution_id == record.requester_execution_id
        ):
            raise StateError(
                "the execution that requested an adjudication cannot also decide it"
            )
        if record.authority_class == OWNER and disposition != OWNER_DECISION_REQUIRED:
            raise AuthorityViolation(
                f"{decision_id} is owner-reserved; ZEUS may only return "
                f"{OWNER_DECISION_REQUIRED}, not {disposition}"
            )
        requested_actions = [str(a).strip().lower() for a in (actions or [])]
        prohibited = sorted(set(requested_actions) & set(PROHIBITED_ACTIONS))
        if prohibited:
            raise AuthorityViolation(
                "an adjudication cannot authorize or waive: "
                f"{prohibited}; ZEUS adjudicates work, it does not confer "
                "integration, release, certification or authority"
            )
        if disposition in PROCEEDING_DISPOSITIONS:
            textual = prohibited_action_vocabulary(
                [record.question, *record.options, selected_option or "", *(follow_up or [])]
            )
            if textual:
                raise AuthorityViolation(
                    "a proceeding adjudication cannot authorize or waive actions "
                    f"named in its question/options/follow-ups: {textual}; return "
                    "OWNER_DECISION_REQUIRED and escalate instead of deciding"
                )
        evidence = list(evidence or [])
        conditions = list(conditions or [])
        rationale = str(rationale or "").strip()
        if disposition in PROCEEDING_DISPOSITIONS:
            if not record.options:
                raise StateError(
                    "a proceeding adjudication requires at least one recorded option"
                )
            if not selected_option or selected_option not in record.options:
                raise StateError(
                    f"selected option {selected_option!r} is not one of {record.options}"
                )
            if not rationale:
                raise StateError("a proceeding adjudication requires a rationale")
            if not evidence:
                raise StateError(
                    "a proceeding adjudication requires evidence; a decision is "
                    "not proof"
                )
            if disposition == CONDITIONAL and not conditions:
                raise StateError(
                    f"{CONDITIONAL} requires at least one explicit condition"
                )
        elif not rationale:
            raise StateError(f"{disposition} requires a rationale")

        record.status = DECIDED
        record.disposition = disposition
        record.selected_option = selected_option
        record.rationale = rationale
        record.evidence = evidence
        record.conditions = conditions
        record.dissent = list(dissent or [])
        record.follow_up = list(follow_up or [])
        record.adjudicator_execution_id = adjudicator_execution_id
        record.updated_at = self._now()
        # A technical adjudication never becomes an authorization.
        record.confers_integration_authority = False
        record.merge_authority_granted = False
        if disposition == OWNER_DECISION_REQUIRED:
            record.owner_escalation = {
                "required": True,
                "question": record.question,
                "options": record.options,
                "recommendation": selected_option,
                "authorization_reference": owner_authorization or "",
            }
            record.next_action = "owner decision required; do not proceed with the reserved action"
        elif disposition in STOPPING_DISPOSITIONS:
            record.next_action = f"hold affected work: {disposition}"
        else:
            record.next_action = "ATHENA dispatches the next bounded action"
        self._append(record)
        self._emit(
            "ADJUDICATION_DECIDED",
            decision_id=record.decision_id,
            task_id=record.task_id,
            disposition=disposition,
            authority_class=record.authority_class,
            artifact_sha=record.artifact_sha,
        )
        return record

    def escalate_owner(
        self,
        decision_id: str,
        *,
        adjudicator_execution_id: str,
        rationale: str,
        options: list[str] | None = None,
        recommendation: str | None = None,
        evidence: list[str] | None = None,
        authority_reason: str = "",
    ) -> DecisionRecord:
        """Escalate to the owner and write a durable decision brief."""
        record = self.get(decision_id)
        if options:
            record.options = list(options)
        if recommendation is not None and recommendation not in record.options:
            raise StateError(
                f"recommendation {recommendation!r} is not one of {record.options}; "
                "an owner brief cannot recommend an option the owner was not offered"
            )
        record.authority_class = OWNER
        record.classification = "reserved"
        record.updated_at = self._now()
        # decide() reloads the record from disk, so the reclassification must be
        # persisted first or the escalation silently keeps delegated authority.
        self._append(record)
        decided = self.decide(
            decision_id,
            disposition=OWNER_DECISION_REQUIRED,
            adjudicator_execution_id=adjudicator_execution_id,
            rationale=rationale,
            selected_option=recommendation,
            evidence=list(evidence or []),
        )
        decided.owner_escalation = dict(decided.owner_escalation or {})
        decided.owner_escalation["authority_reason"] = authority_reason
        brief = self.render_owner_brief(decided)
        self.briefs_dir.mkdir(parents=True, exist_ok=True)
        brief_path = self.briefs_dir / f"{decided.decision_id}.md"
        atomic_write_text(brief_path, brief)
        decided.owner_brief_path = str(brief_path)
        decided.updated_at = self._now()
        self._append(decided)
        self._emit(
            "OWNER_ESCALATION",
            decision_id=decided.decision_id,
            brief=str(brief_path),
            task_id=decided.task_id,
        )
        return decided

    # -- queries -----------------------------------------------------------
    def pending(self) -> list[DecisionRecord]:
        return [r for r in self.load() if r.status == PENDING]

    def for_task(self, task_id: str) -> list[DecisionRecord]:
        records = [r for r in self.load() if r.task_id == task_id]
        return sorted(records, key=lambda r: (r.created_at, r.decision_id))

    def pending_task_ids(self) -> set[str]:
        """Task ids held by an open adjudication request."""
        return {r.task_id for r in self.pending() if r.task_id}

    def _effective_decisions(self) -> dict[str, DecisionRecord]:
        """Latest decided record per task; probes (no task id) are excluded."""
        latest: dict[str, DecisionRecord] = {}
        for record in self.load():
            if not record.task_id or record.status != DECIDED:
                continue
            current = latest.get(record.task_id)
            if current is None or (record.created_at, record.decision_id) >= (
                current.created_at,
                current.decision_id,
            ):
                latest[record.task_id] = record
        return latest

    def stopping_task_ids(self) -> set[str]:
        """Task ids held by a decided adjudication whose latest disposition stops work."""
        return {
            task_id
            for task_id, record in self._effective_decisions().items()
            if record.stops_work
        }

    def held_task_ids(self) -> set[str]:
        """Task ids held by an open request or a decided stopping disposition."""
        return self.pending_task_ids() | self.stopping_task_ids()

    def pending_decision(self, task_id: str) -> DecisionRecord | None:
        """Latest adjudication request still awaiting ZEUS for a task."""
        pending = [r for r in self.for_task(task_id) if r.status == PENDING]
        return pending[-1] if pending else None

    def blocking_decision(self, task_id: str) -> DecisionRecord | None:
        """Latest decided adjudication for a task when it stops the work."""
        decided = [r for r in self.for_task(task_id) if r.status == DECIDED]
        if not decided:
            return None
        latest = decided[-1]
        return latest if latest.stops_work else None

    def owner_escalations(self) -> list[DecisionRecord]:
        return [
            r
            for r in self.load()
            if r.status == DECIDED and r.disposition == OWNER_DECISION_REQUIRED
        ]

    def summary(self) -> dict:
        records = self.load()
        decided = [r for r in records if r.status == DECIDED]
        return {
            "total": len(records),
            "pending": sum(1 for r in records if r.status == PENDING),
            "decided": len(decided),
            "owner_decisions_required": sum(
                1 for r in decided if r.disposition == OWNER_DECISION_REQUIRED
            ),
            "blocking": sorted(
                record.decision_id
                for record in self._effective_decisions().values()
                if record.stops_work
            ),
            "confers_integration_authority": False,
            "merge_authority_granted": False,
            "decisions": [r.row() for r in records],
            "records": [r.to_dict() for r in records],
        }

    def render_owner_brief(self, record: DecisionRecord) -> str:
        escalation = record.owner_escalation or {}
        lines = [
            "# Owner Decision Required",
            "",
            f"- Decision: `{record.decision_id}`",
            f"- Task: `{record.task_id}`" if record.task_id else "- Task: (none)",
            f"- Artifact SHA: `{record.artifact_sha}`"
            if record.artifact_sha
            else "- Artifact SHA: (none)",
            f"- Classification: {record.classification}",
            f"- Authority: {record.authority_class}",
            "",
            "## Decision required",
            "",
            record.question,
            "",
            "## Why existing authority is insufficient",
            "",
            escalation.get("authority_reason") or "owner-reserved decision",
            "",
            "## Options",
            "",
        ]
        options = record.options or []
        lines.extend([f"- {option}" for option in options] or ["- (none recorded)"])
        lines += ["", "## Evidence", ""]
        lines.extend([f"- {item}" for item in record.evidence] or ["- (none recorded)"])
        lines += ["", "## ZEUS rationale", "", record.rationale or "(none)", ""]
        if record.selected_option:
            lines += ["## ZEUS recommendation", "", record.selected_option, ""]
        lines += [
            "## Scope of authorization requested",
            "",
            "Only the decision above. This brief does not authorize a merge, release, "
            "certification, deployment or governance change.",
            "",
        ]
        return "\n".join(lines)
