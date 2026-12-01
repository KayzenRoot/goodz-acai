import hashlib
import io
import stat
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request

import ots_ci_preflight as harness


def _write_zip(path: Path, members, *, compression=zipfile.ZIP_STORED) -> None:
    with zipfile.ZipFile(path, "w", compression=compression) as archive:
        for name, value in members:
            if isinstance(value, zipfile.ZipInfo):
                archive.writestr(value, "link-target")
            else:
                archive.writestr(name, value)


def _minimal_sfnt(glyph_count=3) -> bytes:
    directory = struct.pack(">4sIII", b"maxp", 0, 28, 6)
    maxp = struct.pack(">IH", 0x00010000, glyph_count)
    return struct.pack(">4sHHHH", b"\x00\x01\x00\x00", 1, 16, 0, 0) + directory + maxp


class OtsPreflightUnitTests(unittest.TestCase):
    """Pure tests only: no network, downloads, or OTS execution."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ots-ci-unit-")
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_artifact_hash_and_size_are_checked(self):
        path = self.root / "artifact"
        payload = b"known synthetic bytes"
        path.write_bytes(payload)
        self.assertEqual(
            harness.verify_artifact(path, len(payload), hashlib.sha256(payload).hexdigest()),
            (len(payload), hashlib.sha256(payload).hexdigest()),
        )

    def test_bad_archive_digest_never_reaches_executor(self):
        path = self.root / "archive"
        path.write_bytes(b"synthetic archive mismatch")
        executor = unittest.mock.Mock()
        with self.assertRaises(harness.IntegrityError):
            harness.execute_only_after_verification(path, path.stat().st_size, "0" * 64, executor)
        executor.assert_not_called()

    def test_bad_executable_digest_never_reaches_executor(self):
        path = self.root / "executable"
        path.write_bytes(b"synthetic executable mismatch")
        executor = unittest.mock.Mock()
        with self.assertRaises(harness.IntegrityError):
            harness.execute_only_after_verification(path, path.stat().st_size, "f" * 64, executor)
        executor.assert_not_called()

    def test_verified_artifact_calls_executor_once(self):
        path = self.root / "valid"
        path.write_bytes(b"synthetic")
        executor = unittest.mock.Mock(return_value="verified")
        actual_hash = hashlib.sha256(b"synthetic").hexdigest()
        self.assertEqual(
            harness.execute_only_after_verification(path, 9, actual_hash, executor),
            "verified",
        )
        executor.assert_called_once_with(path)

    def test_redirect_requires_https(self):
        redirect = harness.HTTPSOnlyRedirect()
        request = Request("https://github.com/release")
        with self.assertRaises(harness.IntegrityError):
            redirect.redirect_request(
                request, io.BytesIO(), 302, "Found", {}, "http://files.pythonhosted.org/file"
            )

    def test_redirect_requires_allowlisted_host(self):
        redirect = harness.HTTPSOnlyRedirect()
        request = Request("https://github.com/release")
        with self.assertRaises(harness.IntegrityError):
            redirect.redirect_request(
                request, io.BytesIO(), 302, "Found", {}, "https://downloads.example.test/file"
            )

    def test_allowlisted_https_redirect_is_accepted(self):
        redirect = harness.HTTPSOnlyRedirect()
        request = Request("https://github.com/release")
        result = redirect.redirect_request(
            request,
            io.BytesIO(),
            302,
            "Found",
            {},
            "https://release-assets.githubusercontent.com/file",
        )
        self.assertEqual(result.full_url, "https://release-assets.githubusercontent.com/file")

    def test_archive_exact_inventory_is_accepted(self):
        path = self.root / "archive.zip"
        _write_zip(path, [("bin/tool", b"abc")])
        result = harness.validate_zip_layout(
            path,
            {"bin/tool": (3, "file")},
            maximum_uncompressed_bytes=8,
        )
        self.assertEqual(set(result), {"bin/tool"})

    def test_archive_traversal_path_is_rejected(self):
        path = self.root / "traversal.zip"
        _write_zip(path, [("../escape", b"x")])
        with self.assertRaises(harness.IntegrityError):
            harness.validate_zip_layout(path, {"../escape": (1, "file")}, maximum_uncompressed_bytes=8)

    def test_archive_absolute_and_drive_paths_are_rejected(self):
        for name in ("/absolute", "C:/drive", "safe/../escape", "safe//collision"):
            with self.subTest(name=name):
                path = self.root / ("unsafe-" + str(len(name)) + ".zip")
                _write_zip(path, [(name, b"x")])
                with self.assertRaises(harness.IntegrityError):
                    harness.validate_zip_layout(path, {name: (1, "file")}, maximum_uncompressed_bytes=8)

    def test_archive_duplicate_names_are_rejected(self):
        path = self.root / "duplicate.zip"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("bin/tool", b"a")
            archive.writestr("bin/tool", b"b")
        with self.assertRaises(harness.IntegrityError):
            harness.validate_zip_layout(path, {"bin/tool": (1, "file")}, maximum_uncompressed_bytes=8)

    def test_archive_casefold_collision_is_rejected(self):
        path = self.root / "collision.zip"
        _write_zip(path, [("bin/tool", b"a"), ("BIN/TOOL", b"b")])
        with self.assertRaises(harness.IntegrityError):
            harness.validate_zip_layout(
                path,
                {"bin/tool": (1, "file"), "BIN/TOOL": (1, "file")},
                maximum_uncompressed_bytes=8,
            )

    def test_archive_symlink_is_rejected(self):
        path = self.root / "symlink.zip"
        link = zipfile.ZipInfo("bin/tool")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        _write_zip(path, [("bin/tool", link)])
        with self.assertRaises(harness.IntegrityError):
            harness.validate_zip_layout(path, {"bin/tool": (11, "file")}, maximum_uncompressed_bytes=32)

    def test_archive_extra_member_is_rejected(self):
        path = self.root / "extra.zip"
        _write_zip(path, [("bin/tool", b"a"), ("unexpected", b"b")])
        with self.assertRaises(harness.IntegrityError):
            harness.validate_zip_layout(path, {"bin/tool": (1, "file")}, maximum_uncompressed_bytes=8)

    def test_archive_member_size_mismatch_is_rejected(self):
        path = self.root / "wrong-size.zip"
        _write_zip(path, [("bin/tool", b"abc")])
        with self.assertRaises(harness.IntegrityError):
            harness.validate_zip_layout(path, {"bin/tool": (4, "file")}, maximum_uncompressed_bytes=8)

    def test_archive_crc_mismatch_is_rejected(self):
        path = self.root / "crc.zip"
        _write_zip(path, [("bin/tool", b"Z" * 64)])
        raw = bytearray(path.read_bytes())
        offset = raw.find(b"Z" * 64)
        self.assertGreaterEqual(offset, 0)
        raw[offset] = ord("Y")
        path.write_bytes(raw)
        with self.assertRaises(harness.IntegrityError):
            harness.validate_zip_layout(path, {"bin/tool": (64, "file")}, maximum_uncompressed_bytes=128)

    def test_wheel_license_metadata_and_text_are_required(self):
        path = self.root / "helper.whl"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("helper/__init__.py", "value = 1\n")
            archive.writestr(
                "helper-1.0.dist-info/METADATA",
                "Metadata-Version: 2.1\nName: fonttools\nVersion: 4.60.1\nLicense: MIT\n",
            )
            archive.writestr(
                "helper-1.0.dist-info/licenses/LICENSE",
                "MIT License\nPermission is hereby granted, free of charge.\n",
            )
        expected_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        with patch.object(harness, "emit"):
            root = harness.validate_wheel(
                path, path.stat().st_size, expected_hash, "fontTools"
            )
        self.assertTrue((root / "helper/__init__.py").is_file())

    def test_mit_license_text_without_heading_is_accepted_by_standard_clauses(self):
        path = self.root / "brotli-style.whl"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("brotli/__init__.py", "value = 1\n")
            archive.writestr(
                "brotli-1.0.dist-info/METADATA",
                "Metadata-Version: 2.1\nName: Brotli\nVersion: 1.1.0\nLicense: MIT\n",
            )
            archive.writestr(
                "brotli-1.0.dist-info/LICENSE",
                "Permission is hereby granted, free of charge, to any person.\n"
                "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY.\n",
            )
        expected_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        with patch.object(harness, "emit"):
            root = harness.validate_wheel(
                path, path.stat().st_size, expected_hash, "Brotli"
            )
        self.assertTrue((root / "brotli/__init__.py").is_file())

    def test_wheel_wrong_hash_is_rejected_before_open(self):
        path = self.root / "bad.whl"
        path.write_bytes(b"not opened")
        with self.assertRaises(harness.IntegrityError):
            harness.validate_wheel(path, path.stat().st_size, "0" * 64, "fontTools")

    def test_synthetic_negative_fixtures_are_specific(self):
        valid = b"wOF2" + b"\x00" * 60
        negatives = harness.fixture_negatives(valid)
        self.assertEqual(set(negatives), {"bad_magic", "truncated", "trailing_byte", "invalid_structure"})
        self.assertNotEqual(negatives["bad_magic"][:4], b"wOF2")
        self.assertEqual(len(negatives["truncated"]), len(valid) - 1)
        self.assertEqual(len(negatives["trailing_byte"]), len(valid) + 1)
        self.assertEqual(negatives["invalid_structure"][14:16], b"\x00\x01")

    def test_fixture_negative_generator_rejects_invalid_base(self):
        with self.assertRaises(harness.IntegrityError):
            harness.fixture_negatives(b"bad")

    def test_sfnt_minimal_fixture_reports_tables_and_glyphs(self):
        self.assertEqual(harness.inspect_sfnt(_minimal_sfnt()), (1, 3))

    def test_sfnt_table_limit_is_enforced(self):
        data = struct.pack(">4sHHHH", b"\x00\x01\x00\x00", 21, 0, 0, 0)
        with self.assertRaises(harness.IntegrityError):
            harness.inspect_sfnt(data)

    def test_sfnt_glyph_limit_is_enforced(self):
        with self.assertRaises(harness.IntegrityError):
            harness.inspect_sfnt(_minimal_sfnt(harness.MAX_GLYPHS + 1))

    def test_sfnt_overlapping_or_out_of_bounds_tables_are_rejected(self):
        data = bytearray(_minimal_sfnt())
        struct.pack_into(">I", data, 20, 27)
        with self.assertRaises(harness.IntegrityError):
            harness.inspect_sfnt(bytes(data))

    def test_elf_version_and_architecture_metadata_are_checked(self):
        data = bytearray(256)
        data[:4] = b"\x7fELF"
        data[4:6] = b"\x02\x01"
        struct.pack_into("<H", data, 18, 62)
        struct.pack_into("<Q", data, 32, 64)
        struct.pack_into("<H", data, 54, 56)
        struct.pack_into("<H", data, 56, 1)
        interpreter = b"/lib64/ld-linux-x86-64.so.2\x00"
        struct.pack_into("<IIQQQQQQ", data, 64, 3, 0, 200, 0, 0, len(interpreter), len(interpreter), 1)
        data[200 : 200 + len(interpreter)] = interpreter
        data[230:235] = b"9.3.0"
        path = self.root / "ots"
        path.write_bytes(data)
        self.assertEqual(harness.validate_elf_x86_64(path), ("x86_64", "/lib64/ld-linux-x86-64.so.2"))
        struct.pack_into("<H", data, 18, 183)
        path.write_bytes(data)
        with self.assertRaises(harness.IntegrityError):
            harness.validate_elf_x86_64(path)

    def test_seccomp_program_denies_network_and_process_creation(self):
        instructions = list(struct.iter_unpack("=HBBI", harness.seccomp_bytes()))
        denied_numbers = {
            instruction[3]
            for instruction in instructions
            if instruction[0] == 0x15 and instruction[3] in harness.DENIED_SYSCALLS
        }
        self.assertEqual(denied_numbers, set(harness.DENIED_SYSCALLS))
        self.assertIn(56, denied_numbers)
        self.assertIn(57, denied_numbers)
        self.assertIn(42, denied_numbers)

    def test_integrity_negatives_prove_executor_is_never_called(self):
        with patch.object(harness, "emit"):
            harness._self_test_integrity_gates(self.root)

    def test_process_result_preserves_barrier_evidence_after_child_exit(self):
        result = harness.ProcessResult(
            returncode=0,
            child_exit_code=0,
            stdout=b"SANDBOX_PROBE_OK",
            stderr=b"",
            timed_out=False,
            output_limit_hit=False,
            stderr_limit_hit=False,
            elapsed_seconds=0.1,
            child_pid=1234,
            namespace_evidence={"user": ("user:[1]", "user:[2]")},
            process_limits={"Max address space": ("134217728", "134217728")},
        )
        self.assertEqual(result.namespace_evidence["user"], ("user:[1]", "user:[2]"))
        self.assertEqual(
            result.process_limits["Max address space"],
            ("134217728", "134217728"),
        )

    def test_generator_runtime_environment_is_minimal_and_resolves_python_library(self):
        python_library = self.root / "python-lib"
        python_library.mkdir()
        with patch.object(harness.sysconfig, "get_config_var", return_value=str(python_library)):
            environment = harness._generator_environment()
        self.assertEqual(
            set(environment),
            {"PATH", "LD_LIBRARY_PATH", "PYTHONDONTWRITEBYTECODE", "PYTHONNOUSERSITE"},
        )
        self.assertEqual(environment["LD_LIBRARY_PATH"], str(python_library.resolve()))

    def test_generator_command_uses_inline_synthetic_code(self):
        helper_root = self.root / "helpers"
        output_path = self.root / "fixture.woff2"
        command = harness._generator_command(helper_root, output_path)
        self.assertEqual(command[:3], [harness.sys.executable, "-I", "-c"])
        self.assertEqual(command[3], harness.GENERATOR_SOURCE)
        self.assertEqual(command[4:], [str(helper_root), str(output_path)])

    def test_diagnostics_redact_host_filesystem_paths_and_urls(self):
        diagnostic = harness._safe_diagnostic(
            "load failed /opt/hostedtoolcache/python/lib https://example.test/file"
        )
        self.assertNotIn("/opt/hostedtoolcache", diagnostic)
        self.assertNotIn("https://example.test", diagnostic)
        self.assertIn("<HOST_PATH>", diagnostic)
        self.assertIn("<URL>", diagnostic)


if __name__ == "__main__":
    unittest.main()
