import json
import tempfile
import unittest
from pathlib import Path

from athena.config import AthenaConfig
from athena.errors import ConfigError
from athena.tests import make_config


class ConfigTests(unittest.TestCase):
    def test_defaults_are_a_valid_25_minute_uow(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = make_config(Path(tmp))
        self.assertEqual(config.max_uow_seconds, 1500)
        self.assertEqual(config.target_uow_seconds, 1200)
        self.assertEqual(config.checkpoint_reserve_seconds, 300)
        self.assertEqual(config.schedule, "*/30 * * * *")
        self.assertFalse(config.merge_authority)

    def test_rejects_uow_longer_than_25_minutes(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ConfigError):
                make_config(Path(tmp), max_uow_seconds=1800)

    def test_rejects_reserve_outside_three_to_five_minutes(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ConfigError):
                make_config(Path(tmp), checkpoint_reserve_seconds=60)
            with self.assertRaises(ConfigError):
                make_config(Path(tmp), checkpoint_reserve_seconds=400)

    def test_rejects_target_outside_checkpoint_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ConfigError):
                make_config(Path(tmp), target_uow_seconds=600)

    def test_rejects_lease_shorter_than_uow_plus_grace(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ConfigError):
                make_config(Path(tmp), lock_lease_seconds=1500)

    def test_env_overrides_and_config_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = tmp_path / "repo"
            repo.mkdir()
            (repo / ".athena").mkdir()
            (repo / ".athena" / "config.json").write_text(
                '{"max_concurrent_workers": 2, "min_free_disk_mb": 5}', encoding="utf-8"
            )
            config = AthenaConfig.load(
                repo_root=repo,
                state_root=tmp_path / "state",
                env={"ATHENA_MAX_UOW_SECONDS": "1400", "ATHENA_SCHEDULE": "*/30 * * * *"},
            )
        self.assertEqual(config.max_uow_seconds, 1400)
        self.assertEqual(config.max_concurrent_workers, 2)
        self.assertEqual(config.min_free_disk_mb, 5)

    def test_rejects_non_integer_env_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            with self.assertRaises(ConfigError):
                AthenaConfig.load(
                    repo_root=repo,
                    state_root=Path(tmp) / "state",
                    env={"ATHENA_MAX_UOW_SECONDS": "soon"},
                )

    def test_rejects_merge_authority_from_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            with self.assertRaises(ConfigError):
                AthenaConfig.load(
                    repo_root=repo,
                    state_root=Path(tmp) / "state",
                    env={"ATHENA_MERGE_AUTHORITY": "1"},
                )

    def test_rejects_merge_authority_from_config_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            (repo / ".athena").mkdir(parents=True)
            (repo / ".athena" / "config.json").write_text(
                '{"merge_authority": true}', encoding="utf-8"
            )
            with self.assertRaises(ConfigError):
                AthenaConfig.load(repo_root=repo, state_root=Path(tmp) / "state", env={})

    def test_rejects_weakened_protected_paths(self):
        # THEMIS B4: config may add protected paths, never drop governance defaults.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            (repo / ".athena").mkdir(parents=True)
            (repo / ".athena" / "config.json").write_text(
                '{"protected_paths": []}', encoding="utf-8"
            )
            with self.assertRaises(ConfigError):
                AthenaConfig.load(repo_root=repo, state_root=Path(tmp) / "state", env={})

    def test_protected_paths_may_be_extended(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            (repo / ".athena").mkdir(parents=True)
            defaults = AthenaConfig(repo_root=repo, state_root=Path(tmp) / "state")
            (repo / ".athena" / "config.json").write_text(
                '{"protected_paths": %s}'
                % json.dumps(list(defaults.protected_paths) + ["custom/"]),
                encoding="utf-8",
            )
            config = AthenaConfig.load(
                repo_root=repo, state_root=Path(tmp) / "state", env={}
            )
        self.assertIn("custom/", config.protected_paths)

    def test_explicit_false_merge_authority_is_not_a_grant(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            (repo / ".athena").mkdir(parents=True)
            (repo / ".athena" / "config.json").write_text(
                '{"merge_authority": false}', encoding="utf-8"
            )
            config = AthenaConfig.load(
                repo_root=repo,
                state_root=Path(tmp) / "state",
                env={"ATHENA_MERGE_AUTHORITY": "false"},
            )
        self.assertFalse(config.merge_authority)


if __name__ == "__main__":
    unittest.main()
