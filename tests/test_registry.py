from __future__ import annotations

import pytest

from datamesh.registry import ProductRegistry


def test_duplicate_id_rejected(valid_product) -> None:
    reg = ProductRegistry([valid_product])
    with pytest.raises(ValueError, match="duplicate"):
        reg.add(valid_product)


def test_upstreams_downstreams_blast_radius(make_product) -> None:
    orders = make_product(id="sales.orders", domain="sales", name="orders", input_ports=[])
    c360 = make_product(
        id="marketing.customer_360",
        domain="marketing",
        name="customer_360",
        input_ports=[{"name": "orders_in", "ref": "iceberg://sales.orders@v1"}],
        output_ports=[
            {"name": "table", "type": "iceberg", "uri": "iceberg://marketing.customer_360@v1", "version": 1}
        ],
        contracts=[],
        consumers=[],
    )
    churn = make_product(
        id="marketing.churn_risk",
        domain="marketing",
        name="churn_risk",
        input_ports=[{"name": "c360_in", "ref": "iceberg://marketing.customer_360@v1"}],
        output_ports=[
            {"name": "table", "type": "iceberg", "uri": "iceberg://marketing.churn_risk@v1", "version": 1}
        ],
        contracts=[],
        consumers=[],
    )
    reg = ProductRegistry([orders, c360, churn])
    assert reg.upstreams("marketing.customer_360") == ["sales.orders"]
    assert reg.downstreams("sales.orders") == ["marketing.customer_360"]
    # changing sales.orders affects c360 AND (transitively) churn_risk
    assert reg.blast_radius("sales.orders") == {"marketing.customer_360", "marketing.churn_risk"}


def test_by_domain_grouping(make_product) -> None:
    a = make_product(id="sales.orders", domain="sales", name="orders")
    reg = ProductRegistry([a])
    assert list(reg.by_domain()) == ["sales"]
    assert len(reg) == 1
