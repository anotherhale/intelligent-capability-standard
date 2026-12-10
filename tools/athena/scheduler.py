"""Cron validation, overlap policy and deferred-invocation recording."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from .errors import ConfigError
from .ids import next_slot, schedule_slot
from .locks import LockResult

REQUIRED_INTERVAL_MINUTES = 30


def _parse_field(field: str, low: int, high: int) -> set[int]:
    values: set[int] = set()
    for part in field.split(","):
        part = part.strip()
        if not part:
            raise ConfigError(f"empty cron field component in {field!r}")
        step = 1
        if "/" in part:
            part, _, step_raw = part.partition("/")
            try:
                step = int(step_raw)
            except ValueError as exc:
                raise ConfigError(f"invalid cron step: {field!r}") from exc
            if step <= 0:
                raise ConfigError(f"cron step must be positive: {field!r}")
        if part == "*":
            start, end = low, high
        elif "-" in part:
            start_raw, _, end_raw = part.partition("-")
            try:
                start, end = int(start_raw), int(end_raw)
            except ValueError as exc:
                raise ConfigError(f"invalid cron range: {field!r}") from exc
        else:
            try:
                start = end = int(part)
            except ValueError as exc:
                raise ConfigError(f"invalid cron value: {field!r}") from exc
        if start < low or end > high or start > end:
            raise ConfigError(f"cron value out of range in {field!r}")
        values.update(range(start, end + 1, step))
    return values


@dataclass
class CronSchedule:
    expression: str
    minutes: set[int]
    hours: set[int]
    days: set[int]
    months: set[int]
    weekdays: set[int]

    @property
    def interval_minutes(self) -> int | None:
        ordered = sorted(self.minutes)
        if len(ordered) < 2:
            return None
        gaps = {b - a for a, b in zip(ordered, ordered[1:])}
        if len(gaps) == 1 and len(ordered) == 2:
            return gaps.pop()
        return None

    @property
    def is_every_30_minutes(self) -> bool:
        return (
            self.interval_minutes == REQUIRED_INTERVAL_MINUTES
            and self.hours == set(range(24))
            and self.days == set(range(1, 32))
            and self.months == set(range(1, 13))
            and self.weekdays == set(range(7))
        )

    def validate(self) -> "CronSchedule":
        if not self.is_every_30_minutes:
            raise ConfigError(
                f"schedule {self.expression!r} is not a 30-minute recurring schedule"
            )
        return self

    def next_occurrence(self, now: datetime) -> datetime:
        now = now.astimezone(timezone.utc).replace(second=0, microsecond=0)
        candidate = now
        for _ in range(24 * 60):
            candidate = candidate + timedelta(minutes=1)
            if (
                candidate.minute in self.minutes
                and candidate.hour in self.hours
                and candidate.day in self.days
                and candidate.month in self.months
                and (candidate.weekday() + 1) % 7 in self.weekdays
            ):
                return candidate
        raise ConfigError("could not compute the next cron occurrence")

    def to_dict(self) -> dict:
        return {
            "expression": self.expression,
            "interval_minutes": self.interval_minutes,
            "every_30_minutes": self.is_every_30_minutes,
        }


def parse_cron(expression: str) -> CronSchedule:
    fields = expression.split()
    if len(fields) != 5:
        raise ConfigError("cron expression must have exactly five fields")
    minute, hour, day, month, weekday = fields
    return CronSchedule(
        expression=expression,
        minutes=_parse_field(minute, 0, 59),
        hours=_parse_field(hour, 0, 23),
        days=_parse_field(day, 1, 31),
        months=_parse_field(month, 1, 12),
        weekdays=_parse_field(weekday, 0, 6),
    )


def validate_schedule(expression: str) -> CronSchedule:
    return parse_cron(expression).validate()


@dataclass
class OverlapDecision:
    run: bool
    reason: str
    holder: dict | None = None


def decide_overlap(lock_result: LockResult) -> OverlapDecision:
    if lock_result.acquired:
        return OverlapDecision(True, "lock acquired")
    if lock_result.reason in ("active", "active_remote"):
        return OverlapDecision(
            False,
            f"previous invocation still holds the execution lock ({lock_result.reason})",
            holder=lock_result.holder,
        )
    return OverlapDecision(False, lock_result.reason, holder=lock_result.holder)


def record_deferred(
    store,
    *,
    execution_id: str,
    slot: str,
    reason: str,
    holder: dict | None,
    now: datetime,
) -> dict:
    record = {
        "event": "UOW_DEFERRED",
        "execution_id": execution_id,
        "slot": slot,
        "reason": reason,
        "holder": holder,
        "next_opportunity": next_slot(now).isoformat(),
    }
    store.append_deferred(record)
    store.append_history(record)
    return record


def current_slot(now: datetime) -> str:
    return schedule_slot(now)
