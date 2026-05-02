"""Marketplace model + discoverability standards.

Every product must have a description, SLA, sample query, owner contact and
freshness target to be listable. The marketplace withholds products missing
mandatory fields (a discoverability gate distinct from the governance gate).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from datamesh.spec.models import DataProduct

MANDATORY_DISCOVERABILITY = ("description", "owner", "sla", "sample_query", "freshness")


@dataclass
class MarketplaceEntry:
    id: str
    domain: str
    owner: str
    description: str
    classification: str
    lifecycle: str
    output_ports: list[str]
    freshness: str
    sample_query: str | None
    tags: list[str] = field(default_factory=list)
    health: float | None = None

    def listable(self) -> bool:
        return not discoverability_gaps_from_entry(self)


def to_entry(product: DataProduct, health: float | None = None) -> MarketplaceEntry:
    return MarketplaceEntry(
        id=product.id,
        domain=product.domain,
        owner=product.owner,
        description=product.description,
        classification=product.classification.value,
        lifecycle=product.lifecycle.value,
        output_ports=[f"{p.type.value}://{p.uri}" if "://" not in p.uri else p.uri for p in product.output_ports],
        freshness=product.slas.freshness_human,
        sample_query=product.sample_query,
        tags=list(product.tags),
        health=health,
    )


def discoverability_gaps(product: DataProduct) -> list[str]:
    """Return the list of missing mandatory discoverability fields."""
    gaps: list[str] = []
    if not product.description or len(product.description) < 10:
        gaps.append("description")
    if not product.owner:
        gaps.append("owner")
    if product.slas is None:
        gaps.append("sla")
    if not product.sample_query:
        gaps.append("sample_query")
    if not product.slas or product.slas.freshness_seconds <= 0:
        gaps.append("freshness")
    return gaps


def discoverability_gaps_from_entry(entry: MarketplaceEntry) -> list[str]:
    gaps: list[str] = []
    if not entry.description:
        gaps.append("description")
    if not entry.owner:
        gaps.append("owner")
    if not entry.sample_query:
        gaps.append("sample_query")
    if not entry.freshness:
        gaps.append("freshness")
    return gaps


def is_listable(product: DataProduct) -> bool:
    return not discoverability_gaps(product)
