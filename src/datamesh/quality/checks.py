"""A small, dependency-free DQ check framework.

Domains can also bring Great Expectations or dbt tests; the platform only
requires that results are reported in this normalized shape so the marketplace
can compute a comparable health score across heterogeneous tooling.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any


class Severity(IntEnum):
    """Check severity doubles as its weight in the quality score."""

    info = 1
    warn = 2
    error = 4
    critical = 8


@dataclass
class CheckResult:
    name: str
    passed: bool
    severity: Severity
    observed: Any = None
    detail: str = ""


@dataclass
class DQCheck:
    """A named predicate over a column/dataset summary."""

    name: str
    severity: Severity
    predicate: Callable[[Sequence[Any]], bool]
    detail: str = ""

    def run(self, column: Sequence[Any]) -> CheckResult:
        try:
            ok = bool(self.predicate(column))
        except Exception as exc:  # pragma: no cover - defensive
            return CheckResult(self.name, False, self.severity, detail=f"error: {exc}")
        return CheckResult(self.name, ok, self.severity, detail=self.detail)


@dataclass
class CheckSuite:
    """A suite of checks producing a weighted pass-rate."""

    product_id: str
    checks: list[DQCheck] = field(default_factory=list)

    def add(self, check: DQCheck) -> CheckSuite:
        self.checks.append(check)
        return self

    def run(self, column: Sequence[Any]) -> list[CheckResult]:
        return [c.run(column) for c in self.checks]

    @staticmethod
    def pass_rate(results: Sequence[CheckResult]) -> float:
        """Severity-weighted pass-rate Q in [0, 1]."""
        total = sum(int(r.severity) for r in results)
        if total == 0:
            return 1.0
        passed = sum(int(r.severity) for r in results if r.passed)
        return passed / total


# --- common check factories ----------------------------------------------
def not_null(name: str = "not_null", severity: Severity = Severity.error) -> DQCheck:
    return DQCheck(name, severity, lambda col: all(v is not None for v in col), "no nulls")


def unique(name: str = "unique", severity: Severity = Severity.error) -> DQCheck:
    return DQCheck(name, severity, lambda col: len(set(col)) == len(list(col)), "values unique")


def in_range(lo: float, hi: float, name: str = "in_range", severity: Severity = Severity.warn) -> DQCheck:
    return DQCheck(
        name,
        severity,
        lambda col: all(lo <= v <= hi for v in col if v is not None),
        f"values within [{lo}, {hi}]",
    )


def accepted_values(allowed: set[Any], name: str = "accepted_values", severity: Severity = Severity.error) -> DQCheck:
    return DQCheck(
        name,
        severity,
        lambda col: all(v in allowed for v in col if v is not None),
        f"values in {sorted(allowed)}",
    )
