#!/usr/bin/env python
"""CI guard: every manifest contract must resolve to a real .proto and a semver.

Cross-checks the ``contracts[]`` entries in every ``data_product.yaml`` against
the files on disk, and that each declared contract version is valid semver.
Exits non-zero (failing the Contracts workflow) on the first problem.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from datamesh.spec import load_all_manifests

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def main() -> int:
    problems: list[str] = []
    for path, product in load_all_manifests("."):
        for contract in product.contracts:
            proto = Path(contract.schema_uri)
            if not proto.exists():
                problems.append(f"{product.id}: missing contract file {proto}")
            if not SEMVER.match(contract.version):
                problems.append(f"{product.id}: bad semver {contract.version!r}")
            port_names = {p.name for p in product.output_ports}
            if contract.port not in port_names:
                problems.append(f"{product.id}: contract.port {contract.port!r} not an output port")
        del path
    if problems:
        print("Contract verification FAILED:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("All contract references resolve and versions are valid semver.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
