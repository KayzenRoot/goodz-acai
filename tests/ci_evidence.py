#!/usr/bin/env python3
"""Validate dependency license inventory and emit a path-free summary."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

UNKNOWN_LICENSES = frozenset(
    {"unknown", "unlicensed", "noassertion", "none", "null", "n/a", "not found"}
)
KNOWN_LICENSE_CATEGORIES = frozenset(
    {
        "0BSD",
        "Apache-2.0",
        "Apache-2.0 AND LGPL-3.0-or-later",
        "BSD-2-Clause",
        "BSD-3-Clause",
        "BlueOak-1.0.0",
        "CC-BY-4.0",
        "ISC",
        "LGPL-3.0-or-later",
        "MIT",
        "MPL-2.0",
    }
)
LICENSE_EXPRESSION = re.compile(r"\A[A-Za-z0-9][A-Za-z0-9.+() -]{0,199}\Z")


def _normalize_license(value: str) -> str:
    return " ".join(value.split())


def _is_declared_license(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    normalized = _normalize_license(value)
    return bool(
        normalized
        and normalized.casefold() not in UNKNOWN_LICENSES
        and normalized in KNOWN_LICENSE_CATEGORIES
        and LICENSE_EXPRESSION.fullmatch(normalized)
    )


def summarize_license_inventory(inventory: Any) -> tuple[int, dict[str, int]]:
    """Fail closed on empty, malformed, unidentified, or mismatched pnpm data."""
    if not isinstance(inventory, dict) or not inventory:
        raise ValueError("invalid license inventory")

    counts: dict[str, int] = {}
    total = 0
    for category, records in inventory.items():
        if not _is_declared_license(category):
            raise ValueError("invalid license category")
        normalized_category = _normalize_license(category)
        if not isinstance(records, list) or not records:
            raise ValueError("empty license category")

        for record in records:
            if not isinstance(record, dict):
                raise ValueError("invalid package record")
            name = record.get("name")
            versions = record.get("versions")
            paths = record.get("paths")
            license_name = record.get("license")
            if (
                not isinstance(name, str)
                or not name.strip()
                or not isinstance(versions, list)
                or not versions
                or any(not isinstance(version, str) or not version.strip() for version in versions)
                or not isinstance(paths, list)
                or not paths
                or any(not isinstance(path, str) or not path.strip() for path in paths)
                or not _is_declared_license(license_name)
                or _normalize_license(license_name) != normalized_category
            ):
                raise ValueError("invalid package license metadata")

        counts[normalized_category] = len(records)
        total += len(records)

    if total == 0:
        raise ValueError("empty license inventory")
    return total, dict(sorted(counts.items()))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--license-inventory", required=True, type=Path)
    args = parser.parse_args()

    try:
        inventory = json.loads(args.license_inventory.read_text(encoding="utf-8-sig"))
        package_count, counts = summarize_license_inventory(inventory)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        print("LICENSE_AUDIT: FAIL inventory schema or declarations are invalid", file=sys.stderr)
        return 1

    categories = ",".join(f"{name}:{count}" for name, count in counts.items())
    print(
        f"LICENSE_AUDIT: PASS packages={package_count} categories={len(counts)} "
        f"counts={categories} paths=redacted"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
