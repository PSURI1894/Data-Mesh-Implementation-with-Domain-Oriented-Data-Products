"""Data product registry.

Indexes products by id and domain, resolves input-port references to upstream
products, and computes the dependency graph used for blast-radius analysis when
a breaking change or SLA breach is detected.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable

from datamesh.spec.models import DataProduct

# matches iceberg://sales.orders@v3  /  kafka://x.y.events@v1  / https://api/...
_REF = re.compile(r"^[a-z]+://([a-z][a-z0-9_]*\.[a-z][a-z0-9_]*)")


def _ref_to_id(ref: str) -> str | None:
    m = _REF.match(ref)
    return m.group(1) if m else None


class ProductRegistry:
    def __init__(self, products: Iterable[DataProduct] = ()) -> None:
        self._by_id: dict[str, DataProduct] = {}
        for p in products:
            self.add(p)

    def add(self, product: DataProduct) -> None:
        if product.id in self._by_id:
            raise ValueError(f"duplicate product id {product.id!r}")
        self._by_id[product.id] = product

    def __len__(self) -> int:
        return len(self._by_id)

    def get(self, product_id: str) -> DataProduct | None:
        return self._by_id.get(product_id)

    def by_domain(self) -> dict[str, list[DataProduct]]:
        out: dict[str, list[DataProduct]] = defaultdict(list)
        for p in self._by_id.values():
            out[p.domain].append(p)
        return {k: sorted(v, key=lambda x: x.id) for k, v in sorted(out.items())}

    def upstreams(self, product_id: str) -> list[str]:
        """Resolved upstream product ids referenced by input ports."""
        p = self._by_id.get(product_id)
        if not p:
            return []
        ids = []
        for ip in p.input_ports:
            ref_id = _ref_to_id(ip.ref)
            if ref_id and ref_id in self._by_id:
                ids.append(ref_id)
        return sorted(set(ids))

    def downstreams(self, product_id: str) -> list[str]:
        """Products that depend on ``product_id`` (its blast radius, depth 1)."""
        out = []
        for other_id in self._by_id:
            if product_id in self.upstreams(other_id):
                out.append(other_id)
        return sorted(out)

    def blast_radius(self, product_id: str) -> set[str]:
        """Transitive set of downstream products affected by a change."""
        seen: set[str] = set()
        frontier = [product_id]
        while frontier:
            current = frontier.pop()
            for d in self.downstreams(current):
                if d not in seen:
                    seen.add(d)
                    frontier.append(d)
        return seen
