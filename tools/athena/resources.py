"""Configurable resource guards.

Thresholds come from :class:`AthenaConfig`; nothing is hard-coded to a specific
machine. When a hard threshold is crossed the UoW must stop starting new work,
persist a resource blocker and checkpoint safely.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .errors import ResourceBlocked

_SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".mypy_cache"}


@dataclass
class ResourceReport:
    free_disk_mb: int | None = None
    workspace_mb: int | None = None
    memory_percent: int | None = None
    active_children: int = 0
    warnings: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)

    @property
    def safe(self) -> bool:
        return not self.blockers

    def to_dict(self) -> dict:
        return {
            "free_disk_mb": self.free_disk_mb,
            "workspace_mb": self.workspace_mb,
            "memory_percent": self.memory_percent,
            "active_children": self.active_children,
            "warnings": list(self.warnings),
            "blockers": list(self.blockers),
        }


def _dir_size_mb(root: Path, limit_seconds: float = 5.0) -> int:
    import time

    deadline = time.monotonic() + limit_seconds
    total = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS]
        for name in filenames:
            try:
                total += os.path.getsize(os.path.join(dirpath, name))
            except OSError:
                pass
        if time.monotonic() > deadline:
            break
    return total // (1024 * 1024)


def _memory_percent() -> int | None:
    try:
        if Path("/proc/meminfo").is_file():
            info: dict[str, int] = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                key, _, rest = line.partition(":")
                info[key] = int(rest.strip().split()[0])
            total = info.get("MemTotal")
            available = info.get("MemAvailable")
            if total and available:
                return int(round(100 * (total - available) / total))
    except (OSError, ValueError):
        return None
    try:
        total = int(
            subprocess.run(
                ["sysctl", "-n", "hw.memsize"],
                capture_output=True,
                text=True,
                timeout=5,
            ).stdout.strip()
        )
        page_size = int(
            subprocess.run(
                ["sysctl", "-n", "hw.pagesize"],
                capture_output=True,
                text=True,
                timeout=5,
            ).stdout.strip()
        )
        vm = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=5).stdout
        free_pages = 0
        for line in vm.splitlines():
            if line.startswith("Pages free") or line.startswith("Pages inactive"):
                free_pages += int(line.split(":")[1].strip().rstrip("."))
        used = total - free_pages * page_size
        return max(0, min(100, int(round(100 * used / total))))
    except (OSError, ValueError, subprocess.SubprocessError, ZeroDivisionError):
        return None


class ResourceMonitor:
    def __init__(self, config):
        self.config = config

    def check(self, workspace: str | Path | None = None, active_children: int = 0) -> ResourceReport:
        report = ResourceReport(active_children=active_children)
        try:
            usage = shutil.disk_usage(str(self.config.state_root))
            report.free_disk_mb = usage.free // (1024 * 1024)
        except OSError as exc:
            report.warnings.append(f"disk check unavailable: {exc}")

        workspace_path = Path(workspace or self.config.repo_root)
        if workspace_path.exists():
            report.workspace_mb = _dir_size_mb(workspace_path)

        report.memory_percent = _memory_percent()

        if (
            report.free_disk_mb is not None
            and report.free_disk_mb < self.config.min_free_disk_mb
        ):
            report.blockers.append(
                f"free disk {report.free_disk_mb} MB below minimum "
                f"{self.config.min_free_disk_mb} MB"
            )
        if (
            report.workspace_mb is not None
            and report.workspace_mb > self.config.max_workspace_mb
        ):
            report.blockers.append(
                f"workspace {report.workspace_mb} MB exceeds limit "
                f"{self.config.max_workspace_mb} MB"
            )
        if (
            report.memory_percent is not None
            and report.memory_percent > self.config.max_memory_percent
        ):
            report.blockers.append(
                f"memory use {report.memory_percent}% exceeds limit "
                f"{self.config.max_memory_percent}%"
            )
        if active_children > self.config.max_active_children:
            report.blockers.append(
                f"{active_children} active child agents exceed limit "
                f"{self.config.max_active_children}"
            )
        if active_children >= self.config.max_concurrent_workers:
            report.warnings.append(
                f"{active_children} active children reached worker limit "
                f"{self.config.max_concurrent_workers}; no new workers will start"
            )
        return report

    def assert_safe(self, workspace: str | Path | None = None, active_children: int = 0) -> ResourceReport:
        report = self.check(workspace=workspace, active_children=active_children)
        if not report.safe:
            raise ResourceBlocked("; ".join(report.blockers), report.to_dict())
        return report
