"""Stable identifier helpers."""

from __future__ import annotations

import re
import secrets
from datetime import datetime, timedelta, timezone

_EXEC_RE = re.compile(r"^ATHENA-ICS-(\d{8}T\d{4}Z)-([0-9a-f]{6})$")
_SLOT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z$")


def execution_id(now: datetime | None = None) -> str:
    """Return an execution id such as ATHENA-ICS-20261208T0545Z-a1b2c3."""
    now = now or datetime.now(timezone.utc)
    stamp = now.astimezone(timezone.utc).strftime("%Y%m%dT%H%MZ")
    return f"ATHENA-ICS-{stamp}-{secrets.token_hex(3)}"


def is_execution_id(value: str) -> bool:
    return bool(_EXEC_RE.match(value or ""))


def schedule_slot(now: datetime) -> str:
    """Return the 30-minute slot containing ``now``, e.g. 2026-12-08T05:30Z."""
    now = now.astimezone(timezone.utc)
    minute = 0 if now.minute < 30 else 30
    return now.replace(minute=minute, second=0, microsecond=0).strftime(
        "%Y-%m-%dT%H:%MZ"
    )


def is_schedule_slot(value: str) -> bool:
    return bool(_SLOT_RE.match(value or ""))


def next_slot(now: datetime) -> datetime:
    """Return the start of the next 30-minute slot strictly after ``now``."""
    now = now.astimezone(timezone.utc)
    base = now.replace(minute=0, second=0, microsecond=0)
    for offset in (0, 30, 60):
        candidate = base + timedelta(minutes=offset)
        if candidate > now:
            return candidate
    return base + timedelta(minutes=60)
