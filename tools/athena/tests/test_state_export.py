import subprocess
import tempfile
import unittest
from pathlib import Path

from athena.config import AthenaConfig
from athena.state_export import StateExportError, export_state, recover_state


def _git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=str(repo), capture_output=True, text=True
    )
    if result.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {result.stderr}")
    return result.stdout.strip()


class StateExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-q")
        _git(self.repo, "config", "user.name", "ATHENA Test")
        _git(self.repo, "config", "user.email", "athena@example.test")
        (self.repo / "README.md").write_text("repo\n", encoding="utf-8")
        _git(self.repo, "add", "README.md")
        _git(self.repo, "commit", "-q", "-m", "initial")
        self.config = AthenaConfig(
            repo_root=self.repo, state_root=self.repo / ".athena"
        )
        self.config.ensure_dirs()
        (self.config.state_dir / "CURRENT.json").write_text(
            '{"execution_id": "E1"}', encoding="utf-8"
        )
        (self.config.state_dir / "TASK-LEDGER.json").write_text(
            '{"tasks": {}}', encoding="utf-8"
        )
        (self.config.locks_dir / "ATHENA.lock").write_text("lock", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_export_creates_state_branch_without_switching(self):
        before = _git(self.repo, "rev-parse", "--abbrev-ref", "HEAD")
        result = export_state(self.config, message="checkpoint")
        self.assertEqual(result["branch"], "athena/state")
        self.assertEqual(result["files"], 2)
        self.assertEqual(_git(self.repo, "rev-parse", "--abbrev-ref", "HEAD"), before)
        tree = _git(
            self.repo, "ls-tree", "-r", "--name-only", "athena/state"
        ).splitlines()
        self.assertIn(".athena/state/CURRENT.json", tree)
        self.assertIn(".athena/state/TASK-LEDGER.json", tree)
        self.assertNotIn(".athena/locks/ATHENA.lock", tree)

    def test_export_is_incremental_with_parent(self):
        first = export_state(self.config, message="one")
        second = export_state(self.config, message="two")
        self.assertEqual(second["parent"], first["commit"])
        self.assertNotEqual(second["commit"], first["commit"])

    def test_recover_restores_missing_state(self):
        export_state(self.config)
        (self.config.state_dir / "CURRENT.json").unlink()
        result = recover_state(self.config)
        self.assertTrue(result["available"])
        self.assertIn(".athena/state/CURRENT.json", result["written"])
        self.assertEqual(
            (self.config.state_dir / "CURRENT.json").read_text(encoding="utf-8"),
            '{"execution_id": "E1"}',
        )

    def test_recover_preserves_local_state_by_default(self):
        export_state(self.config)
        (self.config.state_dir / "CURRENT.json").write_text(
            '{"execution_id": "LOCAL"}', encoding="utf-8"
        )
        result = recover_state(self.config)
        self.assertIn(".athena/state/CURRENT.json", result["skipped"])
        self.assertEqual(
            (self.config.state_dir / "CURRENT.json").read_text(encoding="utf-8"),
            '{"execution_id": "LOCAL"}',
        )
        overwritten = recover_state(self.config, overwrite=True)
        self.assertIn(".athena/state/CURRENT.json", overwritten["written"])
        self.assertEqual(
            (self.config.state_dir / "CURRENT.json").read_text(encoding="utf-8"),
            '{"execution_id": "E1"}',
        )

    def test_recover_without_branch_is_unavailable(self):
        result = recover_state(self.config)
        self.assertFalse(result["available"])

    def test_recover_restores_non_utf8_blob_byte_for_byte(self):
        """One undecodable state file must not abort recovery of the rest.

        Regression: recovery decoded every blob as strict UTF-8, so a single
        checkpoint holding invalid bytes raised UnicodeDecodeError and no state
        was restored at all.
        """
        corrupt = self.config.checkpoints_dir / "2026-12-09" / "UOW-X.md"
        corrupt.parent.mkdir(parents=True, exist_ok=True)
        raw = b"header\n\xff\xfe invalid utf-8 \x80\n"
        corrupt.write_bytes(raw)
        export_state(self.config)
        corrupt.unlink()
        (self.config.state_dir / "CURRENT.json").unlink()

        result = recover_state(self.config)

        self.assertTrue(result["available"])
        self.assertIn(".athena/checkpoints/2026-12-09/UOW-X.md", result["written"])
        self.assertEqual(corrupt.read_bytes(), raw)
        self.assertEqual(
            (self.config.state_dir / "CURRENT.json").read_text(encoding="utf-8"),
            '{"execution_id": "E1"}',
        )
        self.assertEqual(len(result["warnings"]), 1)
        self.assertIn("not valid UTF-8", result["warnings"][0])

    def test_recover_uses_remote_tracking_state_branch(self):
        """A fresh clone only has origin/athena/state; recovery must still work."""
        exported = export_state(self.config)
        _git(self.repo, "update-ref", "-d", "refs/heads/athena/state")
        _git(
            self.repo,
            "update-ref",
            "refs/remotes/origin/athena/state",
            exported["commit"],
        )
        (self.config.state_dir / "CURRENT.json").unlink()
        result = recover_state(self.config)
        self.assertTrue(result["available"])
        self.assertEqual(result["commit"], exported["commit"])
        self.assertEqual(
            (self.config.state_dir / "CURRENT.json").read_text(encoding="utf-8"),
            '{"execution_id": "E1"}',
        )

    def test_export_keeps_lineage_from_remote_tracking_branch(self):
        """Export must not fork a new root commit when only origin has the branch."""
        exported = export_state(self.config, message="one")
        _git(self.repo, "update-ref", "-d", "refs/heads/athena/state")
        _git(
            self.repo,
            "update-ref",
            "refs/remotes/origin/athena/state",
            exported["commit"],
        )
        second = export_state(self.config, message="two")
        self.assertEqual(second["parent"], exported["commit"])

    def test_export_missing_state_root_fails_closed(self):
        self.config.state_root = self.root / "absent"
        with self.assertRaises(StateExportError):
            export_state(self.config)

    def test_export_and_recover_skip_lock_files_beside_ledgers(self):
        """Ledger locks live beside the ledgers, not only under locks/."""
        lock = self.config.state_dir / "TASK-LEDGER.json.lock"
        lock.write_text("held", encoding="utf-8")
        exported = export_state(self.config, message="checkpoint")
        self.assertEqual(exported["files"], 2)
        tree = _git(
            self.repo, "ls-tree", "-r", "--name-only", "athena/state"
        ).splitlines()
        self.assertNotIn(".athena/state/TASK-LEDGER.json.lock", tree)

        for path in self.config.state_dir.glob("*.lock"):
            path.unlink()
        result = recover_state(self.config)
        self.assertNotIn(".athena/state/TASK-LEDGER.json.lock", result["written"])
        self.assertFalse(lock.exists())
