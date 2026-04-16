"""Offline policy engine — a Python mirror of the OPA Rego bundle.

Keeping the two in lock-step is enforced by ``tests/test_governance_parity.py``,
which feeds the same fixtures through ``opa eval`` (when available) and this
engine and asserts identical decisions.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from datamesh.spec.models import Classification, DataProduct, PiiLevel, Runtime


class Severity(str, Enum):
    L0 = "L0"  # mandatory — blocks
    L1 = "L1"  # recommended — warns
    L2 = "L2"  # optional — informational


@dataclass(frozen=True)
class Violation:
    rule: str
    severity: Severity
    message: str

    def __str__(self) -> str:
        return f"[{self.severity.value}] {self.rule}: {self.message}"


@dataclass
class Decision:
    """The result of evaluating a product against the policy bundle."""

    product_id: str
    violations: list[Violation] = field(default_factory=list)

    @property
    def blocking(self) -> list[Violation]:
        return [v for v in self.violations if v.severity == Severity.L0]

    @property
    def allowed(self) -> bool:
        """Deploy is allowed iff there are no L0 violations."""
        return not self.blocking

    def add(self, rule: str, severity: Severity, message: str) -> None:
        self.violations.append(Violation(rule, severity, message))


PAVED_ROAD = {Runtime.dbt, Runtime.spark, Runtime.flink}


class OfflinePolicyEngine:
    """Evaluate a :class:`DataProduct` against the federated policy tiers."""

    def evaluate(self, product: DataProduct) -> Decision:
        d = Decision(product_id=product.id)
        self._l0(product, d)
        self._l1(product, d)
        self._l2(product, d)
        return d

    # --- L0: mandatory ----------------------------------------------------
    def _l0(self, p: DataProduct, d: Decision) -> None:
        if not p.output_ports:
            d.add("output_port_required", Severity.L0, "product must expose >=1 output port")
        if not p.owner:
            d.add("owner_required", Severity.L0, "product must declare an owner")
        if p.is_sensitive and "privacy-reviewed" not in p.tags:
            d.add(
                "privacy_review_required",
                Severity.L0,
                "confidential/PII products must carry the 'privacy-reviewed' tag",
            )
        # naming: output port URIs must address the product id
        for port in p.output_ports:
            if p.id not in port.uri:
                d.add(
                    "port_uri_addresses_product",
                    Severity.L0,
                    f"port {port.name!r} URI must reference product id {p.id!r}",
                )

    # --- L1: strongly recommended ----------------------------------------
    def _l1(self, p: DataProduct, d: Decision) -> None:
        if p.transforms.runtime not in PAVED_ROAD:
            d.add(
                "paved_road_runtime",
                Severity.L1,
                f"runtime {p.transforms.runtime} is off the paved road",
            )
        if not p.contracts:
            d.add("contract_recommended", Severity.L1, "no data contract declared for any port")
        if p.slas.freshness_seconds > 7 * 24 * 3600:
            d.add(
                "freshness_realistic",
                Severity.L1,
                "freshness SLA looser than 7d is rarely useful to consumers",
            )
        if p.lifecycle.value == "active" and not p.transforms.schedule:
            d.add("schedule_for_active", Severity.L1, "active products should declare a schedule")

    # --- L2: optional -----------------------------------------------------
    def _l2(self, p: DataProduct, d: Decision) -> None:
        if not p.sample_query:
            d.add("sample_query", Severity.L2, "add a sample query to improve discoverability")
        if not p.tags:
            d.add("semantic_tags", Severity.L2, "add semantic tags to improve search")
        if p.classification == Classification.public and p.pii != PiiLevel.none:
            d.add(
                "public_pii_smell",
                Severity.L2,
                "public classification with PII is unusual — double-check",
            )


def evaluate(product: DataProduct) -> Decision:
    """Convenience wrapper around the default engine."""
    return OfflinePolicyEngine().evaluate(product)
