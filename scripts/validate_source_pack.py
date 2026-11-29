#!/usr/bin/env python3
"""Fail-closed publication checks for the public GOODZ repository."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import stat
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST_PATH = "docs/website/PUBLICATION_ALLOWLIST.json"
WORKFLOW_PATH = ".github/workflows/docs-quality.yml"
MAX_TEXT_BYTES = 1_000_000
MAX_SVG_BYTES = 256_000

REQUIRED_BASE = (
    "README.md",
    "AGENTS.md",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "docs/00-project/PROJECT_OVERVIEW.md",
    "docs/00-project/SOURCE_HIERARCHY.md",
    "docs/00-project/REQUIREMENTS.md",
    "docs/00-project/SCOPE.md",
    "docs/00-project/DEFINITION_OF_DONE.md",
    "docs/00-project/CHECKPOINT.md",
    "docs/09-governance/ARCHITECTURE.md",
    "docs/09-governance/TEST_PLAN.md",
    "docs/09-governance/DEPLOYMENT.md",
    "docs/09-governance/BACKLOG.md",
    "docs/09-governance/DECISIONS_LEDGER.md",
    "docs/09-governance/TEMPLATES.md",
    "docs/10-audit/SOURCE_INVENTORY.md",
    "docs/10-audit/PUBLIC_PRIVATE_BOUNDARY.md",
    "docs/10-audit/MIGRATION_LOG.md",
    "docs/10-audit/OPEN_ISSUES.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    WORKFLOW_PATH,
    ".gitignore",
    "assets/README.md",
    "scripts/validate_source_pack.py",
)

WEBSITE_REQUIRED = (
    "docs/website/ARCHITECTURE.md",
    "docs/website/AUDIT_REPORT.md",
    "docs/website/BACKLOG.md",
    "docs/website/CHECKPOINT.md",
    "docs/website/CHECKPOINT_DELTA.md",
    "docs/website/CONTENT_GOVERNANCE.md",
    "docs/website/CONTEXT_LOCK.md",
    "docs/website/DATA_MODEL.md",
    "docs/website/DECISIONS_LEDGER.md",
    "docs/website/DEFINITION_OF_DONE.md",
    "docs/website/DEPLOYMENT.md",
    "docs/website/DESIGN_SYSTEM.md",
    "docs/website/INTEGRATION_CONTRACTS.md",
    "docs/website/PROJECT_OVERVIEW.md",
    "docs/website/README.md",
    "docs/website/REQUIREMENTS.md",
    "docs/website/SCOPE.md",
    "docs/website/SECURITY.md",
    "docs/website/SEO.md",
    "docs/website/TEST_BENCHMARK_PLAN.md",
    "docs/website/UI_UX.md",
    "docs/website/VISUAL_ASSET_MANIFEST.md",
    "docs/website/VISUAL_LOCK.md",
    "docs/website/VISUAL_LOCK_AUDIT.md",
    "docs/website/VISUAL_LOCK_CHECKPOINT_DELTA.md",
    "docs/website/VISUAL_LOCK_WORK_ORDER.md",
    "docs/website/WORK_ORDER.md",
    "docs/website/work-orders/WEB-IMP-001.md",
    "docs/website/PUBLICATION_POLICY.md",
    ALLOWLIST_PATH,
    "docs/website/CHECKPOINT_DELTA-WEB-IMP-001.md",
    "tests/test_publication_guard.py",
)
REQUIRED = tuple(dict.fromkeys((*REQUIRED_BASE, *WEBSITE_REQUIRED)))

ALLOWED_MARKDOWN = frozenset(
    {
        "README.md",
        "AGENTS.md",
        "SECURITY.md",
        "CONTRIBUTING.md",
        ".github/PULL_REQUEST_TEMPLATE.md",
        "assets/README.md",
        "docs/00-project/CHECKPOINT.md",
        "docs/00-project/DEFINITION_OF_DONE.md",
        "docs/00-project/PROJECT_OVERVIEW.md",
        "docs/00-project/REQUIREMENTS.md",
        "docs/00-project/SCOPE.md",
        "docs/00-project/SOURCE_HIERARCHY.md",
        "docs/01-brand/BRAND_GUIDELINES.md",
        "docs/02-market/POSITIONING.md",
        "docs/03-menu/PRODUCT_CATALOG.md",
        "docs/04-procurement/PROCUREMENT_POLICY.md",
        "docs/04-procurement/TECHNICAL_SHEETS.md",
        "docs/05-finance/FINANCE_MODEL.md",
        "docs/06-operations/OPERATIONS_PLAN.md",
        "docs/07-food-safety/FOOD_SAFETY_INDEX.md",
        "docs/07-food-safety/SANITARY_REGULATIONS.md",
        "docs/08-packaging/PACKAGING_SPEC.md",
        "docs/09-governance/ARCHITECTURE.md",
        "docs/09-governance/BACKLOG.md",
        "docs/09-governance/DECISIONS_LEDGER.md",
        "docs/09-governance/DEPLOYMENT.md",
        "docs/09-governance/TEMPLATES.md",
        "docs/09-governance/TEST_PLAN.md",
        "docs/10-audit/EVIDENCE_INDEX.md",
        "docs/10-audit/EXCLUDED_OR_UNCLASSIFIED_SOURCES.md",
        "docs/10-audit/MIGRATION_LOG.md",
        "docs/10-audit/OPEN_ISSUES.md",
        "docs/10-audit/PRIVATE_ARCHIVE_MANIFEST.md",
        "docs/10-audit/PUBLIC_PRIVATE_BOUNDARY.md",
        "docs/10-audit/SOURCE_INVENTORY.md",
        "docs/website/ARCHITECTURE.md",
        "docs/website/AUDIT_REPORT.md",
        "docs/website/BACKLOG.md",
        "docs/website/CHECKPOINT.md",
        "docs/website/CHECKPOINT_DELTA.md",
        "docs/website/CONTENT_GOVERNANCE.md",
        "docs/website/CONTEXT_LOCK.md",
        "docs/website/DATA_MODEL.md",
        "docs/website/DECISIONS_LEDGER.md",
        "docs/website/DEFINITION_OF_DONE.md",
        "docs/website/DEPLOYMENT.md",
        "docs/website/DESIGN_SYSTEM.md",
        "docs/website/INTEGRATION_CONTRACTS.md",
        "docs/website/PROJECT_OVERVIEW.md",
        "docs/website/README.md",
        "docs/website/REQUIREMENTS.md",
        "docs/website/SCOPE.md",
        "docs/website/SECURITY.md",
        "docs/website/SEO.md",
        "docs/website/TEST_BENCHMARK_PLAN.md",
        "docs/website/UI_UX.md",
        "docs/website/VISUAL_ASSET_MANIFEST.md",
        "docs/website/VISUAL_LOCK.md",
        "docs/website/VISUAL_LOCK_AUDIT.md",
        "docs/website/VISUAL_LOCK_CHECKPOINT_DELTA.md",
        "docs/website/VISUAL_LOCK_WORK_ORDER.md",
        "docs/website/WORK_ORDER.md",
        "docs/website/PUBLICATION_POLICY.md",
        "docs/website/CHECKPOINT_DELTA-WEB-IMP-001.md",
    }
)

KNOWN_JSON = frozenset({"package.json", "tsconfig.json", ALLOWLIST_PATH})
KNOWN_YAML = frozenset({"pnpm-lock.yaml", "pnpm-workspace.yaml"})
KNOWN_TOML = frozenset({"pyproject.toml", "ruff.toml"})
KNOWN_SOURCE_CONFIG = frozenset(
    {
        "next.config.js",
        "next.config.mjs",
        "next.config.ts",
        "postcss.config.mjs",
        "tailwind.config.ts",
        "eslint.config.mjs",
        "playwright.config.ts",
        "vitest.config.ts",
    }
)
KNOWN_TEXT_CONFIG = frozenset(
    {
        ".editorconfig",
        ".gitattributes",
        ".gitignore",
        ".npmrc",
        ".node-version",
        ".nvmrc",
    }
)

BLOCKED_SUFFIXES = frozenset(
    {
        ".xlsx",
        ".xlsm",
        ".xls",
        ".docx",
        ".doc",
        ".pdf",
        ".zip",
        ".tar",
        ".gz",
        ".7z",
        ".rar",
        ".png",
        ".jpg",
        ".jpeg",
        ".webp",
        ".gif",
        ".bmp",
        ".tif",
        ".tiff",
        ".sqlite",
        ".sqlite3",
        ".db",
        ".pem",
        ".key",
        ".p12",
        ".pfx",
        ".woff",
        ".woff2",
        ".ttf",
        ".otf",
        ".mp4",
        ".mov",
        ".bin",
    }
)
SECRET_PATTERNS = (
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"sk_live_[A-Za-z0-9]{16,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(
        r"(?im)\b[A-Z0-9_]*(?:TOKEN|SECRET|PASSWORD|PRIVATE_KEY|API_KEY)[A-Z0-9_]*"
        r"\s*[:=]\s*[\"']?[^\s\"']{12,}"
    ),
)
PRIVATE_DATA_PATTERNS = (
    re.compile(r"(?i)(?<![\w.+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}(?![\w.-])"),
    re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    re.compile(r"(?i)\bR\$\s*\d{1,3}(?:\.\d{3})*(?:,\d{2})\b"),
)
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HASH_RE = re.compile(r"\b[a-fA-F0-9]{64}\b")
WORK_ORDER_PATH_RE = re.compile(r"docs/website/work-orders/WEB-IMP-[0-9]{3}\.md\Z")
ALLOWED_SOURCE_SUFFIXES = frozenset({".py", ".js", ".jsx", ".ts", ".tsx", ".css"})
AUTH_REFERENCE_RE = re.compile(
    r"(?P<path>docs/website/(?:DECISIONS_LEDGER\.md|work-orders/WEB-IMP-[0-9]{3}\.md))"
    r"#(?P<anchor>[A-Za-z0-9][A-Za-z0-9._/-]{0,127})\Z"
)
SVG_NAMESPACE = "http://www.w3.org/2000/svg"
SVG_ELEMENTS = frozenset({"svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon"})
SVG_ATTRIBUTES = frozenset(
    {
        "viewBox",
        "width",
        "height",
        "fill",
        "fill-rule",
        "stroke",
        "stroke-width",
        "stroke-linecap",
        "stroke-linejoin",
        "opacity",
        "fill-opacity",
        "stroke-opacity",
        "x",
        "y",
        "x1",
        "x2",
        "y1",
        "y2",
        "cx",
        "cy",
        "r",
        "rx",
        "ry",
        "d",
        "points",
        "transform",
        "vector-effect",
        "aria-hidden",
        "role",
        "aria-label",
    }
)

# Construct local-path markers from fragments so this guard does not flag itself.
LOCAL_PATH_MARKERS = (
    "sandbox:" + "/" + "mnt" + "/" + "data",
    "/" + "mnt" + "/" + "data" + "/",
    "C:" + "\\" + "Users" + "\\",
    "D:" + "\\" + "Projects" + "\\",
    "C:/" + "Users" + "/",
    "D:/" + "Projects" + "/",
)
ENV_NAME = "." + "env"

README_SCOPE_MARKERS = (
    "Preservação documental histórica: fase GOODZ-REPO-PRESERVATION-001, mantida como registro aprovado.",
    "Work Order executável atual: WEB-IMP-001, limitado à governança, Publication Guard, allowlist vazia e CI.",
    "A aplicação e a importação de assets reais permanecem fora de WEB-IMP-001.",
)


@dataclass(frozen=True)
class SnapshotFile:
    path: str
    mode: str
    data: bytes


def _safe_path(path: str) -> bool:
    if not isinstance(path, str) or not path or "\x00" in path or "\\" in path or ":" in path:
        return False
    if path.startswith("/") or unicodedata.normalize("NFC", path) != path:
        return False
    parts = path.split("/")
    if any(part in {"", ".", ".."} or part.endswith((".", " ")) for part in parts):
        return False
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
    if any(part.split(".", 1)[0].upper() in reserved for part in parts):
        return False
    return not any(unicodedata.category(char) in {"Cc", "Cf"} for char in path)


def classify_path(path: str) -> str | None:
    if not _safe_path(path):
        return None
    if path in ALLOWED_MARKDOWN or WORK_ORDER_PATH_RE.fullmatch(path):
        return "markdown"
    if path in KNOWN_JSON:
        return "json"
    if path in KNOWN_YAML:
        return "yaml"
    if path in KNOWN_TOML:
        return "toml"
    if path in KNOWN_SOURCE_CONFIG:
        return "source"
    if path in KNOWN_TEXT_CONFIG:
        return "text"
    if path == WORKFLOW_PATH:
        return "workflow"
    if path == "scripts/validate_source_pack.py":
        return "python"
    parts = path.split("/")
    suffix = PurePosixPath(path).suffix.lower()
    if len(parts) >= 2 and parts[0] == "src" and suffix in ALLOWED_SOURCE_SUFFIXES:
        return "source"
    if len(parts) >= 2 and parts[0] == "tests" and suffix in ALLOWED_SOURCE_SUFFIXES:
        return "source"
    if len(parts) >= 2 and parts[0] == "public" and suffix == ".svg":
        return "asset"
    return None


def _display_path(path: str) -> str:
    return path if _safe_path(path) else "<unsafe-path>"


def _file_error(path: str, detail: str) -> str:
    return f"{detail}: {_display_path(path)}"


def _unique_object_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_json_constant(_: str) -> None:
    raise ValueError("non-standard JSON constant")


def _parse_json(text: str) -> object:
    return json.loads(
        text,
        object_pairs_hook=_unique_object_pairs,
        parse_constant=_reject_json_constant,
    )


def validate_svg(data: bytes) -> list[str]:
    errors: list[str] = []
    if len(data) > MAX_SVG_BYTES:
        return ["SVG exceeds the supported size limit"]
    if re.search(
        rb"<!\s*(?:DOCTYPE|ENTITY)|<\?xml-stylesheet|<!--|<\?(?!xml(?:\s|\?>))",
        data,
        re.IGNORECASE,
    ):
        return ["SVG contains a prohibited declaration"]
    try:
        text = data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        root = ET.fromstring(text)
    except (UnicodeDecodeError, ET.ParseError):
        return ["SVG is not valid UTF-8 XML"]

    expected_root = f"{{{SVG_NAMESPACE}}}svg"
    if root.tag != expected_root:
        errors.append("SVG root or namespace is unsupported")
    for element in root.iter():
        if not isinstance(element.tag, str) or not element.tag.startswith(f"{{{SVG_NAMESPACE}}}"):
            errors.append("SVG contains an unsupported namespace")
            continue
        name = element.tag.rsplit("}", 1)[-1]
        if name not in SVG_ELEMENTS:
            errors.append("SVG contains an unsupported element")
        for raw_name, value in element.attrib.items():
            if "}" in raw_name:
                errors.append("SVG contains a namespaced attribute")
                continue
            attr = raw_name
            if attr not in SVG_ATTRIBUTES:
                errors.append("SVG contains an unsupported attribute")
            if re.search(r"(?i)url\s*\(|javascript\s*:|data\s*:", value):
                errors.append("SVG contains a reference or executable value")
            if any(unicodedata.category(char) in {"Cc", "Cf"} and char not in "\t\n\r" for char in value):
                errors.append("SVG contains a control character")
        if element.text and element.text.strip():
            errors.append("SVG text nodes are unsupported")
        if element.tail and element.tail.strip():
            errors.append("SVG text nodes are unsupported")
    return sorted(set(errors))


def _validate_plain_text(path: str, data: bytes, kind: str) -> tuple[str | None, list[str]]:
    errors: list[str] = []
    if len(data) > MAX_TEXT_BYTES:
        return None, [_file_error(path, "text exceeds the supported size limit")]
    if b"\x00" in data:
        return None, [_file_error(path, "binary content is not allowed")]
    try:
        text = data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        return None, [_file_error(path, "content is not valid UTF-8")]

    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(_file_error(path, "possible secret pattern"))
            break
    for pattern in PRIVATE_DATA_PATTERNS:
        if pattern.search(text):
            errors.append(_file_error(path, "possible private data pattern"))
            break
    if any(marker in text for marker in LOCAL_PATH_MARKERS):
        errors.append(_file_error(path, "local path pattern"))
    if path.rsplit("/", 1)[-1].lower() == ENV_NAME or (
        path.rsplit("/", 1)[-1].lower().startswith(ENV_NAME + ".")
        and path.rsplit("/", 1)[-1].lower() != ENV_NAME + ".example"
    ):
        errors.append(_file_error(path, "environment file is not allowed"))
    if PurePosixPath(path).suffix.lower() in BLOCKED_SUFFIXES:
        errors.append(_file_error(path, "blocked public file type"))

    if kind == "json":
        try:
            _parse_json(text)
        except (json.JSONDecodeError, ValueError):
            errors.append(_file_error(path, "invalid or ambiguous JSON"))
    elif kind == "toml":
        try:
            import tomllib

            tomllib.loads(text)
        except (ValueError, ModuleNotFoundError):
            errors.append(_file_error(path, "invalid TOML"))
    elif kind == "asset":
        errors.extend(_file_error(path, detail) for detail in validate_svg(data))
    return text, errors


def validate_workflow(text: str) -> list[str]:
    errors: list[str] = []
    required_fragments = (
        "name: GOODZ Documentation Quality",
        "  pull_request:",
        "  push:",
        "    branches: [main]",
        "permissions:\n  contents: read",
        "  docs-quality:",
        "    name: Source Pack integrity and publication guard",
        'python-version: "3.12"',
        "persist-credentials: false",
        "python scripts/validate_source_pack.py",
        "python -m unittest discover -s tests",
        "--commits",
        "git diff --check",
        "git diff --exit-code",
    )
    for fragment in required_fragments:
        if fragment not in text:
            errors.append(_file_error(WORKFLOW_PATH, "required CI contract missing"))
            break
    if "pull_request_target" in text:
        errors.append(_file_error(WORKFLOW_PATH, "unsafe pull_request_target event"))
    action_lines = re.findall(r"(?m)^\s+uses:\s+(\S+)(?:\s+#.*)?\s*$", text)
    if not action_lines or any(not re.search(r"@[0-9a-fA-F]{40}\Z", item) for item in action_lines):
        errors.append(_file_error(WORKFLOW_PATH, "actions must be pinned to full commit SHAs"))
    if "secrets." in text or "GITHUB_TOKEN" in text:
        errors.append(_file_error(WORKFLOW_PATH, "credentials are not allowed in this workflow"))
    return sorted(set(errors))


def _resolve_markdown_target(source: str, target: str) -> tuple[str | None, str | None]:
    target = target.strip()
    if not target or target.startswith(("https://", "http://", "mailto:", "#")):
        return None, None
    if "\\" in target or target.startswith("/") or ":" in target.split("/", 1)[0]:
        return None, "unsafe local link"
    target_path = target.split("#", 1)[0].split("?", 1)[0]
    if not target_path:
        return None, None
    decoded = target_path
    try:
        from urllib.parse import unquote

        decoded = unquote(target_path, errors="strict")
    except (UnicodeDecodeError, ValueError):
        return None, "invalid local link encoding"
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source), decoded))
    if resolved in {".", ""}:
        return None, None
    if resolved == ".." or resolved.startswith("../") or resolved.startswith("/"):
        return None, "link escapes repository"
    if not _safe_path(resolved):
        return None, "unsafe local link"
    return resolved, None


def validate_links(files: Mapping[str, bytes], texts: Mapping[str, str]) -> list[str]:
    available = set(files)
    directories = {posixpath.dirname(path) for path in available}
    for path in tuple(directories):
        parent = path
        while parent and parent != ".":
            directories.add(parent)
            parent = posixpath.dirname(parent)
    errors: list[str] = []
    for source, text in texts.items():
        if PurePosixPath(source).suffix.lower() != ".md":
            continue
        for target in LINK_RE.findall(text):
            resolved, problem = _resolve_markdown_target(source, target)
            if problem:
                errors.append(_file_error(source, problem))
            elif resolved is not None and resolved not in available and resolved not in directories:
                errors.append(_file_error(source, "broken local link"))
    return sorted(set(errors))


def _section_after(text: str, anchor: str) -> str | None:
    heading = re.compile(rf"(?m)^#{{1,6}}\s+{re.escape(anchor)}\s*$")
    match = heading.search(text)
    if match is None:
        # Decisions Ledger rows use stable IDs instead of Markdown headings.
        position = text.find(anchor)
        if position < 0:
            return None
        start = position
    else:
        start = match.start()
    line_end = text.find("\n", start)
    body_start = line_end + 1 if line_end >= 0 else len(text)
    next_heading = re.search(r"(?m)^#{1,6}\s+", text[body_start:])
    end = body_start + next_heading.start() if next_heading else len(text)
    return text[start:end]


def _validate_reference(
    field: str,
    value: object,
    expected_status: str,
    asset_path: str,
    asset_sha256: str,
    files: Mapping[str, bytes],
) -> list[str]:
    errors: list[str] = []
    if not isinstance(value, dict) or set(value) != {"reference", "sha256"}:
        return [f"allowlist {field} reference is incomplete"]
    reference = value.get("reference")
    record_sha = value.get("sha256")
    match = AUTH_REFERENCE_RE.fullmatch(reference) if isinstance(reference, str) else None
    if match is None or not isinstance(record_sha, str) or not re.fullmatch(r"[a-f0-9]{64}", record_sha):
        return [f"allowlist {field} reference is malformed"]
    record_path = match.group("path")
    record = files.get(record_path)
    if record is None:
        return [f"allowlist {field} record is missing"]
    if hashlib.sha256(record).hexdigest() != record_sha:
        errors.append(f"allowlist {field} record hash does not match")
    try:
        record_text = record.decode("utf-8")
    except UnicodeDecodeError:
        return errors + [f"allowlist {field} record is not UTF-8"]
    section = _section_after(record_text, match.group("anchor"))
    if section is None:
        errors.append(f"allowlist {field} anchor is missing")
    else:
        if asset_path not in section or asset_sha256 not in section:
            errors.append(f"allowlist {field} record does not bind the asset bytes")
        status_pattern = r"(?i)\bstatus\s*:\s*" + re.escape(expected_status) + r"\b"
        if not re.search(status_pattern, section):
            errors.append(f"allowlist {field} record status is not verified")
    return errors


def validate_allowlist(
    manifest_data: bytes | None,
    files: Mapping[str, bytes],
    public_paths: Iterable[str],
) -> list[str]:
    public_set = set(public_paths)
    if manifest_data is None:
        return ["public assets require the versioned allowlist"] if public_set else []
    try:
        manifest_text = manifest_data.decode("utf-8")
        manifest = _parse_json(manifest_text)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return ["publication allowlist is invalid UTF-8 or JSON"]
    if not isinstance(manifest, dict) or set(manifest) != {"version", "entries"}:
        return ["publication allowlist has unknown or missing fields"]
    if manifest.get("version") != 1 or isinstance(manifest.get("version"), bool):
        return ["publication allowlist version is unsupported"]
    entries = manifest.get("entries")
    if not isinstance(entries, list):
        return ["publication allowlist entries must be a list"]

    errors: list[str] = []
    seen_paths: set[str] = set()
    seen_hashes: set[str] = set()
    entry_paths: set[str] = set()
    allowed_fields = {
        "path",
        "type",
        "size_bytes",
        "sha256",
        "origin",
        "license",
        "metadata_review",
        "purpose",
        "authorization",
    }
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != allowed_fields:
            errors.append("allowlist entry has unknown or missing fields")
            continue
        path = entry.get("path")
        if not isinstance(path, str) or not _safe_path(path) or classify_path(path) != "asset" or not path.startswith("public/"):
            errors.append("allowlist entry path is unsafe or unsupported")
            continue
        entry_paths.add(path)
        filename = path.rsplit("/", 1)[-1]
        if filename.count(".") != 1 or filename.startswith("."):
            errors.append(_file_error(path, "double or ambiguous asset extension"))
        if path in seen_paths:
            errors.append(_file_error(path, "duplicate allowlist path"))
        seen_paths.add(path)
        if entry.get("type") != "image/svg+xml":
            errors.append(_file_error(path, "unsupported asset type"))
        size = entry.get("size_bytes")
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0 or size > MAX_SVG_BYTES:
            errors.append(_file_error(path, "asset size metadata is invalid"))
        digest = entry.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            errors.append(_file_error(path, "asset SHA-256 metadata is invalid"))
            digest = ""
        if digest and digest in seen_hashes:
            errors.append(_file_error(path, "duplicate allowlist content hash"))
        if digest:
            seen_hashes.add(digest)
        asset = files.get(path)
        if asset is None:
            errors.append(_file_error(path, "orphan allowlist entry"))
        else:
            if isinstance(size, int) and not isinstance(size, bool) and size != len(asset):
                errors.append(_file_error(path, "asset byte length does not match metadata"))
            actual_digest = hashlib.sha256(asset).hexdigest()
            if digest and digest != actual_digest:
                errors.append(_file_error(path, "asset SHA-256 does not match metadata"))
            errors.extend(_file_error(path, detail) for detail in validate_svg(asset))
        for field in ("origin", "license", "purpose"):
            value = entry.get(field)
            if (
                not isinstance(value, str)
                or not value.strip()
                or len(value) > 512
                or value.strip().lower() in {"tbd", "pending", "unknown", "none", "n/a"}
                or any(unicodedata.category(char) in {"Cc", "Cf"} for char in value)
            ):
                errors.append(_file_error(path, f"allowlist {field} metadata is incomplete"))
        errors.extend(
            _validate_reference("metadata review", entry.get("metadata_review"), "REVIEWED", path, digest, files)
        )
        errors.extend(
            _validate_reference("authorization", entry.get("authorization"), "APPROVED", path, digest, files)
        )

    for path in sorted(public_set - entry_paths):
        errors.append(_file_error(path, "public asset is not allowlisted"))
    for path in sorted(entry_paths - public_set):
        errors.append(_file_error(path, "allowlist entry is not present in the public tree"))
    return sorted(set(errors))


def _check_path_set(paths: Iterable[str]) -> list[str]:
    errors: list[str] = []
    seen: dict[str, str] = {}
    for path in paths:
        if not _safe_path(path):
            errors.append(_file_error(path, "unsafe or ambiguous repository path"))
            continue
        folded = path.casefold()
        previous = seen.get(folded)
        if previous is not None and previous != path:
            errors.append(_file_error(path, "case-insensitive path collision"))
        else:
            seen[folded] = path
    return errors


def validate_snapshot(
    snapshot: Mapping[str, SnapshotFile],
    *,
    require_full: bool,
    enforce_workflow: bool = False,
) -> list[str]:
    paths = set(snapshot)
    errors = _check_path_set(paths)
    texts: dict[str, str] = {}
    contents: dict[str, bytes] = {}
    for path, item in snapshot.items():
        if not _safe_path(path):
            continue
        if item.mode not in {"100644", "100755"}:
            errors.append(_file_error(path, "symlink, gitlink, or non-regular Git mode is prohibited"))
            continue
        kind = classify_path(path)
        if kind is None:
            errors.append(_file_error(path, "path or file type is outside the publication policy"))
            continue
        contents[path] = item.data
        text, content_errors = _validate_plain_text(path, item.data, kind)
        errors.extend(content_errors)
        if text is not None:
            texts[path] = text
    errors.extend(validate_links(contents, texts))

    inventory = contents.get("docs/10-audit/SOURCE_INVENTORY.md")
    if inventory is not None:
        try:
            hashes = HASH_RE.findall(inventory.decode("utf-8"))
            if len(hashes) < 10:
                errors.append("source inventory contains fewer than 10 SHA-256 values")
        except UnicodeDecodeError:
            pass

    readme = texts.get("README.md")
    if readme is not None and require_full:
        if any(marker not in readme for marker in README_SCOPE_MARKERS):
            errors.append("README does not reconcile the historical and current Work Order scope")

    if require_full:
        for path in REQUIRED:
            if path not in paths:
                errors.append(_file_error(path, "required publication source is missing"))
    manifest = contents.get(ALLOWLIST_PATH)
    public_paths = {path for path in paths if path.startswith("public/")}
    if manifest is not None or public_paths:
        errors.extend(validate_allowlist(manifest, contents, public_paths))
    elif require_full:
        errors.append("versioned publication allowlist is missing")

    if enforce_workflow:
        workflow = texts.get(WORKFLOW_PATH)
        if workflow is None:
            errors.append(_file_error(WORKFLOW_PATH, "required CI workflow is missing"))
        else:
            errors.extend(validate_workflow(workflow))
    return sorted(set(errors))


def _git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("Git metadata or object read failed")
    return result.stdout


def _decode_git_path(raw: bytes) -> str:
    return raw.decode("utf-8", errors="strict")


def _parse_index(root: Path) -> tuple[dict[str, SnapshotFile], list[str]]:
    errors: list[str] = []
    try:
        raw = _git(root, "ls-files", "--stage", "-z")
    except RuntimeError:
        return {}, ["Git index could not be read"]
    snapshot: dict[str, SnapshotFile] = {}
    stages: dict[str, set[int]] = {}
    records = [record for record in raw.split(b"\x00") if record]
    for record in records:
        try:
            metadata, raw_path = record.split(b"\t", 1)
            mode_raw, oid_raw, stage_raw = metadata.split()
            path = _decode_git_path(raw_path)
            mode = mode_raw.decode("ascii")
            oid = oid_raw.decode("ascii")
            stage = int(stage_raw)
        except (ValueError, UnicodeDecodeError):
            errors.append("Git index contains an unreadable entry")
            continue
        stages.setdefault(path, set()).add(stage)
        if stage != 0:
            continue
        if mode not in {"100644", "100755"}:
            snapshot[path] = SnapshotFile(path, mode, b"")
            continue
        try:
            data = _git(root, "cat-file", "blob", oid)
        except RuntimeError:
            errors.append(_file_error(path, "staged Git object could not be read"))
            continue
        snapshot[path] = SnapshotFile(path, mode, data)
    for path, entries in stages.items():
        if entries != {0}:
            errors.append(_file_error(path, "unmerged Git index entry"))
    return snapshot, errors


def _lstat_read(root: Path, path: str) -> tuple[str | None, bytes | None, str | None]:
    if not _safe_path(path):
        return None, None, _file_error(path, "unsafe or ambiguous repository path")
    current = root
    parts = path.split("/")
    try:
        for index, part in enumerate(parts):
            current = current / part
            info = current.lstat()
            if stat.S_ISLNK(info.st_mode):
                return None, None, _file_error(path, "symbolic links are prohibited")
            if index < len(parts) - 1 and not stat.S_ISDIR(info.st_mode):
                return None, None, _file_error(path, "non-directory parent in repository path")
        if not stat.S_ISREG(info.st_mode):
            return None, None, _file_error(path, "non-regular file or read failure")
        resolved = current.resolve(strict=True)
        resolved.relative_to(root.resolve())
        data = current.read_bytes()
    except (OSError, ValueError, RuntimeError):
        return None, None, _file_error(path, "file could not be read safely")
    mode = "100755" if os.name != "nt" and os.access(current, os.X_OK) else "100644"
    return mode, data, None


def scan_worktree(root: Path = ROOT, *, require_full: bool = True) -> list[str]:
    errors: list[str] = []
    index, index_errors = _parse_index(root)
    errors.extend(index_errors)
    errors.extend(validate_snapshot(index, require_full=False))

    worktree: dict[str, SnapshotFile] = {}
    for path in index:
        mode, data, error = _lstat_read(root, path)
        if error:
            errors.append(error)
        elif mode is not None and data is not None:
            worktree[path] = SnapshotFile(path, mode, data)
    try:
        raw_untracked = _git(root, "ls-files", "--others", "--exclude-standard", "-z")
    except RuntimeError:
        errors.append("untracked candidate paths could not be enumerated")
        raw_untracked = b""
    for raw_path in [part for part in raw_untracked.split(b"\x00") if part]:
        try:
            path = _decode_git_path(raw_path)
        except UnicodeDecodeError:
            errors.append("untracked candidate contains an unreadable path")
            continue
        if path in worktree:
            continue
        mode, data, error = _lstat_read(root, path)
        if error:
            errors.append(error)
        elif mode is not None and data is not None:
            worktree[path] = SnapshotFile(path, mode, data)
    errors.extend(validate_snapshot(worktree, require_full=require_full, enforce_workflow=require_full))
    return sorted(set(errors))


def _read_commit_tree(root: Path, commit: str) -> tuple[dict[str, SnapshotFile], list[str]]:
    errors: list[str] = []
    try:
        raw = _git(root, "ls-tree", "-r", "-z", "--full-tree", commit)
    except RuntimeError:
        return {}, ["candidate commit tree could not be read"]
    snapshot: dict[str, SnapshotFile] = {}
    for record in [part for part in raw.split(b"\x00") if part]:
        try:
            metadata, raw_path = record.split(b"\t", 1)
            mode_raw, object_type_raw, oid_raw = metadata.split()
            path = _decode_git_path(raw_path)
            mode = mode_raw.decode("ascii")
            object_type = object_type_raw.decode("ascii")
            oid = oid_raw.decode("ascii")
        except (ValueError, UnicodeDecodeError):
            errors.append("candidate commit contains an unreadable tree entry")
            continue
        if object_type != "blob" or mode not in {"100644", "100755"}:
            snapshot[path] = SnapshotFile(path, mode, b"")
            continue
        try:
            data = _git(root, "cat-file", "blob", oid)
        except RuntimeError:
            errors.append(_file_error(path, "candidate blob could not be read"))
            continue
        snapshot[path] = SnapshotFile(path, mode, data)
    return snapshot, errors


def scan_commit_range(root: Path, commit_range: str) -> tuple[int, list[str]]:
    if commit_range.count("..") != 1 or "..." in commit_range:
        return 0, ["candidate commit range must use BASE..HEAD"]
    base, head = commit_range.split("..", 1)
    if not base or not head or any(char.isspace() for char in commit_range):
        return 0, ["candidate commit range is malformed"]
    try:
        base_sha = _git(root, "rev-parse", "--verify", f"{base}^{{commit}}").decode("ascii").strip()
        head_sha = _git(root, "rev-parse", "--verify", f"{head}^{{commit}}").decode("ascii").strip()
        _git(root, "merge-base", "--is-ancestor", base_sha, head_sha)
        commits = _git(root, "rev-list", "--reverse", "--topo-order", f"{base_sha}..{head_sha}")
    except (RuntimeError, UnicodeDecodeError):
        return 0, ["candidate commit range cannot be resolved as a fast-forward range"]
    commit_list = [item.decode("ascii") for item in commits.splitlines() if item]
    if not commit_list:
        return 0, ["candidate commit range is empty"]
    errors: list[str] = []
    for commit in commit_list:
        snapshot, tree_errors = _read_commit_tree(root, commit)
        errors.extend(tree_errors)
        errors.extend(validate_snapshot(snapshot, require_full=False, enforce_workflow=False))
    return len(commit_list), sorted(set(errors))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--commits",
        metavar="BASE..HEAD",
        help="scan every candidate commit tree in the range, including intermediate additions",
    )
    args = parser.parse_args(argv)
    if args.commits:
        count, errors = scan_commit_range(ROOT, args.commits)
        label = f"GOODZ CANDIDATE HISTORY ({count} commits)"
    else:
        errors = scan_worktree(ROOT)
        label = "GOODZ SOURCE PACK"
    if errors:
        print(f"{label}: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"{label}: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
