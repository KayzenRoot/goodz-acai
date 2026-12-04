from __future__ import annotations

import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import audit_static_export as audit


def synthetic_webp() -> bytes:
    image = b"\x2f" + (0).to_bytes(4, "little")
    chunk = b"VP8L" + len(image).to_bytes(4, "little") + image + b"\x00"
    body = b"WEBP" + chunk
    return b"RIFF" + len(body).to_bytes(4, "little") + body


class StaticExportAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.original_export_root = audit.EXPORT_ROOT
        self.original_link_check = audit._entry_is_link_or_reparse
        self.original_institutional_assets = audit.INSTITUTIONAL_ASSET_EXPORTS
        audit.INSTITUTIONAL_ASSET_EXPORTS = {}
        self.build_id = "a" * 40
        self.environment = patch.dict(os.environ, {"SOURCE_COMMIT": self.build_id})
        self.environment.start()
        audit.EXPORT_ROOT = self.root

        for directory in audit._expected_directories(self.build_id):
            (self.root / Path(*directory.split("/"))).mkdir(parents=True, exist_ok=True)

        self._write_html("index.html")
        self._write_html("404.html")
        self._write_html("_not-found.html")
        for name in (
            "index.txt",
            "_not-found.txt",
            "__next.__PAGE__.txt",
            "__next._full.txt",
            "__next._tree.txt",
            "_not-found/__next._full.txt",
            "_not-found/__next._tree.txt",
            "_not-found/__next._not-found/__PAGE__.txt",
        ):
            self._write_text(name, "synthetic static payload\n")

        for name in audit.STATIC_MANIFEST_FILES:
            self._write_text(f"_next/static/{self.build_id}/{name}", "export {};\n")
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            'const example = "https://example.invalid"; '
            'new URL(e, "x:/"); const runtimeKey = "NEXT_CACHE_REVALIDATE_TAG_TOKEN_HEADER";\n',
        )
        self._write_text("_next/static/chunks/fixture.css", ":root { --fixture: 1; }\n")

    def tearDown(self) -> None:
        audit.EXPORT_ROOT = self.original_export_root
        audit._entry_is_link_or_reparse = self.original_link_check
        audit.INSTITUTIONAL_ASSET_EXPORTS = self.original_institutional_assets
        self.environment.stop()
        self.temporary_directory.cleanup()

    def _write_text(self, name: str, content: str) -> Path:
        path = self.root / Path(*name.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def _write_binary(self, name: str, content: bytes) -> Path:
        path = self.root / Path(*name.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def _write_html(self, name: str, body: str = "Technical fixture") -> None:
        html = (
            '<!doctype html><html lang="pt-BR"><head>'
            "<title>Synthetic technical page</title>"
            '<meta name="robots" content="noindex,nofollow">'
            '<link rel="stylesheet" href="/_next/static/chunks/fixture.css">'
            "</head><body><script src=\"/_next/static/chunks/runtime-fixture.js\"></script>"
            f"{body}"
            "</body></html>"
        )
        self._write_text(name, html)

    def _errors(self) -> list[str]:
        errors, _ = audit.inspect_export(self.root)
        return errors

    def test_accepts_closed_export_and_legitimate_runtime_protocol_strings(self) -> None:
        errors, manifest = audit.inspect_export(self.root)

        self.assertEqual(errors, [])
        self.assertEqual(len(manifest), 16)

    def test_accepts_semantic_shell_and_unique_local_navigation_targets(self) -> None:
        self._write_html(
            "index.html",
            '<a href="#main-content">Skip</a>'
            '<header><nav aria-label="Institutional navigation"><ul><li>Home</li></ul></nav></header>'
            '<main id="main-content"><section id="launch" aria-labelledby="launch-title">'
            '<h2 id="launch-title"><span class="accent">Launch</span></h2>'
            '</section></main><footer></footer>',
        )

        self.assertEqual(self._errors(), [])

    def test_accepts_closed_accessible_mobile_navigation_disclosure(self) -> None:
        self._write_html(
            "index.html",
            '<button type="button" aria-label="Abrir navegação" '
            'aria-expanded="false" aria-controls="mobile-navigation">'
            '<span aria-hidden="true" class="site-menu-icon"></span></button>'
            '<nav id="mobile-navigation" aria-label="Navegação institucional" hidden>'
            '<a href="#inicio">Início</a></nav><section id="inicio"></section>',
        )

        self.assertEqual(self._errors(), [])

    def test_rejects_malformed_mobile_navigation_disclosure_controls(self) -> None:
        button_prefix = '<nav id="mobile-navigation" aria-label="Navegação institucional" hidden></nav>'
        malformed_buttons = (
            '<button type="submit" aria-label="Abrir navegação" aria-expanded="false" '
            'aria-controls="mobile-navigation"></button>',
            '<button type="button" aria-expanded="false" aria-controls="mobile-navigation"></button>',
            '<button type="button" aria-label="Abrir navegação" aria-expanded="maybe" '
            'aria-controls="mobile-navigation"></button>',
            '<button type="button" aria-label="Abrir navegação" aria-expanded="false" '
            'aria-controls="bad id"></button>',
            '<button type="button" aria-label="Abrir navegação" aria-expanded="false" '
            'aria-controls="mobile-navigation" onclick="openMenu()"></button>',
            '<button type="button" aria-label="Abrir navegação" aria-expanded="false" '
            'aria-controls="mobile-navigation"><span aria-hidden="false"></span></button>',
        )

        for button in malformed_buttons:
            with self.subTest(button=button):
                self._write_html("index.html", button + button_prefix)
                self.assertNotEqual(self._errors(), [])

    def test_rejects_unresolved_wrong_type_and_mismatched_disclosure_targets(self) -> None:
        invalid_controls = (
            '<button type="button" aria-label="Abrir navegação" aria-expanded="false" '
            'aria-controls="missing-navigation"></button>',
            '<button type="button" aria-label="Abrir navegação" aria-expanded="false" '
            'aria-controls="target"></button><section id="target" hidden></section>',
            '<button type="button" aria-label="Abrir navegação" aria-expanded="false" '
            'aria-controls="target"></button><nav id="target" '
            'aria-label="Navegação institucional"></nav>',
            '<button type="button" aria-label="Fechar navegação" aria-expanded="true" '
            'aria-controls="target"></button><nav id="target" '
            'aria-label="Navegação institucional" hidden></nav>',
        )

        for markup in invalid_controls:
            with self.subTest(markup=markup):
                self._write_html("index.html", markup)
                self.assertNotEqual(self._errors(), [])

    def test_allows_only_programmatic_focus_on_the_main_content_target(self) -> None:
        self._write_html(
            "index.html",
            '<a href="#main-content">Skip</a><main id="main-content" tabindex="-1">Main</main>',
        )
        self.assertEqual(self._errors(), [])

        for markup in (
            '<main id="main-content" tabindex="0">Main</main>',
            '<main id="other" tabindex="-1">Main</main>',
            '<nav tabindex="-1">Navigation</nav>',
        ):
            with self.subTest(markup=markup):
                self._write_html("index.html", markup)
                self.assertTrue(
                    any("unapproved focus target" in error for error in self._errors())
                )

    def test_rejects_missing_or_ambiguous_local_navigation_targets(self) -> None:
        self._write_html("index.html", '<a href="#missing">Skip</a>')
        self.assertTrue(any("unapproved URL destination" in error for error in self._errors()))

        self._write_html(
            "index.html",
            '<a href="#section">Skip</a><section id="section"></section><p id="section">Duplicate</p>',
        )
        self.assertTrue(
            any("ambiguous duplicate fragment targets" in error for error in self._errors())
        )

        self._write_html(
            "index.html",
            '<section aria-labelledby="missing-title"></section>',
        )
        self.assertTrue(
            any("unresolved accessible label reference" in error for error in self._errors())
        )

    def test_accepts_linux_flattened_not_found_payload(self) -> None:
        windows_payload = self.root / "_not-found" / "__next._not-found" / "__PAGE__.txt"
        content = windows_payload.read_text(encoding="utf-8")
        windows_payload.unlink()
        windows_payload.parent.rmdir()
        self._write_text("_not-found/__next._not-found.__PAGE__.txt", content)

        errors, manifest = audit.inspect_export(self.root)

        self.assertEqual(errors, [])
        self.assertEqual(len(manifest), 16)

    def test_rejects_mixed_windows_and_linux_route_layouts(self) -> None:
        self._write_text(
            "_not-found/__next._not-found.__PAGE__.txt",
            "synthetic static payload\n",
        )

        errors = self._errors()

        self.assertTrue(any("approved platform layout" in error for error in errors))

    def test_rejects_nested_text_file_outside_the_closed_tree_and_redacts_path(self) -> None:
        self._write_text("_not-found/unexpected/nested.txt", "synthetic payload\n")

        errors = self._errors()

        self.assertTrue(any("unexpected directory" in error for error in errors))
        self.assertTrue(any("unexpected file" in error for error in errors))
        self.assertNotIn("nested.txt", " ".join(errors))
        self.assertNotIn("_not-found", " ".join(errors))

    def test_rejects_type_and_path_mismatch_even_when_suffix_is_text(self) -> None:
        self._write_text("_next/static/chunks/unexpected.txt", "text is not allowed here\n")

        errors = self._errors()

        self.assertTrue(any("path/type mismatch" in error for error in errors))

    def test_rejects_unreferenced_chunk_with_a_valid_generated_name(self) -> None:
        self._write_text("_next/static/chunks/orphan-runtime.js", "export {};\n")

        self.assertTrue(any("unreferenced" in error for error in self._errors()))

    def test_rejects_unexpected_directory(self) -> None:
        (self.root / "_next" / "unexpected").mkdir()

        self.assertTrue(any("unexpected directory" in error for error in self._errors()))

    def test_rejects_build_id_that_differs_from_source_commit(self) -> None:
        with patch.dict(os.environ, {"SOURCE_COMMIT": "b" * 40}):
            errors = self._errors()

        self.assertTrue(any("does not match SOURCE_COMMIT" in error for error in errors))

    def test_rejects_missing_required_static_file(self) -> None:
        (self.root / "__next._full.txt").unlink()

        self.assertTrue(any("missing a required file" in error for error in self._errors()))

    def test_rejects_unapproved_binary_output(self) -> None:
        (self.root / "_next" / "static" / "chunks" / "unexpected.png").write_bytes(
            bytes((137, 80, 78, 71))
        )

        self.assertTrue(any("unexpected file" in error for error in self._errors()))

    def test_accepts_only_a_manifested_local_svg_wordmark(self) -> None:
        relative = "brand/goodz-wordmark.svg"
        content = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2 2"><path d="M0 0 L2 2"/></svg>'
        audit.INSTITUTIONAL_ASSET_EXPORTS = {
            relative: {"size_bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        }
        self._write_binary(relative, content)
        self._write_html(
            "index.html",
            '<main id="main-content"><img alt="GOODZ AÇAÍ" data-nimg="1" decoding="async" loading="eager" '
            'src="/brand/goodz-wordmark.svg" style="color:transparent" width="2" height="2"></main>',
        )
        self.assertEqual(self._errors(), [])
        self._write_binary(relative, content.replace(b"<path", b"<script").replace(b"d=", b"data="))
        self.assertTrue(any("structural validation" in error for error in self._errors()))

    def test_css_references_only_manifested_local_lato_sources(self) -> None:
        path = "fonts/LatoLatin-Regular.woff2"
        face = (
            '@font-face{font-family:Lato;src:url(/fonts/LatoLatin-Regular.woff2)format("woff2");'
            'font-weight:400;font-style:normal;font-display:swap}'
        )
        audit.INSTITUTIONAL_ASSET_EXPORTS = {path: {}}
        self.assertEqual(audit._audit_css_assets(face), ({path}, False))
        for css in (
            face + "div{background:url(https://example.invalid/source)}",
            face.replace("Regular", "Bold"),
            face.replace('format("woff2")', 'format("woff")'),
            face.replace("font-family:Lato", "font-family:url(/unexpected)"),
            '@import "/fonts/LatoLatin-Regular.woff2";' + face,
        ):
            with self.subTest(css=css):
                self.assertTrue(audit._audit_css_assets(css)[1])

    def test_accepts_only_a_manifested_local_webp_image(self) -> None:
        content = synthetic_webp()
        relative = "brand/synthetic.webp"
        audit.INSTITUTIONAL_ASSET_EXPORTS = {
            relative: {"size_bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        }
        self._write_binary(relative, content)
        self._write_html(
            "index.html",
            '<main id="main-content"><img alt="Arte conceitual" class="visual" '
            'data-nimg="1" decoding="async" height="1" loading="lazy" '
            'src="/brand/synthetic.webp" style="color:transparent" width="1"></main>',
        )
        page = self.root / "index.html"
        html = page.read_text(encoding="utf-8")
        page.write_text(
            html.replace(
                "<title>Synthetic technical page</title>",
                '<link rel="preload" as="image" href="/brand/synthetic.webp">'
                "<title>Synthetic technical page</title>",
            ),
            encoding="utf-8",
        )

        errors, manifest = audit.inspect_export(self.root)

        self.assertEqual(errors, [])
        self.assertIn(relative, {path for path, _, _ in manifest})

    def test_rejects_unmanifested_or_hash_mismatched_webp(self) -> None:
        relative = "brand/synthetic.webp"
        content = synthetic_webp()
        audit.INSTITUTIONAL_ASSET_EXPORTS = {
            relative: {"size_bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        }
        self._write_binary(relative, content + b"\x00")
        self.assertTrue(any("does not match its approved bytes" in error for error in self._errors()))

        audit.INSTITUTIONAL_ASSET_EXPORTS = {}
        self._write_binary("brand/unmanifested.webp", content)
        self.assertTrue(any("unexpected file" in error for error in self._errors()))

    def test_rejects_external_and_unnamed_image_destinations(self) -> None:
        content = synthetic_webp()
        relative = "brand/synthetic.webp"
        audit.INSTITUTIONAL_ASSET_EXPORTS = {
            relative: {"size_bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        }
        self._write_binary(relative, content)
        for markup in (
            '<img alt="External" class="visual" data-nimg="1" decoding="async" '
            'height="1" loading="lazy" src="https://example.invalid/image.webp" width="1">',
            '<img class="visual" data-nimg="1" decoding="async" height="1" loading="lazy" '
            'src="/brand/synthetic.webp" width="1">',
            '<img alt="Styled" class="visual" data-nimg="1" decoding="async" height="1" '
            'loading="lazy" src="/brand/synthetic.webp" style="background:url(https://example.invalid)" width="1">',
        ):
            with self.subTest(markup=markup):
                self._write_html("index.html", markup)
                self.assertTrue(self._errors())

    def test_rejects_symbolic_links(self) -> None:
        candidate = self.root / "_next" / "static" / "chunks" / "linked.js"
        target = self.root / "_next" / "static" / "chunks" / "runtime-fixture.js"
        try:
            candidate.symlink_to(target)
        except OSError:
            original = audit._entry_is_link_or_reparse
            with patch.object(
                audit,
                "_entry_is_link_or_reparse",
                side_effect=lambda entry, metadata: entry.name == "runtime-fixture.js"
                or original(entry, metadata),
            ):
                errors = self._errors()
        else:
            errors = self._errors()

        self.assertTrue(any("symbolic link" in error for error in errors))

    def test_rejects_invalid_utf8(self) -> None:
        (self.root / "index.txt").write_bytes(bytes((255,)))

        errors = self._errors()

        self.assertTrue(any("UTF-8" in error for error in errors))

    def test_rejects_remote_and_non_http_url_schemes(self) -> None:
        for destination in (
            "https://example.invalid/",
            "//example.invalid/",
            "javascript:alert(1)",
            "data:text/html,fixture",
            "mailto:" + "fixture" + "@" + "example" + "." + "invalid",
            "tel:+5500000000000",
            "file:///fixture",
        ):
            with self.subTest(destination=destination):
                self._write_html("index.html", f'<a href="{destination}">fixture</a>')
                errors = self._errors()
                self.assertTrue(any("unapproved URL destination" in error for error in errors))

    def test_rejects_remote_html_resource(self) -> None:
        self._write_html("index.html", '<a href="https://example.invalid/">external fixture</a>')

        self.assertTrue(
            any("unapproved URL destination" in error for error in self._errors())
        )

    def test_rejects_homepage_cta_destination(self) -> None:
        self._write_html("index.html", '<a href="/">Order now</a>')

        self.assertTrue(any("unapproved URL destination" in error for error in self._errors()))

    def test_rejects_resource_element_with_path_type_mismatch(self) -> None:
        page = self.root / "index.html"
        html = page.read_text(encoding="utf-8")
        html = html.replace(
            '/_next/static/chunks/fixture.css',
            '/_next/static/chunks/runtime-fixture.js',
        )
        page.write_text(html, encoding="utf-8")

        self.assertTrue(any("unapproved URL destination" in error for error in self._errors()))

    def test_rejects_srcset_and_inline_style(self) -> None:
        self._write_html("index.html", '<img srcset="/local.webp 1x" alt="fixture">')
        self.assertTrue(any("unapproved" in error for error in self._errors()))

        self._write_html("index.html", '<p style="background:url(data:image/png,fixture)">fixture</p>')
        self.assertTrue(any("unapproved attribute" in error for error in self._errors()))

    def test_rejects_meta_refresh_and_unapproved_interactive_elements(self) -> None:
        self._write_html(
            "index.html",
            '<meta http-equiv="refresh" content="0;url=https://example.invalid">',
        )
        self.assertTrue(any("unapproved attribute" in error for error in self._errors()))

        self._write_html("index.html", '<form action="/checkout"><button>Continue</button></form>')
        self.assertTrue(any("unapproved element" in error for error in self._errors()))

    def test_rejects_contradictory_or_duplicate_robots_metadata(self) -> None:
        self._write_html("index.html", '<meta name="robots" content="index,follow">')

        errors = self._errors()

        self.assertTrue(any("robots directives" in error for error in errors))

    def test_rejects_html_without_non_indexing_directives(self) -> None:
        page = self.root / "404.html"
        html = page.read_text(encoding="utf-8")
        page.write_text(
            html.replace('<meta name="robots" content="noindex,nofollow">', ""),
            encoding="utf-8",
        )

        self.assertTrue(any("robots directives" in error for error in self._errors()))

    def test_rejects_unapproved_css_resource_references(self) -> None:
        self._write_text(
            "_next/static/chunks/fixture.css",
            '@import url("https://example.invalid/style.css");\n',
        )

        self.assertTrue(any("CSS contains an unapproved" in error for error in self._errors()))

    def test_rejects_publication_guard_secret_patterns_without_printing_content(self) -> None:
        synthetic_credential = "API" + "_KEY" + "=" + '"' + ("X" * 24) + '"'
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f"const value = {synthetic_credential};\n",
        )

        errors = self._errors()

        self.assertTrue(any("credential pattern" in error for error in errors))
        self.assertNotIn("API_KEY", " ".join(errors))
        self.assertNotIn("X" * 24, " ".join(errors))

    def test_rejects_guard_specific_credential_prefix(self) -> None:
        synthetic_credential = "sk_" + "live_" + ("A" * 20)
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f'const configured = "{synthetic_credential}";\n',
        )

        self.assertTrue(any("credential pattern" in error for error in self._errors()))

    def test_rejects_test_only_catalog_sentinel_in_export(self) -> None:
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f"const marker = '{audit.TEST_ONLY_SENTINELS[0]}';\n",
        )

        errors = self._errors()

        self.assertTrue(any("test-only sentinel" in error for error in errors))
        self.assertNotIn(audit.TEST_ONLY_SENTINELS[0], " ".join(errors))

    def test_fixture_markers_are_loaded_from_the_shared_used_fixture_inventory(self) -> None:
        fixture_source = (audit.ROOT / "tests" / "domain-fixtures.ts").read_text(
            encoding="utf-8"
        )
        fixture_source += (audit.ROOT / "tests" / "catalog-launch.test.ts").read_text(
            encoding="utf-8"
        )
        self.assertIn("export-fixture-markers.json", fixture_source)
        for field in (
            "releaseId",
            "productId",
            "skuPrefix",
            "slug",
            "normalizedSlug",
            "productName",
            "description",
            "composition",
            "allergen",
            "channelHosts",
        ):
            self.assertIn(f"EXPORT_FIXTURE_MARKERS.{field}", fixture_source)
        self.assertGreaterEqual(len(audit.TEST_FIXTURE_MARKERS), 10)

    def test_rejects_each_shared_fixture_marker_class_in_export(self) -> None:
        for marker in audit.TEST_FIXTURE_MARKERS:
            with self.subTest(marker=marker):
                self._write_text(
                    "_next/static/chunks/runtime-fixture.js",
                    f"const leaked = {marker!r};\n",
                )
                errors = self._errors()
                joined_errors = " ".join(errors)
                self.assertTrue(any("fixture marker" in error for error in errors))
                self.assertNotIn(marker, joined_errors)

    def test_rejects_partial_fixture_markers_without_the_primary_sentinel(self) -> None:
        marker = audit.FIXTURE_MARKERS["firstSku"]
        self.assertNotIn(audit.FIXTURE_MARKERS["sentinel"], marker)
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f"const sku = '{marker}';\n",
        )

        errors = self._errors()

        self.assertTrue(any("fixture marker" in error for error in errors))
        self.assertNotIn(marker, " ".join(errors))

    def test_rejects_private_data_and_local_path_markers(self) -> None:
        synthetic_email = "fixture" + "@" + "example" + "." + "invalid"
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f'const contact = "{synthetic_email}";\n',
        )
        self.assertTrue(any("private-data pattern" in error for error in self._errors()))

        synthetic_cpf = "123" + "." + "456" + "." + "789" + "-" + "00"
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f'const identifier = "{synthetic_cpf}";\n',
        )
        self.assertTrue(any("private-data pattern" in error for error in self._errors()))

        synthetic_price = "R" + "$" + " " + "12" + "," + "00"
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f'const amount = "{synthetic_price}";\n',
        )
        self.assertTrue(any("private-data pattern" in error for error in self._errors()))

        synthetic_path = "D" + ":" + "\\" + "Projects" + "\\" + "fixture"
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f'const local = "{synthetic_path}";\n',
        )
        self.assertTrue(any("absolute local path" in error for error in self._errors()))

        windows_user_path = "C" + ":" + "\\" + "Users" + "\\" + "fixture"
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            f'const local = "{windows_user_path}";\n',
        )
        self.assertTrue(any("absolute local path" in error for error in self._errors()))

    def test_rejects_source_map_references(self) -> None:
        self._write_text(
            "_next/static/chunks/runtime-fixture.js",
            "//# sourceMappingURL=runtime-fixture.js.map\n",
        )

        self.assertTrue(any("source-map reference" in error for error in self._errors()))


if __name__ == "__main__":
    unittest.main()
