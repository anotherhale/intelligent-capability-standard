import tempfile
import unittest
from pathlib import Path

from athena.clock import FakeClock
from athena.observability import Observability
from athena.tests import make_config
from athena.watchdog import Watchdog


class ObservabilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.clock = FakeClock()
        self.obs = Observability(self.config, self.clock)

    def tearDown(self):
        self.tmp.cleanup()

    def test_events_and_health(self):
        self.obs.emit("RUN_STARTED", execution_id="E1")
        self.obs.emit("DELEGATED", execution_id="E1", skill="hephaestus-engineering")
        signals = self.obs.signals(execution_id="E1")
        self.assertEqual(signals["health"], "OK")
        self.assertEqual(signals["progress"]["events"], 2)
        self.assertEqual(signals["progress"]["delegations"], 1)

    def test_severe_event_blocks(self):
        self.obs.emit("UOW_BLOCKED", execution_id="E1", reason="disk")
        signals = self.obs.signals(execution_id="E1")
        self.assertEqual(signals["health"], "BLOCKED")
        self.assertIn("UOW_BLOCKED", signals["severe_events"])

    def test_stagnation_is_detected(self):
        obs = Observability(self.config, self.clock, stagnation_seconds=60)
        obs.emit("RUN_STARTED", execution_id="E1")
        self.clock.advance(120)
        signals = obs.signals(execution_id="E1")
        self.assertTrue(signals["stagnation"]["stagnant"])

    def test_budget_from_watchdog(self):
        watchdog = Watchdog(self.clock, 100).start()
        self.clock.advance(25)
        signals = self.obs.signals(watchdog=watchdog)
        self.assertAlmostEqual(signals["budget"]["remaining_seconds"], 75)

    def test_signals_observe_the_ledger_lifecycle(self):
        from athena.state import StateStore, Task

        store = StateStore(self.config, self.clock)
        store.tasks.save(
            {
                "T1": Task(
                    task_id="T1",
                    description="t",
                    status="READY",
                    assigned_skill="hephaestus-engineering",
                )
            }
        )
        store.tasks.transition("T1", "IN_PROGRESS", execution_id="E1")
        events = self.obs.events("E1")
        self.assertEqual(events[0]["source"], "state")
        self.assertEqual(events[0]["status"], "IN_PROGRESS")
        self.assertEqual(self.obs.signals(execution_id="E1")["progress"]["events"], 1)
