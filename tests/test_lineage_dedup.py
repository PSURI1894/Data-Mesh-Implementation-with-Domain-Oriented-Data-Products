from __future__ import annotations

from datamesh.lineage import RunState, build_run_event
from datamesh.lineage.dedup import dedup_events


def test_dedup_drops_repeated_run_events() -> None:
    e1 = build_run_event(RunState.START, "j", run_id="r1").to_json()
    e1_dup = build_run_event(RunState.START, "j", run_id="r1").to_json()
    e2 = build_run_event(RunState.COMPLETE, "j", run_id="r1").to_json()
    e3 = build_run_event(RunState.START, "j", run_id="r2").to_json()
    out = dedup_events([e1, e1_dup, e2, e3])
    # (r1,START) once, (r1,COMPLETE), (r2,START) -> 3
    assert len(out) == 3


def test_dedup_preserves_order() -> None:
    a = build_run_event(RunState.START, "j", run_id="a").to_json()
    b = build_run_event(RunState.START, "j", run_id="b").to_json()
    assert [e["run"]["runId"] for e in dedup_events([a, b, a])] == ["a", "b"]
