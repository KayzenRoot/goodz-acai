#!/usr/bin/env python3
"""Validate the public GOODZ documentation pack without external dependencies."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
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
]
BLOCKED_SUFFIXES = {
    ".xlsx", ".xlsm", ".xls", ".docx", ".doc", ".pdf", ".zip",
    ".png", ".jpg", ".jpeg", ".webp", ".sqlite", ".sqlite3", ".db",
    ".pem", ".key", ".p12", ".pfx",
}
SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"sk_live_[A-Za-z0-9]{16,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HASH_RE = re.compile(r"\b[a-fA-F0-9]{64}\b")
# Construct local-path markers from fragments so the guard does not flag its own source.
LOCAL_PATH_MARKERS = (
    "sandbox:" + "/" + "mnt" + "/" + "data",
    "/" + "mnt" + "/" + "data" + "/",
)


def main() -> int:
    errors: list[str] = []

    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            errors.append(f"missing required file: {rel}")

    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        rel = path.relative_to(ROOT)
        if path.suffix.lower() in BLOCKED_SUFFIXES:
            errors.append(f"blocked public binary/source extension: {rel}")
        if path.name == ".env" or path.name.startswith(".env."):
            if path.name != ".env.example":
                errors.append(f"environment file must not be committed: {rel}")

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"non-UTF-8 file in documentation-only repository: {rel}")
            continue

        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"possible secret pattern in {rel}")

        if any(marker in text for marker in LOCAL_PATH_MARKERS):
            errors.append(f"local sandbox path found in {rel}")

        if path.suffix.lower() == ".md":
            for target in LINK_RE.findall(text):
                target = target.strip()
                if not target or target.startswith(("https://", "http://", "mailto:", "#")):
                    continue
                target_path = target.split("#", 1)[0].split("?", 1)[0]
                if not target_path:
                    continue
                resolved = (path.parent / target_path).resolve()
                try:
                    resolved.relative_to(ROOT.resolve())
                except ValueError:
                    errors.append(f"link escapes repository in {rel}: {target}")
                    continue
                if not resolved.exists():
                    errors.append(f"broken local link in {rel}: {target}")

    inventory = ROOT / "docs/10-audit/SOURCE_INVENTORY.md"
    if inventory.exists():
        hashes = HASH_RE.findall(inventory.read_text(encoding="utf-8"))
        if len(hashes) < 10:
            errors.append("source inventory contains fewer than 10 SHA-256 values")

    readme = ROOT / "README.md"
    if readme.exists() and "Fora do escopo desta etapa" not in readme.read_text(encoding="utf-8"):
        errors.append("README must explicitly keep website/application out of current scope")

    if errors:
        print("GOODZ SOURCE PACK: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1

    count = sum(1 for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts)
    print(f"GOODZ SOURCE PACK: PASS ({count} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
