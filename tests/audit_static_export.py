#!/usr/bin/env python3
"""Validate the exact Next static-export tree and emit a SHA-256 manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
EXPORT_ROOT = ROOT / "out"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import validate_source_pack as publication_guard

GENERIC_POLICY_MARKER = "(?:TOKEN|SECRET|PASSWORD|PRIVATE_KEY|API_KEY)"
GUARD_ASSIGNMENT_PATTERNS = tuple(
    pattern
    for pattern in publication_guard.SECRET_PATTERNS
    if GENERIC_POLICY_MARKER in pattern.pattern
)
if len(GUARD_ASSIGNMENT_PATTERNS) != 1:
    raise RuntimeError("Publication Guard credential policy changed; review export audit")
GUARD_DISTINCTIVE_PATTERNS = tuple(
    pattern
    for pattern in publication_guard.SECRET_PATTERNS
    if pattern not in GUARD_ASSIGNMENT_PATTERNS
)

LOCAL_BUILD_ID = "web-imp-002-local"
FIXTURE_MARKERS_PATH = ROOT / "tests" / "export-fixture-markers.json"
INSTITUTIONAL_MANIFEST_PATH = ROOT / publication_guard.INSTITUTIONAL_MANIFEST_PATH
try:
    FIXTURE_MARKERS = json.loads(FIXTURE_MARKERS_PATH.read_text(encoding="utf-8"))
except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
    raise RuntimeError("test-only export marker inventory is unavailable") from error
REQUIRED_FIXTURE_MARKER_FIELDS = frozenset(
    {
        "sentinel",
        "fixturePrefix",
        "releaseId",
        "productId",
        "skuPrefix",
        "firstSku",
        "slug",
        "normalizedSlug",
        "productName",
        "description",
        "composition",
        "allergen",
        "channelHosts",
    }
)
if (
    not isinstance(FIXTURE_MARKERS, dict)
    or REQUIRED_FIXTURE_MARKER_FIELDS - FIXTURE_MARKERS.keys()
    or not isinstance(FIXTURE_MARKERS.get("channelHosts"), list)
    or len(FIXTURE_MARKERS["channelHosts"]) != 3
):
    raise RuntimeError("test-only export marker inventory is incomplete")


def _flatten_marker_values(value: object) -> tuple[str, ...]:
    if isinstance(value, str):
        return (value,) if len(value) >= 4 else ()
    if isinstance(value, list):
        return tuple(marker for item in value for marker in _flatten_marker_values(item))
    if isinstance(value, dict):
        return tuple(marker for item in value.values() for marker in _flatten_marker_values(item))
    raise RuntimeError("test-only export marker inventory has an unsupported value")


TEST_FIXTURE_MARKERS = tuple(sorted(set(_flatten_marker_values(FIXTURE_MARKERS))))
TEST_ONLY_SENTINELS = (FIXTURE_MARKERS["sentinel"],)
if len(TEST_FIXTURE_MARKERS) < 10:
    raise RuntimeError("test-only export marker inventory is unexpectedly small")


def _institutional_asset_exports() -> dict[str, dict[str, object]]:
    try:
        payload = json.loads(INSTITUTIONAL_MANIFEST_PATH.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RuntimeError("institutional asset manifest is unavailable") from error
    if not isinstance(payload, dict) or set(payload) != {"schema_version", "entries"} or payload.get("schema_version") != 1:
        raise RuntimeError("institutional asset manifest is invalid")
    entries = payload.get("entries")
    if not isinstance(entries, list):
        raise RuntimeError("institutional asset entries are invalid")
    result: dict[str, dict[str, object]] = {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise RuntimeError("institutional asset entry is invalid")
        source_path = entry["path"]
        if publication_guard.institutional_asset_type(source_path) is None:
            raise RuntimeError("institutional asset path is outside the approved namespace")
        export_path = source_path.removeprefix("public/")
        if export_path in result:
            raise RuntimeError("institutional asset path is duplicated")
        result[export_path] = entry
    return result


INSTITUTIONAL_ASSET_EXPORTS = _institutional_asset_exports()
CHUNK_NAME = re.compile(r"\A[a-z0-9][a-z0-9_-]{0,127}\.(?:js|css)\Z")
COMMIT_SHA = re.compile(r"\A[a-fA-F0-9]{40}\Z")
SOURCE_MAP_REFERENCE = re.compile(r"sourceMappingURL\s*=", re.IGNORECASE)
INLINE_JS_SECRET_ASSIGNMENT = re.compile(
    r"(?im)\b[A-Z0-9_]*(?:TOKEN|SECRET|PASSWORD|PRIVATE_KEY|API_KEY)[A-Z0-9_]*"
    r"\s*[:=]\s*(?:\"[^\"\\]{12,}\"|'[^'\\]{12,}'|`[^`\\]{12,}`)"
)
CSS_RESOURCE_SYNTAX = re.compile(r"@import\b|url\s*\(", re.IGNORECASE)
CSS_FONT_FACE = re.compile(r"@font-face\s*\{([^{}]*)\}", re.IGNORECASE)
CSS_WOFF2_SOURCE = re.compile(
    r"""url\(\s*(["']?)(/fonts/LatoLatin-(?:Regular|Bold|Black|BlackItalic)\.woff2)\1\s*\)"""
    r"""\s*format\(\s*(["']?)woff2\3\s*\)"""
)
CSS_LATO_STYLES = {
    "fonts/LatoLatin-Regular.woff2": ("400", "normal"),
    "fonts/LatoLatin-Bold.woff2": ("700", "normal"),
    "fonts/LatoLatin-Black.woff2": ("900", "normal"),
    "fonts/LatoLatin-BlackItalic.woff2": ("900", "italic"),
}
WINDOWS_LOCAL_PATH = re.compile(
    r"(?:^|[\"'=\s(,;])[A-Z]:[\\/](?=[^\\/\s\"'])", re.IGNORECASE
)
UNIX_LOCAL_PATH = re.compile(
    r"(?:^|[\"'=\s(,;])/(?:home|users|workspace)/", re.IGNORECASE
)
FILE_LOCAL_PATH = re.compile(
    r"\bfile:///(?:[A-Z]:[\\/]|(?:home|users|workspace)/)", re.IGNORECASE
)

ROOT_FILES = frozenset(
    {
        "index.html",
        "404.html",
        "_not-found.html",
        "index.txt",
        "_not-found.txt",
        "__next.__PAGE__.txt",
        "__next._full.txt",
        "__next._tree.txt",
    }
)
STATIC_MANIFEST_FILES = frozenset(
    {
        "_buildManifest.js",
        "_clientMiddlewareManifest.js",
        "_ssgManifest.js",
    }
)
ROUTE_FILES = frozenset(
    {
        "_not-found/__next._full.txt",
        "_not-found/__next._tree.txt",
    }
)
ROUTE_LAYOUTS = (
    (
        frozenset({"_not-found/__next._not-found/__PAGE__.txt"}),
        frozenset({"_not-found/__next._not-found"}),
    ),
    (
        frozenset({"_not-found/__next._not-found.__PAGE__.txt"}),
        frozenset(),
    ),
)
ROOT_DIRS = frozenset({"_next", "_not-found"})
STATIC_DIRS = frozenset({"_next/static", "_next/static/chunks"})
ALLOWED_HTML_TAGS = frozenset(
    {
        "html",
        "head",
        "body",
        "meta",
        "link",
        "script",
        "title",
        "div",
        "header",
        "nav",
        "main",
        "section",
        "footer",
        "button",
        "ul",
        "li",
        "p",
        "h1",
        "h2",
        "span",
        "a",
        "img",
        "article",
        "h3",
        "br",
    }
)
ALLOWED_HTML_ATTRIBUTES = {
    "html": frozenset({"lang"}),
    "head": frozenset(),
    "body": frozenset(),
    "meta": frozenset({"charset", "name", "content"}),
    "link": frozenset({"rel", "href", "as", "data-precedence", "fetchpriority"}),
    "script": frozenset({"async", "id", "nomodule", "src"}),
    "title": frozenset(),
    "div": frozenset({"hidden", "class"}),
    "header": frozenset({"class"}),
    "nav": frozenset({"aria-label", "class", "hidden", "id"}),
    "button": frozenset({"aria-controls", "aria-expanded", "aria-label", "class", "type"}),
    "main": frozenset({"class", "id", "tabindex"}),
    "section": frozenset({"class", "id", "aria-labelledby"}),
    "footer": frozenset({"class"}),
    "ul": frozenset({"class"}),
    "li": frozenset({"class"}),
    "p": frozenset({"class"}),
    "h1": frozenset({"class", "id"}),
    "h2": frozenset({"class", "id"}),
    "span": frozenset({"aria-hidden", "class"}),
    "a": frozenset({"class", "href"}),
    "img": frozenset(
        {"alt", "class", "data-nimg", "decoding", "height", "loading", "src", "style", "width"}
    ),
    "article": frozenset({"class"}),
    "h3": frozenset({"class", "id"}),
    "br": frozenset(),
}
URL_ATTRIBUTES = frozenset(
    {"href", "src", "srcset", "action", "formaction", "data", "poster", "xlink:href"}
)
CHUNK_URL_PREFIX = "_next/static/chunks/"
HTML_ID = re.compile(r"\A[A-Za-z_][A-Za-z0-9_:.-]{0,127}\Z")
HTML_FRAGMENT = re.compile(r"\A#[A-Za-z][A-Za-z0-9_-]{0,63}\Z")


def _expected_build_id() -> str | None:
    source_commit = os.environ.get("SOURCE_COMMIT")
    if source_commit is None:
        return LOCAL_BUILD_ID
    if not COMMIT_SHA.fullmatch(source_commit):
        return None
    return source_commit


def _fixed_files(
    build_id: str, route_files: frozenset[str] = ROUTE_LAYOUTS[0][0]
) -> frozenset[str]:
    files = set(ROOT_FILES | ROUTE_FILES | route_files)
    files.update(INSTITUTIONAL_ASSET_EXPORTS)
    files.update(
        f"_next/static/{build_id}/{name}" for name in STATIC_MANIFEST_FILES
    )
    return frozenset(files)


def _expected_directories(
    build_id: str, route_directories: frozenset[str] = ROUTE_LAYOUTS[0][1]
) -> frozenset[str]:
    directories = (
        ROOT_DIRS
        | STATIC_DIRS
        | {
            f"_next/{build_id}",
            f"_next/static/{build_id}",
        }
        | route_directories
    )
    directories = directories | {path.split("/", 1)[0] for path in INSTITUTIONAL_ASSET_EXPORTS}
    return frozenset(directories)


def _closed_layouts(build_id: str) -> tuple[tuple[frozenset[str], frozenset[str]], ...]:
    return tuple(
        (
            _fixed_files(build_id, route_files),
            _expected_directories(build_id, route_directories),
        )
        for route_files, route_directories in ROUTE_LAYOUTS
    )


def _entry_is_link_or_reparse(entry: os.DirEntry[str], metadata: os.stat_result) -> bool:
    if stat.S_ISLNK(metadata.st_mode):
        return True
    # Windows junctions and other reparse points must not be followed either.
    return bool(getattr(metadata, "st_file_attributes", 0) & 0x400)


def _walk_export(root: Path) -> tuple[dict[str, str], list[str]]:
    entries: dict[str, str] = {}
    errors: list[str] = []
    pending: list[tuple[Path, str]] = [(root, "")]

    while pending:
        directory, parent = pending.pop()
        try:
            with os.scandir(directory) as scan:
                children = list(scan)
        except OSError:
            errors.append("export tree contains an unreadable directory")
            continue

        for child in children:
            relative = f"{parent}/{child.name}" if parent else child.name
            try:
                metadata = child.stat(follow_symlinks=False)
            except OSError:
                errors.append("export tree contains an unreadable entry")
                continue

            if _entry_is_link_or_reparse(child, metadata):
                errors.append("export tree contains a symbolic link or reparse point")
                continue
            if stat.S_ISDIR(metadata.st_mode):
                entries[relative] = "directory"
                pending.append((Path(child.path), relative))
            elif stat.S_ISREG(metadata.st_mode):
                entries[relative] = "file"
            else:
                errors.append("export tree contains a non-regular filesystem entry")

    return entries, errors


class ExportHtmlAudit(HTMLParser):
    def __init__(self, exported_files: frozenset[str], page_name: str) -> None:
        super().__init__(convert_charrefs=True)
        self.exported_files = exported_files
        self.page_name = page_name
        self.errors: set[str] = set()
        self.robots: list[list[str]] = []
        self.has_canonical = False
        self.tags: set[str] = set()
        self.referenced_files: set[str] = set()
        self.ids: list[str] = []
        self.id_tags: dict[str, str] = {}
        self.hidden_ids: set[str] = set()
        self.local_fragments: list[str] = []
        self.label_references: list[str] = []
        self.control_references: list[tuple[str, bool]] = []
        self.referenced_assets: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        normalized_tag = tag.lower()
        self.tags.add(normalized_tag)
        allowed_attributes = ALLOWED_HTML_ATTRIBUTES.get(normalized_tag)
        if normalized_tag not in ALLOWED_HTML_TAGS:
            self.errors.add("HTML contains an unapproved element")
            allowed_attributes = frozenset()

        names = [name.lower() for name, _ in attrs]
        if len(names) != len(set(names)):
            self.errors.add("HTML contains ambiguous duplicate attributes")

        attributes = {name.lower(): value or "" for name, value in attrs}
        if any(name not in (allowed_attributes or ()) for name in names):
            self.errors.add("HTML contains an unapproved attribute")
        if "style" in attributes and not (
            normalized_tag == "img" and attributes["style"] == "color:transparent"
        ):
            self.errors.add("HTML contains an unapproved attribute")
        if "tabindex" in attributes and not (
            normalized_tag == "main"
            and attributes.get("id") == "main-content"
            and attributes["tabindex"] == "-1"
        ):
            self.errors.add("HTML contains an unapproved focus target")

        if "id" in attributes:
            element_id = attributes["id"]
            if not HTML_ID.fullmatch(element_id):
                self.errors.add("HTML contains an invalid fragment target")
            else:
                self.ids.append(element_id)
                self.id_tags[element_id] = normalized_tag
                if normalized_tag == "nav" and "hidden" in attributes:
                    self.hidden_ids.add(element_id)

        if normalized_tag == "nav" and "hidden" in attributes:
            if attributes["hidden"] not in {"", "hidden"}:
                self.errors.add("HTML contains an invalid hidden state")

        if normalized_tag == "span" and "aria-hidden" in attributes:
            if attributes["aria-hidden"] != "true":
                self.errors.add("HTML contains an invalid decorative accessibility state")

        if normalized_tag == "button":
            if attributes.get("type") != "button":
                self.errors.add("HTML contains an unapproved button type")
            if not attributes.get("aria-label", "").strip():
                self.errors.add("HTML contains an unnamed disclosure button")
            expanded = attributes.get("aria-expanded", "")
            if expanded not in {"true", "false"}:
                self.errors.add("HTML contains an invalid disclosure state")
            controlled_id = attributes.get("aria-controls", "")
            if not HTML_ID.fullmatch(controlled_id):
                self.errors.add("HTML contains an invalid accessible control reference")
            else:
                self.control_references.append((controlled_id, expanded == "true"))

        if normalized_tag == "img":
            if "alt" not in attributes or not re.fullmatch(r"[1-9][0-9]{0,4}", attributes.get("width", "")) or not re.fullmatch(
                r"[1-9][0-9]{0,4}", attributes.get("height", "")
            ):
                self.errors.add("HTML image is missing bounded alternative text or dimensions")
            if attributes.get("data-nimg") != "1" or attributes.get("decoding") not in {"async", "sync", "auto"}:
                self.errors.add("HTML image does not match the approved static image contract")
            if attributes.get("loading") not in {"lazy", "eager"}:
                self.errors.add("HTML image has an unapproved loading mode")

        if "aria-labelledby" in attributes:
            labels = attributes["aria-labelledby"].split()
            if not labels or any(not HTML_ID.fullmatch(label) for label in labels):
                self.errors.add("HTML contains an invalid accessible label reference")
            else:
                self.label_references.extend(labels)

        if normalized_tag == "meta" and attributes.get("name", "").lower() == "robots":
            directives = [
                directive.strip().lower()
                for directive in attributes.get("content", "").split(",")
                if directive.strip()
            ]
            self.robots.append(directives)

        if normalized_tag == "link" and "canonical" in attributes.get("rel", "").lower().split():
            self.has_canonical = True

        if normalized_tag == "a" and "href" not in attributes:
            self.errors.add("HTML contains an unapproved destination")
        if normalized_tag == "link" and not attributes.get("href"):
            self.errors.add("HTML contains an unapproved destination")

        for name in names:
            if name in URL_ATTRIBUTES:
                value = attributes.get(name, "")
                if not self._allowed_destination(normalized_tag, name, value, attributes):
                    self.errors.add("HTML contains an unapproved URL destination")

    def _allowed_destination(
        self, tag: str, attribute: str, value: str, attributes: dict[str, str]
    ) -> bool:
        if not value or value != value.strip() or any(ord(char) < 0x20 for char in value):
            return False
        if "\\" in value or "%" in value:
            return False
        try:
            parsed = urlsplit(value)
        except ValueError:
            return False
        if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
            if tag == "a" and attribute == "href" and HTML_FRAGMENT.fullmatch(value):
                self.local_fragments.append(value[1:])
                return True
            return False
        if tag == "a" and attribute == "href":
            if value == "/" and self.page_name in {"404.html", "_not-found.html"}:
                return True
            return False
        if tag == "img" and attribute == "src":
            if not value.startswith("/") or value.startswith("//"):
                return False
            path = parsed.path[1:]
            if path not in self.exported_files or path not in INSTITUTIONAL_ASSET_EXPORTS or not path.startswith("brand/"):
                return False
            self.referenced_assets.add(path)
            return True
        if tag not in {"link", "script"} or attribute not in {"href", "src"}:
            return False
        if not value.startswith("/") or value.startswith("//"):
            return False
        path = parsed.path[1:]
        if path not in self.exported_files:
            return False
        if tag == "script" and not path.endswith(".js"):
            return False
        if tag == "link":
            relation = set(attributes.get("rel", "").lower().split())
            if path.endswith(".css"):
                if relation != {"stylesheet"} or attributes.get("as"):
                    return False
            elif path.endswith(".js"):
                if not (
                    (relation == {"preload"} and attributes.get("as", "").lower() == "script")
                    or (relation == {"modulepreload"} and not attributes.get("as"))
                ):
                    return False
            elif path in INSTITUTIONAL_ASSET_EXPORTS and path.startswith("brand/") and relation == {"preload"}:
                if attributes.get("as", "").lower() != "image":
                    return False
                return True
            else:
                return False
        elif not path.endswith(".js"):
            return False
        if not (path.startswith(CHUNK_URL_PREFIX) or path.startswith("_next/static/")):
            return False
        self.referenced_files.add(path)
        return True


def _contains_absolute_local_path(text: str) -> bool:
    if any(marker in text for marker in publication_guard.LOCAL_PATH_MARKERS):
        return True
    return any(
        pattern.search(text)
        for pattern in (WINDOWS_LOCAL_PATH, UNIX_LOCAL_PATH, FILE_LOCAL_PATH)
    )


def _contains_secret(text: str, suffix: str) -> bool:
    # Reuse the Publication Guard's distinctive credential families. Its broad
    # assignment heuristic also matches symbolic identifiers in Next's
    # generated runtime, so JavaScript is checked for quoted secret literals.
    if any(pattern.search(text) for pattern in GUARD_DISTINCTIVE_PATTERNS):
        return True
    if suffix == ".js":
        return bool(INLINE_JS_SECRET_ASSIGNMENT.search(text))
    return bool(GUARD_ASSIGNMENT_PATTERNS[0].search(text))


def _is_expected_chunk(path: str) -> bool:
    if not path.startswith(CHUNK_URL_PREFIX):
        return False
    return bool(CHUNK_NAME.fullmatch(path[len(CHUNK_URL_PREFIX) :]))


def _allowed_files(build_id: str, observed_files: set[str]) -> set[str]:
    fixed = set().union(
        *(
            set(_fixed_files(build_id, route_files))
            for route_files, _ in ROUTE_LAYOUTS
        )
    )
    chunks = {path for path in observed_files if _is_expected_chunk(path)}
    return fixed | chunks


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


def _audit_css_assets(text: str) -> tuple[set[str], bool]:
    assets: set[str] = set()
    invalid = False

    def remove_font_resource(match: re.Match[str]) -> str:
        nonlocal invalid
        declarations = [value.partition(":") for value in match[1].split(";") if value.strip()]
        descriptors = {name.strip(): value.strip() for name, _, value in declarations}
        source = CSS_WOFF2_SOURCE.fullmatch(descriptors.get("src", ""))
        if source is None:
            return match[0]
        path = source[2].removeprefix("/")
        weight, style = CSS_LATO_STYLES[path]
        if (
            path not in INSTITUTIONAL_ASSET_EXPORTS
            or path in assets
            or len(declarations) != 5
            or descriptors != {
                "font-family": "Lato",
                "src": source[0],
                "font-weight": weight,
                "font-style": style,
                "font-display": "swap",
            }
        ):
            invalid = True
        assets.add(path)
        return ""

    remainder = CSS_FONT_FACE.sub(remove_font_resource, text)
    return assets, invalid or bool(CSS_RESOURCE_SYNTAX.search(remainder))


def inspect_export(root: Path) -> tuple[list[str], list[tuple[str, int, str]]]:
    errors: list[str] = []
    manifest: list[tuple[str, int, str]] = []
    expected_root = EXPORT_ROOT.resolve(strict=False)

    if (
        root.is_symlink()
        or (hasattr(root, "is_junction") and root.is_junction())
        or root.resolve(strict=False) != expected_root
        or not root.is_dir()
    ):
        return ["export root must be the repository out directory"], manifest

    build_id = _expected_build_id()
    if build_id is None:
        return ["SOURCE_COMMIT must be a full Git commit SHA"], manifest

    entries, walk_errors = _walk_export(root)
    errors.extend(walk_errors)
    actual_files = {path for path, kind in entries.items() if kind == "file"}
    actual_directories = {path for path, kind in entries.items() if kind == "directory"}

    for prefix in ("_next", "_next/static"):
        actual_ids = {
            path[len(prefix) + 1 :]
            for path in actual_directories
            if path.startswith(f"{prefix}/") and "/" not in path[len(prefix) + 1 :]
            and COMMIT_SHA.fullmatch(path[len(prefix) + 1 :])
        }
        if actual_ids and actual_ids != {build_id}:
            errors.append("export build identifier does not match SOURCE_COMMIT")

    layouts = _closed_layouts(build_id)
    layout_files = [set(files) for files, _ in layouts]
    layout_directories = [set(directories) for _, directories in layouts]
    allowed_directories = set().union(*layout_directories)
    required_directories = set.intersection(*layout_directories)
    if actual_directories - allowed_directories:
        errors.append("export tree contains an unexpected directory")
    if required_directories - actual_directories:
        errors.append("export tree is missing a required directory")

    allowed_files = _allowed_files(build_id, actual_files)
    if actual_files - allowed_files:
        errors.append("export tree contains an unexpected file or path/type mismatch")
    required_files = set.intersection(*layout_files)
    if required_files - actual_files:
        errors.append("export tree is missing a required file")

    chunk_files = {path for path in actual_files if _is_expected_chunk(path)}
    fixed_actual_files = actual_files - chunk_files
    if not any(
        fixed_actual_files == set(files) and actual_directories == set(directories)
        for files, directories in layouts
    ):
        errors.append("export tree does not match an approved platform layout")

    if not any(path.endswith(".js") for path in chunk_files) or not any(
        path.endswith(".css") for path in chunk_files
    ):
        errors.append("export is missing required JavaScript or CSS chunks")

    if errors:
        # Tree-shape failures make file content untrusted; do not read or manifest it.
        return sorted(set(errors)), manifest

    exported_files = frozenset(actual_files)
    referenced_chunks: set[str] = set()
    referenced_assets: set[str] = set()
    for relative in sorted(actual_files):
        path = root / PurePosixPath(relative)
        try:
            content = path.read_bytes()
        except OSError:
            errors.append("export files must be readable")
            continue

        if relative in INSTITUTIONAL_ASSET_EXPORTS:
            entry = INSTITUTIONAL_ASSET_EXPORTS[relative]
            if len(content) != entry.get("size_bytes") or hashlib.sha256(content).hexdigest() != entry.get("sha256"):
                errors.append("exported institutional asset does not match its approved bytes")
            errors.extend(
                f"exported institutional asset failed structural validation: {detail}"
                for detail in publication_guard.validate_institutional_asset_bytes("public/" + relative, content)
            )
            manifest.append((relative, len(content), hashlib.sha256(content).hexdigest()))
            continue

        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            errors.append("export files must be readable UTF-8 text")
            continue

        suffix = PurePosixPath(relative).suffix.lower()
        if _contains_absolute_local_path(text):
            errors.append("export content contains an absolute local path")
        if _contains_secret(text, suffix):
            errors.append("export content matches a credential pattern")
        if any(pattern.search(text) for pattern in publication_guard.PRIVATE_DATA_PATTERNS):
            errors.append("export content matches a private-data pattern")
        if any(marker in text for marker in TEST_FIXTURE_MARKERS):
            errors.append("export content contains a test-only sentinel or fixture marker")
        if SOURCE_MAP_REFERENCE.search(text):
            errors.append("export content contains a source-map reference")

        if suffix == ".html":
            html_audit = ExportHtmlAudit(exported_files, PurePosixPath(relative).name)
            try:
                html_audit.feed(text)
                html_audit.close()
            except (AssertionError, ValueError):
                errors.append("HTML could not be parsed safely")
            errors.extend(html_audit.errors)
            if len(html_audit.ids) != len(set(html_audit.ids)):
                errors.append("HTML contains ambiguous duplicate fragment targets")
            if any(target not in html_audit.ids for target in html_audit.local_fragments):
                errors.append("HTML contains an unapproved URL destination")
            if any(target not in html_audit.ids for target in html_audit.label_references):
                errors.append("HTML contains an unresolved accessible label reference")
            controlled_ids = [target for target, _ in html_audit.control_references]
            if len(controlled_ids) != len(set(controlled_ids)):
                errors.append("HTML contains ambiguous accessible control references")
            for target, expanded in html_audit.control_references:
                if target not in html_audit.ids:
                    errors.append("HTML contains an unresolved accessible control reference")
                elif html_audit.id_tags.get(target) != "nav":
                    errors.append("HTML accessible controls must reference navigation")
                elif expanded == (target in html_audit.hidden_ids):
                    errors.append("HTML disclosure state does not match its controlled navigation")
            if not {"html", "head", "body", "title"}.issubset(html_audit.tags):
                errors.append("HTML is missing required document structure")
            referenced_chunks.update(
                path for path in html_audit.referenced_files if _is_expected_chunk(path)
            )
            referenced_assets.update(html_audit.referenced_assets)
            directives = [value for group in html_audit.robots for value in group]
            if (
                not html_audit.robots
                or any(value not in {"noindex", "nofollow"} for value in directives)
                or set(directives) != {"noindex", "nofollow"}
            ):
                errors.append("HTML robots directives are missing or contradictory")
            if html_audit.has_canonical:
                errors.append("HTML canonical metadata is not allowed")
        elif suffix == ".css":
            css_assets, invalid = _audit_css_assets(text)
            referenced_assets.update(css_assets)
            if invalid:
                errors.append("CSS contains an unapproved resource reference")

        manifest.append((relative, len(content), hashlib.sha256(content).hexdigest()))

    if referenced_chunks != chunk_files:
        errors.append("export contains unreferenced or missing static chunks")
    license_notice = publication_guard.LATO_LICENSE_PATH.removeprefix("public/")
    if referenced_assets != set(INSTITUTIONAL_ASSET_EXPORTS) - {license_notice}:
        errors.append("export contains unreferenced or missing institutional assets")

    return sorted(set(errors)), manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", default="out")
    evidence = parser.add_mutually_exclusive_group()
    evidence.add_argument("--manifest", type=Path)
    evidence.add_argument("--verify-manifest", type=Path, help="compare audited bytes with an existing release manifest")
    args = parser.parse_args()

    root = Path(args.directory)
    if not root.is_absolute():
        root = ROOT / root

    if args.manifest is not None and not _read_manifest_target(args.manifest):
        parser.error("manifest output must be a regular file outside the repository")
    if args.verify_manifest is not None and (
        not _read_manifest_target(args.verify_manifest) or not args.verify_manifest.is_file()
    ):
        parser.error("expected manifest must be an existing regular file outside the repository")

    errors, manifest = inspect_export(root)
    if errors:
        for error in errors:
            print(f"STATIC_EXPORT_AUDIT: FAIL {error}", file=sys.stderr)
        return 1

    lines = ["path\tbytes\tsha256"]
    lines.extend(f"{path}\t{size}\t{digest}" for path, size, digest in manifest)
    manifest_text = "\n".join(lines) + "\n"

    if args.verify_manifest is not None:
        expected = manifest_text.encode("utf-8")
        try:
            with args.verify_manifest.open("rb") as manifest_file:
                matches = manifest_file.read(len(expected) + 1) == expected
        except OSError:
            matches = False
        if not matches:
            print("STATIC_EXPORT_AUDIT: FAIL release manifest does not match audited bytes", file=sys.stderr)
            return 1
        print(f"STATIC_EXPORT_AUDIT: verified manifest sha256={hashlib.sha256(expected).hexdigest()}")
    elif args.manifest is None:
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
        "tree=closed noindex=nofollow destinations=local"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
