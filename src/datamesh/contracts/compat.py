"""Contract evolution rules.

Mapping (from the governance charter):

* add optional field   -> PATCH, no sunset
* rename field         -> MAJOR, dual-publish 90 days
* remove field         -> MAJOR, 180-day sunset
* change field type    -> MAJOR (wire-incompatible)
* add required field   -> MAJOR (breaks existing producers)

CI compares the proposed schema against ``main`` and asserts the declared
version bump satisfies :func:`required_bump`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import semver


class ChangeKind(str, Enum):
    add_optional = "add_optional"
    add_required = "add_required"
    rename = "rename"
    remove = "remove"
    retype = "retype"


# the minimum bump each change kind demands
_BUMP = {
    ChangeKind.add_optional: "patch",
    ChangeKind.add_required: "major",
    ChangeKind.rename: "major",
    ChangeKind.remove: "major",
    ChangeKind.retype: "major",
}

# sunset window (days) a change kind requires before completion
SUNSET_DAYS = {
    ChangeKind.rename: 90,
    ChangeKind.remove: 180,
}


@dataclass(frozen=True)
class SchemaField:
    name: str
    type: str
    required: bool = False


@dataclass
class CompatReport:
    changes: list[tuple[ChangeKind, str]] = field(default_factory=list)
    required: str = "patch"  # patch < minor < major

    @property
    def is_breaking(self) -> bool:
        return self.required == "major"

    def add(self, kind: ChangeKind, detail: str) -> None:
        self.changes.append((kind, detail))
        self.required = _max_bump(self.required, _BUMP[kind])


_ORDER = {"patch": 0, "minor": 1, "major": 2}


def _max_bump(a: str, b: str) -> str:
    return a if _ORDER[a] >= _ORDER[b] else b


def required_bump(kind: ChangeKind) -> str:
    """Minimum semver bump a single change kind demands."""
    return _BUMP[kind]


def classify_change(old: SchemaField | None, new: SchemaField | None) -> ChangeKind | None:
    """Classify the transition of a single field between two schema versions."""
    if old is None and new is not None:
        return ChangeKind.add_required if new.required else ChangeKind.add_optional
    if old is not None and new is None:
        return ChangeKind.remove
    if old is not None and new is not None:
        if old.type != new.type:
            return ChangeKind.retype
        if old.name != new.name:
            return ChangeKind.rename
    return None


def diff_schema(old: list[SchemaField], new: list[SchemaField]) -> CompatReport:
    """Diff two field lists (matched by position-stable field tag/name)."""
    report = CompatReport()
    old_by = {f.name: f for f in old}
    new_by = {f.name: f for f in new}
    for name, of in old_by.items():
        if name not in new_by:
            report.add(ChangeKind.remove, name)
        else:
            kind = classify_change(of, new_by[name])
            if kind:
                report.add(kind, name)
    for name, nf in new_by.items():
        if name not in old_by:
            kind = ChangeKind.add_required if nf.required else ChangeKind.add_optional
            report.add(kind, name)
    return report


def verify_evolution(
    old: list[SchemaField], new: list[SchemaField], old_version: str, new_version: str
) -> tuple[bool, str]:
    """Return ``(ok, message)`` — whether ``new_version`` satisfies the rules."""
    report = diff_schema(old, new)
    old_v = semver.Version.parse(old_version)
    new_v = semver.Version.parse(new_version)
    needed = report.required
    if needed == "major":
        ok = new_v.major > old_v.major
    elif needed == "minor":
        ok = new_v > old_v and (new_v.major > old_v.major or new_v.minor > old_v.minor)
    else:  # patch
        ok = new_v > old_v
    if not ok:
        return False, (
            f"changes require a {needed} bump but version went "
            f"{old_version} -> {new_version}"
        )
    return True, f"{needed} bump satisfied ({old_version} -> {new_version})"
