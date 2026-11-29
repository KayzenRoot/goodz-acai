#!/usr/bin/env python3
"""Reinstall from the frozen lockfile, rebuild cleanly, and compare manifests."""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Sequence

ROOT = Path(__file__).resolve().parents[1]
GENERATED_DIRECTORIES = frozenset({"node_modules", ".next", "out"})
PNPM_COMMAND = "pnpm.cmd" if os.name == "nt" else "pnpm"
MANIFEST_HEADER = "path\tbytes\tsha256"
MANIFEST_DIGEST = re.compile(r"\A[a-f0-9]{64}\Z")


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


def _manifest_summary(content: bytes) -> tuple[str, int, int]:
    """Return aggregate manifest SHA-256, file count, and exported content bytes."""
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("manifest is not UTF-8") from exc
    if not text.endswith("\n"):
        raise ValueError("manifest is not newline terminated")

    lines = text[:-1].split("\n")
    if not lines or lines[0] != MANIFEST_HEADER or len(lines) < 2:
        raise ValueError("manifest header or rows are invalid")

    previous_path = ""
    content_bytes = 0
    for line in lines[1:]:
        columns = line.split("\t")
        if len(columns) != 3:
            raise ValueError("manifest row is invalid")
        path, byte_count, digest = columns
        parts = path.split("/")
        if (
            not path
            or path.startswith("/")
            or "\\" in path
            or any(part in {"", ".", ".."} for part in parts)
            or path <= previous_path
            or not byte_count.isascii()
            or not byte_count.isdecimal()
            or not MANIFEST_DIGEST.fullmatch(digest)
        ):
            raise ValueError("manifest row is invalid")
        previous_path = path
        content_bytes += int(byte_count)

    return hashlib.sha256(content).hexdigest(), len(lines) - 1, content_bytes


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
        [PNPM_COMMAND, "--version"], cwd=ROOT, check=False, capture_output=True, text=True
    )
    if node_version.returncode != 0 or node_version.stdout.strip() != "v24.22.3":
        print("REBUILD_COMPARE: FAIL pinned Node.js version is unavailable", file=sys.stderr)
        return 1
    if pnpm_version.returncode != 0 or pnpm_version.stdout.strip() != "12.23.0":
        print("REBUILD_COMPARE: FAIL pinned pnpm version is unavailable", file=sys.stderr)
        return 1
    print(
        f"REBUILD_COMPARE: provenance effective_source_commit={source_commit.casefold()} "
        f"platform={sys.platform} Node.js=24.22.3 pnpm=12.23.0",
        flush=True,
    )

    try:
        for directory in (".next", "out", "node_modules"):
            _remove_generated_directory(directory)
    except (OSError, ValueError):
        print("REBUILD_COMPARE: FAIL generated directory cleanup was unsafe", file=sys.stderr)
        return 1

    install_code = _run(
        [PNPM_COMMAND, "install", "--frozen-lockfile", "--ignore-scripts"],
        "clean frozen install",
    )
    if install_code != 0:
        return install_code

    build_code = _run([PNPM_COMMAND, "run", "build"], "second clean build")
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

    try:
        first_hash, first_files, first_bytes = _manifest_summary(first)
        second_hash, second_files, second_bytes = _manifest_summary(second)
    except ValueError:
        print("REBUILD_COMPARE: FAIL build manifest schema is invalid", file=sys.stderr)
        return 1

    print(
        f"REBUILD_COMPARE: manifest_a sha256={first_hash} files={first_files} "
        f"exported_bytes={first_bytes}",
        flush=True,
    )
    print(
        f"REBUILD_COMPARE: manifest_b sha256={second_hash} files={second_files} "
        f"exported_bytes={second_bytes}",
        flush=True,
    )
    if first != second:
        print("REBUILD_COMPARE: FAIL clean build manifests differ", file=sys.stderr)
        return 1
    print(
        f"REBUILD_COMPARE: PASS manifests_identical files={first_files} "
        f"exported_bytes={first_bytes}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
