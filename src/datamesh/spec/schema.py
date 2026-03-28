"""Generate / persist the JSON Schema for ``data_product.yaml``.

The JSON Schema is the language-agnostic contract for the manifest, consumed by
editors (autocomplete), the Backstage scaffolder, and non-Python CI steps.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from datamesh.spec.models import DataProduct

SCHEMA_PATH = Path("platform/specs/data_product.schema.json")


def manifest_json_schema() -> dict[str, Any]:
    """Return the JSON Schema for the data product manifest."""
    schema = DataProduct.model_json_schema()
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = "https://mesh.example.com/specs/data_product.schema.json"
    schema["title"] = "Data Product Specification"
    return schema


def write_schema(path: str | Path = SCHEMA_PATH) -> Path:
    """Write the JSON Schema to disk (used by ``dpctl schema`` + CI drift check)."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(manifest_json_schema(), indent=2) + "\n", encoding="utf-8")
    return p


if __name__ == "__main__":  # pragma: no cover
    out = write_schema()
    print(f"wrote {out}")
