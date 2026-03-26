"""datamesh — self-serve platform toolkit for domain-oriented data products.

The package is intentionally dependency-light at its core so that the entire
validation + governance + quality path runs offline in CI with no live infra.
Engine/connector clients (Trino, Iceberg, Kafka, DataHub) are optional extras.
"""

from __future__ import annotations

__all__ = ["__version__"]
__version__ = "1.4.0"
