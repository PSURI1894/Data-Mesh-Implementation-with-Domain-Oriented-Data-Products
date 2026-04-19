from __future__ import annotations

from datamesh.lineage import Dataset, LineageEmitter, RunState, build_run_event


def test_build_run_event_shape() -> None:
    ev = build_run_event(
        RunState.COMPLETE,
        "marketing.customer_360.build",
        inputs=[Dataset("mesh", "sales.orders")],
        outputs=[Dataset("mesh", "marketing.customer_360")],
    )
    body = ev.to_json()
    assert body["eventType"] == "COMPLETE"
    assert body["job"]["name"] == "marketing.customer_360.build"
    assert body["inputs"][0]["name"] == "sales.orders"
    assert body["outputs"][0]["name"] == "marketing.customer_360"
    assert "producer" in body and "schemaURL" in body


def test_offline_emitter_buffers() -> None:
    emitter = LineageEmitter(offline=True)
    emitter.emit(build_run_event(RunState.START, "j"))
    emitter.emit(build_run_event(RunState.COMPLETE, "j"))
    assert len(emitter.buffer) == 2
    assert emitter.as_jsonl().count("\n") == 1


def test_run_id_is_stable_when_provided() -> None:
    ev = build_run_event(RunState.START, "j", run_id="fixed-123")
    assert ev.run_id == "fixed-123"
