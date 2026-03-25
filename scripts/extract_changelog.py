#!/usr/bin/env python
"""Print the CHANGELOG section for a given version (used by the Release job)."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def extract(version: str, changelog: str) -> str:
    version = version.lstrip("v")
    lines = changelog.splitlines()
    out: list[str] = []
    capturing = False
    header = re.compile(r"^## \[([^\]]+)\]")
    for line in lines:
        m = header.match(line)
        if m:
            if capturing:
                break
            capturing = m.group(1) == version
            continue
        if capturing:
            out.append(line)
    return "\n".join(out).strip() or f"Release {version}"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: extract_changelog.py <version>", file=sys.stderr)
        return 2
    text = Path("CHANGELOG.md").read_text(encoding="utf-8")
    print(extract(argv[1], text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
