import unittest
from datetime import datetime

from athena.clock import FakeClock
from athena.errors import DeadlineExceeded
from athena.watchdog import Watchdog


class WatchdogTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()

    def test_remaining_and_expiry(self):
        watchdog = Watchdog(self.clock, 60).start()
        self.assertAlmostEqual(watchdog.remaining_seconds(), 60)
        self.clock.advance(30)
        self.assertAlmostEqual(watchdog.remaining_seconds(), 30)
        self.assertFalse(watchdog.expired)
        self.clock.advance(31)
        self.assertTrue(watchdog.expired)
        with self.assertRaises(DeadlineExceeded):
            watchdog.check()

    def test_child_deadline_is_capped_by_budget(self):
        watchdog = Watchdog(self.clock, 60).start()
        self.clock.advance(50)
        deadline = datetime.fromisoformat(watchdog.child_deadline(30))
        span = (deadline - self.clock.now()).total_seconds()
        self.assertLessEqual(span, 10.0001)

    def test_start_is_required(self):
        with self.assertRaises(RuntimeError):
            Watchdog(self.clock, 10).remaining_seconds()

    def test_budget_must_be_positive(self):
        with self.assertRaises(ValueError):
            Watchdog(self.clock, 0)

    def test_negative_budget_is_rejected(self):
        with self.assertRaises(ValueError):
            Watchdog(self.clock, -60)
