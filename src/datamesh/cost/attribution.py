"""Cost attribution.

Every resource is tagged with ``domain`` and ``data_product``. The bill is
sliced by tag:

    Cost(d) = sum_{p in d} sum_{r in p} usage_r * rate_r

Unit rates are illustrative (USD); operators wire real rates from the cloud
billing export. ``cost-per-query`` is derived for the finance dashboard.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

# illustrative unit rates (USD)
RATES: dict[str, float] = {
    "storage_gb_month": 0.023,      # S3 standard
    "trino_cpu_second": 0.0000111,  # shared cluster amortized
    "kafka_partition_hour": 0.011,  # MSK-equivalent
    "compute_dbu": 0.15,            # spark/dbt compute unit
}


@dataclass(frozen=True)
class ResourceUsage:
    domain: str
    product_id: str
    resource: str          # one of RATES keys
    quantity: float
    queries: int = 0       # query count attributed to this usage record


@dataclass
class CostLine:
    product_id: str
    resource: str
    quantity: float
    rate: float

    @property
    def cost(self) -> float:
        return round(self.quantity * self.rate, 6)


@dataclass
class DomainBill:
    domain: str
    lines: list[CostLine] = field(default_factory=list)
    queries: int = 0

    @property
    def total(self) -> float:
        return round(sum(line.cost for line in self.lines), 2)

    @property
    def cost_per_query(self) -> float | None:
        if self.queries <= 0:
            return None
        return round(self.total / self.queries, 6)

    def by_product(self) -> dict[str, float]:
        out: dict[str, float] = defaultdict(float)
        for line in self.lines:
            out[line.product_id] += line.cost
        return {k: round(v, 2) for k, v in sorted(out.items())}


def attribute(usage: ResourceUsage) -> CostLine:
    rate = RATES.get(usage.resource)
    if rate is None:
        raise KeyError(f"no rate configured for resource {usage.resource!r}")
    return CostLine(usage.product_id, usage.resource, usage.quantity, rate)


def chargeback_by_domain(usages: list[ResourceUsage]) -> dict[str, DomainBill]:
    """Aggregate usage records into per-domain bills."""
    bills: dict[str, DomainBill] = {}
    for u in usages:
        bill = bills.setdefault(u.domain, DomainBill(domain=u.domain))
        bill.lines.append(attribute(u))
        bill.queries += u.queries
    return bills
