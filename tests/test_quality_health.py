from __future__ import annotations

import math

import pytest

from datamesh.quality import CheckSuite, Severity, compute_health, freshness_score
from datamesh.quality.checks import accepted_values, in_range, not_null, unique


def test_freshness_decay() -> None:
    assert freshness_score(0, 3600) == 1.0
    assert math.isclose(freshness_score(3600, 3600), math.exp(-1), rel_tol=1e-9)
    assert freshness_score(10, 0) == 0.0


def test_health_weights_must_sum_to_one() -> None:
    with pytest.raises(ValueError, match="sum to 1"):
        compute_health(0, 3600, 1.0, w_freshness=0.5, w_quality=0.4, w_contract=0.2)


def test_perfect_health() -> None:
    h = compute_health(0, 3600, 1.0, contract_stable=True)
    assert h.value == 1.0
    assert h.grade == "A"
    assert not h.withheld


def test_broken_contract_drops_score() -> None:
    good = compute_health(0, 3600, 1.0, contract_stable=True)
    bad = compute_health(0, 3600, 1.0, contract_stable=False)
    assert bad.value < good.value
    assert bad.contract == 0.0


def test_withheld_when_stale_and_low_quality() -> None:
    h = compute_health(10 * 3600, 3600, 0.2, contract_stable=False)
    assert h.withheld
    assert h.grade == "F"


def test_check_suite_weighted_pass_rate() -> None:
    suite = CheckSuite("sales.orders")
    suite.add(not_null(severity=Severity.critical))
    suite.add(unique(severity=Severity.error))
    results = suite.run([1, 2, 3])
    assert all(r.passed for r in results)
    assert CheckSuite.pass_rate(results) == 1.0


def test_check_suite_detects_failures() -> None:
    suite = CheckSuite("sales.orders")
    suite.add(not_null(severity=Severity.critical))   # weight 8
    suite.add(in_range(0, 10, severity=Severity.warn))  # weight 2
    results = suite.run([None, 5, 99])
    rate = CheckSuite.pass_rate(results)
    # not_null fails (None present) and in_range fails (99) -> 0 / 10
    assert rate == 0.0


def test_accepted_values() -> None:
    suite = CheckSuite("x").add(accepted_values({"A", "B"}))
    assert CheckSuite.pass_rate(suite.run(["A", "B", "A"])) == 1.0
    assert CheckSuite.pass_rate(suite.run(["A", "Z"])) == 0.0
