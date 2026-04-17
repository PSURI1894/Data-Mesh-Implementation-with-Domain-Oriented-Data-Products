"""Regression: the breaking-change gate must reject under-bumped major changes.

Reproduces the incident where a renamed field shipped with only a minor bump and
broke a consumer. The gate now requires a major bump for rename/remove/retype/
add-required.
"""

from __future__ import annotations

import pytest

from datamesh.contracts import SchemaField, verify_evolution


@pytest.mark.parametrize(
    "old,new,from_v,to_v,ok",
    [
        # rename with minor bump -> REJECTED (the original incident)
        ([SchemaField("amt", "int64")], [SchemaField("amount", "int64")], "1.0.0", "1.1.0", False),
        # rename with major bump -> allowed
        ([SchemaField("amt", "int64")], [SchemaField("amount", "int64")], "1.0.0", "2.0.0", True),
        # add required with patch -> REJECTED
        ([SchemaField("a", "string")],
         [SchemaField("a", "string"), SchemaField("b", "string", required=True)],
         "2.3.0", "2.3.1", False),
    ],
)
def test_under_bumped_breaking_change_is_blocked(old, new, from_v, to_v, ok) -> None:
    result, _ = verify_evolution(old, new, from_v, to_v)
    assert result is ok
