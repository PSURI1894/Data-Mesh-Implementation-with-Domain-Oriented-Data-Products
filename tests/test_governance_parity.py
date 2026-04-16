"""Parity: the OPA Rego bundle and the Python engine must agree.

Runs `opa eval` against governance/policies when the `opa` binary is on PATH;
otherwise skips (CI installs OPA in the governance job). Either way the Python
engine is exercised so the offline path always has coverage.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from datamesh.governance import evaluate

REPO_ROOT = Path(__file__).resolve().parents[1]
POLICY_DIR = REPO_ROOT / "governance" / "policies"

CLEAN = {
    "id": "sales.orders",
    "owner": "sales-data@example.com",
    "classification": "internal",
    "pii": "none",
    "tags": ["curated"],
    "transforms": {"runtime": "dbt"},
    "slas": {"freshness_seconds": 3600},
    "contracts": [{"port": "table", "version": "1.0.0"}],
    "sample_query": "SELECT 1",
    "output_ports": [{"name": "table", "uri": "iceberg://sales.orders@v1"}],
}
CONFIDENTIAL = {**CLEAN, "classification": "confidential", "tags": []}


def _opa_allow(payload: dict) -> bool:
    opa = shutil.which("opa")
    if not opa:  # pragma: no cover - depends on environment
        pytest.skip("opa binary not on PATH")
    proc = subprocess.run(  # noqa: S603
        [opa, "eval", "-d", str(POLICY_DIR), "-I", "data.mesh.governance.decision.allow"],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)["result"][0]["expressions"][0]["value"]


def test_python_engine_clean_allowed() -> None:
    # Build a full DataProduct-shaped fixture for the Python engine.
    from datamesh.spec.models import DataProduct

    product = DataProduct.model_validate(
        {
            **CLEAN,
            "domain": "sales",
            "name": "orders",
            "description": "Curated sales orders fact table for tests.",
            "lifecycle": "active",
            "transforms": {"runtime": "dbt", "source": "x", "schedule": "@hourly"},
            "slas": {"freshness_seconds": 3600, "completeness": 0.99, "validity": 0.99},
            "output_ports": [
                {"name": "table", "type": "iceberg", "uri": "iceberg://sales.orders@v1", "version": 1}
            ],
            "contracts": [],
        }
    )
    assert evaluate(product).allowed


@pytest.mark.parametrize("payload,expected", [(CLEAN, True), (CONFIDENTIAL, False)])
def test_opa_matches_expectation(payload: dict, expected: bool) -> None:
    assert _opa_allow(payload) is expected
