"""Authority and constitutional safeguards.

Autonomous execution never creates authority. These guards are deliberately
default-deny: merging, changing protected governance artifacts, or approving
one's own work raises unless explicit owner authorization is supplied.
"""

from __future__ import annotations

import posixpath
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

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


class AuthorityGuard:
    def __init__(self, config):
        self.config = config

    # -- integration -------------------------------------------------------
    def assert_merge_allowed(self, authorization: Authorization | None) -> None:
        if not self.config.merge_authority:
            raise AuthorityViolation(
                "merge authority is not delegated to this engine: it holds no merge "
                "capability and performs no integration (see OD-10/D-023 and "
                "OD-11/D-024 in the owner-decision register)"
            )
        if authorization is None or not authorization.is_complete():
            raise AuthorityViolation(
                "merge requires an explicit, attributable owner authorization"
            )
        if not authorization.covers("merge"):
            raise AuthorityViolation("authorization scope does not cover merging")

    # -- protected and constitutional artifacts ----------------------------
    def _resolved_relative(self, path: str) -> str | None:
        """Resolve ``path`` against the repo root; ``None`` if it escapes it.

        A relative path must be interpreted against the repository, not against
        whatever directory the process happens to run in, or ``../docs/adr``
        would normalise to ``../docs/adr`` and evade the prefix screen (THEMIS F10).
        """
        raw = str(path).strip().replace("\\", "/")
        if not raw:
            return ""
        root = Path(self.config.repo_root).resolve()
        candidate = Path(raw)
        if not candidate.is_absolute():
            candidate = root / candidate
        try:
            return candidate.resolve().relative_to(root).as_posix()
        except ValueError:
            return None

    def normalise_path(self, path: str) -> str:
        resolved = self._resolved_relative(path)
        if resolved is not None:
            return resolved
        raw = str(path).strip().replace("\\", "/")
        return posixpath.normpath(raw)

    def _is_constitutional(self, path: str) -> bool:
        upper = self.normalise_path(path).upper()
        return any(marker in upper for marker in CONSTITUTIONAL_PATH_MARKERS)

    def _is_protected(self, path: str) -> bool:
        normalised = self.normalise_path(path).lower()
        for prefix in self.config.protected_paths:
            prefix = prefix.replace("\\", "/").rstrip("/").lower()
            if normalised == prefix or normalised.startswith(prefix + "/"):
                return True
        return False

    def assert_paths_allowed(
        self,
        paths: Iterable[str],
        authorization: Authorization | None = None,
    ) -> None:
        paths = list(paths)
        escaping = [p for p in paths if self._resolved_relative(p) is None]
        if escaping:
            raise AuthorityViolation(
                "paths outside the repository root are not admissible scope; a "
                f"traversal path could evade the protected-prefix screen: {sorted(escaping)}"
            )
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
        implementer_skill: str | Iterable[str],
        reviewer_skill: str,
        artifact_sha: str | None,
        reviewed_sha: str | None,
    ) -> None:
        if isinstance(implementer_skill, str):
            implementers = {implementer_skill}
        else:
            implementers = set(implementer_skill)
        if reviewer_skill in implementers:
            raise AuthorityViolation(
                "a worker cannot review or approve its own work; "
                f"{reviewer_skill!r} is an author"
            )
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
