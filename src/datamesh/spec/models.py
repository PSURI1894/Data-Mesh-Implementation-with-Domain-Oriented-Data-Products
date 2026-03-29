"""Pydantic models for the Data Product Specification.

These models are the typed, validated representation of ``data_product.yaml``.
They enforce the interop standards the governance council mandates at L0:
snake_case naming, a ``<domain>.<name>`` identifier, a real owner, at least one
output port, and a coherent SLA.
"""

from __future__ import annotations

import re
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SNAKE = re.compile(r"^[a-z][a-z0-9_]*$")
ID_RE = re.compile(r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Classification(str, Enum):
    """Data sensitivity classification (governs access + masking)."""

    public = "public"
    internal = "internal"
    confidential = "confidential"


class PiiLevel(str, Enum):
    """Presence of personally identifiable information."""

    none = "none"
    quasi = "quasi"
    direct = "direct"


class Lifecycle(str, Enum):
    """Where the product sits in its lifecycle."""

    draft = "draft"
    active = "active"
    deprecated = "deprecated"


class Runtime(str, Enum):
    """Paved-road transformation runtimes."""

    dbt = "dbt"
    spark = "spark"
    flink = "flink"


class PortType(str, Enum):
    """Output port substrate."""

    iceberg = "iceberg"
    kafka = "kafka"
    api = "api"


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid", use_enum_values=False, frozen=False)


class InputPort(_Base):
    """An upstream dependency this product reads from."""

    name: str
    ref: str = Field(..., description="versioned URI of an upstream product, e.g. iceberg://sales.orders@v3")

    @field_validator("name")
    @classmethod
    def _snake(cls, v: str) -> str:
        if not SNAKE.match(v):
            raise ValueError(f"port name must be snake_case: {v!r}")
        return v


class OutputPort(_Base):
    """A published, versioned access point to the product's data."""

    name: str
    type: PortType
    uri: str = Field(..., description="versioned URI, e.g. iceberg://marketing.customer_360@v2")
    version: int = Field(..., ge=1)
    description: str | None = None

    @field_validator("name")
    @classmethod
    def _snake(cls, v: str) -> str:
        if not SNAKE.match(v):
            raise ValueError(f"port name must be snake_case: {v!r}")
        return v

    @model_validator(mode="after")
    def _uri_carries_version(self) -> OutputPort:
        if f"@v{self.version}" not in self.uri:
            raise ValueError(
                f"output port URI {self.uri!r} must pin version @v{self.version}"
            )
        return self


class Contract(_Base):
    """A data contract binding an output port to a versioned Protobuf schema."""

    port: str
    schema_uri: str = Field(..., description="path to the .proto contract")
    version: str = Field(..., description="semantic version of the contract")

    @field_validator("version")
    @classmethod
    def _semver(cls, v: str) -> str:
        if not SEMVER.match(v):
            raise ValueError(f"contract version must be semver MAJOR.MINOR.PATCH: {v!r}")
        return v


class SLA(_Base):
    """Service-level objectives the product owner commits to."""

    freshness_seconds: int = Field(..., gt=0, description="max age of the latest materialization")
    completeness: float = Field(..., ge=0.0, le=1.0)
    validity: float = Field(..., ge=0.0, le=1.0)
    availability: float = Field(0.99, ge=0.0, le=1.0)

    @property
    def freshness_human(self) -> str:
        s = self.freshness_seconds
        if s % 86400 == 0:
            return f"{s // 86400}d"
        if s % 3600 == 0:
            return f"{s // 3600}h"
        return f"{s // 60}m"


class IcebergTable(_Base):
    name: str
    partition_by: list[str] = Field(default_factory=list)


class KafkaTopic(_Base):
    name: str
    partitions: int = Field(6, ge=1)
    retention_hours: int = Field(168, ge=1)


class Infra(_Base):
    """Concrete infrastructure the platform provisions for the product."""

    tables: list[IcebergTable] = Field(default_factory=list)
    topics: list[KafkaTopic] = Field(default_factory=list)


class Transform(_Base):
    """How the product is computed."""

    source: str = Field(..., description="code repo / path to transformation code")
    runtime: Runtime
    schedule: str | None = Field(None, description="cron or '@hourly' etc.")


class DataProduct(_Base):
    """The fully-typed Data Product manifest."""

    id: str = Field(..., description="<domain>.<name>")
    domain: str
    name: str
    owner: str = Field(..., description="owning team contact email")
    description: str = Field(..., min_length=10)
    classification: Classification
    pii: PiiLevel = PiiLevel.none
    lifecycle: Lifecycle = Lifecycle.draft
    contracts: list[Contract] = Field(default_factory=list)
    slas: SLA
    infra: Infra = Field(default_factory=Infra)
    transforms: Transform
    input_ports: list[InputPort] = Field(default_factory=list)
    output_ports: list[OutputPort] = Field(..., min_length=1)
    consumers: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    sample_query: str | None = None

    @field_validator("domain", "name")
    @classmethod
    def _snake(cls, v: str) -> str:
        if not SNAKE.match(v):
            raise ValueError(f"must be snake_case: {v!r}")
        return v

    @field_validator("owner")
    @classmethod
    def _email(cls, v: str) -> str:
        if not EMAIL.match(v):
            raise ValueError(f"owner must be a contact email: {v!r}")
        return v

    @model_validator(mode="after")
    def _coherence(self) -> DataProduct:
        if not ID_RE.match(self.id):
            raise ValueError(f"id must be '<domain>.<name>': {self.id!r}")
        if self.id != f"{self.domain}.{self.name}":
            raise ValueError(
                f"id {self.id!r} must equal '{self.domain}.{self.name}'"
            )
        # confidential or PII products must carry a privacy review tag (L0)
        sensitive = self.classification == Classification.confidential or self.pii != PiiLevel.none
        if sensitive and "privacy-reviewed" not in self.tags:
            # not raised here — surfaced by the governance engine so the message
            # is uniform across CI and runtime. Models stay structurally valid.
            pass
        # every contract must reference a real output port
        port_names = {p.name for p in self.output_ports}
        for c in self.contracts:
            if c.port not in port_names:
                raise ValueError(f"contract references unknown output port {c.port!r}")
        return self

    @property
    def is_sensitive(self) -> bool:
        return self.classification == Classification.confidential or self.pii != PiiLevel.none

    def primary_port(self) -> OutputPort:
        """The first Iceberg port if present, else the first declared port."""
        for p in self.output_ports:
            if p.type == PortType.iceberg:
                return p
        return self.output_ports[0]
