"""Federated computational governance.

Global interop rules are expressed once as policy and enforced *twice*: at CI
(on the manifest) and at runtime (on materialization events). Policies are
tiered:

* **L0** mandatory — violations block CI and deploy.
* **L1** strongly recommended — violations warn and dock the leaderboard.
* **L2** optional — informational.

The canonical policy lives in ``governance/policies/*.rego`` and is evaluated by
OPA in production. :class:`OfflinePolicyEngine` is a faithful Python mirror so
the full governance suite runs in CI with no OPA server.
"""

from __future__ import annotations

from datamesh.governance.engine import (
    Decision,
    OfflinePolicyEngine,
    Severity,
    Violation,
    evaluate,
)
from datamesh.governance.opa import OpaClient

__all__ = [
    "Decision",
    "OfflinePolicyEngine",
    "OpaClient",
    "Severity",
    "Violation",
    "evaluate",
]
