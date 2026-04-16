"""Thin OPA (Open Policy Agent) HTTP client for the *runtime* enforcement path.

At deploy/runtime the platform POSTs a product (or a materialization event) to
OPA's Data API and reads back the same decision the offline engine computes in
CI. When ``OFFLINE=1`` (the CI default) callers should use
:class:`~datamesh.governance.engine.OfflinePolicyEngine` instead; this client is
exercised by integration tests against the bundled ``opa`` container.
"""

from __future__ import annotations

import os
from typing import Any

import httpx

from datamesh.governance.engine import Decision, Severity, Violation
from datamesh.spec.models import DataProduct


class OpaClient:
    """Evaluate products against an OPA server's policy bundle."""

    def __init__(self, base_url: str | None = None, timeout: float = 5.0) -> None:
        self.base_url = (base_url or os.environ.get("OPA_URL", "http://localhost:8181/v1/data")).rstrip("/")
        self.timeout = timeout

    def evaluate(self, product: DataProduct, package: str = "mesh/governance") -> Decision:
        url = f"{self.base_url}/{package}/decision"
        payload = {"input": product.model_dump(mode="json")}
        resp = httpx.post(url, json=payload, timeout=self.timeout)
        resp.raise_for_status()
        result = resp.json().get("result", {})
        return self._parse(product.id, result)

    @staticmethod
    def _parse(product_id: str, result: dict[str, Any]) -> Decision:
        d = Decision(product_id=product_id)
        for raw in result.get("violations", []):
            d.violations.append(
                Violation(
                    rule=raw["rule"],
                    severity=Severity(raw["severity"]),
                    message=raw["message"],
                )
            )
        return d

    def healthy(self) -> bool:
        try:
            resp = httpx.get(self.base_url.replace("/v1/data", "/health"), timeout=self.timeout)
            return resp.status_code == 200
        except httpx.HTTPError:
            return False
