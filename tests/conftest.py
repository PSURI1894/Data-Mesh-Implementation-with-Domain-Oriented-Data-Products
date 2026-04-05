"""Shared fixtures: valid/invalid product factories."""

from __future__ import annotations

import copy
from typing import Any

import pytest

from datamesh.spec.models import DataProduct

_VALID: dict[str, Any] = {
    "id": "sales.orders",
    "domain": "sales",
    "name": "orders",
    "owner": "sales-data@example.com",
    "description": "Curated sales orders fact, one row per order line.",
    "classification": "internal",
    "pii": "none",
    "lifecycle": "active",
    "slas": {
        "freshness_seconds": 3600,
        "completeness": 0.99,
        "validity": 0.99,
        "availability": 0.99,
    },
    "transforms": {
        "source": "data_products/sales/orders",
        "runtime": "dbt",
        "schedule": "@hourly",
    },
    "infra": {
        "tables": [{"name": "orders", "partition_by": ["order_date"]}],
        "topics": [{"name": "sales.orders.events", "partitions": 12, "retention_hours": 168}],
    },
    "output_ports": [
        {"name": "table", "type": "iceberg", "uri": "iceberg://sales.orders@v1", "version": 1}
    ],
    "contracts": [
        {"port": "table", "schema_uri": "contracts/sales/orders.proto", "version": "1.0.0"}
    ],
    "consumers": ["marketing.customer_360"],
    "tags": ["curated", "fact"],
    "sample_query": "SELECT * FROM sales.orders LIMIT 100;",
}


@pytest.fixture
def valid_payload() -> dict[str, Any]:
    return copy.deepcopy(_VALID)


@pytest.fixture
def valid_product(valid_payload: dict[str, Any]) -> DataProduct:
    return DataProduct.model_validate(valid_payload)


@pytest.fixture
def make_product():
    def _make(**overrides: Any) -> DataProduct:
        payload = copy.deepcopy(_VALID)
        payload.update(overrides)
        return DataProduct.model_validate(payload)

    return _make
