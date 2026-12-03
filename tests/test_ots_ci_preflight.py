import hashlib
import io
import stat
import subprocess
import sys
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


def _structural_woff2(directory=None, *, compressed=b"ABC", tail=b"", reserved=0):
    """Synthetic envelope only. The stream is intentionally not used as font data."""
    if directory is None:
        directory = [bytes((index, 4)) for index in range(8)]
        directory.extend((b"\xca\x04", b"\xcb\x04"))
    payload = b"".join(directory) + compressed + tail
    return struct.pack(
        ">4s4sIHHIIHHIIIII", b"wOF2", b"\x00\x01\x00\x00",
        48 + len(payload), len(directory), reserved, 256, len(compressed),
        1, 0, 0, 0, 0, 0, 0,
    ) + payload


class Woff2EnvelopeTests(unittest.TestCase):
    def test_bounded_static_header_and_null_or_supported_transforms(self):
        self.assertEqual(harness.inspect_woff2_envelope(_structural_woff2()), (10, 40))
        self.assertEqual(harness.inspect_woff2_envelope(_structural_woff2(tail=b"\0")), (10, 40))
        self.assertEqual(harness.inspect_woff2_envelope(_structural_woff2(reserved=1)), (10, 40))
        core = [bytes((i, 4)) for i in range(8)]
        core[3] = b"\x43\x04\x03"
        directory = core + [b"\x0a\x08\x03", b"\x0b\x08\x00"]
        self.assertEqual(harness.inspect_woff2_envelope(_structural_woff2(directory)), (10, 34))

    def test_rejects_header_bounds_and_optional_blocks(self):
        valid = _structural_woff2()
        cases = {
            (0, ">4s", b"WOFF"): "static_truetype_required",
            (4, ">4s", b"ttcf"): "static_truetype_required",
            (8, ">I", len(valid) + 4): "length_invalid",
            (12, ">H", 21): "table_count_out_of_bounds",
            (16, ">I", harness.MAX_SFNT_BYTES + 1): "declared_sfnt_out_of_bounds",
            (20, ">I", 0): "length_invalid",
            (20, ">I", len(valid) - 48): "directory_truncated",
            (28, ">I", 48): "optional_blocks_forbidden",
            (36, ">I", 1): "optional_blocks_forbidden",
            (44, ">I", 1): "optional_blocks_forbidden",
        }
        for (offset, fmt, value), reason in cases.items():
            with self.subTest(reason=reason, offset=offset):
                modified = bytearray(valid)
                struct.pack_into(fmt, modified, offset, value)
                with self.assertRaisesRegex(harness.IntegrityError, reason):
                    harness.inspect_woff2_envelope(bytes(modified))

    def test_rejects_directory_ambiguity_and_unsupported_tables(self):
        core = [bytes((i, 4)) for i in range(8)]
        plain = [b"\xca\x04", b"\xcb\x04"]
        variants = [
            (core + [b"\xca\x04", b"\xca\x04"], "duplicate_table"),
            (core + [b"\x2f\x04", b"\xcb\x04"], "table_outside_profile"),
            (core + [b"\x3f\x04", b"\xcb\x04"], "table_outside_profile"),
            (core + [b"\x4a\x04", b"\xcb\x04"], "transform_unsupported"),
            (core + [b"\x0a\x04\x02", b"\xcb\x04"], "glyf_loca_transform_mismatch"),
            (core + [b"\x0a\x04\x02", b"\x0b\x04\x01"], "transformed_loca_invalid"),
            (core + [b"\x0b\x04\x00", b"\x0a\x04\x02"], "transformed_loca_invalid"),
            (core + [b"\xca\x04", b"\x0b\x04"], "directory_truncated"),
            (core[:-1] + [b"\x08\x04"] + plain, "required_table_missing"),
            (core + [b"\xca\x80\x04", b"\xcb\x04"], "varint_noncanonical"),
            (core + [b"\xca\xff\xff\xff\xff\x7f", b"\xcb\x04"], "varint_overflow"),
            (core + [b"\xca\x81\x81\x81\x81\x81\x00", b"\xcb\x04"], "varint_unterminated"),
            (core + [b"\xca\x00", b"\xcb\x04"], "original_table_length_out_of_bounds"),
            (core + [b"\xca\x89\x80\x00", b"\xcb\x89\x80\x00"], "table_lengths_out_of_bounds"),
        ]
        for directory, reason in variants:
            with self.subTest(reason=reason), self.assertRaisesRegex(harness.IntegrityError, reason):
                harness.inspect_woff2_envelope(_structural_woff2(directory))

    def test_rejects_extra_bytes_even_if_declared_file_length_matches(self):
        for tail in (b"X", b"\0\0", b"\0\0\0\0"):
            with self.subTest(tail=tail), self.assertRaisesRegex(
                harness.IntegrityError, "trailing_data_invalid"
            ):
                harness.inspect_woff2_envelope(_structural_woff2(tail=tail))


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
        valid_header = bytearray(b"wOF2" + b"\x00" * 60)
        struct.pack_into(">H", valid_header, 12, 1)
        valid = bytes(valid_header)
        negatives = harness.fixture_negatives(valid)
        self.assertEqual(set(negatives), {"bad_magic", "truncated", "trailing_byte", "invalid_structure"})
        self.assertNotEqual(negatives["bad_magic"][:4], b"wOF2")
        self.assertEqual(len(negatives["truncated"]), len(valid) - 1)
        self.assertEqual(len(negatives["trailing_byte"]), len(valid) + 1)
        self.assertEqual(negatives["invalid_structure"][12:14], b"\xff\xff")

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

    def test_seccomp_kills_wrong_architecture_and_x32_abi(self):
        program = harness.seccomp_instructions()

        def evaluate(architecture, syscall_number):
            accumulator = 0
            index = 0
            while index < len(program):
                code, jump_true, jump_false, value = program[index]
                if code == 0x20:  # BPF_LD | BPF_W | BPF_ABS
                    accumulator = architecture if value == 4 else syscall_number
                elif code == 0x15:  # BPF_JMP | BPF_JEQ | BPF_K
                    index += 1 + (jump_true if accumulator == value else jump_false)
                    continue
                elif code == 0x45:  # BPF_JMP | BPF_JSET | BPF_K
                    index += 1 + (jump_true if accumulator & value else jump_false)
                    continue
                elif code == 0x06:  # BPF_RET | BPF_K
                    return value
                else:
                    self.fail(f"unexpected_seccomp_instruction_{code:#x}")
                index += 1
            self.fail("seccomp_program_fell_through")

        self.assertEqual(
            evaluate(harness.AUDIT_ARCH_X86_64, 0x40000000 | 42),
            harness.SECCOMP_RET_KILL_PROCESS,
        )
        self.assertEqual(
            evaluate(0xC00000B7, 42), harness.SECCOMP_RET_KILL_PROCESS
        )
        self.assertEqual(
            evaluate(harness.AUDIT_ARCH_X86_64, 42), harness.EPERM_ACTION
        )
        self.assertEqual(
            evaluate(harness.AUDIT_ARCH_X86_64, 0), harness.SECCOMP_RET_ALLOW
        )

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

    def test_generator_command_uses_isolated_paths_and_no_host_outputs(self):
        python_path = self.root / "python"
        command = harness._generator_command(python_path)
        self.assertEqual(command[:5], [str(python_path), "-I", "-S", "-B", "-c"])
        self.assertEqual(command[5], harness.GENERATOR_SOURCE)
        self.assertEqual(command[6:], ["/helpers", "/scratch/synthetic.woff2"])
        self.assertNotIn(str(self.root), " ".join(command[1:]))

    def test_generator_refuses_to_touch_output_without_go(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "candidate.woff2"
            command = harness._generator_command(Path(sys.executable))[:-2]
            command.extend([temporary, str(output)])
            for invalid in (b"", b"NO\n", b"GO"):
                with self.subTest(invalid=invalid):
                    result = subprocess.run(command, input=invalid, capture_output=True, timeout=5)
                    self.assertEqual(result.returncode, 71)
                    self.assertEqual(result.stdout, b"READY\n")
                    self.assertFalse(output.exists())

    def test_python_shared_library_is_selected_from_contained_runtime(self):
        prefix = self.root / "python"
        libdir = prefix / "lib"
        libdir.mkdir(parents=True)
        library_name = "libpython3.12.so.1.0"
        library_path = libdir / library_name
        library_path.write_bytes(b"synthetic shared runtime")

        def config_value(name):
            return {
                "LIBDIR": str(libdir),
                "INSTSONAME": library_name,
                "LDLIBRARY": library_name,
            }.get(name)

        with patch.object(harness.sysconfig, "get_config_var", side_effect=config_value), patch.object(
            harness.sys, "base_prefix", str(prefix)
        ):
            self.assertEqual(
                harness._python_shared_library_overrides(),
                {library_name: library_path},
            )

    def test_python_shared_library_outside_runtime_prefix_is_rejected(self):
        prefix = self.root / "python"
        prefix.mkdir()
        libdir = self.root / "external-lib"
        libdir.mkdir()
        library_name = "libpython3.12.so.1.0"
        (libdir / library_name).write_bytes(b"synthetic external runtime")

        def config_value(name):
            return {
                "LIBDIR": str(libdir),
                "INSTSONAME": library_name,
                "LDLIBRARY": library_name,
            }.get(name)

        with patch.object(harness.sysconfig, "get_config_var", side_effect=config_value), patch.object(
            harness.sys, "base_prefix", str(prefix)
        ):
            with self.assertRaisesRegex(
                harness.BlockedError, "python_runtime_library_dir_outside_prefix"
            ):
                harness._python_shared_library_overrides()

    def test_runtime_mounts_resolve_python_library_missing_from_ldconfig(self):
        binary = self.root / "python"
        binary.write_bytes(b"synthetic executable")
        libdir = self.root / "python-lib"
        libdir.mkdir()
        library_name = "libpython3.12.so.1.0"
        python_library = libdir / library_name
        python_library.write_bytes(b"synthetic Python shared runtime")
        libc = self.root / "libc.so.6"
        libc.write_bytes(b"synthetic libc")

        def readelf_metadata(_readelf, path):
            resolved = path.resolve()
            if resolved == binary.resolve():
                return None, [library_name]
            if resolved == python_library.resolve():
                return None, ["libc.so.6"]
            if resolved == libc.resolve():
                return None, []
            self.fail("runtime resolver received an unexpected binary")

        ldconfig = harness.subprocess.CompletedProcess(
            args=["ldconfig", "-p"],
            returncode=0,
            stdout=f"libc.so.6 (x86-64) => {libc}\n",
            stderr="",
        )
        with patch.object(harness.subprocess, "run", return_value=ldconfig), patch.object(
            harness, "_readelf_metadata", side_effect=readelf_metadata
        ):
            mounts, library_dirs, hashes = harness.runtime_mounts(
                "readelf",
                [(binary, str(binary))],
                library_overrides={library_name: python_library, "libc.so.6": libc},
            )

        self.assertIn((python_library.resolve(), str(python_library)), mounts)
        self.assertIn((libc.resolve(), str(libc)), mounts)
        self.assertIn(str(libdir), library_dirs)
        self.assertIn((library_name, hashlib.sha256(b"synthetic Python shared runtime").hexdigest()), hashes)

    def test_generator_is_run_in_minimal_sandbox_and_writes_bounded_output(self):
        helper_root = self.root / "helpers"
        helper_root.mkdir()
        extension = helper_root / "Brotli" / "_brotli.abi3.so"
        extension.parent.mkdir()
        extension.write_bytes(b"synthetic extension")
        python_path = self.root / "python"
        python_path.write_bytes(b"synthetic python")
        stdlib = self.root / "stdlib"
        stdlib.mkdir()
        dynamic_module_dir = stdlib / "lib-dynload"
        dynamic_module_dir.mkdir()
        native_modules = []
        for module_name in ("_struct", "_hashlib"):
            native_module = dynamic_module_dir / (module_name + ".so")
            native_module.write_bytes(b"synthetic native module")
            native_modules.append(native_module)
        output_path = self.root / "fixture.woff2"
        fixture = b"wOF2" + b"x" * 60
        python_library = self.root / "libpython3.12.so.1.0"
        python_library.write_bytes(b"synthetic Python shared runtime")
        python_libraries = {python_library.name: python_library}
        runtime = self.root / "libc.so"
        runtime.write_bytes(b"synthetic runtime")
        result = harness.ProcessResult(
            returncode=0,
            child_exit_code=0,
            stdout=fixture,
            stderr=b"",
            timed_out=False,
            output_limit_hit=False,
            stderr_limit_hit=False,
            elapsed_seconds=0.2,
            child_pid=1234,
            namespace_evidence={name: ("host", "sandbox") for name in ("user", "pid", "net", "ipc", "uts", "mnt")},
            process_limits={"Max cpu time": ("5", "5")},
            open_fds=((0, "pipe:[10]"), (1, "pipe:[11]"), (2, "pipe:[12]")),
        )
        runtime_mounts = (
            [
                (python_path, str(python_path)),
                (extension, "/helpers/Brotli/_brotli.abi3.so"),
                *((path, str(path)) for path in native_modules),
                (python_library, str(python_library)),
                (runtime, "/lib/x86_64-linux-gnu/libc.so"),
            ],
            ["/helpers/Brotli", str(self.root), "/lib/x86_64-linux-gnu"],
            [(python_library.name, "b" * 64), ("libc.so", "a" * 64)],
        )
        with patch.object(harness, "resource", object()), patch.object(
            harness.sys, "platform", "linux"
        ), patch.object(
            harness.sys, "executable", str(python_path)
        ), patch.object(
            harness.sysconfig, "get_path", return_value=str(stdlib)
        ), patch.object(
            harness, "_python_shared_library_overrides", return_value=python_libraries
        ), patch.object(
            harness, "runtime_mounts", return_value=runtime_mounts
        ) as runtime_mounts_mock, patch.object(
            harness, "run_sandboxed", return_value=result
        ) as run_sandboxed, patch.object(harness, "_wait_child_gone", return_value=True), patch.object(
            harness, "emit"
        ) as emit_mock:
            size, digest = harness.build_synthetic_woff2(
                [helper_root],
                output_path,
                readelf="readelf",
                bwrap="bwrap",
                prlimit="prlimit",
                temp_root=self.root,
                forbidden_roots=[],
            )
        self.assertEqual(output_path.read_bytes(), fixture)
        self.assertEqual(size, len(fixture))
        self.assertEqual(digest, hashlib.sha256(fixture).hexdigest())
        generated = next(
            call
            for call in emit_mock.call_args_list
            if call.args[0] == "synthetic_fixture_generated"
        )
        self.assertEqual(
            generated.kwargs["runtime_library_digests"],
            [{"name": name, "sha256": value} for name, value in runtime_mounts[2]],
        )
        kwargs = run_sandboxed.call_args.kwargs
        self.assertTrue(kwargs["barrier"])
        self.assertTrue(kwargs["generator_readiness"])
        self.assertEqual(kwargs["stdout_limit"], harness.MAX_WOFF2_BYTES)
        observed_runtime_binaries = {
            str(item[0]) for item in runtime_mounts_mock.call_args.args[1]
        }
        self.assertTrue({str(path.resolve()) for path in native_modules}.issubset(observed_runtime_binaries))
        targets = {target for _, target in kwargs["mounts"]}
        self.assertIn("/helpers", targets)
        self.assertIn(str(stdlib.resolve()), targets)
        self.assertIn(str(python_library), targets)
        self.assertEqual(
            runtime_mounts_mock.call_args.kwargs["library_overrides"], python_libraries
        )
        self.assertNotIn(str(self.root), " ".join(kwargs["command"][1:]))
        self.assertNotIn("/home", targets)
        self.assertNotIn("/workspace", targets)
        self.assertNotIn("/run/secrets", targets)

    def test_generator_fails_closed_when_sandbox_evidence_is_incomplete(self):
        helper_root = self.root / "helpers"
        helper_root.mkdir()
        extension = helper_root / "_brotli.abi3.so"
        extension.write_bytes(b"synthetic extension")
        python_path = self.root / "python"
        python_path.write_bytes(b"synthetic python")
        stdlib = self.root / "stdlib"
        stdlib.mkdir()
        dynamic_module_dir = stdlib / "lib-dynload"
        dynamic_module_dir.mkdir()
        for module_name in ("_struct", "_hashlib"):
            (dynamic_module_dir / (module_name + ".so")).write_bytes(b"synthetic native module")
        output_path = self.root / "fixture.woff2"
        python_library = self.root / "libpython3.12.so.1.0"
        python_library.write_bytes(b"synthetic Python shared runtime")
        result = harness.ProcessResult(
            returncode=0,
            child_exit_code=0,
            stdout=b"wOF2" + b"x" * 60,
            stderr=b"",
            timed_out=False,
            output_limit_hit=False,
            stderr_limit_hit=False,
            elapsed_seconds=0.2,
            child_pid=1234,
            namespace_evidence={"user": ("host", "sandbox")},
            process_limits={"Max cpu time": ("5", "5")},
            open_fds=((0, "pipe:[10]"), (1, "pipe:[11]"), (2, "pipe:[12]")),
        )
        with patch.object(harness, "resource", object()), patch.object(
            harness.sys, "platform", "linux"
        ), patch.object(
            harness.sys, "executable", str(python_path)
        ), patch.object(
            harness.sysconfig, "get_path", return_value=str(stdlib)
        ), patch.object(
            harness,
            "_python_shared_library_overrides",
            return_value={python_library.name: python_library},
        ), patch.object(
            harness,
            "runtime_mounts",
            return_value=([(python_path, str(python_path)), (extension, "/helpers/_brotli.abi3.so")], [], []),
        ), patch.object(harness, "run_sandboxed", return_value=result), patch.object(
            harness, "_wait_child_gone", return_value=True
        ), patch.object(harness, "emit"):
            with self.assertRaises(harness.BlockedError):
                harness.build_synthetic_woff2(
                    [helper_root],
                    output_path,
                    readelf="readelf",
                    bwrap="bwrap",
                    prlimit="prlimit",
                    temp_root=self.root,
                    forbidden_roots=[],
                )
        self.assertFalse(output_path.exists())

    def test_generator_rejects_runtime_mount_from_checkout_or_home(self):
        helper_root = self.root / "helpers"
        helper_root.mkdir()
        extension = helper_root / "_brotli.abi3.so"
        extension.write_bytes(b"synthetic extension")
        python_path = self.root / "python"
        python_path.write_bytes(b"synthetic python")
        stdlib = self.root / "stdlib"
        stdlib.mkdir()
        dynamic_module_dir = stdlib / "lib-dynload"
        dynamic_module_dir.mkdir()
        for module_name in ("_struct", "_hashlib"):
            (dynamic_module_dir / (module_name + ".so")).write_bytes(b"synthetic native module")
        output_path = self.root / "fixture.woff2"
        python_library = self.root / "libpython3.12.so.1.0"
        python_library.write_bytes(b"synthetic Python shared runtime")
        with patch.object(harness, "resource", object()), patch.object(
            harness.sys, "platform", "linux"
        ), patch.object(
            harness.sys, "executable", str(python_path)
        ), patch.object(
            harness.sysconfig, "get_path", return_value=str(stdlib)
        ), patch.object(
            harness,
            "_python_shared_library_overrides",
            return_value={python_library.name: python_library},
        ), patch.object(
            harness,
            "runtime_mounts",
            return_value=([(python_path, str(python_path)), (extension, "/helpers/_brotli.abi3.so")], [], []),
        ), patch.object(harness, "run_sandboxed") as run_sandboxed:
            with self.assertRaisesRegex(
                harness.BlockedError, "isolated_generator_host_path_mount_rejected"
            ):
                harness.build_synthetic_woff2(
                    [helper_root],
                    output_path,
                    readelf="readelf",
                    bwrap="bwrap",
                    prlimit="prlimit",
                    temp_root=self.root,
                    forbidden_roots=[python_path],
                )
        run_sandboxed.assert_not_called()
        self.assertFalse(output_path.exists())

    def test_diagnostics_redact_host_filesystem_paths_and_urls(self):
        diagnostic = harness._safe_diagnostic(
            "load failed /opt/hostedtoolcache/python/lib https://example.test/file"
        )
        self.assertNotIn("/opt/hostedtoolcache", diagnostic)
        self.assertNotIn("https://example.test", diagnostic)
        self.assertIn("<HOST_PATH>", diagnostic)
        self.assertIn("<URL>", diagnostic)


class OtsOutputFileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ots-output-unit-")
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def _run_case(
        self, *, exit_code, output_data, expected_accept, stdout=b"", expect_error=False
    ):
        fixture = self.root / "synthetic.woff2"
        fixture.write_bytes(b"wOF2" + b"synthetic")
        ots_path = self.root / "ots-sanitize"
        ots_path.write_bytes(b"pinned synthetic executable placeholder")
        result = harness.ProcessResult(
            returncode=exit_code,
            child_exit_code=exit_code,
            stdout=stdout,
            stderr=b"",
            timed_out=False,
            output_limit_hit=False,
            stderr_limit_hit=False,
            elapsed_seconds=0.2,
            child_pid=1234,
        )

        def run(**kwargs):
            self.assertEqual(
                kwargs["command"],
                ["/ots/ots-sanitize", "/input/font.woff2", harness.OTS_OUTPUT_CONTAINER_PATH],
            )
            output_path = kwargs["ots_output_file"]
            self.assertEqual(output_path.parent.resolve(), self.root.resolve())
            self.assertNotIn(str(output_path), " ".join(kwargs["command"]))
            self.assertIn((fixture, "/input/font.woff2"), kwargs["mounts"])
            if output_data is not None:
                output_path.write_bytes(output_data)
            return result

        with patch.object(harness, "verify_artifact"), patch.object(
            harness, "run_sandboxed", side_effect=run
        ) as run_sandboxed, patch.object(
            harness, "_wait_child_gone", return_value=True
        ), patch.object(harness, "emit") as emitted:
            if expect_error:
                with self.assertRaisesRegex(
                    harness.PreflightError, "ots_fixture_expectation_mismatch_"
                ):
                    harness._run_ots_case(
                        label="synthetic_case",
                        fixture_path=fixture,
                        ots_path=ots_path,
                        mounts=[],
                        library_dirs=[],
                        bwrap="bwrap",
                        prlimit="prlimit",
                        temp_root=self.root,
                        expected_accept=expected_accept,
                    )
                observed = next(
                    call
                    for call in emitted.call_args_list
                    if call.args[0] == "ots_fixture_case"
                ).kwargs
                self.assertEqual(
                    observed["accepted_output"], output_data == _minimal_sfnt()
                )
                self.assertEqual(observed["stdout_bytes"], len(stdout))
                self.assertFalse(observed["case_pass"])
            else:
                actual = harness._run_ots_case(
                    label="synthetic_case",
                    fixture_path=fixture,
                    ots_path=ots_path,
                    mounts=[],
                    library_dirs=[],
                    bwrap="bwrap",
                    prlimit="prlimit",
                    temp_root=self.root,
                    expected_accept=expected_accept,
                )
                self.assertEqual(run_sandboxed.call_count, 1)
                self.assertEqual(
                    next(
                        call
                        for call in emitted.call_args_list
                        if call.args[0] == "ots_fixture_case"
                    ).kwargs["case_pass"],
                    True,
                )
                return actual
        self.assertEqual(list(self.root.glob("ots-output-*")), [])

    def test_sandbox_binds_only_the_output_file_before_nonrecursive_root_remount(self):
        output_path = harness._create_ots_output_file(self.root)
        try:
            command = harness._sandbox_base_command(
                bwrap="bwrap",
                prlimit="prlimit",
                seccomp_fd=7,
                status_fd=8,
                mounts=[],
                library_dirs=[],
                cpu_seconds=5,
                cpu_hard_seconds=5,
                ots_output_file=output_path,
            )
            root_remount = command.index("--remount-ro")
            output_bind = command.index("--bind")
            output_chmod = next(
                index
                for index in range(len(command) - 2)
                if command[index : index + 3] == ["--chmod", "0733", "/output"]
            )
            self.assertEqual(command[root_remount + 1], "/")
            self.assertEqual(command[output_chmod : output_chmod + 3], ["--chmod", "0733", "/output"])
            self.assertLess(output_chmod, output_bind)
            self.assertLess(output_bind, root_remount)
            self.assertEqual(
                command[output_bind : output_bind + 3],
                ["--bind", str(output_path), harness.OTS_OUTPUT_CONTAINER_PATH],
            )
            self.assertEqual(command.count("--bind"), 1)
            self.assertIn("/output", command)
        finally:
            output_path.unlink(missing_ok=True)

    def test_sandbox_output_probe_checks_file_write_and_read_only_sibling(self):
        self.assertIn('strcmp(argv[1], "output-file")', harness.LIMIT_PROBE_SOURCE)
        self.assertIn('open("/output/sanitized.sfnt", O_WRONLY | O_TRUNC', harness.LIMIT_PROBE_SOURCE)
        self.assertIn('open("/output/should-not-create", O_WRONLY | O_CREAT | O_EXCL', harness.LIMIT_PROBE_SOURCE)
        self.assertIn("errno != EROFS", harness.LIMIT_PROBE_SOURCE)

    def test_output_file_must_be_a_single_direct_child_of_temp_root(self):
        output_path = self.root / "outside-output"
        output_path.write_bytes(b"")
        other_root = self.root / "nested"
        other_root.mkdir()
        with self.assertRaisesRegex(
            harness.BlockedError, "ots_output_file_not_private_single_file"
        ):
            harness._validate_ots_output_file(output_path, other_root)

    def test_output_file_mount_collision_fails_before_process_start(self):
        output_path = harness._create_ots_output_file(self.root)
        try:
            with self.assertRaisesRegex(harness.BlockedError, "ots_output_mount_collision"):
                harness.run_sandboxed(
                    bwrap="bwrap",
                    prlimit="prlimit",
                    temp_root=self.root,
                    mounts=[(self.root / "unused-runtime", "/output")],
                    library_dirs=[],
                    command=["/ots/ots-sanitize"],
                    ots_output_file=output_path,
                )
        finally:
            output_path.unlink(missing_ok=True)

    def test_positive_fixture_uses_sanitized_file_not_success_message_stdout(self):
        sfnt = _minimal_sfnt()
        actual = self._run_case(
            exit_code=0,
            output_data=sfnt,
            expected_accept=True,
            stdout=b"File sanitized successfully!\n",
        )
        self.assertEqual(actual, (0, len(sfnt), 1))

    def test_success_message_without_output_file_is_not_accepted(self):
        self._run_case(
            exit_code=0,
            output_data=None,
            expected_accept=True,
            stdout=b"File sanitized successfully!\n",
            expect_error=True,
        )

    def test_success_code_with_invalid_sfnt_file_is_not_accepted(self):
        self._run_case(
            exit_code=0,
            output_data=b"synthetic invalid sfnt",
            expected_accept=True,
            expect_error=True,
        )

    def test_ots_child_status_mismatch_is_logged_safely_before_output_read(self):
        fixture = self.root / "synthetic.woff2"
        fixture.write_bytes(b"wOF2" + b"synthetic")
        ots_path = self.root / "ots-sanitize"
        ots_path.write_bytes(b"pinned synthetic executable placeholder")
        result = harness.ProcessResult(
            returncode=1,
            child_exit_code=None,
            stdout=b"",
            stderr=b"bwrap could not bind /home/runner/work/private/output\n",
            timed_out=False,
            output_limit_hit=False,
            stderr_limit_hit=False,
            elapsed_seconds=0.2,
            child_pid=1234,
        )
        with patch.object(harness, "verify_artifact"), patch.object(
            harness, "run_sandboxed", return_value=result
        ), patch.object(harness, "_wait_child_gone", return_value=True), patch.object(
            harness, "_read_ots_output_file"
        ) as read_output, patch.object(harness, "emit") as emitted:
            with self.assertRaisesRegex(
                harness.BlockedError, "ots_child_exit_status_unavailable_or_mismatch"
            ):
                harness._run_ots_case(
                    label="synthetic_case",
                    fixture_path=fixture,
                    ots_path=ots_path,
                    mounts=[],
                    library_dirs=[],
                    bwrap="bwrap",
                    prlimit="prlimit",
                    temp_root=self.root,
                    expected_accept=True,
                )
        read_output.assert_not_called()
        diagnostic = next(
            call
            for call in emitted.call_args_list
            if call.args[0] == "ots_child_status_diagnostic"
        )
        observed = diagnostic.kwargs["observed"]
        self.assertEqual(observed["runner_exit_code"], 1)
        self.assertIsNone(observed["child_exit_code"])
        self.assertTrue(observed["child_reaped"])
        self.assertNotIn("/home/runner", observed["stderr"])
        self.assertEqual(list(self.root.glob("ots-output-*")), [])

    def test_negative_fixture_requires_nonzero_exit_and_no_valid_output(self):
        self.assertEqual(
            self._run_case(exit_code=1, output_data=None, expected_accept=False),
            (1, 0, 0),
        )

    def test_negative_fixture_exit_zero_without_output_is_not_rejection(self):
        self._run_case(
            exit_code=0,
            output_data=None,
            expected_accept=False,
            expect_error=True,
        )

    def test_negative_fixture_with_valid_output_fails_even_if_exit_nonzero(self):
        self._run_case(
            exit_code=1,
            output_data=_minimal_sfnt(),
            expected_accept=False,
            expect_error=True,
        )

    def test_output_file_size_is_bounded_before_read(self):
        output_path = self.root / "oversized-output"
        output_path.write_bytes(b"x" * (harness.MAX_OTS_OUTPUT_BYTES + 1))
        with self.assertRaisesRegex(
            harness.IntegrityError, "ots_output_file_limit_exceeded"
        ):
            harness._read_ots_output_file(output_path)

    def test_output_symlink_is_rejected(self):
        target = self.root / "target.sfnt"
        target.write_bytes(_minimal_sfnt())
        link = self.root / "linked.sfnt"
        try:
            link.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks are unavailable in this Windows environment")
        with self.assertRaisesRegex(
            harness.IntegrityError, "ots_output_file_not_regular"
        ):
            harness._read_ots_output_file(link)


class IsolationProbeDiagnosticTests(unittest.TestCase):
    def _result(self, **overrides):
        values = {
            "returncode": 0,
            "child_exit_code": 0,
            "stdout": b"SANDBOX_PROBE_OK\n",
            "stderr": b"",
            "timed_out": False,
            "output_limit_hit": False,
            "stderr_limit_hit": False,
            "elapsed_seconds": 0.1,
            "child_pid": 1234,
            "open_fds": (
                (0, "pipe:[10]"),
                (1, "pipe:[11]"),
                (2, "pipe:[12]"),
            ),
        }
        values.update(overrides)
        return harness.ProcessResult(**values)

    def _assert_blocked_with_reason(self, result, reason, *, child_gone=True):
        with patch.object(harness, "_wait_child_gone", return_value=child_gone), patch.object(
            harness, "emit"
        ) as emitted:
            with self.assertRaises(harness.BlockedError) as raised:
                harness._validate_probe_output(result)
        self.assertEqual(str(raised.exception), "runner_isolation_probe_failed")
        call = next(
            item
            for item in emitted.call_args_list
            if item.args and item.args[0] == "isolation_probe_diagnostic"
        )
        self.assertEqual(call.kwargs["observed"]["failure_reason"], reason)
        return call.kwargs["observed"]

    def test_probe_exit_code_map_covers_all_script_codes(self):
        self.assertEqual(set(harness.PROBE_EXIT_REASONS), set(range(70, 85)))
        self.assertEqual(
            harness.PROBE_EXIT_REASONS[82], "unexpected_open_file_descriptor"
        )

    def test_fd_failure_emits_expected_and_observed_status_with_redaction(self):
        result = self._result(
            child_exit_code=82,
            stdout=b"PROBE_FD_OPEN fd=3\n",
            stderr=b"probe failed /home/runner/work/private/file " + b"token" + b"=" + b"not-for-logs",
            open_fds=(
                (0, "pipe:[10]"),
                (1, "pipe:[11]"),
                (2, "pipe:[12]"),
                (3, "/home/runner/work/private/file"),
            ),
        )
        observed = self._assert_blocked_with_reason(
            result, "unexpected_open_file_descriptor"
        )
        self.assertEqual(observed["child_exit_reason"], "unexpected_open_file_descriptor")
        self.assertEqual([item["fd"] for item in observed["open_fds"]], [0, 1, 2, 3])
        self.assertIn("<HOST_PATH>", observed["open_fds"][3]["target"])
        self.assertNotIn("/home/runner", observed["stderr"])
        self.assertNotIn("not-for-logs", observed["stderr"])

    def test_probe_timeout_limits_marker_fd_inventory_and_cleanup_fail_closed(self):
        cases = (
            ({"timed_out": True}, "probe_timeout", True),
            ({"output_limit_hit": True}, "probe_stdout_limit_exceeded", True),
            ({"stderr_limit_hit": True}, "probe_stderr_limit_exceeded", True),
            ({"stdout": b""}, "probe_success_marker_missing", True),
            (
                {"open_fds": ((0, "pipe:[10]"), (1, "pipe:[11]"), (2, "pipe:[12]"), (3, "/dev/null"))},
                "sandbox_open_fd_inventory_not_standard_only",
                True,
            ),
            ({}, "sandbox_child_not_reaped", False),
            ({"returncode": 1}, "bubblewrap_runner_exit_nonzero", True),
            ({"child_exit_code": None}, "probe_child_exit_status_unavailable", True),
        )
        for overrides, reason, child_gone in cases:
            with self.subTest(reason=reason):
                self._assert_blocked_with_reason(
                    self._result(**overrides), reason, child_gone=child_gone
                )

    def test_missing_executable_result_requires_not_found_and_cleanup(self):
        result = self._result(
            returncode=1,
            child_exit_code=None,
            stdout=b"",
            stderr=b"bwrap: execvp /ots/missing-ots-sanitize: No such file or directory\n",
        )
        with patch.object(harness, "_wait_child_gone", return_value=True), patch.object(
            harness, "emit"
        ) as emitted:
            harness._validate_missing_executable_result(result)
        event = emitted.call_args
        self.assertEqual(event.args[0], "sandbox_missing_executable")
        self.assertEqual(event.kwargs["observed_wrapper_exit"], 1)
        self.assertIsNone(event.kwargs["child_exit_code"])
        self.assertTrue(event.kwargs["execvp_not_found_diagnostic"])
        self.assertNotIn("/ots/", event.kwargs["diagnostic"])

    def test_missing_executable_failures_emit_bounded_reasons_and_block(self):
        cases = (
            ({"returncode": 2}, "missing_executable_wrapper_exit_mismatch", True),
            ({"child_exit_code": 127}, "missing_executable_unexpected_child_status", True),
            ({"stderr": b"unexpected"}, "missing_executable_diagnostic_mismatch", True),
            ({"stdout": b"unexpected"}, "missing_executable_stdout_not_empty", True),
            ({"timed_out": True}, "missing_executable_timed_out", True),
            ({"output_limit_hit": True}, "missing_executable_stdout_limit_exceeded", True),
            ({"stderr_limit_hit": True}, "missing_executable_stderr_limit_exceeded", True),
            ({}, "missing_executable_child_not_reaped", False),
        )
        for overrides, reason, child_gone in cases:
            values = {
                "returncode": 1,
                "child_exit_code": None,
                "stdout": b"",
                "stderr": b"bwrap: execvp /ots/missing-ots-sanitize: No such file or directory\n",
            }
            values.update(overrides)
            result = self._result(**values)
            with self.subTest(reason=reason), patch.object(
                harness, "_wait_child_gone", return_value=child_gone
            ), patch.object(harness, "emit") as emitted:
                with self.assertRaisesRegex(
                    harness.PreflightError, "missing_executable_case_failed"
                ):
                    harness._validate_missing_executable_result(result)
            diagnostic = next(
                call
                for call in emitted.call_args_list
                if call.args[0] == "sandbox_missing_executable_diagnostic"
            )
            self.assertIn(reason, diagnostic.kwargs["observed"]["failure_reasons"])

    def test_stale_glob_candidate_does_not_hide_or_fail_standard_fd_inventory(self):
        result = self._result(
            stdout=b"PROBE_FD_GLOB_STALE fd=3\nSANDBOX_PROBE_OK\n"
        )
        with patch.object(harness, "_wait_child_gone", return_value=True):
            harness._validate_probe_output(result)

    def test_fd_negative_control_opens_and_detects_a_real_descriptor(self):
        self.assertIn("exec 3</dev/null", harness.FD_NEGATIVE_SCRIPT)
        self.assertIn('[[ -L "/proc/self/fd/$fd" ]]', harness.FD_NEGATIVE_SCRIPT)
        self.assertIn("FD_NEGATIVE_DETECTED fd=%s target_open=yes", harness.FD_NEGATIVE_SCRIPT)

    def test_legacy_fd_glob_failure_is_attributed_only_to_a_new_candidate(self):
        result = self._result(
            returncode=82,
            child_exit_code=82,
            stdout=b"LEGACY_FD_GLOB_CANDIDATE fd=3 target_open=no\n",
            namespace_evidence={
                name: ("host", "sandbox") for name in ("user", "pid", "net", "ipc", "uts", "mnt")
            },
            process_limits={"Max cpu time": ("5", "5")},
        )
        with patch.object(harness, "_wait_child_gone", return_value=True), patch.object(
            harness, "emit"
        ) as emitted:
            conclusion = harness._validate_legacy_fd_glob_reproduction(result)
        self.assertEqual(
            conclusion, "legacy_predicate_rejects_shell_created_glob_candidate"
        )
        event = emitted.call_args.kwargs
        self.assertEqual(event["pre_go_open_fds"], [0, 1, 2])
        self.assertEqual(event["candidate_fd"], 3)
        self.assertEqual(event["candidate_target_open"], "no")

    def test_legacy_fd_glob_reproduction_requires_matching_wrapper_status(self):
        result = self._result(
            returncode=0,
            child_exit_code=82,
            stdout=b"LEGACY_FD_GLOB_CANDIDATE fd=3 target_open=no\n",
            namespace_evidence={
                name: ("host", "sandbox") for name in ("user", "pid", "net", "ipc", "uts", "mnt")
            },
            process_limits={"Max cpu time": ("5", "5")},
        )
        with patch.object(harness, "_wait_child_gone", return_value=True), patch.object(
            harness, "emit"
        ) as emitted:
            with self.assertRaisesRegex(
                harness.BlockedError, "legacy_fd_glob_diagnostic_isolation_failed"
            ):
                harness._validate_legacy_fd_glob_reproduction(result)
        diagnostic = next(
            call for call in emitted.call_args_list if call.args[0] == "legacy_fd_glob_diagnostic"
        )
        self.assertEqual(
            diagnostic.kwargs["observed"]["failure_reasons"],
            ["reproduction_wrapper_child_status_mismatch"],
        )

    def test_legacy_fd_glob_reproduction_rejects_inherited_descriptor(self):
        result = self._result(
            returncode=82,
            child_exit_code=82,
            stdout=b"LEGACY_FD_GLOB_CANDIDATE fd=3 target_open=yes\n",
            open_fds=(
                (0, "pipe:[10]"),
                (1, "pipe:[11]"),
                (2, "pipe:[12]"),
                (3, "/dev/null"),
            ),
            namespace_evidence={
                name: ("host", "sandbox") for name in ("user", "pid", "net", "ipc", "uts", "mnt")
            },
            process_limits={"Max cpu time": ("5", "5")},
        )
        with patch.object(harness, "_wait_child_gone", return_value=True), patch.object(
            harness, "emit"
        ) as emitted:
            with self.assertRaisesRegex(
                harness.BlockedError, "legacy_fd_glob_diagnostic_isolation_failed"
            ):
                harness._validate_legacy_fd_glob_reproduction(result)
        diagnostic = next(
            call for call in emitted.call_args_list if call.args[0] == "legacy_fd_glob_diagnostic"
        )
        self.assertEqual(
            diagnostic.kwargs["observed"]["failure_reasons"],
            ["reproduction_inherited_fd_inventory_not_standard_only"],
        )

    def test_mount_namespace_is_part_of_mandatory_separation_evidence(self):
        names = ("user", "pid", "net", "ipc", "uts", "mnt")
        runner = {name: f"{name}:[1]" for name in names}
        child = {name: f"{name}:[2]" for name in names}
        with patch.object(harness, "_namespace_ids", side_effect=(runner, child)):
            evidence = harness._verify_namespace_separation(1234)
        self.assertEqual(set(evidence), set(names))
        child_with_shared_mount = dict(child, mnt=runner["mnt"])
        with patch.object(
            harness, "_namespace_ids", side_effect=(runner, child_with_shared_mount)
        ):
            with self.assertRaisesRegex(
                harness.BlockedError, "sandbox_namespace_not_separated_mnt"
            ):
                harness._verify_namespace_separation(1234)


class CpuLimitDiagnosticTests(unittest.TestCase):
    def _result(self, **overrides):
        values = {
            "returncode": 0,
            "child_exit_code": harness.SIGXCPU_EXIT_CODE,
            "stdout": b"",
            "stderr": b"",
            "timed_out": False,
            "output_limit_hit": False,
            "stderr_limit_hit": False,
            "elapsed_seconds": 1.1,
            "child_pid": 1234,
            "process_limits": {"Max cpu time": ("1", "2")},
        }
        values.update(overrides)
        return harness.ProcessResult(**values)

    def test_cpu_limit_sigxcpu_and_reaping_are_required(self):
        result = self._result()
        with patch.object(harness, "_wait_child_gone", return_value=True), patch.object(
            harness, "emit"
        ) as emitted:
            harness._validate_cpu_limit_result(result)
        event = emitted.call_args
        self.assertEqual(event.args[0], "sandbox_cpu_limit")
        self.assertEqual(event.kwargs["observed_child_exit"], harness.SIGXCPU_EXIT_CODE)
        self.assertEqual(event.kwargs["observed_signal"], "SIGXCPU_SOFT_LIMIT")
        self.assertTrue(event.kwargs["child_reaped"])

    def test_cpu_limit_hard_sigkill_at_configured_limit_is_verified(self):
        result = self._result(
            child_exit_code=harness.SIGKILL_EXIT_CODE,
            elapsed_seconds=2.026,
        )
        with patch.object(harness, "_wait_child_gone", return_value=True), patch.object(
            harness, "emit"
        ) as emitted:
            harness._validate_cpu_limit_result(result)
        event = emitted.call_args
        self.assertEqual(event.args[0], "sandbox_cpu_limit")
        self.assertEqual(event.kwargs["observed_signal"], "SIGKILL_HARD_LIMIT")

    def test_cpu_limit_negative_observations_fail_closed_with_bounded_reasons(self):
        cases = (
            ({"child_exit_code": 0}, "cpu_limit_child_exit_mismatch", True),
            (
                {"child_exit_code": harness.SIGKILL_EXIT_CODE, "elapsed_seconds": 0.2},
                "cpu_limit_hard_kill_before_hard_limit",
                True,
            ),
            ({"timed_out": True}, "cpu_limit_wall_timeout", True),
            ({"output_limit_hit": True}, "cpu_limit_stdout_limit_exceeded", True),
            ({"stderr_limit_hit": True}, "cpu_limit_stderr_limit_exceeded", True),
            ({"stdout": b"unexpected"}, "cpu_limit_unexpected_stdout", True),
            ({"stderr": b"unexpected"}, "cpu_limit_unexpected_stderr", True),
            ({"elapsed_seconds": 0.1}, "cpu_limit_elapsed_out_of_bounds", True),
            ({"elapsed_seconds": 4.0}, "cpu_limit_elapsed_out_of_bounds", True),
            ({"process_limits": None}, "cpu_limit_process_limits_unavailable", True),
            (
                {"process_limits": {"Max cpu time": ("1", "5")}},
                "cpu_limit_soft_hard_mismatch",
                True,
            ),
            ({}, "cpu_limit_child_not_reaped", False),
        )
        for overrides, reason, child_gone in cases:
            result = self._result(**overrides)
            with self.subTest(reason=reason), patch.object(
                harness, "_wait_child_gone", return_value=child_gone
            ), patch.object(harness, "emit") as emitted:
                with self.assertRaisesRegex(
                    harness.BlockedError, "sandbox_cpu_limit_or_cleanup_failed"
                ):
                    harness._validate_cpu_limit_result(result)
            diagnostic = emitted.call_args
            self.assertEqual(diagnostic.args[0], "sandbox_cpu_limit_diagnostic")
            self.assertIn(reason, diagnostic.kwargs["observed"]["failure_reasons"])


if __name__ == "__main__":
    unittest.main()
