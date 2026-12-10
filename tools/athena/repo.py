"""Read-only inspection of the repository state ATHENA is working in."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RepoState:
    root: str
    is_git: bool
    branch: str | None = None
    head_sha: str | None = None
    upstream_sha: str | None = None
    repository: str | None = None
    dirty: bool = False
    changed_paths: list[str] = field(default_factory=list)
    error: str | None = None

    def to_dict(self) -> dict:
        return {
            "root": self.root,
            "is_git": self.is_git,
            "branch": self.branch,
            "head_sha": self.head_sha,
            "upstream_sha": self.upstream_sha,
            "repository": self.repository,
            "dirty": self.dirty,
            "changed_paths": list(self.changed_paths),
            "error": self.error,
        }


class RepoInspector:
    def __init__(self, root: str | Path, timeout: int = 20):
        self.root = Path(root)
        self.timeout = timeout

    def _git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=str(self.root),
            capture_output=True,
            text=True,
            timeout=self.timeout,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
        # Preserve leading whitespace: porcelain status lines begin with a
        # significant space for unstaged changes.
        return result.stdout.rstrip("\n")

    def capture(self) -> RepoState:
        state = RepoState(root=str(self.root), is_git=False)
        try:
            self._git("rev-parse", "--git-dir")
        except (RuntimeError, FileNotFoundError, subprocess.TimeoutExpired) as exc:
            state.error = str(exc)
            return state
        state.is_git = True
        try:
            state.branch = self._git("rev-parse", "--abbrev-ref", "HEAD")
            state.head_sha = self._git("rev-parse", "HEAD")
            status = self._git("status", "--porcelain=v1")
            state.changed_paths = [line[3:] for line in status.splitlines() if line.strip()]
            state.dirty = bool(state.changed_paths)
            try:
                state.upstream_sha = self._git("rev-parse", "@{upstream}")
            except RuntimeError:
                state.upstream_sha = None
            state.repository = self._repository_slug()
        except (RuntimeError, subprocess.TimeoutExpired) as exc:
            state.error = str(exc)
        return state

    def _repository_slug(self) -> str | None:
        """Return ``owner/name`` for origin, or the directory name without a remote."""
        try:
            url = self._git("remote", "get-url", "origin")
        except (RuntimeError, subprocess.TimeoutExpired):
            return self.root.name or None
        url = url.strip()
        for prefix in ("https://", "http://", "ssh://", "git@"):
            if url.startswith(prefix):
                url = url[len(prefix):]
                break
        if url.endswith(".git"):
            url = url[: -len(".git")]
        if ":" in url:
            # scp-style remote: ``host:owner/name``
            url = url.split(":", 1)[1]
        parts = [part for part in url.split("/") if part]
        return "/".join(parts[-2:]) if len(parts) >= 2 else (self.root.name or None)

    def changed_since(self, base_sha: str) -> list[str]:
        try:
            output = self._git("diff", "--name-only", f"{base_sha}..HEAD")
        except (RuntimeError, subprocess.TimeoutExpired):
            return []
        return [line for line in output.splitlines() if line.strip()]
