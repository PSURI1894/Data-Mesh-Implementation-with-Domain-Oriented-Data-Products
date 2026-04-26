from __future__ import annotations

from datamesh.catalog import build_mce, discoverability_gaps, is_listable, to_entry
from datamesh.catalog.datahub import dataset_urn


def test_listable_product_has_no_gaps(valid_product) -> None:
    assert discoverability_gaps(valid_product) == []
    assert is_listable(valid_product)


def test_missing_sample_query_is_a_gap(make_product) -> None:
    p = make_product(sample_query=None)
    assert "sample_query" in discoverability_gaps(p)
    assert not is_listable(p)


def test_to_entry_surfaces_ports(valid_product) -> None:
    entry = to_entry(valid_product, health=0.91)
    assert entry.id == "sales.orders"
    assert entry.freshness == "1h"
    assert entry.health == 0.91
    assert any("iceberg://sales.orders@v1" in p for p in entry.output_ports)


def test_build_mce_shape(valid_product) -> None:
    mce = build_mce(valid_product)
    snap = mce["proposedSnapshot"]["com.linkedin.metadata.snapshot.DatasetSnapshot"]
    assert snap["urn"] == dataset_urn(valid_product)
    aspects = snap["aspects"]
    props = aspects[0]["com.linkedin.dataset.DatasetProperties"]
    assert props["customProperties"]["domain"] == "sales"
    owners = aspects[1]["com.linkedin.common.Ownership"]["owners"]
    assert owners[0]["owner"].endswith("sales-data@example.com")
