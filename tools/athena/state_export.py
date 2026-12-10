"""Export and recover durable ATHENA state on the ``athena/state`` branch.

Local ``.athena/`` is authoritative during a run. This module gives the next
invocation a durable copy that survives the sandbox: the state tree is written
to an orphan branch with git plumbing (no checkout, no branch switch, no
network), and can be restored into a fresh working tree when local state is
missing. Locks are transient and never exported.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .store import atomic_write_bytes

# Transient or machine-local state that must not travel between invocations.
_EXCLUDED_PARTS = ("locks", "__pycache__")


class StateExportError(RuntimeError):
    """Raised when a git plumbing step fails during export or recovery."""


def _is_excluded(relative: Path) -> bool:
    """Transient state never travels: lock files and excluded directories.

    Ledger locks are written beside the ledgers (``TASK-LEDGER.json.lock``), not
    only under ``locks/``, so a tree walk that skips directories alone exports
    them and recovery resurrects a stale lock in the next invocation's tree.
    """
    if any(part in _EXCLUDED_PARTS for part in relative.parts):
        return True
    return relative.suffix == ".lock"


def _git(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    merged = dict(os.environ)
    if env:
        merged.update(env)
    result = subprocess.run(
        ["git", *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        env=merged,
    )
    if result.returncode != 0:
        raise StateExportError(
            f"git {' '.join(args)} failed ({result.returncode}): "
            f"{(result.stderr or result.stdout).strip()}"
        )
    return result.stdout.strip()


def _local_head(repo: Path, branch: str) -> str | None:
    try:
        return _git(repo, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}")
    except StateExportError:
        return None


def _branch_head(repo: Path, branch: str) -> str | None:
    """Resolve the state branch head, preferring the local branch.

    A fresh clone carries only ``origin/<branch>``. Falling back to the
    remote-tracking ref keeps recovery working there and stops export from
    forking a new root commit that would orphan the existing state history.
    """
    local = _local_head(repo, branch)
    if local:
        return local
    try:
        return _git(repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{branch}")
    except StateExportError:
        return None


def _tree_prefix(repo: Path, state_root: Path) -> str:
    """Repo-relative prefix for the state tree (``.athena`` in production)."""
    try:
        return state_root.relative_to(repo).as_posix()
    except ValueError:
        return state_root.name


def _exportable_files(state_root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(state_root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(state_root)
        if _is_excluded(relative):
            continue
        files.append(path)
    return files


def export_state(config, *, now: datetime | None = None, message: str | None = None) -> dict:
    """Commit the local state tree to ``config.state_branch`` as an orphan tree.

    Returns a summary dict with the branch, commit, parent, and file count.
    Raises ``StateExportError`` if git plumbing fails so callers fail closed.
    """
    repo = Path(config.repo_root)
    state_root = Path(config.state_root)
    if not state_root.is_dir():
        raise StateExportError(f"state root does not exist: {state_root}")
    files = _exportable_files(state_root)
    if not files:
        raise StateExportError(f"no exportable state files under {state_root}")

    branch = config.state_branch
    ref = f"refs/heads/{branch}"
    local = _local_head(repo, branch)
    parent = local or _branch_head(repo, branch)
    stamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    commit_message = message or f"athena: state checkpoint {stamp.isoformat()}"

    index_fd, index_path = tempfile.mkstemp(prefix="athena-index-")
    os.close(index_fd)
    try:
        os.unlink(index_path)
        env = {"GIT_INDEX_FILE": index_path}
        _git(repo, "read-tree", "--empty", env=env)
        prefix = _tree_prefix(repo, state_root)
        for path in files:
            blob = _git(repo, "hash-object", "-w", str(path))
            relative = f"{prefix}/{path.relative_to(state_root).as_posix()}"
            mode = "100755" if os.access(path, os.X_OK) else "100644"
            _git(repo, "update-index", "--add", "--cacheinfo", f"{mode},{blob},{relative}", env=env)
        tree = _git(repo, "write-tree", env=env)
        commit_args = ["commit-tree", tree]
        if parent:
            commit_args += ["-p", parent]
        commit_args += ["-m", commit_message]
        commit = _git(repo, *commit_args)
        update = ["update-ref", ref, commit]
        if local:
            update.append(local)
        _git(repo, *update)
    finally:
        if os.path.exists(index_path):
            os.unlink(index_path)

    return {
        "branch": branch,
        "commit": commit,
        "parent": parent,
        "files": len(files),
    }


def recover_state(config, *, overwrite: bool = False) -> dict:
    """Restore durable state from ``config.state_branch`` into the working tree.

    Existing files are preserved unless ``overwrite`` is set, so recovery never
    discards uncommitted work. Returns a summary of what was written/skipped.
    """
    repo = Path(config.repo_root)
    state_root = Path(config.state_root)
    branch = config.state_branch
    head = _branch_head(repo, branch)
    if not head:
        return {
            "available": False,
            "branch": branch,
            "written": [],
            "skipped": [],
        }

    prefix = _tree_prefix(repo, state_root)
    listing = _git(repo, "ls-tree", "-r", "--name-only", head, "--", prefix)
    written: list[str] = []
    skipped: list[str] = []
    warnings: list[str] = []
    for relative in [line for line in listing.splitlines() if line.strip()]:
        parts = Path(relative).parts
        remainder = Path(*parts[len(Path(prefix).parts):])
        if _is_excluded(remainder):
            continue
        target = state_root / remainder
        if target.exists() and not overwrite:
            skipped.append(relative)
            continue
        content = subprocess.run(
            ["git", "show", f"{head}:{relative}"],
            cwd=str(repo),
            capture_output=True,
        )
        if content.returncode != 0:
            raise StateExportError(
                f"git show {head}:{relative} failed: "
                f"{content.stderr.decode('utf-8', 'replace').strip()}"
            )
        try:
            content.stdout.decode("utf-8")
        except UnicodeDecodeError:
            warnings.append(
                f"{relative}: not valid UTF-8; restored byte for byte, "
                "review it before the next export"
            )
        atomic_write_bytes(target, content.stdout)
        written.append(relative)

    return {
        "available": True,
        "branch": branch,
        "commit": head,
        "written": written,
        "skipped": skipped,
        "warnings": warnings,
    }
