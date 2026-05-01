from __future__ import annotations

import pytest

from datamesh.cost import ResourceUsage, attribute, chargeback_by_domain


def test_attribute_unknown_resource() -> None:
    with pytest.raises(KeyError):
        attribute(ResourceUsage("sales", "sales.orders", "gpu_hour", 1.0))


def test_chargeback_groups_by_domain() -> None:
    usages = [
        ResourceUsage("sales", "sales.orders", "storage_gb_month", 1000, queries=0),
        ResourceUsage("sales", "sales.orders", "trino_cpu_second", 200_000, queries=500),
        ResourceUsage("marketing", "marketing.customer_360", "compute_dbu", 100, queries=120),
    ]
    bills = chargeback_by_domain(usages)
    assert set(bills) == {"sales", "marketing"}
    assert bills["sales"].total > 0
    assert bills["sales"].queries == 500
    assert bills["sales"].cost_per_query is not None
    assert bills["marketing"].by_product() == {
        "marketing.customer_360": pytest.approx(round(100 * 0.15, 2))
    }


def test_cost_per_query_none_when_no_queries() -> None:
    bills = chargeback_by_domain(
        [ResourceUsage("hr", "hr.headcount", "storage_gb_month", 10)]
    )
    assert bills["hr"].cost_per_query is None
