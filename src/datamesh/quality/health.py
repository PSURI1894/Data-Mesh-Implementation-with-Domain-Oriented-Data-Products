"""Marketplace health score.

    H = w_f * f(dt) + w_q * Q + w_c * C,   w_f + w_q + w_c = 1
    f(dt) = exp(-dt / tau)            (freshness vs SLA target tau)
    Q     = severity-weighted DQ pass-rate
    C     = contract-stability score (1.0 unless a breaking change is pending)

Weights default to the governance weight policy and may be overridden per
product. The marketplace withholds products with H < ``WITHHOLD_BELOW``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

WITHHOLD_BELOW = 0.5

DEFAULT_W_FRESHNESS = 0.4
DEFAULT_W_QUALITY = 0.4
DEFAULT_W_CONTRACT = 0.2


def freshness_score(age_seconds: float, sla_freshness_seconds: float) -> float:
    """f(dt) = exp(-dt / tau), clamped to [0, 1]."""
    if sla_freshness_seconds <= 0:
        return 0.0
    if age_seconds <= 0:
        return 1.0
    return math.exp(-age_seconds / sla_freshness_seconds)


@dataclass
class HealthScore:
    value: float
    freshness: float
    quality: float
    contract: float

    @property
    def grade(self) -> str:
        if self.value >= 0.9:
            return "A"
        if self.value >= 0.75:
            return "B"
        if self.value >= 0.5:
            return "C"
        return "F"

    @property
    def withheld(self) -> bool:
        return self.value < WITHHOLD_BELOW


def compute_health(
    age_seconds: float,
    sla_freshness_seconds: float,
    quality: float,
    contract_stable: bool = True,
    *,
    w_freshness: float = DEFAULT_W_FRESHNESS,
    w_quality: float = DEFAULT_W_QUALITY,
    w_contract: float = DEFAULT_W_CONTRACT,
) -> HealthScore:
    """Compose the weighted health score H."""
    total_w = w_freshness + w_quality + w_contract
    if not math.isclose(total_w, 1.0, abs_tol=1e-6):
        raise ValueError(f"weights must sum to 1.0, got {total_w}")
    f = freshness_score(age_seconds, sla_freshness_seconds)
    c = 1.0 if contract_stable else 0.0
    q = max(0.0, min(1.0, quality))
    h = w_freshness * f + w_quality * q + w_contract * c
    return HealthScore(value=round(h, 4), freshness=round(f, 4), quality=round(q, 4), contract=c)
