"""Data Product Specification — the single source of truth.

A ``data_product.yaml`` manifest declares everything about a product: identity,
ownership, classification, contracts, SLAs, infrastructure, transforms and
consumers. CI turns the manifest into infrastructure, catalog entries and tests.
"""

from __future__ import annotations

from datamesh.spec.loader import (
    ManifestError,
    load_manifest,
    load_all_manifests,
)
from datamesh.spec.models import (
    Classification,
    Contract,
    DataProduct,
    Infra,
    InputPort,
    Lifecycle,
    OutputPort,
    PiiLevel,
    PortType,
    Runtime,
    SLA,
    Transform,
)

__all__ = [
    "Classification",
    "Contract",
    "DataProduct",
    "Infra",
    "InputPort",
    "Lifecycle",
    "ManifestError",
    "OutputPort",
    "PiiLevel",
    "PortType",
    "Runtime",
    "SLA",
    "Transform",
    "load_all_manifests",
    "load_manifest",
]
