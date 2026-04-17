from __future__ import annotations

import pytest

from datamesh.contracts import ChangeKind, SchemaField, classify_change, required_bump, verify_evolution
from datamesh.contracts.compat import diff_schema


def test_required_bump_table() -> None:
    assert required_bump(ChangeKind.add_optional) == "patch"
    assert required_bump(ChangeKind.rename) == "major"
    assert required_bump(ChangeKind.remove) == "major"
    assert required_bump(ChangeKind.retype) == "major"


def test_classify_add_remove_retype() -> None:
    assert classify_change(None, SchemaField("x", "string")) == ChangeKind.add_optional
    assert classify_change(None, SchemaField("x", "string", required=True)) == ChangeKind.add_required
    assert classify_change(SchemaField("x", "string"), None) == ChangeKind.remove
    assert classify_change(SchemaField("x", "int32"), SchemaField("x", "int64")) == ChangeKind.retype


def test_add_optional_is_patch_ok() -> None:
    old = [SchemaField("id", "string")]
    new = [SchemaField("id", "string"), SchemaField("note", "string")]
    report = diff_schema(old, new)
    assert not report.is_breaking
    ok, _ = verify_evolution(old, new, "1.0.0", "1.0.1")
    assert ok


def test_remove_field_requires_major() -> None:
    old = [SchemaField("id", "string"), SchemaField("legacy", "string")]
    new = [SchemaField("id", "string")]
    report = diff_schema(old, new)
    assert report.is_breaking
    ok_patch, msg = verify_evolution(old, new, "1.2.0", "1.2.1")
    assert not ok_patch and "major" in msg
    ok_major, _ = verify_evolution(old, new, "1.2.0", "2.0.0")
    assert ok_major


def test_retype_requires_major() -> None:
    old = [SchemaField("amount", "int32")]
    new = [SchemaField("amount", "int64")]
    ok, _ = verify_evolution(old, new, "1.0.0", "1.1.0")
    assert not ok


@pytest.mark.parametrize("bump,ok", [("1.0.1", False), ("1.1.0", False), ("2.0.0", True)])
def test_breaking_needs_major(bump: str, ok: bool) -> None:
    old = [SchemaField("a", "string", required=True)]
    new = [SchemaField("a", "string", required=True), SchemaField("b", "string", required=True)]
    result, _ = verify_evolution(old, new, "1.0.0", bump)
    assert result is ok
