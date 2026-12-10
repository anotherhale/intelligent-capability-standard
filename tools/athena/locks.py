"""Process-level execution lock with a lease and stale-lock recovery.

Two independent mechanisms protect a single ATHENA orchestrator:

1. An OS advisory ``flock`` held for the lifetime of the process. The kernel
   releases it automatically if the process dies, so a crashed invocation can
   never leave a permanently held local lock.
2. A JSON lease stored in the lock file. It makes the holder visible and lets a
   different host sharing the same durable state detect an abandoned lock.

If another invocation still holds the lock, the caller must record a deferred
invocation rather than start competing work. Stale lock metadata is archived
(never deleted) so recovery is auditable.
"""

from __future__ import annotations

import json
import os
import socket
import weakref
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .clock import Clock, SystemClock
from .errors import LockError
from .store import atomic_write_json

try:  # pragma: no cover - platform guard
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None  # type: ignore[assignment]


@dataclass
class LockResult:
    acquired: bool
    reason: str
    holder: dict[str, Any] | None = None
    recovered: dict[str, Any] | None = None


def _utc(dt: datetime) -> datetime:
    return dt.astimezone(timezone.utc)


# Locks held by this process, keyed by resolved lock path. POSIX flock does not
# always refuse a second lock on the same file from the same process (notably
# on macOS), so a second orchestrator inside one process is rejected explicitly.
_PROCESS_HOLDERS: dict[str, "weakref.ReferenceType[ExecutionLock]"] = {}


def _holder_key(path: Path) -> str:
    return str(Path(path).resolve())


