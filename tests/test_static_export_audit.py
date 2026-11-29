from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import audit_static_export as audit


class StaticExportAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.original_export_root = audit.EXPORT_ROOT
        audit.EXPORT_ROOT = self.root

        (self.root / "_next").mkdir()
        (self.root / "_not-found").mkdir()
        self._write_html("index.html")
        self._write_html("404.html")
        self._write_html("_not-found.html")
        for name in (
            "index.txt",
            "_not-found.txt",
            "__next.__PAGE__.txt",
            "__next._full.txt",
            "__next._tree.txt",
        ):
            (self.root / name).write_text("synthetic static payload\n", encoding="utf-8")

    def tearDown(self) -> None:
        audit.EXPORT_ROOT = self.original_export_root
        self.temporary_directory.cleanup()

    def _write_html(self, name: str, body: str = "Technical fixture") -> None:
        html = (
            '<!doctype html><html lang="pt-BR"><head>'
            '<meta name="robots" content="noindex,nofollow">'
            "</head><body>"
            f"{body}"
            "</body></html>"
        )
        (self.root / name).write_text(html, encoding="utf-8")

    def test_accepts_static_export_and_protocol_strings_in_javascript(self) -> None:
        (self.root / "_next" / "runtime.js").write_text(
            'const example = "https://example.invalid"; new URL(e, "x:/");\n',
            encoding="utf-8",
        )

        errors, manifest = audit.inspect_export(self.root)

        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(manifest), 9)

    def test_rejects_absolute_local_path_constructed_as_fixture(self) -> None:
        synthetic_path = chr(67) + ":" + chr(92) + "Users" + chr(92) + "fixture"
        (self.root / "_next" / "runtime.js").write_text(
            f'const source = "{synthetic_path}";\n', encoding="utf-8"
        )

        errors, _ = audit.inspect_export(self.root)

        self.assertTrue(any("absolute local path" in error for error in errors))

    def test_rejects_remote_html_resource(self) -> None:
        self._write_html(
            "index.html",
            '<a href="https://example.invalid/">external fixture</a>',
        )

        errors, _ = audit.inspect_export(self.root)

        self.assertTrue(any("remote resource reference" in error for error in errors))

    def test_rejects_html_without_non_indexing_directives(self) -> None:
        (self.root / "404.html").write_text(
            '<!doctype html><html><head></head><body>fixture</body></html>',
            encoding="utf-8",
        )

        errors, _ = audit.inspect_export(self.root)

        self.assertTrue(any("noindex and nofollow" in error for error in errors))

    def test_rejects_unapproved_binary_output(self) -> None:
        (self.root / "unexpected.png").write_bytes(bytes((137, 80, 78, 71)))

        errors, _ = audit.inspect_export(self.root)

        self.assertTrue(any("unexpected or binary" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
