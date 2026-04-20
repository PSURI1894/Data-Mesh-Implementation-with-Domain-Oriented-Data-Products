"""Build and emit OpenLineage run events (spec-compliant subset)."""

from __future__ import annotations

import json
import os
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any

import httpx

PRODUCER = "https://github.com/PSURI1894/Data-Mesh-Implementation-with-Domain-Oriented-Data-Products"
SCHEMA_URL = "https://openlineage.io/spec/1-0-5/OpenLineage.json#/$defs/RunEvent"


class RunState(str, Enum):
    START = "START"
    COMPLETE = "COMPLETE"
    FAIL = "FAIL"
    ABORT = "ABORT"


@dataclass(frozen=True)
class Dataset:
    namespace: str
    name: str

    def to_json(self) -> dict[str, Any]:
        return {"namespace": self.namespace, "name": self.name}


@dataclass
class RunEvent:
    event_type: RunState
    job_namespace: str
    job_name: str
    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_time: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    inputs: list[Dataset] = field(default_factory=list)
    outputs: list[Dataset] = field(default_factory=list)

    def to_json(self) -> dict[str, Any]:
        return {
            "eventType": self.event_type.value,
            "eventTime": self.event_time,
            "producer": PRODUCER,
            "schemaURL": SCHEMA_URL,
            "run": {"runId": self.run_id},
            "job": {"namespace": self.job_namespace, "name": self.job_name},
            "inputs": [d.to_json() for d in self.inputs],
            "outputs": [d.to_json() for d in self.outputs],
        }


def build_run_event(
    state: RunState,
    job_name: str,
    *,
    namespace: str = "mesh",
    run_id: str | None = None,
    inputs: list[Dataset] | None = None,
    outputs: list[Dataset] | None = None,
) -> RunEvent:
    ev = RunEvent(
        event_type=state,
        job_namespace=namespace,
        job_name=job_name,
        inputs=inputs or [],
        outputs=outputs or [],
    )
    if run_id:
        ev.run_id = run_id
    return ev


class LineageEmitter:
    """Emit events to an OpenLineage backend, or buffer them when OFFLINE=1."""

    def __init__(self, url: str | None = None, *, offline: bool | None = None) -> None:
        self.url = url or os.environ.get("OPENLINEAGE_URL", "http://localhost:5000")
        self.offline = os.environ.get("OFFLINE", "0") == "1" if offline is None else offline
        self.buffer: list[dict[str, Any]] = []

    def emit(self, event: RunEvent) -> dict[str, Any]:
        body = event.to_json()
        if self.offline:
            self.buffer.append(body)
            return body
        resp = httpx.post(f"{self.url}/api/v1/lineage", json=body, timeout=5.0)
        resp.raise_for_status()
        return body

    def as_jsonl(self) -> str:
        return "\n".join(json.dumps(b, sort_keys=True) for b in self.buffer)
