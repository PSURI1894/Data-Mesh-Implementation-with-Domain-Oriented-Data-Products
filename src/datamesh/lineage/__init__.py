"""OpenLineage emission.

Every transform run emits OpenLineage ``START`` / ``COMPLETE`` (or ``FAIL``)
events naming input and output datasets. Events feed a central backend
(Marquez/DataHub) so cross-product lineage and blast-radius analysis work across
heterogeneous domain tooling (dbt, Spark, Flink).
"""

from __future__ import annotations

from datamesh.lineage.openlineage import (
    Dataset,
    LineageEmitter,
    RunEvent,
    RunState,
    build_run_event,
)

__all__ = ["Dataset", "LineageEmitter", "RunEvent", "RunState", "build_run_event"]
