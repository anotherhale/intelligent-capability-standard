"""Wall-clock watchdog for one bounded run.

The watchdog is independent of the UoW deadline. The UoW caps how long work may
take; the watchdog guarantees the process checkpoints and exits before the
harness reclaims the run. It never mutates state: it only reports or raises.
"""

from __future__ import annotations

from datetime import timedelta

from .errors import DeadlineExceeded


class Watchdog:
    def __init__(self, clock, budget_seconds: int):
        if budget_seconds <= 0:
            raise ValueError("watchdog budget must be positive")
        self.clock = clock
        self.budget_seconds = budget_seconds
        self._deadline: float | None = None

    def start(self) -> "Watchdog":
        self._deadline = self.clock.monotonic() + self.budget_seconds
        return self

    def _deadline_or_raise(self) -> float:
        if self._deadline is None:
            raise RuntimeError("watchdog.start() must be called first")
        return self._deadline

    def remaining_seconds(self) -> float:
        return self._deadline_or_raise() - self.clock.monotonic()

    def elapsed_seconds(self) -> float:
        return self.budget_seconds - self.remaining_seconds()

    @property
    def expired(self) -> bool:
        return self.remaining_seconds() <= 0

    def check(self, label: str = "run") -> None:
        if self.expired:
            raise DeadlineExceeded(
                f"watchdog expired during {label}; checkpoint and stop starting new work"
            )

    def child_deadline(self, seconds: float) -> str:
        """Return an ISO deadline no later than the watchdog deadline."""
        span = min(max(0.0, seconds), max(0.0, self.remaining_seconds()))
        return (self.clock.now() + timedelta(seconds=span)).isoformat()

    def to_dict(self) -> dict:
        return {
            "budget_seconds": self.budget_seconds,
            "elapsed_seconds": round(self.elapsed_seconds(), 3),
            "remaining_seconds": round(self.remaining_seconds(), 3),
            "expired": self.expired,
        }
