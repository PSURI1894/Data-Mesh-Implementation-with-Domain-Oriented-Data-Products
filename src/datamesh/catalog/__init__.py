"""Catalog / marketplace — the discovery layer.

Products are surfaced with descriptions, SLAs, owners, sample queries, health
scores and lineage. :class:`MarketplaceEntry` is the normalized record the
portal renders; :func:`build_mce` renders a DataHub Metadata Change Event for
the live ingestion path.
"""

from __future__ import annotations

from datamesh.catalog.datahub import build_mce
from datamesh.catalog.marketplace import (
    MarketplaceEntry,
    discoverability_gaps,
    is_listable,
    to_entry,
)

__all__ = [
    "MarketplaceEntry",
    "build_mce",
    "discoverability_gaps",
    "is_listable",
    "to_entry",
]
