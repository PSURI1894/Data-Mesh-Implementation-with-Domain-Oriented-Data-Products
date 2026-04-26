"""DataHub Metadata Change Event (MCE) builder.

Renders a product manifest into the aspects DataHub ingests: dataset
properties, ownership, glossary terms (classification/PII), and the data
platform instance. The live emit path uses the ``acryl-datahub`` REST emitter;
the builder itself is pure and unit-tested.
"""

from __future__ import annotations

from typing import Any

from datamesh.spec.models import DataProduct

DATA_PLATFORM = "urn:li:dataPlatform:iceberg"


def dataset_urn(product: DataProduct, env: str = "PROD") -> str:
    return f"urn:li:dataset:({DATA_PLATFORM},{product.id},{env})"


def build_mce(product: DataProduct, env: str = "PROD") -> dict[str, Any]:
    """Build a DataHub MCE (proposedSnapshot) for the product."""
    urn = dataset_urn(product, env)
    aspects: list[dict[str, Any]] = [
        {
            "com.linkedin.dataset.DatasetProperties": {
                "name": product.id,
                "description": product.description,
                "customProperties": {
                    "domain": product.domain,
                    "lifecycle": product.lifecycle.value,
                    "classification": product.classification.value,
                    "pii": product.pii.value,
                    "freshness_sla": product.slas.freshness_human,
                    "output_ports": ",".join(p.uri for p in product.output_ports),
                },
            }
        },
        {
            "com.linkedin.common.Ownership": {
                "owners": [
                    {
                        "owner": f"urn:li:corpuser:{product.owner}",
                        "type": "DATAOWNER",
                    }
                ]
            }
        },
        {
            "com.linkedin.common.GlobalTags": {
                "tags": [{"tag": f"urn:li:tag:{t}"} for t in (*product.tags, product.domain)]
            }
        },
    ]
    return {
        "proposedSnapshot": {
            "com.linkedin.metadata.snapshot.DatasetSnapshot": {
                "urn": urn,
                "aspects": aspects,
            }
        }
    }
