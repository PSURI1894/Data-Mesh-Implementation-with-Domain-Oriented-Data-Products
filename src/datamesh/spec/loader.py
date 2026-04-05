"""Load and validate ``data_product.yaml`` manifests."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import ValidationError

from datamesh.spec.models import DataProduct

DATA_PRODUCTS_DIR = "data_products"
MANIFEST_NAME = "data_product.yaml"


class ManifestError(Exception):
    """Raised when a manifest is malformed or violates the spec."""

    def __init__(self, path: Path, message: str) -> None:
        self.path = path
        super().__init__(f"{path}: {message}")


def load_manifest(path: str | Path) -> DataProduct:
    """Parse and validate a single manifest into a :class:`DataProduct`."""
    p = Path(path)
    if not p.exists():
        raise ManifestError(p, "manifest does not exist")
    try:
        raw = yaml.safe_load(p.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:  # pragma: no cover - defensive
        raise ManifestError(p, f"invalid YAML: {exc}") from exc
    if not isinstance(raw, dict):
        raise ManifestError(p, "manifest root must be a mapping")
    try:
        return DataProduct.model_validate(raw)
    except ValidationError as exc:
        raise ManifestError(p, _format_errors(exc)) from exc


def load_all_manifests(root: str | Path = ".") -> list[tuple[Path, DataProduct]]:
    """Discover and load every manifest under ``data_products/``.

    Returns a list of ``(path, product)`` tuples sorted by product id. Raises
    :class:`ManifestError` on the first invalid manifest.
    """
    base = Path(root) / DATA_PRODUCTS_DIR
    results: list[tuple[Path, DataProduct]] = []
    for manifest in sorted(base.rglob(MANIFEST_NAME)):
        results.append((manifest, load_manifest(manifest)))
    results.sort(key=lambda t: t[1].id)
    return results


def _format_errors(exc: ValidationError) -> str:
    lines = []
    for err in exc.errors():
        loc = ".".join(str(x) for x in err["loc"])
        lines.append(f"  - {loc}: {err['msg']}")
    return "spec validation failed:\n" + "\n".join(lines)