class ExecutionLock:
    def __init__(
        self,
        path: Path,
        clock: Clock | None = None,
        lease_seconds: int = 1800,
        stale_grace_seconds: int = 60,
        hostname: str | None = None,
        pid_alive: Any | None = None,
    ):
        self.path = Path(path)
        self.stale_dir = self.path.parent / "stale"
        self.clock = clock or SystemClock()
        self.lease_seconds = lease_seconds
        self.stale_grace_seconds = stale_grace_seconds
        self.hostname = hostname or socket.gethostname()
        self._pid_alive = pid_alive or self._default_pid_alive
        self._fd: int | None = None
        self.execution_id: str | None = None

    # -- process liveness --------------------------------------------------
    def _default_pid_alive(self, pid: int) -> bool | None:
        if not isinstance(pid, int) or pid <= 0:
            return None
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        except OSError:
            return None
        return True

    def _is_stale(self, info: dict[str, Any] | None, now: datetime) -> bool:
        if not info:
            return False
        if info.get("_corrupt"):
            return True
        expires = info.get("lease_expires_at")
        if not expires:
            return True
        try:
            expiry = datetime.fromisoformat(str(expires).replace("Z", "+00:00"))
        except ValueError:
            return True
        if _utc(now) > _utc(expiry) + timedelta(seconds=self.stale_grace_seconds):
            return True
        if info.get("hostname") == self.hostname:
            alive = self._pid_alive(info.get("pid"))
            if alive is False:
                return True
        return False

    # -- file helpers ------------------------------------------------------
    def _holder_provably_dead(self, info: dict[str, Any] | None) -> bool:
        """True only when the recorded holder is on this host and its pid is gone."""
        if not info:
            return True
        if info.get("hostname") not in (None, self.hostname):
            return False
        pid = info.get("pid")
        if not isinstance(pid, int) or pid <= 0:
            return False
        if pid == os.getpid():
            return False
        return self._pid_alive(pid) is False

    def _read(self) -> dict[str, Any] | None:
        if not self.path.exists():
            return None
        try:
            text = self.path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return {"_corrupt": True, "raw": ""}
        if not text.strip():
            return None
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"_corrupt": True, "raw": text[:2000]}

    def _process_holder(self) -> "ExecutionLock | None":
        key = _holder_key(self.path)
        ref = _PROCESS_HOLDERS.get(key)
        if ref is None:
            return None
        holder = ref()
        if holder is None or holder._fd is None:
            _PROCESS_HOLDERS.pop(key, None)
            return None
        return holder

    def _register(self) -> None:
        _PROCESS_HOLDERS[_holder_key(self.path)] = weakref.ref(self)

    def _unregister(self) -> None:
        key = _holder_key(self.path)
        ref = _PROCESS_HOLDERS.get(key)
        if ref is not None and ref() is self:
            _PROCESS_HOLDERS.pop(key, None)

    def _archive_stale(self, info: dict[str, Any] | None) -> dict[str, Any] | None:
        if info is None:
            return None
        self.stale_dir.mkdir(parents=True, exist_ok=True)
        stamp = _utc(self.clock.now()).strftime("%Y%m%dT%H%M%S%fZ")
        holder = (info or {}).get("execution_id", "unknown")
        target = self.stale_dir / f"ATHENA.lock.{stamp}.{holder}.json"
        atomic_write_json(target, {"archived_at": self.clock.now().isoformat(), "lock": info})
        # The path is deliberately left in place. Unlinking it would let a later
        # opener lock a fresh inode while this process still holds the lock on
        # the old one, which is exactly the overlap the lock must prevent.
        return {"archived_to": str(target), "holder": info}

    def holder(self) -> dict[str, Any] | None:
        return self._read()

    # -- lifecycle ---------------------------------------------------------
    def acquire(self, execution_id: str, slot: str) -> LockResult:
        if fcntl is None:  # pragma: no cover - non-POSIX fallback
            raise LockError("advisory locking is unavailable on this platform")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        holder = self._process_holder()
        if holder is not None and holder is not self:
            return LockResult(False, "active", holder=self._read())
        fd = os.open(str(self.path), os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd)
            return LockResult(False, "active", holder=self._read())

        now = _utc(self.clock.now())
        existing = self._read()
        recovered = None
        if existing and existing.get("execution_id") != execution_id:
            foreign_unexpired = (
                existing.get("hostname") not in (None, self.hostname)
                and not self._is_stale(existing, now)
            )
            if foreign_unexpired:
                fcntl.flock(fd, fcntl.LOCK_UN)
                os.close(fd)
                return LockResult(False, "active_remote", holder=existing)
            already_released = existing.get("status") == "RELEASED"
            if not already_released and (
                self._is_stale(existing, now)
                or existing.get("hostname") == self.hostname
            ):
                recovered = self._archive_stale(existing)

        info = {
            "execution_id": execution_id,
            "slot": slot,
            "pid": os.getpid(),
            "hostname": self.hostname,
            "acquired_at": now.isoformat(),
            "heartbeat_at": now.isoformat(),
            "lease_seconds": self.lease_seconds,
            "lease_expires_at": (now + timedelta(seconds=self.lease_seconds)).isoformat(),
            "status": "HELD",
        }
        self._write(fd, info)
        self._fd = fd
        self.execution_id = execution_id
        self._register()
        return LockResult(True, "acquired", recovered=recovered)

    def _write(self, fd: int, info: dict[str, Any]) -> None:
        payload = json.dumps(info, indent=2, sort_keys=True).encode("utf-8")
        os.lseek(fd, 0, os.SEEK_SET)
        os.ftruncate(fd, 0)
        os.write(fd, payload)
        os.fsync(fd)

    def heartbeat(self) -> dict[str, Any]:
        if self._fd is None or self.execution_id is None:
            raise LockError("cannot heartbeat a lock this process does not hold")
        info = self._read() or {}
        if info.get("execution_id") != self.execution_id:
            raise LockError("lock ownership changed; refusing to heartbeat")
        now = _utc(self.clock.now())
        info["heartbeat_at"] = now.isoformat()
        info["lease_expires_at"] = (
            now + timedelta(seconds=self.lease_seconds)
        ).isoformat()
        self._write(self._fd, info)
        return info

    def release(self) -> dict[str, Any] | None:
        if self._fd is None:
            return None
        info = self._read() or {}
        owned = info.get("execution_id") in (None, self.execution_id)
        if owned:
            info["status"] = "RELEASED"
            info["released_at"] = _utc(self.clock.now()).isoformat()
        try:
            if owned:
                self._write(self._fd, info)
        finally:
            fcntl.flock(self._fd, fcntl.LOCK_UN)
            os.close(self._fd)
            self._fd = None
            self._unregister()
        return info if owned else None

    def release_owned(self, execution_id: str | None) -> dict[str, Any]:
        """Release a lease owned by ``execution_id`` from any process.

        ``begin`` and ``finish`` normally run in separate processes, so
        ``finish`` has no in-memory fd. In that case it takes the advisory lock
        to prove the prior process is gone, then marks the durable lease
        RELEASED only when this execution owns it. It never clobbers a live
        process or a foreign holder. The returned mapping states the real
        outcome so callers can report it honestly.
        """
        if self._fd is not None:
            info = self.release()
            if info is None:
                return {
                    "released": False,
                    "status": "NOT_OWNED",
                    "reason": "lock ownership changed; not released",
                }
            return {
                "released": True,
                "status": info.get("status"),
                "released_at": info.get("released_at"),
            }
        if fcntl is None:  # pragma: no cover - non-POSIX fallback
            return {"released": False, "status": "UNSUPPORTED", "reason": "advisory locking unavailable"}
        if not self.path.exists():
            return {"released": True, "status": "ABSENT", "reason": "no lock file"}
        fd = os.open(str(self.path), os.O_RDWR)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                return {
                    "released": False,
                    "status": "HELD_BY_LIVE_PROCESS",
                    "reason": "another process holds the advisory lock; refusing to release",
                }
            info = self._read() or {}
            if execution_id is not None and info.get("execution_id") not in (None, execution_id):
                return {
                    "released": False,
                    "status": info.get("status", "UNKNOWN"),
                    "reason": "lock belongs to a different execution",
                    "holder": info,
                }
            if info.get("status") == "RELEASED":
                return {
                    "released": True,
                    "status": "RELEASED",
                    "released_at": info.get("released_at"),
                    "already": True,
                }
            info["status"] = "RELEASED"
            info["released_at"] = _utc(self.clock.now()).isoformat()
            info.setdefault("release_reason", "finish released the lease")
            self._write(fd, info)
            return {
                "released": True,
                "status": "RELEASED",
                "released_at": info["released_at"],
            }
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:  # pragma: no cover - fd may already be unlocked
                pass
            os.close(fd)

    def force_release(self, *, reason: str = "operator release", force: bool = False) -> dict[str, Any]:
        """Release a lock left behind by a dead invocation.

        Safe by default: it refuses while a live process holds the advisory
        lock or while the lease is still valid. ``force`` only overrides the
        lease when the recorded holder is provably dead on this host; it never
        releases a live process or a foreign holder it cannot inspect.
        """
        if fcntl is None:  # pragma: no cover - non-POSIX fallback
            raise LockError("advisory locking is unavailable on this platform")
        if not self.path.exists():
            return {"status": "ABSENT"}
        fd = os.open(str(self.path), os.O_RDWR)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                raise LockError(
                    "lock is held by a live process; refusing to release"
                )
            info = self._read() or {}
            if info.get("status") == "RELEASED":
                return info
            if info and not self._is_stale(info, _utc(self.clock.now())):
                if not force:
                    raise LockError(
                        "lock lease is still valid; pass force to override a known-dead holder"
                    )
                if not self._holder_provably_dead(info):
                    raise LockError(
                        "cannot prove the lock holder is dead (foreign host or live pid); "
                        "refusing forced release"
                    )
            info["status"] = "RELEASED"
            info["released_at"] = _utc(self.clock.now()).isoformat()
            info["release_reason"] = reason
            self._write(fd, info)
            return info
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:  # pragma: no cover - fd may already be unlocked
                pass
            os.close(fd)
