#!/usr/bin/env python
"""Emit Iceberg snapshot-expiry SQL for every table-backed product.

Run by the platform maintenance cron. Regulated products keep a longer
retention; everything else uses the default 7 days. Fixes unbounded snapshot
growth (metadata scaling).
"""

from __future__ import annotations

import sys

from datamesh.spec import load_all_manifests

REGULATED_RETENTION = "365d"
DEFAULT_RETENTION = "7d"
REGULATED_TAGS = {"regulated", "finance"}


def retention_for(tags: list[str]) -> str:
    return REGULATED_RETENTION if REGULATED_TAGS & set(tags) else DEFAULT_RETENTION


def main(root: str = ".") -> int:
    for _path, product in load_all_manifests(root):
        ret = retention_for(product.tags)
        for table in product.infra.tables:
            fqn = f"iceberg.{product.domain}.{table.name}"
            print(f"-- {product.id} (retention {ret})")
            print(f"ALTER TABLE {fqn} EXECUTE expire_snapshots(retention_threshold => '{ret}');")
            print(f"ALTER TABLE {fqn} EXECUTE optimize(file_size_threshold => '128MB');")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
