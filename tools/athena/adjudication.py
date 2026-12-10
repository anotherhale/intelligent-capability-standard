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
import subprocess
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .authority import AuthorityGuard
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

# Refs a bounded push adjudication may never name: delivery is limited to a
# non-protected PR/feature branch (ZEUS-20261210T0843Z-6cb22f).
_PROTECTED_REF_TOKENS = ("main", "master", "protected", "production", "release")
_BRANCH_SCOPE = re.compile(r"\b(branch|pr|feature|head|ref)\b")


def _one_line(text: object) -> str:
    """Collapse whitespace so a list item cannot forge brief structure.

    Options and evidence are rendered as bullet items. An embedded newline could
    start a new Markdown heading and misrepresent the owner's choices (THEMIS F4).
    """
    return " ".join(str(text or "").split())


def repository_label(repo_root: str | Path) -> str:
    """Return a stable ``owner/repo`` label instead of a machine-local path.

    Decision records are provenance: they must stay meaningful when read from a
    different checkout. An absolute sandbox path does not (THEMIS F9).
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_root), "config", "--get", "remote.origin.url"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        url = result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        url = ""
    if url:
        cleaned = re.sub(r"\.git$", "", url)
        match = re.search(r"([^/:]+/[^/]+)$", cleaned)
        if match:
            return match.group(1)
    return Path(repo_root).name


# Surface forms (lowercase, space separated) for each prohibited action. The
# canonical names are hyphenated; the matcher normalises hyphen/space and covers
# common inflections so "merging", "deployment" or "waiving the review" cannot
# slip a prohibited action past the prose screen as a natural-language variant.
# Filler words between tokens ("waive the review") are tolerated.
_ACTION_FORMS: dict[str, tuple[str, ...]] = {
    "merge": ("merge", "merges", "merged", "merging"),
    "release": ("release", "releases", "released", "releasing"),
    "deploy": ("deploy", "deploys", "deployed", "deploying", "deployment", "deployments"),
    "certify": ("certify", "certifies", "certified", "certifying", "certification", "certifications"),
    "accredit": ("accredit", "accredits", "accredited", "accrediting", "accreditation", "accreditations"),
    "publish": ("publish", "publishes", "published", "publishing", "publication", "publications"),
    "tag": ("tag", "tags", "tagged", "tagging"),
    "force-push": ("force push", "force pushes", "force pushed", "force pushing"),
    "change-branch-protection": (
        "change branch protection",
        "changing branch protection",
        "changes branch protection",
        "changed branch protection",
        "alter branch protection",
        "altering branch protection",
        "weaken branch protection",
        "weakening branch protection",
        "remove branch protection",
        "removing branch protection",
        "disable branch protection",
        "disabling branch protection",
    ),
    "waive-review": ("waive review", "waives review", "waived review", "waiving review", "waiver of review"),
    "waive-verification": (
        "waive verification",
        "waives verification",
        "waived verification",
        "waiving verification",
        "waiver of verification",
    ),
    "grant-authority": ("grant authority", "grants authority", "granted authority", "granting authority"),
    "expand-authority": ("expand authority", "expands authority", "expanded authority", "expanding authority"),
    "alter-constitution": (
        "alter constitution",
        "alters constitution",
        "altered constitution",
        "altering constitution",
        "amend constitution",
        "amends constitution",
        "amended constitution",
        "amending constitution",
        "rewrite constitution",
        "rewriting constitution",
    ),
}

_FILLER = r"(?:(?:the|a|an|this|that|our|its|their)\s+)?"


def _form_pattern(form: str) -> str:
    """Regex body for one surface form, tolerating hyphen/space and fillers."""
    tokens = [re.escape(token) for token in form.split()]
    joiner = rf"(?:\s+{_FILLER}|-)"
    return joiner.join(tokens)


def prohibited_action_vocabulary(texts: list[str] | None) -> list[str]:
    """Return prohibited action terms named in ``texts`` in any common form.

    ``actions`` is the explicit authorization channel, but a caller can also
    phrase a request for a merge, release or waiver in the question, options,
    follow-ups, conditions, rationale or dissent. A proceeding adjudication must
    not adopt that prose as authorization (ATH-AC-106 / ATH-AC-113), so the same
    vocabulary is screened there too. Matching normalises hyphen/space
    ("force push" / "force-push") and covers inflected and nominal forms
    ("merging", "deployment", "waiving the review").

    This is a vocabulary screen, not a semantic analyser: a paraphrase that
    names no prohibited term ("get it landed", "make it live") passes. The
    structured authority gate remains the primary control; this screen only
    catches the common explicit phrasings (ATH-AC-129).
    """
    blob = " ".join(str(t or "") for t in (texts or [])).lower()
    found: list[str] = []
    for action in PROHIBITED_ACTIONS:
        forms = _ACTION_FORMS.get(action, (action.replace("-", " "),))
        if any(
            re.search(rf"(?<![a-z0-9_]){_form_pattern(form)}(?![a-z0-9_])", blob)
            for form in forms
        ):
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
    actions: list[str] = field(default_factory=list)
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
    def _assert_scope_delegable(
        self,
        scope: list[str] | None,
        governing_sources: list[str] | None,
        classification: str,
        authority_class: str,
    ) -> None:
        """Screen scope and governing sources against the delegated boundary.

        ``decide`` already screens the explicit action channel, but a request can
        take scope over protected governance or name a reserved act in prose and
        only later receive a benign-looking action list. Screening at both
        request and decision time stops that laundering (THEMIS F3).
        """
        if authority_class == OWNER or classification == "reserved":
            return
        AuthorityGuard(self.config).assert_paths_allowed(list(scope or []))
        named = prohibited_action_vocabulary(
            [*(scope or []), *(governing_sources or [])]
        )
        if named:
            raise AuthorityViolation(
                "a delegated adjudication cannot take scope over owner-reserved "
                f"actions: {named}; request authority_class 'owner' instead"
            )

    def _assert_push_scope(self, scope: list[str] | None, actions: list[str]) -> None:
        """A push adjudication must name a non-protected branch (THEMIS F5).

        Without this, a request whose scope is ``['main']`` with action ``push``
        was accepted: the vocabulary screen does not know branch names, so
        "push to main" passed as bounded delivery.
        """
        if "push" not in actions:
            return
        blob = " ".join(str(s or "") for s in (scope or [])).lower()
        protected = [
            token
            for token in _PROTECTED_REF_TOKENS
            if re.search(rf"(?<![a-z0-9_]){token}(?![a-z0-9_])", blob)
        ]
        if protected:
            raise AuthorityViolation(
                f"a push adjudication cannot target a protected ref: {protected}; "
                "bounded delivery is limited to a non-protected PR/feature branch"
            )
        if not _BRANCH_SCOPE.search(blob):
            raise AuthorityViolation(
                "a push adjudication must name the non-protected branch it delivers "
                "to in its scope"
            )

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
        self._assert_scope_delegable(
            scope, governing_sources, classification, authority_class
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
            repository=repository_label(self.config.repo_root),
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
        prohibited = sorted(
            (set(requested_actions) & set(PROHIBITED_ACTIONS))
            | set(prohibited_action_vocabulary(requested_actions))
        )
        if prohibited:
            raise AuthorityViolation(
                "an adjudication cannot authorize or waive: "
                f"{prohibited}; ZEUS adjudicates work, it does not confer "
                "integration, release, certification or authority"
            )
        self._assert_scope_delegable(
            record.scope,
            record.governing_sources,
            record.classification,
            record.authority_class,
        )
        self._assert_push_scope(record.scope, requested_actions)
        if disposition in PROCEEDING_DISPOSITIONS:
            textual = prohibited_action_vocabulary(
                [
                    record.question,
                    *record.options,
                    selected_option or "",
                    *(follow_up or []),
                    *(conditions or []),
                    *(dissent or []),
                    rationale or "",
                ]
            )
            if textual:
                raise AuthorityViolation(
                    "a proceeding adjudication cannot authorize or waive actions "
                    f"named in its question/options/follow-ups/conditions/rationale/"
                    f"dissent: {textual}; return OWNER_DECISION_REQUIRED and escalate "
                    "instead of deciding"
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
        record.actions = requested_actions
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
        decided.owner_brief_path = self._reference_path(brief_path)
        decided.updated_at = self._now()
        self._append(decided)
        self._emit(
            "OWNER_ESCALATION",
            decision_id=decided.decision_id,
            brief=decided.owner_brief_path,
            task_id=decided.task_id,
        )
        return decided

    def _reference_path(self, path: Path) -> str:
        """Repository-relative reference for a durable artifact (THEMIS F9).

        Prefers a path relative to the repository root, falls back to the state
        root (prefixed by its directory name so it stays locatable), and only
        then to the bare filename.
        """
        resolved = path.resolve()
        for root in (self.config.repo_root, self.config.state_root):
            root = Path(root).resolve()
            try:
                relative = resolved.relative_to(root).as_posix()
            except ValueError:
                continue
            if root == Path(self.config.state_root).resolve():
                return f"{root.name}/{relative}"
            return relative
        return path.name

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
        lines.extend(
            [f"- {_one_line(option)}" for option in options] or ["- (none recorded)"]
        )
        lines += ["", "## Evidence", ""]
        lines.extend(
            [f"- {_one_line(item)}" for item in record.evidence]
            or ["- (none recorded)"]
        )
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
