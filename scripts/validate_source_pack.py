#!/usr/bin/env python3
"""Fail-closed publication checks for the public GOODZ repository."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import posixpath
import re
import stat
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST_PATH = "docs/website/PUBLICATION_ALLOWLIST.json"
INSTITUTIONAL_MANIFEST_PATH = "docs/website/INSTITUTIONAL_ASSET_MANIFEST.json"
INSTITUTIONAL_WORDMARK_PATH = "public/brand/goodz-wordmark.svg"
LATO_LICENSE_PATH = "public/fonts/OFL.txt"
LATO_RELEASE_FILES = {
    "public/fonts/LatoLatin-Regular.woff2": "ddd4ef7f97f4361b60841d59753218a57134b0f99f5b46a9612234f1c2733ab0",
    "public/fonts/LatoLatin-Bold.woff2": "276401632a998400be8a5895038f4f72d3760d3c3d6aaf3cf445d109cb9d1540",
    "public/fonts/LatoLatin-Black.woff2": "e2c997abb38ede2240d957b57a3216882e8416b1f757f26b92128a8875e00e73",
    "public/fonts/LatoLatin-BlackItalic.woff2": "cc2a117b21b3c376a97a1f7b0d6558f2e9becbe8c6b0a4fcb38437ce4b96e5bf",
    LATO_LICENSE_PATH: "bac163b7ef3044511d80804165ff7ca3df6677da83ed32f21fa6c17041d6fa28",
}
WORKFLOW_PATH = ".github/workflows/docs-quality.yml"
MAX_TEXT_BYTES = 1_000_000
MAX_SVG_BYTES = 256_000
MAX_WEBP_BYTES = 750_000
MAX_WEBP_DIMENSION = 2_400
MAX_WEBP_PIXELS = 4_000_000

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
    "docs/website/work-orders/README.md",
    "docs/website/PUBLICATION_POLICY.md",
    ALLOWLIST_PATH,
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
        "docs/website/work-orders/README.md",
        "docs/website/PUBLICATION_POLICY.md",
    }
)

KNOWN_JSON = frozenset(
    {
        "package.json", "tsconfig.json", ALLOWLIST_PATH,
        INSTITUTIONAL_MANIFEST_PATH, "tests/export-fixture-markers.json",
    }
)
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
WORK_ORDER_ID_RE = r"WEB-[A-Z0-9]+(?:-[A-Z0-9]+)*-[0-9]{3}"
WORK_ORDER_PATH_RE = re.compile(rf"docs/website/work-orders/{WORK_ORDER_ID_RE}\.md\Z")
CHECKPOINT_DELTA_PATH_RE = re.compile(rf"docs/website/CHECKPOINT_DELTA-{WORK_ORDER_ID_RE}\.md\Z")
ASSET_RECORDS_PATH = "docs/website/DECISIONS_LEDGER.md"
ALLOWED_SOURCE_SUFFIXES = frozenset({".py", ".js", ".jsx", ".ts", ".tsx", ".css"})
AUTH_REFERENCE_RE = re.compile(
    rf"(?P<path>{re.escape(ASSET_RECORDS_PATH)})"
    r"#(?P<anchor>asset-(?:metadata-review|publication-authorization)-[a-z0-9]+(?:-[a-z0-9]+)*)\Z"
)
ASSET_RECORD_HEADING_RE = re.compile(
    r"(?m)^[ \t]{0,3}## (?P<kind>asset-metadata-review|asset-publication-authorization)-"
    r"(?P<record_id>[a-z0-9]+(?:-[a-z0-9]+)*)[ \t]*$"
)
ASSET_RECORD_CANDIDATE_RE = re.compile(
    r"^[ \t]{0,3}#{1,6}[ \t]+asset-(?:metadata-review|publication-authorization)(?:\b|[-_]).*$"
)
ASSET_RECORD_KEYS = frozenset(
    {"schema_version", "record_type", "record_id", "asset_path", "asset_sha256", "status"}
)
SVG_NAMESPACE = "http://www.w3.org/2000/svg"
SVG_ELEMENTS = frozenset({"svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon"})
SVG_COMMON_ATTRIBUTES = frozenset(
    {
        "fill",
        "fill-rule",
        "stroke",
        "stroke-width",
        "stroke-linecap",
        "stroke-linejoin",
        "opacity",
        "fill-opacity",
        "stroke-opacity",
        "transform",
        "vector-effect",
        "aria-hidden",
        "role",
    }
)
SVG_ELEMENT_ATTRIBUTES = {
    "svg": SVG_COMMON_ATTRIBUTES | {"viewBox", "width", "height"},
    "g": SVG_COMMON_ATTRIBUTES,
    "path": SVG_COMMON_ATTRIBUTES | {"d"},
    "rect": SVG_COMMON_ATTRIBUTES | {"x", "y", "width", "height", "rx", "ry"},
    "circle": SVG_COMMON_ATTRIBUTES | {"cx", "cy", "r"},
    "ellipse": SVG_COMMON_ATTRIBUTES | {"cx", "cy", "rx", "ry"},
    "line": SVG_COMMON_ATTRIBUTES | {"x1", "y1", "x2", "y2"},
    "polyline": SVG_COMMON_ATTRIBUTES | {"points"},
    "polygon": SVG_COMMON_ATTRIBUTES | {"points"},
}
SVG_NUMBER_PATTERN = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"
SVG_NUMBER_RE = re.compile(rf"\A{SVG_NUMBER_PATTERN}\Z")
SVG_COLOR_RE = re.compile(r"\A(?:none|#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{4}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8}))\Z")
SVG_PATH_PART_RE = re.compile(r"[MmZzLlHhVvCcSsQqTtAa]|[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)|[\s,]+")
SVG_PATH_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
SVG_RECORD_LIMIT = 10_000
GITHUB_REPOSITORY = "KayzenRoot/goodz-acai"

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
    if path in ALLOWED_MARKDOWN or WORK_ORDER_PATH_RE.fullmatch(path) or CHECKPOINT_DELTA_PATH_RE.fullmatch(path):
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
    if path in LATO_RELEASE_FILES:
        return "asset"
    parts = path.split("/")
    suffix = PurePosixPath(path).suffix.lower()
    if len(parts) >= 2 and parts[0] == "src" and suffix in ALLOWED_SOURCE_SUFFIXES:
        return "source"
    if len(parts) >= 2 and parts[0] == "tests" and suffix in ALLOWED_SOURCE_SUFFIXES:
        return "source"
    if len(parts) >= 2 and parts[0] == "public" and suffix in {".svg", ".webp"}:
        return "asset"
    return None


def _display_path(path: str) -> str:
    # Even syntactically safe names can disclose a person's name or other private context.
    return "<path redacted>"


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


def _svg_number(value: str, *, positive: bool = False, nonnegative: bool = False) -> float | None:
    if len(value) > 24 or not SVG_NUMBER_RE.fullmatch(value):
        return None
    try:
        number = float(value)
    except ValueError:
        return None
    if not math.isfinite(number) or abs(number) > 1_000_000:
        return None
    if positive and number <= 0:
        return None
    if nonnegative and number < 0:
        return None
    return number


def _svg_number_list(value: str) -> list[float] | None:
    if not value or len(value) > 16_384 or re.search(r",\s*,|^\s*,|,\s*$", value):
        return None
    fields = re.split(r"[\s,]+", value.strip())
    if not fields or any(not field for field in fields):
        return None
    numbers = [_svg_number(field) for field in fields]
    if any(number is None for number in numbers):
        return None
    return [number for number in numbers if number is not None]


def _valid_svg_path_data(value: str) -> bool:
    if not value or len(value) > 65_536 or re.search(r",\s*,|^\s*,|,\s*$", value):
        return False
    parts: list[tuple[str, str]] = []
    position = 0
    while position < len(value):
        match = SVG_PATH_PART_RE.match(value, position)
        if match is None:
            return False
        part = match.group(0)
        position = match.end()
        if part.isspace() or part == "," or re.fullmatch(r"[\s,]+", part):
            continue
        if part in "MmZzLlHhVvCcSsQqTtAa":
            parts.append(("command", part))
            continue
        number = _svg_number(part)
        if number is None:
            return False
        parts.append(("number", part))

    if not parts or parts[0] != ("command", "M") and parts[0] != ("command", "m"):
        return False
    index = 0
    while index < len(parts):
        kind, command = parts[index]
        if kind != "command":
            return False
        index += 1
        arity = SVG_PATH_ARITY[command.upper()]
        numbers: list[str] = []
        while index < len(parts) and parts[index][0] == "number":
            numbers.append(parts[index][1])
            index += 1
        if arity == 0:
            if numbers:
                return False
            continue
        if len(numbers) < arity or len(numbers) % arity:
            return False
        if command.upper() == "A":
            if any(numbers[offset] not in {"0", "1"} for offset in range(3, len(numbers), 7)):
                return False
            if any(numbers[offset] not in {"0", "1"} for offset in range(4, len(numbers), 7)):
                return False
    return True


def _valid_svg_transform(value: str) -> bool:
    match = re.fullmatch(r"(translate|scale|rotate)\(([^()]*)\)", value)
    if match is None:
        return False
    name, raw_args = match.groups()
    args = _svg_number_list(raw_args)
    if args is None:
        return False
    return (name in {"translate", "scale"} and len(args) in {1, 2}) or (
        name == "rotate" and len(args) in {1, 3}
    )


def _valid_svg_attribute(element: str, name: str, value: str) -> bool:
    if len(value) > 65_536 or any(
        unicodedata.category(char) in {"Cc", "Cf"} and char not in "\t\n\r" for char in value
    ):
        return False
    if name in {"fill", "stroke"}:
        return bool(SVG_COLOR_RE.fullmatch(value))
    if name in {"fill-rule", "clip-rule"}:
        return value in {"nonzero", "evenodd"}
    if name == "stroke-linecap":
        return value in {"butt", "round", "square"}
    if name == "stroke-linejoin":
        return value in {"miter", "round", "bevel"}
    if name in {"opacity", "fill-opacity", "stroke-opacity"}:
        number = _svg_number(value)
        return number is not None and 0 <= number <= 1
    if name == "stroke-width":
        number = _svg_number(value, nonnegative=True)
        return number is not None
    if name in {"width", "height"}:
        number = _svg_number(value, positive=True)
        return number is not None
    if name in {"r", "rx", "ry"}:
        number = _svg_number(value, nonnegative=True)
        return number is not None
    if name in {"x", "y", "x1", "x2", "y1", "y2", "cx", "cy"}:
        return _svg_number(value) is not None
    if name == "viewBox":
        numbers = _svg_number_list(value)
        return numbers is not None and len(numbers) == 4 and numbers[2] > 0 and numbers[3] > 0
    if name == "d":
        return element == "path" and _valid_svg_path_data(value)
    if name == "points":
        numbers = _svg_number_list(value)
        return numbers is not None and len(numbers) >= 4 and len(numbers) % 2 == 0
    if name == "transform":
        return _valid_svg_transform(value)
    if name == "vector-effect":
        return value in {"none", "non-scaling-stroke"}
    if name == "aria-hidden":
        return value in {"true", "false"}
    if name == "role":
        return value == "img"
    return False


def validate_svg(data: bytes) -> list[str]:
    errors: list[str] = []
    if len(data) > MAX_SVG_BYTES:
        return ["SVG exceeds the supported size limit"]
    if re.search(rb"<!\s*(?:DOCTYPE|ENTITY)|<!--|<\?", data, re.IGNORECASE):
        return ["SVG contains a prohibited declaration"]
    try:
        text = data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        root = ET.fromstring(text)
    except (UnicodeDecodeError, ET.ParseError, RecursionError):
        return ["SVG is not valid UTF-8 XML"]

    expected_root = f"{{{SVG_NAMESPACE}}}svg"
    if root.tag != expected_root:
        errors.append("SVG root or namespace is unsupported")
    for index, element in enumerate(root.iter()):
        if index >= SVG_RECORD_LIMIT:
            errors.append("SVG exceeds the supported element count")
            break
        if not isinstance(element.tag, str) or not element.tag.startswith(f"{{{SVG_NAMESPACE}}}"):
            errors.append("SVG contains an unsupported namespace")
            continue
        name = element.tag.rsplit("}", 1)[-1]
        if name not in SVG_ELEMENTS:
            errors.append("SVG contains an unsupported element")
            continue
        allowed_attributes = SVG_ELEMENT_ATTRIBUTES[name]
        for raw_name, value in element.attrib.items():
            if "}" in raw_name:
                errors.append("SVG contains a namespaced attribute")
                continue
            if raw_name not in allowed_attributes or not _valid_svg_attribute(name, raw_name, value):
                errors.append("SVG contains an unsupported or unsafe attribute value")
        if element.text and element.text.strip():
            errors.append("SVG text nodes are unsupported")
        if element.tail and element.tail.strip():
            errors.append("SVG text nodes are unsupported")
    return sorted(set(errors))


def validate_webp(data: bytes) -> list[str]:
    """Accept only bounded, static WebP containers with a single image frame."""
    errors: list[str] = []
    if not data or len(data) > MAX_WEBP_BYTES:
        return ["WebP size is outside the supported limit"]
    if len(data) < 20 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return ["invalid WebP RIFF signature"]
    if int.from_bytes(data[4:8], "little") != len(data) - 8:
        return ["WebP RIFF length does not match the file"]

    chunks: list[tuple[bytes, bytes]] = []
    offset = 12
    while offset < len(data):
        if offset + 8 > len(data):
            errors.append("WebP chunk header is truncated")
            break
        tag = data[offset : offset + 4]
        chunk_size = int.from_bytes(data[offset + 4 : offset + 8], "little")
        body_start = offset + 8
        body_end = body_start + chunk_size
        padded_end = body_end + (chunk_size & 1)
        if body_end < body_start or padded_end > len(data):
            errors.append("WebP chunk exceeds the container bounds")
            break
        if tag not in {b"VP8X", b"VP8 ", b"VP8L", b"ALPH"}:
            errors.append("WebP contains a metadata, animation, or unsupported chunk")
            break
        if chunk_size & 1 and data[body_end] != 0:
            errors.append("WebP chunk padding is not canonical")
        chunks.append((tag, data[body_start:body_end]))
        offset = padded_end
    if errors:
        return sorted(set(errors))
    if offset != len(data) or not chunks:
        return ["WebP chunk sequence is incomplete"]

    tags = [tag for tag, _ in chunks]
    extended = tags[0] == b"VP8X"
    if tags.count(b"VP8X") != (1 if extended else 0):
        errors.append("WebP extended header is misplaced or duplicated")
    image_tags = [tag for tag in tags if tag in {b"VP8 ", b"VP8L"}]
    if len(image_tags) != 1 or tags.count(b"ALPH") > 1:
        errors.append("WebP must contain exactly one static image frame")
    if tags.count(b"ALPH") and (
        not extended
        or b"VP8L" in tags
        or b"VP8 " not in tags
        or tags.index(b"ALPH") > tags.index(b"VP8 ")
    ):
        errors.append("WebP alpha chunk is misplaced or unsupported")

    canvas_width = canvas_height = 0
    has_alpha = False
    if extended:
        header = chunks[0][1]
        if len(header) != 10:
            errors.append("WebP extended header has an invalid length")
        else:
            flags = header[0]
            if flags & 0xEF or header[1:4] != b"\x00\x00\x00":
                errors.append("WebP metadata, animation, or reserved flags are not allowed")
            has_alpha = bool(flags & 0x10)
            canvas_width = int.from_bytes(header[4:7], "little") + 1
            canvas_height = int.from_bytes(header[7:10], "little") + 1

    frame_tag = image_tags[0] if image_tags else b""
    frame = next((body for tag, body in chunks if tag == frame_tag), b"")
    frame_width = frame_height = 0
    frame_alpha = False
    if frame_tag == b"VP8L":
        if len(frame) < 5 or frame[0] != 0x2F:
            errors.append("WebP lossless image header is malformed")
        else:
            bits = int.from_bytes(frame[1:5], "little")
            frame_width = (bits & 0x3FFF) + 1
            frame_height = ((bits >> 14) & 0x3FFF) + 1
            frame_alpha = bool(bits & (1 << 28))
            if bits >> 29:
                errors.append("WebP lossless image uses an unsupported version")
    elif frame_tag == b"VP8 ":
        if len(frame) < 10 or frame[3:6] != b"\x9d\x01\x2a":
            errors.append("WebP lossy image header is malformed")
        else:
            frame_width = int.from_bytes(frame[6:8], "little") & 0x3FFF
            frame_height = int.from_bytes(frame[8:10], "little") & 0x3FFF
            frame_alpha = b"ALPH" in tags

    if extended and canvas_width and canvas_height:
        if (canvas_width, canvas_height) != (frame_width, frame_height):
            errors.append("WebP canvas and image dimensions do not match")
        if has_alpha != frame_alpha:
            errors.append("WebP alpha metadata does not match the image")
    elif b"ALPH" in tags:
        errors.append("WebP alpha requires an extended header")

    width, height = (canvas_width, canvas_height) if extended else (frame_width, frame_height)
    if (
        width < 1
        or height < 1
        or width > MAX_WEBP_DIMENSION
        or height > MAX_WEBP_DIMENSION
        or width * height > MAX_WEBP_PIXELS
    ):
        errors.append("WebP dimensions exceed the supported limits")
    return sorted(set(errors))


def _validate_plain_text(path: str, data: bytes, kind: str) -> tuple[str | None, list[str]]:
    errors: list[str] = []
    if path in LATO_RELEASE_FILES:
        return None, [_file_error(path, detail) for detail in validate_institutional_asset_bytes(path, data)]
    if kind == "asset" and PurePosixPath(path).suffix.lower() == ".webp":
        return None, [_file_error(path, detail) for detail in validate_webp(data)]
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
        "  pull_request_review:",
        "    types: [submitted, edited, dismissed]",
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
        "--transition-gate",
        "git diff --check",
    )
    for fragment in required_fragments:
        if fragment not in text:
            errors.append(_file_error(WORKFLOW_PATH, "required CI contract missing"))
            break
    transition_gate_position = text.find("name: Verify checkpoint and publication transition gate")
    pull_request_whitespace_position = text.find("name: Check whitespace errors (pull request)")
    if transition_gate_position < 0 or "--review-gate" in text:
        errors.append(_file_error(WORKFLOW_PATH, "review-dependent transition gate is obsolete"))
    if (
        transition_gate_position >= 0
        and pull_request_whitespace_position >= 0
        and transition_gate_position < pull_request_whitespace_position
    ):
        errors.append(_file_error(WORKFLOW_PATH, "transition gate must run after independent candidate checks"))
    if "pull_request_target" in text:
        errors.append(_file_error(WORKFLOW_PATH, "unsafe pull_request_target event"))
    if "git diff --exit-code" in text:
        errors.append(_file_error(WORKFLOW_PATH, "checkpoint immutability must use the reviewed promotion gate"))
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


def _asset_record_headings(text: str) -> tuple[list[re.Match[str]], list[str]]:
    matches: list[re.Match[str]] = []
    errors: list[str] = []
    offset = 0
    fence: tuple[str, int] | None = None
    in_comment = False
    for line in text.splitlines(keepends=True):
        content = line.rstrip("\r\n")
        candidate = ASSET_RECORD_CANDIDATE_RE.fullmatch(content)
        heading = ASSET_RECORD_HEADING_RE.fullmatch(content)
        if candidate:
            if heading is None:
                errors.append("asset approval record heading is malformed")
            elif fence is not None or in_comment or "<!--" in content or "-->" in content:
                errors.append("asset approval record heading appears inside a comment or code fence")
            else:
                match = ASSET_RECORD_HEADING_RE.match(text, offset)
                if match is None:
                    errors.append("asset approval record heading is malformed")
                else:
                    matches.append(match)

        if fence is not None:
            close = re.match(r"^ {0,3}(\x60{3,}|~{3,})[ \t]*$", content)
            if close and close.group(1)[0] == fence[0] and len(close.group(1)) >= fence[1]:
                fence = None
        else:
            opening = re.match(r"^ {0,3}(\x60{3,}|~{3,})", content)
            if opening:
                fence = (opening.group(1)[0], len(opening.group(1)))

        for token in re.finditer(r"<!--|-->", content):
            if token.group() == "<!--":
                in_comment = True
            elif in_comment:
                in_comment = False
        offset += len(line)
    return matches, errors


def _parse_asset_record_sections(text: str) -> tuple[list[dict[str, str]], list[str]]:
    matches, errors = _asset_record_headings(text)
    records: list[dict[str, str]] = []
    seen_anchors: set[str] = set()
    for index, match in enumerate(matches):
        kind = match.group("kind")
        record_id = match.group("record_id")
        anchor = f"{kind}-{record_id}"
        if anchor in seen_anchors:
            errors.append("asset approval record has a duplicate anchor")
        seen_anchors.add(anchor)
        next_heading = re.search(r"(?m)^#{1,2}[ \t]+", text[match.end() :])
        end = match.end() + next_heading.start() if next_heading else len(text)
        section = text[match.end() : end]
        if "<!--" in section or "-->" in section:
            errors.append("asset approval record contains a comment")
            continue
        fenced = re.fullmatch(r"\s*```json[ \t]*\n(?P<body>.*?)\n```[ \t]*\s*", section, re.DOTALL)
        if fenced is None:
            errors.append("asset approval record must contain one exact JSON block")
            continue
        try:
            record = _parse_json(fenced.group("body"))
        except (json.JSONDecodeError, ValueError):
            errors.append("asset approval record JSON is invalid or ambiguous")
            continue
        if not isinstance(record, dict) or set(record) != ASSET_RECORD_KEYS:
            errors.append("asset approval record has unknown or missing fields")
            continue
        expected_type = "metadata_review" if kind == "asset-metadata-review" else "publication_authorization"
        valid_statuses = {"REVIEWED", "REVOKED"} if expected_type == "metadata_review" else {"APPROVED", "REVOKED"}
        version = record.get("schema_version")
        if isinstance(version, bool) or version != 1:
            errors.append("asset approval record schema version is unsupported")
            continue
        if record.get("record_type") != expected_type or record.get("record_id") != record_id:
            errors.append("asset approval record type or identifier is inconsistent")
            continue
        status = record.get("status")
        if not isinstance(status, str) or status not in valid_statuses:
            errors.append("asset approval record status is not an exact allowed value")
            continue
        path = record.get("asset_path")
        digest = record.get("asset_sha256")
        if not isinstance(path, str) or not _safe_path(path) or classify_path(path) != "asset":
            errors.append("asset approval record path is unsafe or unsupported")
            continue
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            errors.append("asset approval record hash is malformed")
            continue
        records.append(
            {
                "anchor": anchor,
                "record_type": expected_type,
                "record_id": record_id,
                "asset_path": path,
                "asset_sha256": digest,
                "status": status,
            }
        )
    return records, errors


def _parse_asset_records(files: Mapping[str, bytes]) -> tuple[list[dict[str, str]], list[str]]:
    records: list[dict[str, str]] = []
    errors: list[str] = []
    for path, data in files.items():
        if PurePosixPath(path).suffix.lower() != ".md":
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        found, parse_errors = _parse_asset_record_sections(text)
        errors.extend(parse_errors)
        if not found:
            continue
        if path != ASSET_RECORDS_PATH:
            errors.append("asset approval records must be stored in the canonical Decisions Ledger")
            continue
        records.extend(found)
    return records, sorted(set(errors))


def _validate_reference(
    field: str,
    value: object,
    expected_status: str,
    asset_path: str,
    asset_sha256: str,
    files: Mapping[str, bytes],
    all_records: list[dict[str, str]],
) -> list[str]:
    if not isinstance(value, dict) or set(value) != {"reference", "sha256"}:
        return [f"allowlist {field} reference is incomplete"]
    reference = value.get("reference")
    record_sha = value.get("sha256")
    match = AUTH_REFERENCE_RE.fullmatch(reference) if isinstance(reference, str) else None
    anchor = match.group("anchor") if match is not None else ""
    if match is None or not isinstance(record_sha, str) or not re.fullmatch(r"[a-f0-9]{64}", record_sha):
        return [f"allowlist {field} reference is malformed"]
    record_path = match.group("path")
    record = files.get(record_path)
    if record is None:
        return [f"allowlist {field} record is missing"]
    errors: list[str] = []
    if hashlib.sha256(record).hexdigest() != record_sha:
        errors.append(f"allowlist {field} record hash does not match")
    try:
        record_text = record.decode("utf-8")
    except UnicodeDecodeError:
        return errors + [f"allowlist {field} record is not UTF-8"]
    anchored = [item for item in all_records if item["anchor"] == anchor]
    if len(anchored) != 1:
        errors.append(f"allowlist {field} anchor is missing or invalid")
        return errors
    expected_type = "metadata_review" if field == "metadata review" else "publication_authorization"
    same_asset = [
        item
        for item in all_records
        if item["record_type"] == expected_type and item["asset_path"] == asset_path
    ]
    if len(same_asset) != 1:
        errors.append(f"allowlist {field} record is duplicated or contradictory")
        return sorted(set(errors))
    selected = same_asset[0]
    if selected["anchor"] != anchor:
        errors.append(f"allowlist {field} anchor does not identify the asset record")
    if selected["asset_sha256"] != asset_sha256:
        errors.append(f"allowlist {field} record does not bind the asset bytes")
    if selected["status"] != expected_status:
        errors.append(f"allowlist {field} record status is not exactly approved")
    return errors


def validate_allowlist(
    manifest_data: bytes | None,
    files: Mapping[str, bytes],
    public_paths: Iterable[str],
) -> list[str]:
    """Check manifest, record, and asset integrity; this does not authenticate human approval."""
    public_set = set(public_paths)
    all_records, record_errors = _parse_asset_records(files)
    if manifest_data is None:
        return sorted(
            set(record_errors + (["public assets require the versioned allowlist"] if public_set else []))
        )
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

    errors: list[str] = list(record_errors)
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
            _validate_reference(
                "metadata review", entry.get("metadata_review"), "REVIEWED", path, digest, files, all_records
            )
        )
        errors.extend(
            _validate_reference(
                "authorization", entry.get("authorization"), "APPROVED", path, digest, files, all_records
            )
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


def validate_readme_scope(texts: Mapping[str, str], files: Mapping[str, bytes]) -> list[str]:
    readme = texts.get("README.md")
    index_path = "docs/website/work-orders/README.md"
    order_index = texts.get(index_path)
    if readme is None or order_index is None or index_path not in files:
        return [_file_error("README.md", "historical scope or Work Order index is missing")]
    if not re.search(r"(?i)\b(?:hist[oó]rico|hist[oó]rica|registros? históricos?)\b", readme):
        return [_file_error("README.md", "historical scope is not identified")]
    if not re.search(r"(?i)\bwork orders?\b.{0,160}\b(?:versionad\w*|aplic[aá]vel\w*)", readme):
        return [_file_error("README.md", "generic versioned Work Order scope is missing")]
    readme_links = {
        _resolve_markdown_target("README.md", target)[0]
        for target in LINK_RE.findall(readme)
        if not _resolve_markdown_target("README.md", target)[1]
    }
    if index_path not in readme_links:
        return [_file_error("README.md", "generic Work Order index link is missing")]
    linked_orders: set[str] = set()
    for target in LINK_RE.findall(order_index):
        resolved, problem = _resolve_markdown_target(index_path, target)
        if not problem and resolved and WORK_ORDER_PATH_RE.fullmatch(resolved) and resolved in files:
            linked_orders.add(resolved)
    if not linked_orders:
        return [_file_error(index_path, "versioned Work Order index has no valid entry")]
    return []


def validate_governance_language(texts: Mapping[str, str]) -> list[str]:
    required_terms = {
        "AGENTS.md": ("Work Order", "Checkpoint Delta", "aprovação explícita", "allowlist", "autor da PR", "CI não atesta"),
        "README.md": ("histórico", "Work Order versionado", "Work Orders do produto digital"),
        "CONTRIBUTING.md": ("Checkpoint Delta", "auditoria independente", "aceite explícito", "head efetivo", "autor da PR"),
        "SECURITY.md": ("allowlist", "auditoria independente", "não autentica aprovação humana", "conteúdo privado"),
        "docs/website/README.md": ("Work Orders versionados", "registros históricos"),
        "docs/website/SECURITY.md": ("allowlist", "auditoria independente", "head efetivo", "não autentica o status"),
        "docs/website/PUBLICATION_POLICY.md": (
            "DECISIONS_LEDGER.md",
            "não autenticam a autorização humana",
            "CANDIDATE",
            "CI não exige duas aprovações",
        ),
    }
    stale_patterns = {
        "AGENTS.md": (
            r"repositório contém somente documentação",
            r"registrada em revisão github no head exato",
        ),
        "README.md": (
            r"work order executável atual\s*:",
            r"nenhum código de aplicação está autorizado neste work order",
        ),
        "CONTRIBUTING.md": (
            r"atualize source_inventory, migration_log e checkpoint quando fontes mudarem",
            r"aprovação explícita registrada em revisão github no head exato",
        ),
        "SECURITY.md": (r"revisões formais do proprietário e de revisor independente",),
        "docs/website/SECURITY.md": (r"antes de implementar, adaptar guard documental",),
        "docs/website/PUBLICATION_POLICY.md": (
            r"exige aprovação do usuário proprietário e de outro usuário independente",
            r"a ci consulta as revisões formais",
        ),
    }
    errors: list[str] = []
    for path, terms in required_terms.items():
        text = texts.get(path)
        if text is None or any(term.casefold() not in text.casefold() for term in terms):
            errors.append(_file_error(path, "governance text does not distinguish history, scope, and promotion gates"))
    for path, patterns in stale_patterns.items():
        text = texts.get(path, "")
        normalized = re.sub(r"\s+", " ", text).casefold()
        if any(re.search(pattern, normalized) for pattern in patterns):
            errors.append(_file_error(path, "obsolete or conflicting governance wording"))
    return sorted(set(errors))


def validate_squash_rollback_policy(text: str) -> list[str]:
    heading = re.search(r"(?mi)^##[ \t]+Rollback[ \t]*$", text)
    if heading is None:
        return ["checkpoint delta has no rollback section"]
    end_match = re.search(r"(?m)^##[ \t]+", text[heading.end() :])
    section = text[heading.end() : heading.end() + end_match.start()] if end_match else text[heading.end() :]
    normalized = re.sub(r"\s+", " ", section).casefold()
    required = ("squash merge", "merge_commit_sha", "novo pr", "head da branch")
    if any(term not in normalized for term in required):
        return ["rollback must identify the effective squash commit and use a new PR"]
    if "reverter o commit desta pr" in normalized:
        return ["rollback must not assume that the branch head is the squash commit"]
    return []


def institutional_asset_type(path: str) -> str | None:
    if path == INSTITUTIONAL_WORDMARK_PATH:
        return "image/svg+xml"
    if path in LATO_RELEASE_FILES:
        return "text/plain" if path == LATO_LICENSE_PATH else "font/woff2"
    if re.fullmatch(r"public/brand/[a-z0-9][a-z0-9-]{0,63}\.webp", path):
        return "image/webp"
    return None


def validate_institutional_asset_bytes(path: str, data: bytes) -> list[str]:
    asset_type = institutional_asset_type(path)
    if asset_type == "image/svg+xml":
        return validate_svg(data)
    if asset_type == "image/webp":
        return validate_webp(data)
    if path in LATO_RELEASE_FILES:
        # Only the exact bytes qualified by the isolated WOFF2 laboratory
        # may pass. This is not a generic font validator or decoder.
        if len(data) > 64_000 or hashlib.sha256(data).hexdigest() != LATO_RELEASE_FILES[path]:
            return ["bytes do not match the qualified Lato release"]
        return []
    return ["unsupported institutional asset path"]


def validate_institutional_manifest(
    data: bytes | None,
    public_paths: set[str],
    files: Mapping[str, bytes] | None = None,
) -> list[str]:
    """Validate institutional visuals separately from commercial assets."""
    assets = {
        path for path in public_paths if path.casefold().startswith(("public/brand/", "public/fonts/"))
    }
    errors: list[str] = []
    if any(path.casefold().startswith("public/fonts/") and path not in LATO_RELEASE_FILES for path in assets):
        errors.append("institutional font paths remain reserved and unavailable")
    present_lato = assets.intersection(LATO_RELEASE_FILES)
    if present_lato and present_lato != set(LATO_RELEASE_FILES):
        errors.append("Lato faces and the original license notice must be published together")
    if data is None:
        if assets:
            errors.append("institutional assets require the versioned institutional manifest")
        return errors
    if len(data) > MAX_TEXT_BYTES:
        return errors + [_file_error(INSTITUTIONAL_MANIFEST_PATH, "manifest exceeds size limit")]
    try:
        payload = _parse_json(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        return errors + [_file_error(INSTITUTIONAL_MANIFEST_PATH, "invalid institutional manifest")]
    if (
        not isinstance(payload, dict)
        or payload.keys() != {"schema_version", "entries"}
        or isinstance(payload.get("schema_version"), bool)
        or payload.get("schema_version") != 1
        or not isinstance(payload.get("entries"), list)
        or len(payload["entries"]) > 32
    ):
        return errors + [_file_error(INSTITUTIONAL_MANIFEST_PATH, "institutional manifest schema is invalid")]

    content_map = files or {}
    records, record_errors = _parse_asset_records(content_map)
    errors.extend(record_errors)
    fields = {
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
    entry_paths: set[str] = set()
    entry_hashes: set[str] = set()
    for entry in payload["entries"]:
        if not isinstance(entry, dict) or set(entry) != fields:
            errors.append("institutional manifest entry has unknown or missing fields")
            continue
        path = entry.get("path")
        if (
            not isinstance(path, str)
            or not _safe_path(path)
            or classify_path(path) != "asset"
            or institutional_asset_type(path) is None
        ):
            errors.append("institutional manifest path is unsafe or unsupported")
            continue
        if path in entry_paths:
            errors.append(_file_error(path, "duplicate institutional manifest path"))
        entry_paths.add(path)
        asset_type = institutional_asset_type(path)
        max_bytes = {"image/svg+xml": MAX_SVG_BYTES, "image/webp": MAX_WEBP_BYTES}.get(asset_type, 64_000)
        if entry.get("type") != asset_type:
            errors.append(_file_error(path, "unsupported institutional asset type"))
        size = entry.get("size_bytes")
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0 or size > max_bytes:
            errors.append(_file_error(path, "institutional asset size metadata is invalid"))
        digest = entry.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            errors.append(_file_error(path, "institutional asset SHA-256 metadata is invalid"))
            digest = ""
        if digest and digest in entry_hashes:
            errors.append(_file_error(path, "duplicate institutional asset hash"))
        if digest:
            entry_hashes.add(digest)
        asset = content_map.get(path)
        if asset is None:
            errors.append(_file_error(path, "institutional manifest entry is orphaned"))
        else:
            if isinstance(size, int) and not isinstance(size, bool) and size != len(asset):
                errors.append(_file_error(path, "institutional asset byte length does not match metadata"))
            actual_digest = hashlib.sha256(asset).hexdigest()
            if digest and digest != actual_digest:
                errors.append(_file_error(path, "institutional asset SHA-256 does not match metadata"))
            errors.extend(_file_error(path, detail) for detail in validate_institutional_asset_bytes(path, asset))
        for field in ("origin", "license", "purpose"):
            value = entry.get(field)
            if (
                not isinstance(value, str)
                or not value.strip()
                or len(value) > 512
                or value.strip().lower() in {"tbd", "pending", "unknown", "none", "n/a"}
                or any(unicodedata.category(char) in {"Cc", "Cf"} for char in value)
            ):
                errors.append(_file_error(path, f"institutional asset {field} metadata is incomplete"))
        errors.extend(
            _validate_reference("metadata review", entry.get("metadata_review"), "REVIEWED", path, digest, content_map, records)
        )
        errors.extend(
            _validate_reference("authorization", entry.get("authorization"), "APPROVED", path, digest, content_map, records)
        )

    for path in sorted(assets - entry_paths):
        errors.append(_file_error(path, "institutional asset is not manifested"))
    for path in sorted(entry_paths - assets):
        errors.append(_file_error(path, "institutional manifest entry is not present in the public tree"))
    return sorted(set(errors))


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
        errors.extend(validate_readme_scope(texts, contents))
        errors.extend(validate_governance_language(texts))

    if require_full:
        for path in REQUIRED:
            if path not in paths:
                errors.append(_file_error(path, "required publication source is missing"))
        if not any(WORK_ORDER_PATH_RE.fullmatch(path) for path in paths):
            errors.append("versioned Work Order source is missing")
        if not any(CHECKPOINT_DELTA_PATH_RE.fullmatch(path) for path in paths):
            errors.append("versioned Checkpoint Delta is missing")
        for path, text in texts.items():
            if CHECKPOINT_DELTA_PATH_RE.fullmatch(path):
                errors.extend(_file_error(path, detail) for detail in validate_squash_rollback_policy(text))
    manifest = contents.get(ALLOWLIST_PATH)
    public_paths = {path for path in paths if path.casefold().startswith("public/")}
    errors.extend(
        validate_institutional_manifest(
            contents.get(INSTITUTIONAL_MANIFEST_PATH), public_paths, contents
        )
    )
    commercial_asset_paths = {
        path for path in public_paths if not path.casefold().startswith(("public/brand/", "public/fonts/"))
    }
    if manifest is not None or commercial_asset_paths:
        errors.extend(validate_allowlist(manifest, contents, commercial_asset_paths))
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


def _protected_transition(paths: Iterable[str]) -> bool:
    return any(
        path in {"docs/website/CHECKPOINT.md", ALLOWLIST_PATH} or path.startswith("public/")
        for path in paths
    )


def _candidate_changed_paths(root: Path, base_sha: str, head_sha: str) -> set[str]:
    try:
        commits = _git(root, "rev-list", "--parents", "--reverse", "--topo-order", f"{base_sha}..{head_sha}")
    except RuntimeError as exc:
        raise RuntimeError("candidate commit ancestry could not be read") from exc
    changed_paths: set[str] = set()
    for raw_commit in commits.splitlines():
        fields = raw_commit.decode("ascii").split()
        if not fields:
            continue
        commit = fields[0]
        parent = fields[1] if len(fields) > 1 else base_sha
        try:
            raw_paths = _git(root, "diff", "--no-renames", "--name-only", "-z", parent, commit)
        except RuntimeError as exc:
            raise RuntimeError("candidate commit paths could not be read") from exc
        for raw_path in raw_paths.split(b"\x00"):
            if raw_path:
                changed_paths.add(_decode_git_path(raw_path))
    return changed_paths


def _checkpoint_delta_errors(
    delta_path: str,
    delta_data: bytes,
    old_checkpoint: bytes | None,
    new_checkpoint: bytes | None,
    head_files: Mapping[str, bytes],
) -> list[str]:
    try:
        text = delta_data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        return [_file_error(delta_path, "checkpoint delta is not UTF-8")]
    if "<!--" in text or "-->" in text:
        return [_file_error(delta_path, "checkpoint delta contains a hidden comment")]

    def exact_field(name: str) -> str | None:
        values = re.findall(rf"(?mi)^{re.escape(name)}[ \t]*:[ \t]*(.*?)[ \t]*$", text)
        return values[0] if len(values) == 1 else None

    status = exact_field("Promotion status")
    previous_hash = exact_field("Previous checkpoint SHA-256")
    candidate_hash = exact_field("Candidate checkpoint SHA-256")
    work_order = exact_field("Work Order")
    if status != "CANDIDATE":
        return [_file_error(delta_path, "checkpoint delta is not a structurally consistent candidate")]
    if old_checkpoint is None or new_checkpoint is None:
        return [_file_error(delta_path, "checkpoint delta cannot bind both checkpoint versions")]
    if previous_hash != hashlib.sha256(old_checkpoint).hexdigest():
        return [_file_error(delta_path, "previous checkpoint hash is missing, ambiguous, or mismatched")]
    if candidate_hash != hashlib.sha256(new_checkpoint).hexdigest():
        return [_file_error(delta_path, "candidate checkpoint hash is missing, ambiguous, or mismatched")]
    delta_match = re.fullmatch(
        rf"docs/website/CHECKPOINT_DELTA-(?P<id>{WORK_ORDER_ID_RE})\.md",
        delta_path,
    )
    order_match = WORK_ORDER_PATH_RE.fullmatch(work_order) if isinstance(work_order, str) else None
    if order_match is None or work_order not in head_files:
        return [_file_error(delta_path, "checkpoint delta does not reference a versioned Work Order")]
    if delta_match is None or delta_match.group("id") != order_match.group(0).rsplit("/", 1)[-1][:-3]:
        return [_file_error(delta_path, "checkpoint delta and Work Order identifiers do not match")]
    return []


def validate_pr_transition_context(
    pull_request: object,
    *,
    expected_base_sha: str,
    expected_head_sha: str,
) -> list[str]:
    """Check only current PR state and exact base/head, not audit or owner authorization."""
    errors: list[str] = []
    if not isinstance(pull_request, dict):
        return ["GitHub pull request state is missing or malformed"]
    user = pull_request.get("user")
    base = pull_request.get("base")
    head = pull_request.get("head")
    if not isinstance(user, dict) or not isinstance(user.get("login"), str) or not user.get("login"):
        errors.append("GitHub pull request author is missing")
    if pull_request.get("state") != "open" or pull_request.get("draft") is not False:
        errors.append("checkpoint or publication transition requires the current PR to be open and non-draft")
    if not isinstance(base, dict) or base.get("ref") != "main" or base.get("sha") != expected_base_sha:
        errors.append("GitHub pull request base does not match the checked base")
    if not isinstance(head, dict) or head.get("sha") != expected_head_sha:
        errors.append("GitHub pull request head does not match the checked commit")
    return sorted(set(errors))


def validate_checkpoint_transition(
    base_files: Mapping[str, bytes],
    head_files: Mapping[str, bytes],
    changed_paths: Iterable[str],
    *,
    expected_base_sha: str,
    expected_head_sha: str,
    pull_request: object = None,
) -> list[str]:
    """Validate structural transition consistency; human closure decisions remain external."""
    paths = set(changed_paths)
    errors: list[str] = []
    business_checkpoint = "docs/00-project/CHECKPOINT.md"
    digital_checkpoint = "docs/website/CHECKPOINT.md"
    if business_checkpoint in paths:
        errors.append(_file_error(business_checkpoint, "business checkpoint is immutable in digital promotion"))
    checkpoint_changed = base_files.get(digital_checkpoint) != head_files.get(digital_checkpoint)
    asset_changed = any(path == ALLOWLIST_PATH or path.startswith("public/") for path in paths)

    if checkpoint_changed:
        delta_paths = sorted(path for path in paths if CHECKPOINT_DELTA_PATH_RE.fullmatch(path))
        if len(delta_paths) != 1:
            errors.append("a checkpoint promotion requires exactly one changed versioned Checkpoint Delta")
        elif delta_paths[0] not in head_files:
            errors.append(_file_error(delta_paths[0], "checkpoint promotion delta is missing from the candidate tree"))
        else:
            errors.extend(
                _checkpoint_delta_errors(
                    delta_paths[0],
                    head_files[delta_paths[0]],
                    base_files.get(digital_checkpoint),
                    head_files.get(digital_checkpoint),
                    head_files,
                )
            )
    else:
        for path in paths:
            if not CHECKPOINT_DELTA_PATH_RE.fullmatch(path) or path not in head_files:
                continue
            try:
                delta_text = head_files[path].decode("utf-8")
            except UnicodeDecodeError:
                continue
            if re.search(
                r"(?mi)^Promotion status[ \t]*:[ \t]*(?:CANDIDATE|APPROVED_FOR_PROMOTION)[ \t]*$",
                delta_text,
            ):
                errors.append(_file_error(path, "checkpoint candidate cannot be claimed while the checkpoint is unchanged"))

    if digital_checkpoint in paths or checkpoint_changed or asset_changed:
        errors.extend(
            validate_pr_transition_context(
                pull_request,
                expected_base_sha=expected_base_sha,
                expected_head_sha=expected_head_sha,
            )
        )
    return sorted(set(errors))


def _github_api_json(url: str) -> object:
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "GOODZ-publication-guard"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        if response.status != 200:
            raise RuntimeError("GitHub API returned an unexpected status")
        body = response.read(1_000_001)
    if len(body) > 1_000_000:
        raise RuntimeError("GitHub API response exceeded the supported size")
    try:
        return _parse_json(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise RuntimeError("GitHub API response was malformed") from exc


def _fetch_pull_request(pr_number: int) -> object:
    api_root = f"https://api.github.com/repos/{GITHUB_REPOSITORY}/pulls/{pr_number}"
    return _github_api_json(api_root)


def scan_transition_gate(root: Path, commit_range: str, pr_number: int) -> list[str]:
    if commit_range.count("..") != 1 or "..." in commit_range:
        return ["transition-gate range must use BASE..HEAD"]
    base, head = commit_range.split("..", 1)
    if not re.fullmatch(r"[a-fA-F0-9]{40}", base) or not re.fullmatch(r"[a-fA-F0-9]{40}", head):
        return ["transition-gate range must use full commit SHAs"]
    if isinstance(pr_number, bool) or not isinstance(pr_number, int) or pr_number <= 0:
        return ["pull request number is invalid"]
    try:
        base_sha = _git(root, "rev-parse", "--verify", f"{base}^{{commit}}").decode("ascii").strip()
        head_sha = _git(root, "rev-parse", "--verify", f"{head}^{{commit}}").decode("ascii").strip()
        _git(root, "merge-base", "--is-ancestor", base_sha, head_sha)
        changed_paths = _candidate_changed_paths(root, base_sha, head_sha)
    except (RuntimeError, UnicodeDecodeError):
        return ["transition-gate commit range could not be resolved"]
    base_tree, base_errors = _read_commit_tree(root, base_sha)
    head_tree, head_errors = _read_commit_tree(root, head_sha)
    if base_errors or head_errors:
        return ["transition-gate candidate trees could not be read"]
    base_files = {path: item.data for path, item in base_tree.items()}
    head_files = {path: item.data for path, item in head_tree.items()}

    if not _protected_transition(changed_paths):
        return validate_checkpoint_transition(
            base_files,
            head_files,
            changed_paths,
            expected_base_sha=base_sha,
            expected_head_sha=head_sha,
        )
    try:
        pull_request = _fetch_pull_request(pr_number)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, RuntimeError, ValueError):
        return ["required GitHub pull request state could not be read; transition fails closed"]
    return validate_checkpoint_transition(
        base_files,
        head_files,
        changed_paths,
        expected_base_sha=base_sha,
        expected_head_sha=head_sha,
        pull_request=pull_request,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--commits",
        metavar="BASE..HEAD",
        help="scan every candidate commit tree in the range, including intermediate additions",
    )
    parser.add_argument(
        "--transition-gate",
        "--review-gate",
        dest="transition_gate",
        nargs=2,
        metavar=("BASE..HEAD", "PR_NUMBER"),
        help=(
            "verify checkpoint/publication transition consistency against the exact current PR state; "
            "--review-gate is a compatibility alias and does not authenticate human approval"
        ),
    )
    args = parser.parse_args(argv)
    if args.transition_gate:
        try:
            pr_number = int(args.transition_gate[1])
        except ValueError:
            errors = ["pull request number is invalid"]
        else:
            errors = scan_transition_gate(ROOT, args.transition_gate[0], pr_number)
        label = "GOODZ CHECKPOINT/PUBLICATION TRANSITION GATE"
    elif args.commits:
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
