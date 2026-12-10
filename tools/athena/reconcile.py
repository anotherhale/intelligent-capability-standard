"""Read-only reconciliation against GitHub and the owner-decision register.

This module never mutates GitHub or the register. When ``gh`` is unavailable or
fails it degrades to ``available: false`` and records why, so a run proceeds
with the working tree and durable state as the authoritative local truth.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .repo import RepoInspector

_OD_ROW = re.compile(r"^\|\s*(OD-\d+)\s*\|(.*)\|\s*$")
_OD_SECTION = re.compile(r"^##\s+(OD-\d+)\s*[—–-]\s*(.+?)\s*$")
_OD_BULLET = re.compile(r"^\s*[-*]\s*\*{0,2}([A-Za-z][A-Za-z ]*?)\*{0,2}\s*:\s*(.*)$")
_RESOLVED_PREFIXES = ("DECIDED", "ADOPTED", "CLOSED", "REJECTED", "WITHDRAWN")


def _clean_markdown(value: str) -> str:
    return value.replace("**", "").strip()


def _section_fields(lines: list[str]) -> dict[str, str]:
    """Extract ``- **Key:** value`` bullets from a decision section body."""
    fields: dict[str, str] = {}
    for line in lines:
        match = _OD_BULLET.match(line)
        if not match:
            continue
        key = match.group(1).strip().lower()
        if key in fields:
            continue
        fields[key] = _clean_markdown(match.group(2))
    return fields


def _is_resolved(status: str) -> bool:
    return status.strip().upper().startswith(_RESOLVED_PREFIXES)


def _sections(lines: list[str]) -> list[tuple[str, str, list[str]]]:
    """Collect ``## OD-NN — Title`` sections as (id, title, body lines)."""
    sections: list[tuple[str, str, list[str]]] = []
    current: tuple[str, str, list[str]] | None = None
    for line in lines:
        heading = _OD_SECTION.match(line)
        if heading:
            current = (heading.group(1), heading.group(2).strip(), [])
            sections.append(current)
            continue
        if line.startswith("## "):
            current = None
            continue
        if current is not None:
            current[2].append(line)
    return sections


@dataclass
class OwnerDecision:
    decision_id: str
    area: str
    issue: str
    status: str
    blocks: str

    @property
    def resolved(self) -> bool:
        return _is_resolved(self.status)

    def to_dict(self) -> dict:
        return {
            "decision_id": self.decision_id,
            "area": self.area,
            "issue": self.issue,
            "status": self.status,
            "blocks": self.blocks,
            "resolved": self.resolved,
        }


def parse_owner_decisions(path: str | Path) -> list[OwnerDecision]:
    register = Path(path)
    if not register.is_file():
        return []
    lines = register.read_text(encoding="utf-8").splitlines()
    decisions: list[OwnerDecision] = []
    seen: set[str] = set()
    for line in lines:
        match = _OD_ROW.match(line.strip())
        if not match:
            continue
        cells = [cell.strip() for cell in match.group(2).split("|")]
        if len(cells) < 4:
            continue
        decision_id = match.group(1)
        if decision_id in seen:
            continue
        seen.add(decision_id)
        decisions.append(
            OwnerDecision(
                decision_id=decision_id,
                area=cells[0],
                issue=cells[1],
                status=cells[2],
                blocks=cells[3],
            )
        )
    decisions.extend(_parse_section_decisions(lines, seen))
    return decisions


def _parse_section_decisions(
    lines: list[str], seen: set[str]
) -> list[OwnerDecision]:
    """Parse decisions recorded only as ``## OD-NN — Title`` sections (e.g. OD-11)."""
    decisions: list[OwnerDecision] = []
    for decision_id, title, body in _sections(lines):
        if decision_id in seen:
            continue
        fields = _section_fields(body)
        status = fields.get("status")
        if not status:
            continue
        seen.add(decision_id)
        decisions.append(
            OwnerDecision(
                decision_id=decision_id,
                area=title,
                issue=fields.get("issue", ""),
                status=status,
                blocks=fields.get("blocks", ""),
            )
        )
    return decisions


