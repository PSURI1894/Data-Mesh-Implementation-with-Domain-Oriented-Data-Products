"""Data contracts — Protobuf schemas governed by semantic-version rules.

Producers declare Protobuf schemas; Buf enforces wire/JSON compatibility in CI.
This package encodes the *organizational* evolution rules on top of Buf's
mechanical checks: which kind of change demands which version bump and which
sunset window.
"""

from __future__ import annotations

from datamesh.contracts.compat import (
    ChangeKind,
    CompatReport,
    SchemaField,
    classify_change,
    required_bump,
    verify_evolution,
)

__all__ = [
    "ChangeKind",
    "CompatReport",
    "SchemaField",
    "classify_change",
    "required_bump",
    "verify_evolution",
]
