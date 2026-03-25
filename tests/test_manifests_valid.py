"""Repo-level guard: every shipped manifest parses and passes L0 governance."""

from __future__ import annotations

from pathlib import Path

import pytest

from datamesh.governance import evaluate
from datamesh.spec import load_all_manifests

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = load_all_manifests(REPO_ROOT)


def test_repo_has_data_products() -> None:
    assert MANIFESTS, "no data product manifests discovered under data_products/"


@pytest.mark.parametrize("path,product", MANIFESTS, ids=[p.id for _, p in MANIFESTS])
def test_manifest_passes_l0(path: Path, product) -> None:  # noqa: ARG001
    decision = evaluate(product)
    assert decision.allowed, "; ".join(str(v) for v in decision.blocking)


def test_ids_are_unique() -> None:
    ids = [p.id for _, p in MANIFESTS]
    assert len(ids) == len(set(ids))
