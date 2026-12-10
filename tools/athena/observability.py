"""ARGUS observability for ATHENA.

Telemetry is observation, never authoritative state. Events are append-only and
signals are derived from them; the signal file can be regenerated at any time
without changing durable orchestration state.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .store import append_jsonl, atomic_write_json, read_jsonl

SEVERE_EVENTS = {
    "UOW_BLOCKED",
    "RESOURCE_BLOCKED",
    "RUN_DEADLINE_EXCEEDED",
    "RUN_ABORTED",
    "DELEGATION_FAILED",
}


def _parse(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(
            timezone.utc
        )
    except ValueError:
        return None


class Observability:
    def __init__(self, config, clock, stagnation_seconds: int = 600):
        self.config = config
        self.clock = clock
        self.stagnation_seconds = stagnation_seconds
        self.dir = Path(config.state_root) / "observability"
        self.events_path = self.dir / "EVENTS.jsonl"
        self.signals_path = self.dir / "SIGNALS.json"

    def emit(self, event: str, *, execution_id: str | None = None, **fields) -> dict:
        record = {
            "event": event,
            "at": self.clock.now().astimezone(timezone.utc).isoformat(),
        }
        if execution_id:
            record["execution_id"] = execution_id
        record.update(fields)
        append_jsonl(self.events_path, record)
        return record

    def events(self, execution_id: str | None = None) -> list[dict]:
        items = read_jsonl(self.events_path)
        if execution_id is None:
            return items
        return [e for e in items if e.get("execution_id") == execution_id]

    def signals(
        self,
        *,
        execution_id: str | None = None,
        watchdog=None,
        current=None,
    ) -> dict:
        events = self.events(execution_id)
        now = self.clock.now().astimezone(timezone.utc)
        last_at = events[-1].get("at") if events else None
        parsed = _parse(last_at)
        age = max(0.0, (now - parsed).total_seconds()) if parsed else None
        severe = [e for e in events if e.get("event") in SEVERE_EVENTS]
        health = "BLOCKED" if severe else ("OK" if events else "UNKNOWN")
        progress = {
            "events": len(events),
            "delegations": sum(e.get("event") == "DELEGATED" for e in events),
            "phase_changes": sum(e.get("event") == "PHASE" for e in events),
            "finished": sum(e.get("event") == "RUN_FINISHED" for e in events),
        }
        stagnation = {
            "last_event_at": last_at,
            "seconds_since_last_event": None if age is None else round(age, 3),
            "stagnant": bool(age is not None and age > self.stagnation_seconds),
        }
        budget: dict = {}
        if watchdog is not None:
            budget = watchdog.to_dict()
        elif current is not None:
            deadline = _parse(getattr(current, "uow_deadline", None))
            if deadline is not None:
                budget = {
                    "remaining_seconds": round((deadline - now).total_seconds(), 3)
                }
        result = {
            "generated_at": now.isoformat(),
            "execution_id": execution_id,
            "health": health,
            "progress": progress,
            "stagnation": stagnation,
            "budget": budget,
            "severe_events": [e.get("event") for e in severe],
        }
        atomic_write_json(self.signals_path, result)
        return result
