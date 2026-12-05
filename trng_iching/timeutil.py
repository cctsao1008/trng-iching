"""Shared ISO 8601 helpers.

Each caller keeps its own validation (required offset, error message and error
type); these helpers only parse and format. ``transport.utcnow`` stays the single
clock so that time can be controlled in one place.
"""
from __future__ import annotations

from datetime import datetime, timezone


def parse_iso(value: str) -> datetime:
    """Parse an ISO 8601 timestamp, accepting a trailing ``Z`` on every Python version."""
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def iso_utc(value: datetime) -> str:
    """Format as UTC with microseconds and a ``Z`` suffix."""
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
