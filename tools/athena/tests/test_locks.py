import json
import multiprocessing
import os
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from athena.clock import FakeClock
from athena.errors import LockError
from athena.locks import ExecutionLock
from athena.store import atomic_write_json


def make_lock(path: Path, clock: FakeClock, **kwargs) -> ExecutionLock:
    return ExecutionLock(
        path,
        clock=clock,
        lease_seconds=kwargs.pop("lease_seconds", 1800),
        stale_grace_seconds=kwargs.pop("stale_grace_seconds", 0),
        **kwargs,
    )


class LockTests(unittest.TestCase):
    def test_acquire_and_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            first = make_lock(path, clock, hostname="host-a")
            result = first.acquire("ATHENA-ICS-20261208T1000Z-aaaaaa", "2026-12-08T10:00Z")
            self.assertTrue(result.acquired)
            info = first.holder()
            self.assertEqual(info["status"], "HELD")
            self.assertEqual(info["execution_id"], "ATHENA-ICS-20261208T1000Z-aaaaaa")
            released = first.release()
            self.assertEqual(released["status"], "RELEASED")

    def test_competing_acquire_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            first = make_lock(path, clock, hostname="host-a")
            second = make_lock(path, clock, hostname="host-a")
            self.assertTrue(first.acquire("ATHENA-ICS-20261208T1000Z-aaaaaa", "s1").acquired)
            blocked = second.acquire("ATHENA-ICS-20261208T1000Z-bbbbbb", "s1")
            self.assertFalse(blocked.acquired)
            self.assertEqual(blocked.reason, "active")
            self.assertEqual(
                blocked.holder["execution_id"], "ATHENA-ICS-20261208T1000Z-aaaaaa"
            )
            first.release()
            self.assertTrue(second.acquire("ATHENA-ICS-20261208T1030Z-cccccc", "s2").acquired)

    def test_expired_foreign_lease_is_recovered_and_archived(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            stale = {
                "execution_id": "ATHENA-ICS-20260101T0000Z-dead00",
                "pid": 424242,
                "hostname": "host-b",
                "acquired_at": "2025-12-31T23:00:00+00:00",
                "heartbeat_at": "2025-12-31T23:00:00+00:00",
                "lease_expires_at": "2025-12-31T23:30:00+00:00",
                "status": "HELD",
            }
            atomic_write_json(path, stale)
            lock = make_lock(path, clock, hostname="host-a")
            result = lock.acquire("ATHENA-ICS-20261208T1000Z-dddddd", "s")
            self.assertTrue(result.acquired)
            self.assertIsNotNone(result.recovered)
            archived = list((path.parent / "stale").glob("*.json"))
            self.assertEqual(len(archived), 1)
            self.assertEqual(
                json.loads(archived[0].read_text())["lock"]["execution_id"],
                stale["execution_id"],
            )

    def test_dead_pid_on_same_host_is_recovered(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            atomic_write_json(
                path,
                {
                    "execution_id": "ATHENA-ICS-20260101T0000Z-dead01",
                    "pid": 999999,
                    "hostname": "host-a",
                    "lease_expires_at": (clock.now() + timedelta(hours=1)).isoformat(),
                    "status": "HELD",
                },
            )
            lock = make_lock(path, clock, hostname="host-a", pid_alive=lambda pid: False)
            result = lock.acquire("ATHENA-ICS-20261208T1000Z-eeeeee", "s")
            self.assertTrue(result.acquired)
            self.assertIsNotNone(result.recovered)

    def test_live_foreign_holder_is_not_stolen(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            atomic_write_json(
                path,
                {
                    "execution_id": "ATHENA-ICS-20260101T0000Z-live01",
                    "pid": 1234,
                    "hostname": "host-b",
                    "lease_expires_at": (clock.now() + timedelta(hours=1)).isoformat(),
                    "status": "HELD",
                },
            )
            lock = make_lock(path, clock, hostname="host-a")
            result = lock.acquire("ATHENA-ICS-20261208T1000Z-ffffff", "s")
            self.assertFalse(result.acquired)
            self.assertEqual(result.reason, "active_remote")

    def test_corrupt_lock_is_archived_and_recovered(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            path.write_text("this is not json", encoding="utf-8")
            lock = make_lock(path, clock, hostname="host-a")
            result = lock.acquire("ATHENA-ICS-20261208T1000Z-aaaaaa", "s")
            self.assertTrue(result.acquired)
            archived = list((path.parent / "stale").glob("*.json"))
            self.assertEqual(len(archived), 1)
            self.assertTrue(json.loads(archived[0].read_text())["lock"]["_corrupt"])

    def test_heartbeat_refuses_after_ownership_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            lock = make_lock(path, clock, hostname="host-a")
            lock.acquire("ATHENA-ICS-20261208T1000Z-aaaaaa", "s")
            atomic_write_json(
                path,
                {
                    "execution_id": "ATHENA-ICS-20261208T1000Z-other1",
                    "pid": os.getpid(),
                    "hostname": "host-a",
                    "lease_expires_at": (clock.now() + timedelta(hours=1)).isoformat(),
                },
            )
            with self.assertRaises(LockError):
                lock.heartbeat()
            lock.release()

    def test_stale_recovery_keeps_lock_path_intact(self):
        """Recovering stale metadata must not replace the lock file.

        Unlinking the path would let a second orchestrator lock a fresh inode
        while a live process still holds the old one, defeating overlap
        prevention entirely.
        """
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            first = make_lock(path, clock, hostname="host-a")
            self.assertTrue(first.acquire("ATHENA-ICS-20261208T1000Z-aaaaaa", "s1"))
            inode_before = path.stat().st_ino

            clock.advance(7200)
            second = make_lock(path, clock, hostname="host-a")
            # The live holder still owns the flock, so the second acquire is
            # refused and nothing is archived or rewritten.
            blocked = second.acquire("ATHENA-ICS-20261208T1200Z-bbbbbb", "s2")
            self.assertFalse(blocked.acquired)
            self.assertEqual(blocked.reason, "active")
            self.assertTrue(path.exists())
            self.assertEqual(path.stat().st_ino, inode_before)
            self.assertEqual(
                json.loads(path.read_text())["execution_id"],
                "ATHENA-ICS-20261208T1000Z-aaaaaa",
            )
            first.release()

    def test_heartbeat_extends_lease(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            lock = make_lock(path, clock, hostname="host-a")
            lock.acquire("ATHENA-ICS-20261208T1000Z-aaaaaa", "s")
            before = lock.holder()["lease_expires_at"]
            clock.advance(600)
            after = lock.heartbeat()["lease_expires_at"]
            self.assertNotEqual(before, after)
            lock.release()

    def test_force_release_clears_a_stale_dead_holder(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            atomic_write_json(
                path,
                {
                    "execution_id": "ATHENA-DEAD",
                    "status": "HELD",
                    "hostname": "host-a",
                    "lease_expires_at": (
                        clock.now() - timedelta(seconds=10)
                    ).isoformat(),
                },
            )
            lock = make_lock(path, clock, hostname="host-a")
            released = lock.force_release(reason="test cleanup")
            self.assertEqual(released["status"], "RELEASED")
            self.assertEqual(lock.holder()["status"], "RELEASED")

    def test_force_release_refuses_a_live_foreign_holder(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            atomic_write_json(
                path,
                {
                    "execution_id": "ATHENA-LIVE-REMOTE",
                    "pid": 1234,
                    "hostname": "host-b",
                    "lease_expires_at": (clock.now() + timedelta(hours=1)).isoformat(),
                    "status": "HELD",
                },
            )
            lock = make_lock(path, clock, hostname="host-a")
            with self.assertRaises(LockError):
                lock.force_release(reason="cleanup")
            self.assertEqual(lock.holder()["execution_id"], "ATHENA-LIVE-REMOTE")

    def test_force_release_with_force_still_refuses_a_foreign_live_holder(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            atomic_write_json(
                path,
                {
                    "execution_id": "ATHENA-LIVE-REMOTE",
                    "pid": 1234,
                    "hostname": "host-b",
                    "lease_expires_at": (clock.now() + timedelta(hours=1)).isoformat(),
                    "status": "HELD",
                },
            )
            lock = make_lock(path, clock, hostname="host-a")
            with self.assertRaises(LockError) as ctx:
                lock.force_release(reason="cleanup", force=True)
            self.assertIn("cannot prove", str(ctx.exception))
            self.assertEqual(lock.holder()["execution_id"], "ATHENA-LIVE-REMOTE")
            self.assertEqual(lock.holder()["status"], "HELD")

    def test_release_owned_releases_a_dead_process_lease(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            holder = make_lock(path, clock, hostname="host-a")
            self.assertTrue(holder.acquire("E1", "slot"))
            # A separate process finishing later has no fd: closing the fd here
            # models the kernel dropping the flock when the begin process exits.
            os.close(holder._fd)
            holder._fd = None
            finisher = make_lock(path, clock, hostname="host-a")
            result = finisher.release_owned("E1")
            self.assertTrue(result["released"])
            self.assertEqual(result["status"], "RELEASED")
            self.assertEqual(json.loads(path.read_text())["status"], "RELEASED")

    def test_release_owned_refuses_while_a_live_process_holds(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            holder = make_lock(path, clock, hostname="host-a")
            self.assertTrue(holder.acquire("E1", "slot"))
            finisher = make_lock(path, clock, hostname="host-a")
            result = finisher.release_owned("E1")
            self.assertFalse(result["released"])
            self.assertEqual(result["status"], "HELD_BY_LIVE_PROCESS")
            self.assertEqual(holder.holder()["status"], "HELD")
            holder.release()

    def test_release_owned_refuses_a_foreign_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            holder = make_lock(path, clock, hostname="host-a")
            self.assertTrue(holder.acquire("E1", "slot"))
            os.close(holder._fd)
            holder._fd = None
            finisher = make_lock(path, clock, hostname="host-a")
            result = finisher.release_owned("E2")
            self.assertFalse(result["released"])
            self.assertEqual(result["status"], "HELD")
            self.assertEqual(json.loads(path.read_text())["status"], "HELD")

    def test_force_release_refuses_a_live_local_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            clock = FakeClock()
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            atomic_write_json(
                path,
                {
                    "execution_id": "ATHENA-LIVE-LOCAL",
                    "pid": 4321,
                    "hostname": "host-a",
                    "lease_expires_at": (clock.now() + timedelta(hours=1)).isoformat(),
                    "status": "HELD",
                },
            )
            lock = make_lock(path, clock, hostname="host-a", pid_alive=lambda pid: True)
            with self.assertRaises(LockError):
                lock.force_release(reason="cleanup")
            self.assertEqual(lock.holder()["status"], "HELD")


def _concurrent_acquire(
    path_str: str,
    execution_id: str,
    results_path: str,
    barrier,
    attempts,
    all_done,
    hold: bool,
    expected: int,
) -> None:
    """Child process: race for the lock and record the outcome."""
    barrier.wait()
    lock = ExecutionLock(
        Path(path_str),
        hostname="host-a",
        lease_seconds=30,
        stale_grace_seconds=60,
    )
    result = lock.acquire(execution_id, "slot")
    line = f"{execution_id}\t{int(result.acquired)}\t{result.reason}\n"
    fd = os.open(results_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, line.encode("utf-8"))
    finally:
        os.close(fd)
    with attempts.get_lock():
        attempts.value += 1
        if attempts.value >= expected:
            all_done.set()
    if result.acquired and hold:
        all_done.wait(20)
        lock.release()


class LockConcurrencyTests(unittest.TestCase):
    """Real multi-process contention: exactly one orchestrator may hold the lock."""

    def test_only_one_of_many_processes_acquires(self):
        n = 6
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "locks" / "ATHENA.lock"
            path.parent.mkdir(parents=True)
            results = Path(tmp) / "results.tsv"
            ctx = multiprocessing.get_context("spawn")
            barrier = ctx.Barrier(n)
            attempts = ctx.Value("i", 0)
            all_done = ctx.Event()
            procs = [
                ctx.Process(
                    target=_concurrent_acquire,
                    args=(
                        str(path),
                        f"ATHENA-ICS-RACE-{index}",
                        str(results),
                        barrier,
                        attempts,
                        all_done,
                        True,
                        n,
                    ),
                )
                for index in range(n)
            ]
            for proc in procs:
                proc.start()
            for proc in procs:
                proc.join(60)
                self.assertFalse(proc.is_alive())
                self.assertEqual(proc.exitcode, 0)

            rows = [
                line.split("\t")
                for line in results.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(len(rows), n)
            winners = [row for row in rows if row[1] == "1"]
            self.assertEqual(len(winners), 1, rows)
            for row in rows:
                if row[1] == "0":
                    self.assertIn(row[2], {"active", "active_remote"}, rows)

            # The winner released on exit, so the lock is free for the next run.
            final = ExecutionLock(path, hostname="host-a")
            self.assertTrue(final.acquire("ATHENA-ICS-AFTER", "slot").acquired)


if __name__ == "__main__":
    unittest.main()
