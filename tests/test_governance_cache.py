from __future__ import annotations

from datamesh.governance.cache import CachedPolicyEngine


def test_cache_hits_on_repeat(valid_product) -> None:
    engine = CachedPolicyEngine()
    d1 = engine.evaluate(valid_product)
    d2 = engine.evaluate(valid_product)
    assert engine.misses == 1
    assert engine.hits == 1
    assert engine.hit_rate == 0.5
    assert d1 is d2  # same cached object


def test_cache_distinguishes_products(make_product, valid_product) -> None:
    engine = CachedPolicyEngine()
    other = make_product(classification="confidential", tags=[])
    engine.evaluate(valid_product)
    engine.evaluate(other)
    assert engine.misses == 2
    # the confidential-without-review product must still be blocked through cache
    assert not engine.evaluate(other).allowed
    assert engine.hits == 1


def test_cache_eviction() -> None:
    from tests.conftest import _VALID  # noqa: PLC0415
    import copy

    engine = CachedPolicyEngine(maxsize=2)
    from datamesh.spec.models import DataProduct

    for i in range(5):
        payload = copy.deepcopy(_VALID)
        payload["name"] = f"orders_{i}"
        payload["id"] = f"sales.orders_{i}"
        payload["output_ports"][0]["uri"] = f"iceberg://sales.orders_{i}@v1"
        payload["contracts"] = []
        engine.evaluate(DataProduct.model_validate(payload))
    assert len(engine._cache) <= 2