def owner_decision_contradictions(path: str | Path) -> list[dict]:
    """Report decision ids whose statuses disagree between register occurrences.

    The register carries both a summary table and detailed sections. A table row
    can say a decision is open while its section records adoption (or the
    reverse). Precedence silently picks the row, which hides the conflict from
    the orchestrator, so the disagreement is surfaced instead (THEMIS F4).
    """
    register = Path(path)
    if not register.is_file():
        return []
    lines = register.read_text(encoding="utf-8").splitlines()
    occurrences: dict[str, list[dict]] = {}
    for line in lines:
        match = _OD_ROW.match(line.strip())
        if not match:
            continue
        cells = [cell.strip() for cell in match.group(2).split("|")]
        if len(cells) < 4:
            continue
        occurrences.setdefault(match.group(1), []).append(
            {"source": "table", "status": _clean_markdown(cells[2])}
        )
    for decision_id, _title, body in _sections(lines):
        status = _section_fields(body).get("status")
        if status:
            occurrences.setdefault(decision_id, []).append(
                {"source": "section", "status": _clean_markdown(status)}
            )
    contradictions = [
        {"decision_id": decision_id, "occurrences": entries}
        for decision_id, entries in occurrences.items()
        if len({_is_resolved(entry["status"]) for entry in entries}) > 1
    ]
    return sorted(contradictions, key=lambda item: item["decision_id"])


class Reconciler:
    def __init__(self, config, clock, repo=None, gh: str | None = None, timeout: int = 20):
        self.config = config
        self.clock = clock
        self.repo = repo or RepoInspector(config.repo_root)
        self._gh = gh
        self.timeout = timeout

    def _gh_path(self) -> str | None:
        if self._gh is not None:
            return self._gh
        return shutil.which("gh")

    def _gh_json(self, *args: str):
        gh = self._gh_path()
        if not gh:
            return None, "gh CLI not available"
        try:
            result = subprocess.run(
                [gh, *args], capture_output=True, text=True, timeout=self.timeout
            )
        except (OSError, subprocess.SubprocessError) as exc:
            return None, f"gh invocation failed: {exc}"
        if result.returncode != 0:
            return None, (result.stderr.strip() or f"gh exited {result.returncode}")
        try:
            return json.loads(result.stdout or "null"), None
        except json.JSONDecodeError as exc:
            return None, f"invalid gh JSON: {exc}"

    def owner_decisions(self) -> list[OwnerDecision]:
        return parse_owner_decisions(self.config.repo_root / "docs" / "planning" / "OWNER-DECISIONS.md")

    def owner_decision_conflicts(self) -> list[dict]:
        return owner_decision_contradictions(
            self.config.repo_root / "docs" / "planning" / "OWNER-DECISIONS.md"
        )

    def github(self, pr_number: int = 81) -> dict:
        issues, issues_err = self._gh_json(
            "issue", "list", "--state", "open", "--limit", "100",
            "--json", "number,title,labels",
        )
        prs, prs_err = self._gh_json(
            "pr", "list", "--state", "open", "--limit", "100",
            "--json", "number,title,isDraft,headRefName,state",
        )
        focus, focus_err = self._gh_json(
            "pr", "view", str(pr_number),
            "--json", "number,title,state,isDraft,headRefOid,mergeable,reviewDecision",
        )
        errors = [e for e in (issues_err, prs_err, focus_err) if e]
        return {
            "available": not (issues is None and prs is None and focus is None),
            "focus_pr": focus,
            "open_issues": issues or [],
            "open_prs": prs or [],
            "errors": errors,
        }

    def reconcile(self, pr_number: int = 81) -> dict:
        repo_state = self.repo.capture()
        decisions = self.owner_decisions()
        open_ids = [d.decision_id for d in decisions if not d.resolved]
        conflicts = self.owner_decision_conflicts()
        github = self.github(pr_number)
        notes: list[str] = []
        if not github["available"]:
            notes.append("; ".join(github["errors"]) or "GitHub read-back unavailable")
        if repo_state.dirty:
            notes.append("working tree has uncommitted changes; preserve them")
        if conflicts:
            notes.append(
                "owner-decision register contradicts itself for "
                + ", ".join(item["decision_id"] for item in conflicts)
                + "; the reported status follows the register row and the conflict is "
                "escalated to the owner, not resolved by the engine"
            )
        if "OD-10" in open_ids:
            notes.append(
                "this engine holds no merge capability and performs no integration; "
                "integration authority is governed by the owner-decision register (OD-10/OD-11)"
            )
        return {
            "generated_at": self.clock.now().isoformat(),
            "repository": repo_state.to_dict(),
            "owner_decisions": {
                "total": len(decisions),
                "open": open_ids,
                "decisions": [d.to_dict() for d in decisions],
                "contradictions": conflicts,
            },
            "github": github,
            "notes": notes,
            "authoritative": "working tree and durable state; GitHub read-back corroborates",
        }
