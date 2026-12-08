import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from athena.clock import FakeClock
from athena.errors import ConfigError
from athena.locks import LockResult
from athena.scheduler import decide_overlap, parse_cron, record_deferred, validate_schedule
from athena.state import StateStore
from athena.tests import make_config


class ScheduleTests(unittest.TestCase):
    def test_slash_thirty_is_valid(self):
        schedule = validate_schedule("*/30 * * * *")
        self.assertTrue(schedule.is_every_30_minutes)
        self.assertEqual(schedule.interval_minutes, 30)

    def test_offset_thirty_is_also_valid(self):
        schedule = validate_schedule("15,45 * * * *")
        self.assertTrue(schedule.is_every_30_minutes)

    def test_fifteen_minute_schedule_is_rejected(self):
        with self.assertRaises(ConfigError):
            validate_schedule("*/15 * * * *")

    def test_hourly_schedule_is_rejected(self):
        with self.assertRaises(ConfigError):
            validate_schedule("0 * * * *")

    def test_business_hours_schedule_is_rejected(self):
        with self.assertRaises(ConfigError):
            validate_schedule("*/30 9-17 * * *")

    def test_next_occurrence(self):
        schedule = parse_cron("*/30 * * * *")
        now = datetime(2026, 12, 8, 10, 7, tzinfo=timezone.utc)
        self.assertEqual(
            schedule.next_occurrence(now),
            datetime(2026, 12, 8, 10, 30, tzinfo=timezone.utc),
        )
        boundary = datetime(2026, 12, 8, 10, 30, tzinfo=timezone.utc)
        self.assertEqual(
            schedule.next_occurrence(boundary),
            datetime(2026, 12, 8, 11, 0, tzinfo=timezone.utc),
        )

    def test_overlap_decision_defers_when_lock_is_held(self):
        decision = decide_overlap(
            LockResult(False, "active", holder={"execution_id": "ATHENA-ICS-x"})
        )
        self.assertFalse(decision.run)
        self.assertIn("still holds", decision.reason)

    def test_deferred_invocation_is_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = make_config(Path(tmp))
            store = StateStore(config)
            clock = FakeClock()
            record_deferred(
                store,
                execution_id="ATHENA-ICS-20261208T1000Z-abcdef",
                slot="2026-12-08T10:00Z",
                reason="previous invocation still holds the execution lock",
                holder={"execution_id": "ATHENA-ICS-20261208T0930Z-111111"},
                now=clock.now(),
            )
            deferred = store.deferred()
            history = store.history()
        self.assertEqual(len(deferred), 1)
        self.assertEqual(deferred[0]["event"], "UOW_DEFERRED")
        self.assertEqual(deferred[0]["next_opportunity"], "2026-01-01T00:30:00+00:00")
        self.assertEqual(history[-1]["event"], "UOW_DEFERRED")


if __name__ == "__main__":
    unittest.main()
