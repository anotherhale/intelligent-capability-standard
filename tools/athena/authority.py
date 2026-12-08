"""Authority and constitutional safeguards.

Autonomous execution never creates authority. These guards are deliberately
default-deny: merging, changing protected governance artifacts, or approving
one's own work raises unless explicit owner authorization is supplied.
"""

from __future__ import annotations

import json
import posixpath
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

from .config import DEFAULT_PROTECTED_PATHS
from .errors import AuthorityViolation

# Claim classes that must never be conflated.
RECOMMENDATION = "RECOMMENDATION"
RESEARCH_FINDING = "RESEARCH_FINDING"
IMPLEMENTATION_PROPOSAL = "IMPLEMENTATION_PROPOSAL"
OWNER_DECISION = "OWNER_DECISION"
VERIFIED_IMPLEMENTATION = "VERIFIED_IMPLEMENTATION"
AUTHORIZED_INTEGRATION = "AUTHORIZED_INTEGRATION"
CLAIM_CLASSES = (
    RECOMMENDATION,
    RESEARCH_FINDING,
    IMPLEMENTATION_PROPOSAL,
    OWNER_DECISION,
    VERIFIED_IMPLEMENTATION,
    AUTHORIZED_INTEGRATION,
)

# Governance artifacts whose status may not be changed by autonomous execution.
CONSTITUTIONAL_PATH_MARKERS = (
    "CONSTITUTION",
    "PROJECT-CHARTER",
    "OWNER-DECISIONS",
    "FOUNDATIONAL-PRINCIPLES",
)

# Scopes that can never be granted by the engine itself.
_ENGINE_GRANTABLE_SCOPES = {"merge", "integration", "protected-path", "governance"}


@dataclass
class Authorization:
    """An attributable owner authorization.

    ``scope`` lists the actions the owner authorized. An authorization that is
    incomplete, unattributed, or does not cover the requested scope is refused.
    """

    authority_id: str
    granted_by: str
    scope: Sequence[str] = field(default_factory=tuple)
    complete: bool = True
    reference: str = ""

    def is_complete(self) -> bool:
        return bool(
            self.complete
            and self.authority_id
            and self.granted_by
            and self.scope
        )

    def covers(self, scope: str) -> bool:
        return scope in set(self.scope)


def load_authority_config(repo_root: str | Path) -> dict:
    """Load ``.athena/authority.json``, refusing self-granted merge authority."""
    defaults = {
        "merge_authority": False,
        "protected_paths": list(DEFAULT_PROTECTED_PATHS),
    }
    path = Path(repo_root) / ".athena" / "authority.json"
    if not path.is_file():
        return defaults
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise AuthorityViolation(f"invalid authority config at {path}: {exc}") from exc
    unknown = set(data) - set(defaults)
    if unknown:
        raise AuthorityViolation(f"unknown authority config keys: {sorted(unknown)}")
    if data.get("merge_authority"):
        raise AuthorityViolation(
            "merge authority cannot be self-granted while OD-10 is OPEN / NOT ADOPTED"
        )
    merged = dict(defaults)
    merged.update(data)
    return merged


class AuthorityGuard:
    def __init__(self, config):
        self.config = config

    # -- integration -------------------------------------------------------
    def assert_merge_allowed(self, authorization: Authorization | None) -> None:
        if not self.config.merge_authority:
            raise AuthorityViolation(
                "merge authority is not delegated: OD-10 is OPEN / NOT ADOPTED"
            )
        if authorization is None or not authorization.is_complete():
            raise AuthorityViolation(
                "merge requires an explicit, attributable owner authorization"
            )
        if not authorization.covers("merge"):
            raise AuthorityViolation("authorization scope does not cover merging")

    # -- protected and constitutional artifacts ----------------------------
    def normalise_path(self, path: str) -> str:
        raw = str(path).strip().replace("\\", "/")
        if not raw:
            return ""
        candidate = Path(raw)
        if candidate.is_absolute():
            try:
                raw = (
                    candidate.resolve()
                    .relative_to(Path(self.config.repo_root).resolve())
                    .as_posix()
                )
            except ValueError:
                return posixpath.normpath(raw)
        while raw.startswith("./"):
            raw = raw[2:]
        return posixpath.normpath(raw)

    def _is_constitutional(self, path: str) -> bool:
        upper = self.normalise_path(path).upper()
        return any(marker in upper for marker in CONSTITUTIONAL_PATH_MARKERS)

    def _is_protected(self, path: str) -> bool:
        normalised = self.normalise_path(path)
        for prefix in self.config.protected_paths:
            prefix = prefix.replace("\\", "/").rstrip("/")
            if normalised == prefix or normalised.startswith(prefix + "/"):
                return True
        return False

    def assert_paths_allowed(
        self,
        paths: Iterable[str],
        authorization: Authorization | None = None,
    ) -> None:
        paths = list(paths)
        constitutional = [p for p in paths if self._is_constitutional(p)]
        if constitutional:
            allowed = (
                authorization is not None
                and authorization.is_complete()
                and authorization.covers("constitutional-amendment")
            )
            if not allowed:
                raise AuthorityViolation(
                    "constitutional authority is outside autonomous execution; an "
                    f"independent owner amendment is required: {sorted(constitutional)}"
                )
        protected = [p for p in paths if self._is_protected(p)]
        if protected:
            allowed = authorization is not None and authorization.is_complete() and (
                authorization.covers("protected-path")
                or authorization.covers("governance")
            )
            if not allowed:
                raise AuthorityViolation(
                    f"protected governance paths require owner authorization: {sorted(protected)}"
                )

    # -- independence ------------------------------------------------------
    def assert_independent_review(
        self,
        implementer_skill: str,
        reviewer_skill: str,
        artifact_sha: str | None,
        reviewed_sha: str | None,
    ) -> None:
        if reviewer_skill == implementer_skill:
            raise AuthorityViolation("a worker cannot review or approve its own work")
        if reviewer_skill != "themis-independent-pr-review":
            raise AuthorityViolation(
                "independent review must be performed by THEMIS, not "
                f"{reviewer_skill!r}"
            )
        if not artifact_sha or not reviewed_sha:
            raise AuthorityViolation("review must bind to an exact artifact SHA")
        if artifact_sha != reviewed_sha:
            raise AuthorityViolation(
                "reviewed SHA does not match the artifact SHA; the review is invalid"
            )

    # -- claim classification ---------------------------------------------
    def assert_claim(self, claim: str) -> None:
        if claim not in CLAIM_CLASSES:
            raise AuthorityViolation(f"unknown claim class: {claim}")

    def is_verified_claim(self, claim: str) -> bool:
        return claim in (VERIFIED_IMPLEMENTATION, AUTHORIZED_INTEGRATION)
