"""Custom DataHub ingestion source backed by the data product manifests.

Treats ``data_product.yaml`` files as the source of truth and emits one MCE per
product via :func:`datamesh.catalog.build_mce`. Runnable standalone to preview
the payloads:

    python catalog/datahub/mesh_source.py .
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from typing import Any

from datamesh.catalog import build_mce
from datamesh.spec import load_all_manifests


def iter_mces(repo_root: str = ".") -> Iterator[dict[str, Any]]:
    for _path, product in load_all_manifests(repo_root):
        yield build_mce(product)


class MeshProductSource:
    """Minimal DataHub-style source adapter (duck-typed work units)."""

    def __init__(self, repo_root: str = ".") -> None:
        self.repo_root = repo_root

    def get_workunits(self) -> Iterator[dict[str, Any]]:
        yield from iter_mces(self.repo_root)


def main(argv: list[str]) -> int:
    root = argv[1] if len(argv) > 1 else "."
    mces = list(iter_mces(root))
    json.dump(mces, sys.stdout, indent=2)
    print(f"\n# {len(mces)} MCE(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
