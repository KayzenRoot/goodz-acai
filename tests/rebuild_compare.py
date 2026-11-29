#!/usr/bin/env python3
"""Reinstall from the frozen lockfile, rebuild cleanly, and compare manifests."""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Sequence

ROOT = Path(__file__).resolve().parents[1]
GENERATED_DIRECTORIES = frozenset({"node_modules", ".next", "out"})


def _outside_repository(path: Path) -> bool:
    resolved = path.resolve(strict=False)
    root = ROOT.resolve(strict=False)
    return resolved != root and root not in resolved.parents


def _manifest_is_safe(path: Path, must_exist: bool) -> bool:
    if not _outside_repository(path):
        return False
    if path.is_symlink():
        return False
    if must_exist:
        return path.is_file()
    return not path.exists()


def _remove_generated_directory(name: str) -> None:
    if name not in GENERATED_DIRECTORIES:
        raise ValueError("refusing to remove an unapproved generated directory")

    target = ROOT / name
    if target.parent.resolve(strict=True) != ROOT.resolve(strict=True):
        raise ValueError("generated directory escaped repository root")
    if target.is_symlink():
        target.unlink()
    elif hasattr(target, "is_junction") and target.is_junction():
        target.rmdir()
    elif target.is_dir():
        shutil.rmtree(target)
    elif target.exists():
        target.unlink()


def _run(command: Sequence[str], label: str) -> int:
    print(f"REBUILD_COMPARE: start {label}", flush=True)
    result = subprocess.run(command, cwd=ROOT, check=False)
    print(f"REBUILD_COMPARE: {label} exit={result.returncode}", flush=True)
    return result.returncode


def _git_state_matches(source_commit: str) -> bool:
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if head.returncode != 0 or head.stdout.strip().casefold() != source_commit.casefold():
        return False

    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    return status.returncode == 0 and not status.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-manifest", required=True, type=Path)
    parser.add_argument("--second-manifest", required=True, type=Path)
    args = parser.parse_args()

    if not _manifest_is_safe(args.first_manifest, must_exist=True):
        parser.error("first manifest must be a regular file outside the repository")
    if not _manifest_is_safe(args.second_manifest, must_exist=False):
        parser.error("second manifest must be a new file outside the repository")

    source_commit = os.environ.get("SOURCE_COMMIT", "")
    if not re.fullmatch(r"[a-fA-F0-9]{40}", source_commit):
        parser.error("SOURCE_COMMIT must be a full Git commit SHA")
    if not _git_state_matches(source_commit):
        print(
            "REBUILD_COMPARE: FAIL HEAD must equal SOURCE_COMMIT and the worktree must be clean",
            file=sys.stderr,
        )
        return 1

    node_version = subprocess.run(
        ["node", "--version"], cwd=ROOT, check=False, capture_output=True, text=True
    )
    pnpm_version = subprocess.run(
        ["pnpm", "--version"], cwd=ROOT, check=False, capture_output=True, text=True
    )
    if node_version.returncode != 0 or node_version.stdout.strip() != "v24.22.3":
        print("REBUILD_COMPARE: FAIL pinned Node.js version is unavailable", file=sys.stderr)
        return 1
    if pnpm_version.returncode != 0 or pnpm_version.stdout.strip() != "12.23.0":
        print("REBUILD_COMPARE: FAIL pinned pnpm version is unavailable", file=sys.stderr)
        return 1
    print(
        "REBUILD_COMPARE: pinned runtime Node.js 24.22.3 and pnpm 12.23.0",
        flush=True,
    )

    try:
        for directory in (".next", "out", "node_modules"):
            _remove_generated_directory(directory)
    except (OSError, ValueError):
        print("REBUILD_COMPARE: FAIL generated directory cleanup was unsafe", file=sys.stderr)
        return 1

    install_code = _run(
        ["pnpm", "install", "--frozen-lockfile", "--ignore-scripts"],
        "clean frozen install",
    )
    if install_code != 0:
        return install_code

    build_code = _run(["pnpm", "run", "build"], "second clean build")
    if build_code != 0:
        return build_code

    audit_code = _run(
        [
            sys.executable,
            "tests/audit_static_export.py",
            "--directory",
            "out",
            "--manifest",
            str(args.second_manifest),
        ],
        "second export audit",
    )
    if audit_code != 0:
        return audit_code

    try:
        first = args.first_manifest.read_bytes()
        second = args.second_manifest.read_bytes()
    except OSError:
        print("REBUILD_COMPARE: FAIL build manifests could not be read", file=sys.stderr)
        return 1

    if first != second:
        print("REBUILD_COMPARE: FAIL clean build manifests differ", file=sys.stderr)
        return 1

    file_count = max(0, len(first.decode("utf-8").splitlines()) - 1)
    print(
        f"REBUILD_COMPARE: PASS files={file_count} content_sha256_manifests_identical",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
