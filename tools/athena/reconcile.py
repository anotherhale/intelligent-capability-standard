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
_RESOLVED_PREFIXES = ("DECIDED", "ADOPTED", "CLOSED", "REJECTED", "WITHDRAWN")


@dataclass
class OwnerDecision:
    decision_id: str
    area: str
    issue: str
    status: str
    blocks: str

    @property
    def resolved(self) -> bool:
        return self.status.strip().upper().startswith(_RESOLVED_PREFIXES)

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
    decisions: list[OwnerDecision] = []
    for line in register.read_text(encoding="utf-8").splitlines():
        match = _OD_ROW.match(line.strip())
        if not match:
            continue
        cells = [cell.strip() for cell in match.group(2).split("|")]
        if len(cells) < 4:
            continue
        decisions.append(
            OwnerDecision(
                decision_id=match.group(1),
                area=cells[0],
                issue=cells[1],
                status=cells[2],
                blocks=cells[3],
            )
        )
    return decisions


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
        return parse_owner_decisions(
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
        github = self.github(pr_number)
        notes: list[str] = []
        if not github["available"]:
            notes.append("; ".join(github["errors"]) or "GitHub read-back unavailable")
        if repo_state.dirty:
            notes.append("working tree has uncommitted changes; preserve them")
        if "OD-10" in open_ids:
            notes.append("OD-10 is open: no standing merge authority")
        return {
            "generated_at": self.clock.now().isoformat(),
            "repository": repo_state.to_dict(),
            "owner_decisions": {
                "total": len(decisions),
                "open": open_ids,
                "decisions": [d.to_dict() for d in decisions],
            },
            "github": github,
            "notes": notes,
            "authoritative": "working tree and durable state; GitHub read-back corroborates",
        }
