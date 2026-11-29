#!/usr/bin/env python3
"""Inspect a static export and emit its sorted SHA-256 content manifest."""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
EXPORT_ROOT = ROOT / "out"
ALLOWED_SUFFIXES = frozenset({".html", ".js", ".css", ".json", ".txt"})
SECRET_PATTERNS = (
    re.compile(r"(?<![A-Z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}(?![A-Z0-9])"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)
REMOTE_CSS_URL = re.compile(r"url\(\s*['\"]?\s*(?:(?:https?:)?//)", re.IGNORECASE)
REMOTE_CSS_IMPORT = re.compile(
    r"@import\s+(?:url\(\s*)?['\"]?\s*(?:(?:https?:)?//)", re.IGNORECASE
)
WINDOWS_LOCAL_PATH = re.compile(
    r"(?:^|[\"'=\s(,;])[A-Z]:[\\/](?=[^\\/\s\"'])", re.IGNORECASE
)
UNIX_LOCAL_PATH = re.compile(
    r"(?:^|[\"'=\s(,;])/(?:home|users|workspace)/", re.IGNORECASE
)
FILE_LOCAL_PATH = re.compile(
    r"\bfile:///(?:[A-Z]:[\\/]|(?:home|users|workspace)/)", re.IGNORECASE
)
REQUIRED_ROOT_ENTRIES = frozenset(
    {
        "index.html",
        "404.html",
        "_not-found.html",
        "index.txt",
        "_not-found.txt",
        "__next.__PAGE__.txt",
        "__next._full.txt",
        "__next._tree.txt",
        "_next",
        "_not-found",
    }
)
OPTIONAL_ROOT_ENTRIES = frozenset()


class ExportHtmlAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.robots: list[str] = []
        self.has_canonical = False
        self.remote_resources: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {name.lower(): value or "" for name, value in attrs}
        if tag == "meta" and attributes.get("name", "").lower() == "robots":
            self.robots.append(attributes.get("content", "").lower())
        if tag == "link" and "canonical" in attributes.get("rel", "").lower().split():
            self.has_canonical = True

        resource_attributes: tuple[str, ...] = ()
        if tag in {"script", "img", "iframe", "source", "video", "audio", "embed"}:
            resource_attributes = ("src",)
        elif tag == "object":
            resource_attributes = ("data",)
        elif tag == "link":
            resource_attributes = ("href",)
        elif tag in {"a", "area", "base"}:
            resource_attributes = ("href",)
        elif tag == "form":
            resource_attributes = ("action",)

        for name in resource_attributes:
            value = attributes.get(name, "")
            if not value:
                continue
            parsed = urlsplit(value)
            if parsed.scheme.lower() in {"http", "https"} and parsed.netloc:
                self.remote_resources.append(value)
            elif parsed.netloc:
                self.remote_resources.append(value)


def _contains_absolute_local_path(text: str) -> bool:
    return any(
        pattern.search(text)
        for pattern in (WINDOWS_LOCAL_PATH, UNIX_LOCAL_PATH, FILE_LOCAL_PATH)
    )


def _outside_repository(path: Path) -> bool:
    resolved = path.resolve(strict=False)
    root = ROOT.resolve(strict=False)
    return resolved != root and root not in resolved.parents


def _read_manifest_target(path: Path) -> bool:
    if not _outside_repository(path):
        return False
    if path.exists() and (path.is_symlink() or not path.is_file()):
        return False
    return True


def inspect_export(root: Path) -> tuple[list[str], list[tuple[str, int, str]]]:
    errors: list[str] = []
    manifest: list[tuple[str, int, str]] = []
    expected_root = EXPORT_ROOT.resolve(strict=False)

    if root.is_symlink() or root.resolve(strict=False) != expected_root or not root.is_dir():
        return ["export root must be the repository out directory"], manifest

    root_entries = {entry.name for entry in root.iterdir()}
    if not REQUIRED_ROOT_ENTRIES.issubset(root_entries) or root_entries - (
        REQUIRED_ROOT_ENTRIES | OPTIONAL_ROOT_ENTRIES
    ):
        errors.append("export root contains missing or unexpected entries")

    for path in sorted(root.rglob("*"), key=lambda item: item.relative_to(root).as_posix()):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            errors.append(f"{relative}: symbolic links are not allowed")
            continue
        if path.is_dir():
            continue
        if not path.is_file():
            errors.append(f"{relative}: non-regular output is not allowed")
            continue

        suffix = PurePosixPath(relative).suffix.lower()
        if suffix == ".map":
            errors.append(f"{relative}: source maps are not allowed")
            continue
        if suffix not in ALLOWED_SUFFIXES:
            errors.append(f"{relative}: unexpected or binary export type")
            continue

        try:
            content = path.read_bytes()
            text = content.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            errors.append(f"{relative}: output must be readable UTF-8 text")
            continue

        if _contains_absolute_local_path(text):
            errors.append(f"{relative}: absolute local path detected")
        if any(pattern.search(text) for pattern in SECRET_PATTERNS):
            errors.append(f"{relative}: credential pattern detected")
        if "sourceMappingURL=" in text:
            errors.append(f"{relative}: source map reference detected")

        if suffix == ".html":
            html_audit = ExportHtmlAudit()
            html_audit.feed(text)
            directives = {
                directive.strip()
                for value in html_audit.robots
                for directive in value.split(",")
            }
            if not {"noindex", "nofollow"}.issubset(directives):
                errors.append(f"{relative}: noindex and nofollow metadata are required")
            if html_audit.has_canonical:
                errors.append(f"{relative}: canonical metadata is not allowed")
            if html_audit.remote_resources:
                errors.append(f"{relative}: remote resource reference detected")
        elif suffix == ".css" and (
            REMOTE_CSS_URL.search(text) or REMOTE_CSS_IMPORT.search(text)
        ):
            errors.append(f"{relative}: remote CSS resource reference detected")

        manifest.append((relative, len(content), hashlib.sha256(content).hexdigest()))

    required_files = {"index.html", "404.html"}
    actual_files = {path for path, _, _ in manifest}
    if not required_files.issubset(actual_files):
        errors.append("index.html and 404.html are required")

    return errors, manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", default="out")
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()

    root = Path(args.directory)
    if not root.is_absolute():
        root = ROOT / root

    if args.manifest is not None and not _read_manifest_target(args.manifest):
        parser.error("manifest output must be a regular file outside the repository")

    errors, manifest = inspect_export(root)
    if errors:
        for error in errors:
            print(f"STATIC_EXPORT_AUDIT: FAIL {error}", file=sys.stderr)
        return 1

    lines = ["path\tbytes\tsha256"]
    lines.extend(f"{path}\t{size}\t{digest}" for path, size, digest in manifest)
    manifest_text = "\n".join(lines) + "\n"

    if args.manifest is None:
        sys.stdout.write(manifest_text)
    else:
        try:
            args.manifest.write_text(manifest_text, encoding="utf-8", newline="\n")
        except OSError:
            print("STATIC_EXPORT_AUDIT: FAIL manifest could not be written", file=sys.stderr)
            return 1
        print("STATIC_EXPORT_AUDIT: manifest written outside the repository")

    print(
        f"STATIC_EXPORT_AUDIT: PASS files={len(manifest)} "
        "index.html=present 404.html=present noindex=nofollow"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
