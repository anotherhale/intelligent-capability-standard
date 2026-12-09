"""Repository identity used to separate repository from branch in reports."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from athena.repo import RepoInspector


def _git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, text=True
    )


class RepositoryIdentityTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        _git(self.root, "init", "-q")
        _git(self.root, "config", "user.email", "t@example.com")
        _git(self.root, "config", "user.name", "t")
        (self.root / "f").write_text("x")
        _git(self.root, "add", "f")
        _git(self.root, "commit", "-qm", "init")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_origin_remote_becomes_owner_name(self) -> None:
        _git(
            self.root,
            "remote",
            "add",
            "origin",
            "https://github.com/anotherhale/intelligent-capability-standard.git",
        )
        state = RepoInspector(self.root).capture()
        self.assertEqual(
            state.repository, "anotherhale/intelligent-capability-standard"
        )
        self.assertEqual(state.to_dict()["repository"], state.repository)

    def test_ssh_remote_is_normalised(self) -> None:
        _git(self.root, "remote", "add", "origin", "git@github.com:owner/repo.git")
        self.assertEqual(RepoInspector(self.root).capture().repository, "owner/repo")

    def test_no_remote_falls_back_to_directory_name(self) -> None:
        state = RepoInspector(self.root).capture()
        self.assertEqual(state.repository, self.root.name)


class RuntimeStateIsNotTrackedTests(unittest.TestCase):
    """B2: .athena/ is runtime state and must not be tracked in git."""

    def test_no_athena_state_file_is_tracked(self) -> None:
        root = Path(__file__).resolve().parents[3]
        if not (root / ".git").exists():
            return
        tracked = subprocess.run(
            ["git", "ls-files", ".athena"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        self.assertEqual(tracked, [], f"runtime state is tracked: {tracked[:5]}")


if __name__ == "__main__":
    unittest.main()
