"""LRU decision cache for the runtime governance path.

Profiling showed repeated OPA/engine evaluations of unchanged products dominated
p95 deploy latency. This cache memoizes decisions keyed by a content hash of the
product so re-evaluations are O(1). Fixes the policy-eval latency regression.
"""

from __future__ import annotations

import hashlib
import json
from collections import OrderedDict

from datamesh.governance.engine import Decision, OfflinePolicyEngine
from datamesh.spec.models import DataProduct


class CachedPolicyEngine:
    def __init__(self, engine: OfflinePolicyEngine | None = None, maxsize: int = 256) -> None:
        self._engine = engine or OfflinePolicyEngine()
        self._cache: OrderedDict[str, Decision] = OrderedDict()
        self.maxsize = maxsize
        self.hits = 0
        self.misses = 0

    @staticmethod
    def _key(product: DataProduct) -> str:
        blob = json.dumps(product.model_dump(mode="json"), sort_keys=True)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    def evaluate(self, product: DataProduct) -> Decision:
        key = self._key(product)
        if key in self._cache:
            self.hits += 1
            self._cache.move_to_end(key)
            return self._cache[key]
        self.misses += 1
        decision = self._engine.evaluate(product)
        self._cache[key] = decision
        if len(self._cache) > self.maxsize:
            self._cache.popitem(last=False)
        return decision

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total else 0.0
