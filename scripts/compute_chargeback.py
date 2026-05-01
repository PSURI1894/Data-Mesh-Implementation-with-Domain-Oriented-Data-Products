#!/usr/bin/env python
"""Produce a per-domain chargeback report from a usage export (JSON).

Demonstrates the cost-attribution model end to end:

    python scripts/compute_chargeback.py observability/usage_sample.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from datamesh.cost import ResourceUsage, chargeback_by_domain


def load_usage(path: Path) -> list[ResourceUsage]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    return [ResourceUsage(**row) for row in rows]


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path("observability/usage_sample.json")
    bills = chargeback_by_domain(load_usage(path))
    print(f"{'domain':<14}{'total $':>12}{'$/query':>12}")
    print("-" * 38)
    for domain in sorted(bills):
        b = bills[domain]
        cpq = f"{b.cost_per_query:.5f}" if b.cost_per_query is not None else "n/a"
        print(f"{domain:<14}{b.total:>12.2f}{cpq:>12}")
        for pid, cost in b.by_product().items():
            print(f"  {pid:<24}{cost:>10.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
