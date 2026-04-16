from __future__ import annotations

from datamesh.governance import Severity, evaluate
from datamesh.governance.engine import OfflinePolicyEngine


def test_clean_product_allowed(valid_product) -> None:
    decision = evaluate(valid_product)
    assert decision.allowed
    assert decision.blocking == []


def test_confidential_without_privacy_tag_blocks(make_product) -> None:
    p = make_product(classification="confidential", tags=[])
    decision = evaluate(p)
    assert not decision.allowed
    rules = {v.rule for v in decision.blocking}
    assert "privacy_review_required" in rules


def test_pii_with_privacy_tag_allowed(make_product) -> None:
    p = make_product(pii="direct", tags=["privacy-reviewed"])
    assert evaluate(p).allowed


def test_port_uri_must_address_product(make_product) -> None:
    p = make_product(
        output_ports=[
            {"name": "table", "type": "iceberg", "uri": "iceberg://other.thing@v1", "version": 1}
        ],
        contracts=[],
    )
    decision = evaluate(p)
    assert "port_uri_addresses_product" in {v.rule for v in decision.blocking}


def test_off_paved_road_is_l1_only(make_product) -> None:
    # runtime is constrained to the enum, so simulate via a clean product that
    # has no contract -> L1 warning but still deployable.
    p = make_product(contracts=[])
    decision = evaluate(p)
    assert decision.allowed  # L1 does not block
    assert any(v.severity == Severity.L1 for v in decision.violations)


def test_loose_freshness_warns(make_product) -> None:
    p = make_product(
        slas={"freshness_seconds": 30 * 24 * 3600, "completeness": 0.9, "validity": 0.9, "availability": 0.9}
    )
    decision = evaluate(p)
    assert "freshness_realistic" in {v.rule for v in decision.violations}
    assert decision.allowed


def test_engine_is_reusable(valid_product) -> None:
    engine = OfflinePolicyEngine()
    d1 = engine.evaluate(valid_product)
    d2 = engine.evaluate(valid_product)
    assert d1.violations == d2.violations
