"""Configuration for the ATHENA orchestration engine.

Thresholds are configurable rather than hard-coded to one machine. Precedence:
built-in defaults < JSON config file < ``ATHENA_*`` environment variables.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

from .errors import ConfigError

# The nine Pantheon skills ATHENA must be able to dispatch work to.
PANTHEON_SKILLS: tuple[str, ...] = (
    "athena-coordination",
    "themis-independent-pr-review",
    "hephaestus-engineering",
    "apollo-verification",
    "metis-planning",
    "hermes-integration",
    "argus-observability",
    "mnemosyne-memory",
    "prometheus-research",
)

# ZEUS adjudication is a bounded decision authority, not a tenth work skill:
# it is validated separately so the nine-skill dispatch roster stays exact.
ADJUDICATION_SKILL = "zeus-adjudication"

DEFAULT_SCHEDULE = "*/30 * * * *"

# Governance artifacts no autonomous execution may modify without an owner grant.
DEFAULT_PROTECTED_PATHS: tuple[str, ...] = (
    ".agents/skills/",
    ".github/",
    "CODEOWNERS",
    "docs/adr/",
    "docs/ontology/",
    "docs/taxonomy/",
    "docs/specifications/",
    "docs/planning/OWNER-DECISIONS.md",
    "schemas/",
    "catalog/",
    "conformance/",
    "AGENTS.md",
    ".athena/config.json",
    ".athena/authority.json",
)


@dataclass
class AthenaConfig:
    repo_root: Path
    state_root: Path
    schedule: str = DEFAULT_SCHEDULE
    max_uow_seconds: int = 1500
    target_uow_seconds: int = 1200
    checkpoint_reserve_seconds: int = 300
    lock_lease_seconds: int = 1800
    stale_lock_grace_seconds: int = 60
    max_concurrent_workers: int = 3
    max_concurrent_workers_hard_cap: int = 4
    min_free_disk_mb: int = 1024
    max_workspace_mb: int = 8192
    max_memory_percent: int = 90
    max_active_children: int = 3
    merge_authority: bool = False
    protected_paths: tuple[str, ...] = DEFAULT_PROTECTED_PATHS
    required_skills: tuple[str, ...] = PANTHEON_SKILLS
    adjudication_skills: tuple[str, ...] = (ADJUDICATION_SKILL,)
    state_branch: str = "athena/state"

    def __post_init__(self) -> None:
        self.repo_root = Path(self.repo_root).resolve()
        self.state_root = Path(self.state_root).resolve()
        self._validate()

    @property
    def harness_budget_seconds(self) -> int:
        """Wall-clock budget the harness allows per invocation (UoW cap + checkpoint reserve)."""
        return self.max_uow_seconds + self.checkpoint_reserve_seconds

    def _validate(self) -> None:
        if self.max_uow_seconds <= 0:
            raise ConfigError("max_uow_seconds must be positive")
        if self.max_uow_seconds > 1500:
            raise ConfigError("max_uow_seconds must not exceed 25 minutes (1500 s)")
        if not (0 < self.target_uow_seconds <= self.max_uow_seconds):
            raise ConfigError("target_uow_seconds must be in (0, max_uow_seconds]")
        if not (180 <= self.checkpoint_reserve_seconds <= 300):
            raise ConfigError(
                "checkpoint_reserve_seconds must be between 3 and 5 minutes"
            )
        if not (
            self.max_uow_seconds - self.checkpoint_reserve_seconds
            <= self.target_uow_seconds
            <= self.max_uow_seconds
        ):
            raise ConfigError(
                "target_uow_seconds must fall inside the final checkpoint window"
            )
        if self.lock_lease_seconds <= self.max_uow_seconds + self.stale_lock_grace_seconds:
            raise ConfigError("lock_lease_seconds must exceed max UoW plus grace")
        if not (1 <= self.max_concurrent_workers <= self.max_concurrent_workers_hard_cap):
            raise ConfigError("max_concurrent_workers is outside its allowed range")
        if self.min_free_disk_mb < 0 or self.max_workspace_mb <= 0:
            raise ConfigError("resource thresholds must be non-negative")
        if not (1 <= self.max_memory_percent <= 100):
            raise ConfigError("max_memory_percent must be between 1 and 100")
        if not self.required_skills:
            raise ConfigError("required_skills must not be empty")
        if not self.state_branch.strip():
            raise ConfigError("state_branch must not be empty")
        if not self.adjudication_skills:
            raise ConfigError("adjudication_skills must not be empty")
        overlap = set(self.required_skills) & set(self.adjudication_skills)
        if overlap:
            raise ConfigError(
                f"adjudication skills must not be work skills: {sorted(overlap)}"
            )

    # -- derived paths -----------------------------------------------------
    @property
    def state_dir(self) -> Path:
        return self.state_root / "state"

    @property
    def locks_dir(self) -> Path:
        return self.state_root / "locks"

    @property
    def checkpoints_dir(self) -> Path:
        return self.state_root / "checkpoints"

    @property
    def plans_dir(self) -> Path:
        return self.state_root / "plans"

    @property
    def reports_dir(self) -> Path:
        return self.state_root / "reports"

    @property
    def current_path(self) -> Path:
        return self.state_dir / "CURRENT.json"

    @property
    def task_ledger_path(self) -> Path:
        return self.state_dir / "TASK-LEDGER.json"

    @property
    def delegation_ledger_path(self) -> Path:
        return self.state_dir / "DELEGATION-LEDGER.json"

    @property
    def history_path(self) -> Path:
        return self.state_dir / "EXECUTION-HISTORY.jsonl"

    @property
    def deferred_path(self) -> Path:
        return self.state_dir / "DEFERRED-INVOCATIONS.jsonl"

    @property
    def lock_path(self) -> Path:
        return self.locks_dir / "ATHENA.lock"

    @property
    def decisions_path(self) -> Path:
        return self.state_dir / "ZEUS-DECISIONS.jsonl"

    @property
    def decision_briefs_dir(self) -> Path:
        return self.state_root / "decisions" / "briefs"

    @property
    def active_plan_path(self) -> Path:
        return self.plans_dir / "ACTIVE-UOW.md"

    def ensure_dirs(self) -> None:
        for path in (
            self.state_dir,
            self.locks_dir,
            self.checkpoints_dir,
            self.plans_dir,
            self.reports_dir,
            self.decision_briefs_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["repo_root"] = str(self.repo_root)
        data["state_root"] = str(self.state_root)
        data["protected_paths"] = list(self.protected_paths)
        data["required_skills"] = list(self.required_skills)
        data["adjudication_skills"] = list(self.adjudication_skills)
        return data

    # -- loading -----------------------------------------------------------
    @classmethod
    def load(
        cls,
        repo_root: str | Path,
        state_root: str | Path | None = None,
        config_path: str | Path | None = None,
        env: dict[str, str] | None = None,
    ) -> "AthenaConfig":
        env = dict(os.environ if env is None else env)
        repo = Path(repo_root).resolve()
        state = Path(
            state_root or env.get("ATHENA_STATE_DIR") or repo / ".athena"
        ).resolve()

        candidate = Path(config_path) if config_path else repo / ".athena" / "config.json"
        data: dict = {}
        if candidate.is_file():
            try:
                data = json.loads(candidate.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                raise ConfigError(f"invalid config JSON at {candidate}: {exc}") from exc
        elif config_path:
            raise ConfigError(f"config file not found: {candidate}")

        for key, env_name in (
            ("schedule", "ATHENA_SCHEDULE"),
            ("max_uow_seconds", "ATHENA_MAX_UOW_SECONDS"),
            ("target_uow_seconds", "ATHENA_TARGET_UOW_SECONDS"),
            ("checkpoint_reserve_seconds", "ATHENA_CHECKPOINT_RESERVE_SECONDS"),
            ("lock_lease_seconds", "ATHENA_LOCK_LEASE_SECONDS"),
            ("stale_lock_grace_seconds", "ATHENA_STALE_LOCK_GRACE_SECONDS"),
            ("max_concurrent_workers", "ATHENA_MAX_CONCURRENT_WORKERS"),
            ("min_free_disk_mb", "ATHENA_MIN_FREE_DISK_MB"),
            ("max_workspace_mb", "ATHENA_MAX_WORKSPACE_MB"),
            ("max_memory_percent", "ATHENA_MAX_MEMORY_PERCENT"),
        ):
            raw = env.get(env_name)
            if raw not in (None, ""):
                try:
                    data[key] = int(raw) if key != "schedule" else raw
                except ValueError as exc:
                    raise ConfigError(f"{env_name} must be an integer") from exc
        # Merge authority is never granted by a config file or the environment;
        # the dataclass default is False and execution never creates authority.
        merge = env.get("ATHENA_MERGE_AUTHORITY")
        requested = data.pop("merge_authority", False) or (
            merge is not None and merge.strip().lower() in ("1", "true", "yes")
        )
        if requested:
            raise ConfigError(
                "merge authority cannot be granted by config file or environment: "
                "this engine holds no merge capability and execution never creates authority"
            )

        data.pop("repo_root", None)
        data.pop("state_root", None)
        if "protected_paths" in data:
            requested = tuple(data["protected_paths"])
            missing = [p for p in DEFAULT_PROTECTED_PATHS if p not in requested]
            if missing:
                raise ConfigError(
                    "config may not weaken protected_paths; missing governance "
                    f"defaults: {missing}"
                )
            data["protected_paths"] = requested
        if "required_skills" in data:
            data["required_skills"] = tuple(data["required_skills"])
        if "adjudication_skills" in data:
            data["adjudication_skills"] = tuple(data["adjudication_skills"])
        return cls(repo_root=repo, state_root=state, **data)
