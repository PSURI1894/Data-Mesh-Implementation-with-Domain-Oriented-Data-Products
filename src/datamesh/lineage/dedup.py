"""Idempotent de-duplication of OpenLineage events.

Retried transform jobs re-emit identical events; at >1M events/day the
duplicates overwhelmed the lineage backend ingestion queue. Events are
idempotent on ``(runId, eventType)`` so we drop repeats client-side before
flushing the buffer. Fixes the lineage-event backlog.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any


def event_key(event: dict[str, Any]) -> tuple[str, str]:
    return event["run"]["runId"], event["eventType"]


def dedup_events(events: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str]] = set()
    out: list[dict[str, Any]] = []
    for ev in events:
        key = event_key(ev)
        if key in seen:
            continue
        seen.add(key)
        out.append(ev)
    return out
