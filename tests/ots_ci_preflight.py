#!/usr/bin/env python3
"""Isolated, synthetic-only OTS 9.3.0 runner for WEB-IMP-004/C1-CI-001."""

from __future__ import annotations

import ctypes
import errno
import hashlib
import json
import os
import platform
import re
import selectors
import shutil
import signal
import stat
import struct
import subprocess
import sys
import sysconfig
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath
from typing import Callable

try:
    import resource
except ImportError:  # pragma: no cover - the CI target is Linux
    resource = None


OTS_URL = (
    "https://github.com/khaledhosny/ots/releases/download/v9.3.0/"
    "ots-9.3.0-Linux.zip"
)
OTS_ARCHIVE_BYTES = 3_803_247
OTS_ARCHIVE_SHA256 = "1caab4037806688203efd124b97443694794ca69a3dddd9a42b4833a4f8c4967"
OTS_BINARY_BYTES = 973_272
OTS_BINARY_SHA256 = "cab3c8d1b83a1745cb38672a899474411e4aaa98bad6f4ac6066a20a42622457"
OTS_IDEMPOTENT_BYTES = 2_025_944
OTS_IDEMPOTENT_SHA256 = "ae1e5c891ad3d344a3541db84a7eb673b141c7e827dedc538d0486ca49a06094"

FONTTOOLS_URL = (
    "https://files.pythonhosted.org/packages/c7/93/"
    "0dd45cd283c32dea1545151d8c3637b4b8c53cdb3a625aeb2885b184d74d/"
    "fonttools-4.60.1-py3-none-any.whl"
)
FONTTOOLS_BYTES = 1_143_175
FONTTOOLS_SHA256 = "906306ac7afe2156fcf0042173d6ebbb05416af70f6b370967b47f8f00103bbb"
BROTLI_URL = (
    "https://files.pythonhosted.org/packages/ab/fb/"
    "0517cea182219d6768113a38167ef6d4eb157a033178cc938033a552ed6d/"
    "Brotli-1.1.0-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl"
)
BROTLI_BYTES = 2_919_252
BROTLI_SHA256 = "d0c5516f0aed654134a2fc936325cc2e642f8a0e096d075209672eb321cff408"

ARCHIVE_MEMBERS = {
    "ots-9.3.0-Linux/": (0, "directory"),
    "ots-9.3.0-Linux/ots-side-by-side": (2_025_944, "file"),
    "ots-9.3.0-Linux/ots-sanitize": (OTS_BINARY_BYTES, "file"),
    "ots-9.3.0-Linux/ots-idempotent": (OTS_IDEMPOTENT_BYTES, "file"),
    "ots-9.3.0-Linux/ots-perf": (965_080, "file"),
    "ots-9.3.0-Linux/ots-validator-checker": (2_025_944, "file"),
}

MAX_WOFF2_BYTES = 57_344
MAX_SFNT_BYTES = 188_416
MAX_OTS_OUTPUT_BYTES = 192_512
OTS_OUTPUT_CONTAINER_PATH = "/output/sanitized.sfnt"
MAX_TABLES = 20
MAX_GLYPHS = 520
MAX_SCRATCH_BYTES = 1_048_576
MAX_STDERR_BYTES = 16_384
MAX_HOST_OUTPUT = 8_192
MEMORY_LIMIT_BYTES = 128 * 1024 * 1024
CPU_LIMIT_SECONDS = 5
SIGXCPU_EXIT_CODE = 128 + 24  # Linux x86_64 signal number for SIGXCPU.
SIGKILL_EXIT_CODE = 128 + 9  # Linux x86_64 signal number for the CPU hard limit.
WALL_LIMIT_SECONDS = 8.0

REDIRECT_HOSTS = {
    "github.com",
    "release-assets.githubusercontent.com",
    "objects.githubusercontent.com",
    "files.pythonhosted.org",
}

# x86_64 Linux syscall numbers. A runner on any other architecture is rejected.
DENIED_SYSCALLS = frozenset(
    {
        16,  # ioctl: no inherited terminal or device-control escape
        41,  # socket
        42,  # connect
        43,  # accept
        44,  # sendto
        45,  # recvfrom
        46,  # sendmsg
        47,  # recvmsg
        48,  # shutdown
        49,  # bind
        50,  # listen
        51,  # getsockname
        52,  # getpeername
        53,  # socketpair
        54,  # setsockopt
        55,  # getsockopt
        56,  # clone
        57,  # fork
        58,  # vfork
        101,  # ptrace
        155,  # pivot_root
        157,  # prctl
        165,  # mount
        166,  # umount2
        248,  # add_key
        249,  # request_key
        250,  # keyctl
        272,  # unshare
        288,  # accept4
        298,  # perf_event_open
        299,  # recvmmsg
        307,  # sendmmsg
        308,  # setns
        317,  # seccomp
        321,  # bpf
        323,  # userfaultfd
        425,  # io_uring_setup
        435,  # clone3
    }
)

AUDIT_ARCH_X86_64 = 0xC000003E
SECCOMP_RET_KILL_PROCESS = 0x80000000
SECCOMP_RET_ERRNO = 0x00050000
SECCOMP_RET_ALLOW = 0x7FFF0000
EPERM_ACTION = SECCOMP_RET_ERRNO | errno.EPERM


class PreflightError(RuntimeError):
    """A required integrity or behavioral assertion failed."""


class BlockedError(RuntimeError):
    """The runner cannot provide a required isolation primitive."""


class IntegrityError(PreflightError):
    """An artifact did not pass a pre-execution integrity gate."""


@dataclass(frozen=True)
class ProcessResult:
    returncode: int | None
    child_exit_code: int | None
    stdout: bytes
    stderr: bytes
    timed_out: bool
    output_limit_hit: bool
    stderr_limit_hit: bool
    elapsed_seconds: float
    child_pid: int | None
    namespace_evidence: dict[str, tuple[str, str]] | None = None
    process_limits: dict[str, tuple[str, str]] | None = None
    open_fds: tuple[tuple[int, str], ...] | None = None


def _safe_text(value: object) -> str:
    text = str(value)
    text = re.sub(r"https?://[^\s]+", "<URL>", text)
    text = re.sub(r"(?i)(token|secret|password|authorization)=([^&\s]+)", r"\1=<REDACTED>", text)
    text = re.sub(r"(?i)[A-Z]:\\Users\\[^\\\s]+(?:\\[^\s:]*)*", "<HOST_PATH>", text)
    text = re.sub(r"/(?:home|runner)/[^\s:]+", "<HOST_PATH>", text)
    text = "".join(char if char in "\t\n\r" or ord(char) >= 32 else "?" for char in text)
    return text[:2_000]


def _safe_diagnostic(value: object) -> str:
    text = _safe_text(value)
    text = re.sub(r"(?<![A-Za-z0-9_])/(?:[^\s:/]+/)*[^\s:/]+", "<HOST_PATH>", text)
    return text[:2_000]


def _safe_value(value: object) -> object:
    if isinstance(value, dict):
        return {str(key): _safe_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_safe_value(item) for item in value]
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return _safe_text(value)


def emit(event: str, **fields: object) -> None:
    payload = {"event": event, **{key: _safe_value(value) for key, value in fields.items()}}
    print("C1_CI_001 " + json.dumps(payload, ensure_ascii=True, sort_keys=True), flush=True)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_artifact(path: Path, expected_size: int, expected_sha256: str) -> tuple[int, str]:
    size = path.stat().st_size
    digest = sha256_file(path)
    if size != expected_size or digest != expected_sha256:
        raise IntegrityError("artifact_size_or_sha256_mismatch")
    return size, digest


def execute_only_after_verification(
    path: Path,
    expected_size: int,
    expected_sha256: str,
    executor: Callable[[Path], object],
) -> object:
    verify_artifact(path, expected_size, expected_sha256)
    return executor(path)


class HTTPSOnlyRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, file_pointer, code, message, headers, new_url):
        parsed = urllib.parse.urlsplit(new_url)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https" or host not in REDIRECT_HOSTS or parsed.username or parsed.password:
            raise IntegrityError("redirect_scheme_or_host_rejected")
        return super().redirect_request(request, file_pointer, code, message, headers, new_url)


def download_fixed(
    url: str,
    destination: Path,
    expected_size: int,
    expected_sha256: str,
    allowed_hosts: set[str],
    label: str,
) -> tuple[int, str]:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in allowed_hosts:
        raise IntegrityError("pinned_url_scheme_or_host_rejected")
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "goodz-web-imp-004-c1-ci-001/1"},
        method="GET",
    )
    opener = urllib.request.build_opener(HTTPSOnlyRedirect())
    total = 0
    try:
        with opener.open(request, timeout=20) as response:
            final_url = urllib.parse.urlsplit(response.geturl())
            if (
                final_url.scheme != "https"
                or (final_url.hostname or "").lower() not in allowed_hosts
                or final_url.username
                or final_url.password
            ):
                raise IntegrityError("final_download_host_rejected")
            declared = response.headers.get("Content-Length")
            if declared is not None and declared.isdigit() and int(declared) > expected_size:
                raise IntegrityError("download_declared_size_exceeded")
            with destination.open("xb") as output:
                while True:
                    chunk = response.read(64 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > expected_size:
                        raise IntegrityError("download_size_limit_exceeded")
                    output.write(chunk)
    except IntegrityError:
        raise
    except (OSError, urllib.error.URLError, TimeoutError):
        raise PreflightError("pinned_download_failed") from None
    if total != expected_size:
        raise IntegrityError("download_size_mismatch")
    result = verify_artifact(destination, expected_size, expected_sha256)
    emit(
        "download_verified",
        artifact=label,
        bytes=result[0],
        sha256=result[1],
        final_host=(final_url.hostname or "").lower(),
        redirects_require_https=True,
    )
    return result


def _zip_name_is_safe(name: str) -> bool:
    if not name or "\\" in name or "\x00" in name or name.startswith("/"):
        return False
    raw_name = name[:-1] if name.endswith("/") else name
    parts = raw_name.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        return False
    if parts and re.match(r"^[A-Za-z]:", parts[0]):
        return False
    return True


def validate_zip_layout(
    archive_path: Path,
    expected_members: dict[str, tuple[int, str]],
    *,
    maximum_uncompressed_bytes: int,
    maximum_members: int = 128,
) -> dict[str, zipfile.ZipInfo]:
    try:
        archive = zipfile.ZipFile(archive_path, "r")
    except (OSError, zipfile.BadZipFile):
        raise IntegrityError("archive_container_invalid") from None
    with archive:
        infos = archive.infolist()
        if not infos or len(infos) > maximum_members:
            raise IntegrityError("archive_member_count_rejected")
        names: set[str] = set()
        normalized_names: set[str] = set()
        total = 0
        found: dict[str, zipfile.ZipInfo] = {}
        for info in infos:
            if not _zip_name_is_safe(info.filename) or info.filename in names:
                raise IntegrityError("archive_path_or_duplicate_rejected")
            names.add(info.filename)
            normalized = info.filename.rstrip("/").casefold()
            if normalized in normalized_names:
                raise IntegrityError("archive_path_collision_rejected")
            normalized_names.add(normalized)
            expected = expected_members.get(info.filename)
            if expected is None:
                raise IntegrityError("archive_unexpected_member")
            expected_size, expected_kind = expected
            is_dir = info.is_dir()
            mode = (info.external_attr >> 16) & 0xFFFF
            file_type = stat.S_IFMT(mode)
            kind = "directory" if is_dir else "file"
            if (
                kind != expected_kind
                or info.file_size != expected_size
                or (file_type not in {0, stat.S_IFDIR} if is_dir else file_type not in {0, stat.S_IFREG})
                or info.flag_bits & 0x1
            ):
                raise IntegrityError("archive_member_type_or_size_rejected")
            total += info.file_size
            if total > maximum_uncompressed_bytes:
                raise IntegrityError("archive_expansion_limit_exceeded")
            found[info.filename] = info
        if names != set(expected_members):
            raise IntegrityError("archive_member_set_incomplete")
        # Decompress and CRC-check only after the digest, exact names and sizes pass.
        try:
            for info in infos:
                with archive.open(info, "r") as source:
                    consumed = 0
                    while True:
                        chunk = source.read(64 * 1024)
                        if not chunk:
                            break
                        consumed += len(chunk)
                        if consumed > info.file_size:
                            raise IntegrityError("archive_member_expansion_mismatch")
                    if consumed != info.file_size:
                        raise IntegrityError("archive_member_crc_or_size_invalid")
        except (zipfile.BadZipFile, RuntimeError, OSError):
            raise IntegrityError("archive_member_crc_or_size_invalid") from None
        return found


def extract_verified_member(
    archive_path: Path,
    info: zipfile.ZipInfo,
    destination: Path,
    expected_size: int,
    expected_sha256: str,
) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            with archive.open(info, "r") as source, destination.open("xb") as output:
                while True:
                    chunk = source.read(64 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > expected_size:
                        raise IntegrityError("executable_expansion_limit_exceeded")
                    digest.update(chunk)
                    output.write(chunk)
    except IntegrityError:
        destination.unlink(missing_ok=True)
        raise
    except (OSError, zipfile.BadZipFile, RuntimeError):
        destination.unlink(missing_ok=True)
        raise IntegrityError("executable_extraction_failed") from None
    result = (size, digest.hexdigest())
    if result != (expected_size, expected_sha256):
        destination.unlink(missing_ok=True)
        raise IntegrityError("executable_size_or_sha256_mismatch")
    destination.chmod(0o555)
    return result


def validate_elf_x86_64(path: Path) -> tuple[str, str | None]:
    data = path.read_bytes()
    if (
        len(data) < 64
        or data[:4] != b"\x7fELF"
        or data[4] != 2
        or data[5] != 1
        or struct.unpack_from("<H", data, 18)[0] != 62
    ):
        raise IntegrityError("ots_elf_architecture_rejected")
    if b"9.3.0" not in data:
        raise IntegrityError("ots_version_marker_missing")
    phoff = struct.unpack_from("<Q", data, 32)[0]
    phentsize = struct.unpack_from("<H", data, 54)[0]
    phnum = struct.unpack_from("<H", data, 56)[0]
    if phentsize < 56 or phnum > 128 or phoff + phentsize * phnum > len(data):
        raise IntegrityError("ots_elf_program_headers_invalid")
    interpreter = None
    for index in range(phnum):
        entry = data[phoff + index * phentsize : phoff + (index + 1) * phentsize]
        p_type, _, p_offset, _, _, p_filesz, _, _ = struct.unpack_from("<IIQQQQQQ", entry)
        if p_type == 3:
            if p_filesz < 2 or p_filesz > 512 or p_offset + p_filesz > len(data):
                raise IntegrityError("ots_elf_interpreter_invalid")
            raw = data[p_offset : p_offset + p_filesz].split(b"\0", 1)[0]
            try:
                interpreter = raw.decode("ascii")
            except UnicodeDecodeError:
                raise IntegrityError("ots_elf_interpreter_invalid") from None
            if not interpreter.startswith("/"):
                raise IntegrityError("ots_elf_interpreter_invalid")
            break
    return "x86_64", interpreter


def validate_wheel(path: Path, expected_size: int, expected_sha256: str, distribution: str) -> Path:
    verify_artifact(path, expected_size, expected_sha256)
    root = path.parent / (distribution.lower() + "-extracted")
    root.mkdir(mode=0o700)
    metadata_text = None
    license_texts: list[str] = []
    try:
        with zipfile.ZipFile(path, "r") as archive:
            infos = archive.infolist()
            if not infos or len(infos) > 2_000:
                raise IntegrityError("wheel_member_count_rejected")
            seen: set[str] = set()
            normalized_names: set[str] = set()
            total = 0
            for info in infos:
                if not _zip_name_is_safe(info.filename) or info.filename in seen:
                    raise IntegrityError("wheel_path_or_duplicate_rejected")
                seen.add(info.filename)
                normalized = info.filename.rstrip("/").casefold()
                if normalized in normalized_names:
                    raise IntegrityError("wheel_path_collision_rejected")
                normalized_names.add(normalized)
                mode = (info.external_attr >> 16) & 0xFFFF
                file_type = stat.S_IFMT(mode)
                if info.is_dir():
                    if file_type not in {0, stat.S_IFDIR}:
                        raise IntegrityError("wheel_directory_type_rejected")
                elif file_type not in {0, stat.S_IFREG}:
                    raise IntegrityError("wheel_special_file_rejected")
                total += info.file_size
                if info.file_size > 10 * 1024 * 1024 or total > 30 * 1024 * 1024:
                    raise IntegrityError("wheel_expansion_limit_exceeded")
            for info in infos:
                target = root.joinpath(*PurePosixPath(info.filename).parts)
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                content = bytearray()
                with archive.open(info, "r") as source, target.open("xb") as output:
                    while True:
                        chunk = source.read(64 * 1024)
                        if not chunk:
                            break
                        content.extend(chunk)
                        output.write(chunk)
                if len(content) != info.file_size:
                    raise IntegrityError("wheel_member_size_mismatch")
                if info.filename.endswith(".dist-info/METADATA"):
                    metadata_text = bytes(content).decode("utf-8", errors="strict")
                if PurePosixPath(info.filename).name.upper() in {
                    "LICENSE",
                    "LICENSE.TXT",
                    "COPYING",
                    "COPYING.TXT",
                }:
                    license_texts.append(bytes(content).decode("utf-8", errors="replace"))
    except IntegrityError:
        shutil.rmtree(root, ignore_errors=True)
        raise
    except (OSError, UnicodeError, zipfile.BadZipFile, RuntimeError):
        shutil.rmtree(root, ignore_errors=True)
        raise IntegrityError("wheel_container_or_metadata_invalid") from None
    if metadata_text is None:
        shutil.rmtree(root, ignore_errors=True)
        raise IntegrityError("wheel_metadata_missing")
    metadata_fields = {}
    for line in metadata_text.splitlines():
        if ":" in line and not line[:1].isspace():
            key, value = line.split(":", 1)
            metadata_fields.setdefault(key.strip().lower(), []).append(value.strip())
    expected_identity = {
        "fonttools": ("fonttools", "4.60.1"),
        "brotli": ("brotli", "1.1.0"),
    }.get(distribution.casefold())
    observed_name = (metadata_fields.get("name") or [""])[0].casefold()
    observed_version = (metadata_fields.get("version") or [""])[0]
    if expected_identity is None or (observed_name, observed_version) != expected_identity:
        shutil.rmtree(root, ignore_errors=True)
        raise IntegrityError("wheel_name_or_version_metadata_mismatch")
    license_fields = metadata_fields.get("license-expression", []) + metadata_fields.get("license", [])
    if not any(re.fullmatch(r"(?i)MIT", value) for value in license_fields):
        shutil.rmtree(root, ignore_errors=True)
        raise IntegrityError("wheel_license_metadata_not_mit")
    def mit_license_text(text: str) -> bool:
        normalized = text.lower()
        return "mit license" in normalized or (
            "permission is hereby granted, free of charge" in normalized
            and "the software is provided \"as is\"" in normalized
        )

    if not any(mit_license_text(text) for text in license_texts):
        shutil.rmtree(root, ignore_errors=True)
        raise IntegrityError("wheel_mit_license_text_missing")
    emit(
        "helper_wheel_verified",
        distribution=distribution,
        version="4.60.1" if distribution == "fontTools" else "1.1.0",
        license="MIT",
        metadata="verified",
        license_text="present",
        bytes=expected_size,
        sha256=expected_sha256,
    )
    return root


def seccomp_instructions() -> list[tuple[int, int, int, int]]:
    # struct sock_filter: unsigned short code; unsigned char jt, jf; unsigned int k.
    instructions = [
        (0x20, 0, 0, 4),  # BPF_LD | BPF_W | BPF_ABS, seccomp_data.arch
        (0x15, 1, 0, AUDIT_ARCH_X86_64),  # BPF_JMP | BPF_JEQ | BPF_K
        (0x06, 0, 0, SECCOMP_RET_KILL_PROCESS),  # BPF_RET | BPF_K
        (0x20, 0, 0, 0),  # seccomp_data.nr
        (0x45, 0, 1, 0x40000000),  # BPF_JSET: x32 ABI numbers are never accepted
        (0x06, 0, 0, SECCOMP_RET_KILL_PROCESS),
    ]
    for syscall_number in sorted(DENIED_SYSCALLS):
        instructions.append((0x15, 0, 1, syscall_number))
        instructions.append((0x06, 0, 0, EPERM_ACTION))
    instructions.append((0x06, 0, 0, SECCOMP_RET_ALLOW))
    return instructions


def seccomp_bytes() -> bytes:
    return b"".join(struct.pack("=HBBI", *instruction) for instruction in seccomp_instructions())


def _install_seccomp_in_child() -> None:
    if resource is None:
        os._exit(96)
    instructions = seccomp_instructions()

    class SockFilter(ctypes.Structure):
        _fields_ = [
            ("code", ctypes.c_ushort),
            ("jt", ctypes.c_ubyte),
            ("jf", ctypes.c_ubyte),
            ("k", ctypes.c_uint),
        ]

    class SockFprog(ctypes.Structure):
        _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.POINTER(SockFilter))]

    filter_array = (SockFilter * len(instructions))(
        *(SockFilter(code, jt, jf, value) for code, jt, jf, value in instructions)
    )
    program = SockFprog(len(instructions), filter_array)
    libc = ctypes.CDLL(None, use_errno=True)
    libc.prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]
    libc.prctl.restype = ctypes.c_int
    if libc.prctl(38, 1, 0, 0, 0) != 0:  # PR_SET_NO_NEW_PRIVS
        os._exit(97)
    if libc.prctl(22, 2, ctypes.addressof(program), 0, 0) != 0:  # PR_SET_SECCOMP
        os._exit(98)


def _set_child_limits() -> None:
    if resource is None:
        os._exit(95)
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT_BYTES, MEMORY_LIMIT_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT_SECONDS, CPU_LIMIT_SECONDS))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_OTS_OUTPUT_BYTES, MAX_OTS_OUTPUT_BYTES))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    _install_seccomp_in_child()


GENERATOR_SOURCE = r"""
import sys
from pathlib import Path

sys.stdout.buffer.write(b"READY\n")
sys.stdout.buffer.flush()
if sys.stdin.buffer.read(3) != b"GO\n":
    raise SystemExit(71)

helper_root = Path(sys.argv[1])
output_path = Path(sys.argv[2])
sys.path.insert(0, str(helper_root))

try:
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    glyph_order = [".notdef", "space", "A"]
    builder = FontBuilder(unitsPerEm=1000, isTTF=True)
    builder.setupGlyphOrder(glyph_order)
    builder.setupCharacterMap({32: "space", 65: "A"})

    glyphs = {}
    for name in glyph_order:
        pen = TTGlyphPen(None)
        if name == "A":
            pen.moveTo((60, 0))
            pen.lineTo((300, 700))
            pen.lineTo((540, 0))
            pen.closePath()
        glyphs[name] = pen.glyph()

    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({name: (600, 0) for name in glyph_order})
    builder.setupHorizontalHeader(ascent=800, descent=-200)
    builder.setupNameTable(
        {
            "familyName": "Synthetic CI Fixture",
            "styleName": "Regular",
            "uniqueFontIdentifier": "GOODZ-C1-CI-001-SYNTHETIC-1",
            "fullName": "Synthetic CI Fixture Regular",
            "psName": "Synthetic-CI-Fixture-Regular",
            "version": "Version 1.000",
        }
    )
    builder.setupOS2(
        sTypoAscender=800,
        sTypoDescender=-200,
        usWinAscent=800,
        usWinDescent=200,
        sxHeight=500,
        sCapHeight=700,
    )
    builder.setupPost()
    builder.setupMaxp()
    font = builder.font
    font["head"].created = 2082844800
    font["head"].modified = 2082844800
    font["head"].fontRevision = 1.0
    font.flavor = "woff2"
    font.save(output_path)
    sys.stdout.buffer.write(output_path.read_bytes())
    sys.stdout.buffer.flush()
except Exception as error:
    sys.stderr.write("synthetic_generator_failed " + type(error).__name__ + "\n")
    raise SystemExit(2)
"""


LIMIT_PROBE_SOURCE = r"""
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static int network_probe(void) {
  int fd = socket(AF_INET, SOCK_STREAM, 0);
  if (fd < 0) {
    if (errno == EPERM) {
      puts("NETWORK_BLOCKED syscall=socket errno=EPERM");
      return 0;
    }
    return 31;
  }
  struct sockaddr_in address;
  memset(&address, 0, sizeof(address));
  address.sin_family = AF_INET;
  address.sin_port = htons(443);
  inet_pton(AF_INET, "1.1.1.1", &address.sin_addr);
  int result = connect(fd, (struct sockaddr *)&address, sizeof(address));
  int saved = errno;
  close(fd);
  if (result < 0 && saved == EPERM) {
    puts("NETWORK_BLOCKED syscall=connect errno=EPERM");
    return 0;
  }
  puts("NETWORK_NOT_BLOCKED");
  return 32;
}

int main(int argc, char **argv) {
  if (argc != 2) return 90;
  if (strcmp(argv[1], "network") == 0) return network_probe();
  if (strcmp(argv[1], "fork") == 0) {
    pid_t child = fork();
    if (child < 0 && errno == EPERM) {
      puts("DESCENDANT_BLOCKED syscall=fork errno=EPERM");
      return 0;
    }
    if (child == 0) _exit(91);
    if (child > 0) {
      kill(child, SIGKILL);
      waitpid(child, NULL, 0);
    }
    return 92;
  }
  if (strcmp(argv[1], "memory") == 0) {
    void *memory = mmap(NULL, 256u * 1024u * 1024u, PROT_READ | PROT_WRITE,
                        MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (memory == MAP_FAILED && errno == ENOMEM) {
      puts("MEMORY_LIMIT_ENFORCED request_bytes=268435456");
      return 0;
    }
    if (memory != MAP_FAILED) munmap(memory, 256u * 1024u * 1024u);
    puts("MEMORY_LIMIT_NOT_ENFORCED");
    return 93;
  }
  if (strcmp(argv[1], "cpu") == 0) {
    volatile uint64_t value = 1;
    for (;;) value = value * 3u + 1u;
  }
  if (strcmp(argv[1], "sleep") == 0) {
    struct timespec delay = {30, 0};
    nanosleep(&delay, NULL);
    puts("SLEEP_COMPLETED");
    return 94;
  }
  if (strcmp(argv[1], "fail") == 0) {
    puts("SYNTHETIC_CHILD_FAILURE");
    return 7;
  }
  if (strcmp(argv[1], "output") == 0) {
    unsigned char block[4096];
    memset(block, 'X', sizeof(block));
    size_t total = 0;
    while (total < 256u * 1024u) {
      ssize_t written = write(STDOUT_FILENO, block, sizeof(block));
      if (written <= 0) return 95;
      total += (size_t)written;
    }
    return 0;
  }
  if (strcmp(argv[1], "output-file") == 0) {
    static const char payload[] = "SYNTHETIC_OUTPUT_MOUNT_OK";
    int fd = open("/output/sanitized.sfnt", O_WRONLY | O_TRUNC | O_CLOEXEC);
    if (fd < 0) return 35;
    ssize_t written = write(fd, payload, sizeof(payload) - 1);
    int close_result = close(fd);
    if (written != (ssize_t)(sizeof(payload) - 1) || close_result != 0) return 36;
    fd = open("/output/should-not-create", O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC, 0600);
    if (fd >= 0) {
      close(fd);
      unlink("/output/should-not-create");
      puts("OUTPUT_SIBLING_WRITE_ALLOWED");
      return 37;
    }
    if (errno != EROFS) return 38;
    puts("OUTPUT_FILE_WRITE_OK_OUTPUT_SIBLING_BLOCKED");
    return 0;
  }
  return 96;
}
"""


def run_bounded_host(
    command: list[str],
    *,
    timeout_seconds: float,
    output_limit: int,
    env: dict[str, str] | None = None,
    install_limits: bool = False,
) -> ProcessResult:
    start = time.monotonic()
    try:
        process = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            close_fds=True,
            start_new_session=True,
            preexec_fn=_set_child_limits if install_limits else None,
        )
    except OSError:
        raise PreflightError("bounded_host_process_start_failed") from None
    return _collect_process(
        process,
        start,
        timeout_seconds=timeout_seconds,
        stdout_limit=output_limit,
        stderr_limit=MAX_STDERR_BYTES,
        status_file=None,
    )


def _parse_status(status_file) -> tuple[int | None, int | None]:
    try:
        raw = os.pread(status_file.fileno(), 8_192, 0)
    except OSError:
        return None, None
    child_pid = None
    exit_code = None
    for line in raw.splitlines():
        try:
            item = json.loads(line)
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        if isinstance(item.get("child-pid"), int):
            child_pid = item["child-pid"]
        if isinstance(item.get("exit-code"), int):
            exit_code = item["exit-code"]
    return child_pid, exit_code


def _kill_process_group(process: subprocess.Popen) -> None:
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except OSError:
        try:
            process.kill()
        except OSError:
            pass


def _collect_process(
    process: subprocess.Popen,
    start: float,
    *,
    timeout_seconds: float,
    stdout_limit: int,
    stderr_limit: int,
    status_file,
    child_pid: int | None = None,
) -> ProcessResult:
    stdout_data = bytearray()
    stderr_data = bytearray()
    output_limit_hit = False
    stderr_limit_hit = False
    timed_out = False
    selector = selectors.DefaultSelector()
    streams = []
    for name, stream in (("stdout", process.stdout), ("stderr", process.stderr)):
        if stream is not None:
            os.set_blocking(stream.fileno(), False)
            selector.register(stream, selectors.EVENT_READ, name)
            streams.append(stream)

    deadline = start + timeout_seconds
    while selector.get_map() or process.poll() is None:
        now = time.monotonic()
        if now >= deadline and process.poll() is None:
            timed_out = True
            _kill_process_group(process)
        events = selector.select(0.05 if not timed_out else 0.01)
        for key, _ in events:
            name = key.data
            stream = key.fileobj
            remaining = (
                stdout_limit - len(stdout_data)
                if name == "stdout"
                else stderr_limit - len(stderr_data)
            )
            try:
                chunk = os.read(stream.fileno(), min(8_192, max(1, remaining + 1)))
            except BlockingIOError:
                continue
            except OSError:
                chunk = b""
            if not chunk:
                try:
                    selector.unregister(stream)
                except (KeyError, ValueError):
                    pass
                stream.close()
                continue
            if name == "stdout":
                if len(chunk) > remaining:
                    output_limit_hit = True
                    _kill_process_group(process)
                else:
                    stdout_data.extend(chunk)
            else:
                if len(chunk) > remaining:
                    stderr_limit_hit = True
                    _kill_process_group(process)
                else:
                    stderr_data.extend(chunk)
        if process.poll() is not None and selector.get_map():
            # Continue draining only the already bounded pipes.
            continue
        if process.poll() is not None and not selector.get_map():
            break
        if (output_limit_hit or stderr_limit_hit or timed_out) and process.poll() is None:
            _kill_process_group(process)
    try:
        process.wait(timeout=2)
    except subprocess.TimeoutExpired:
        _kill_process_group(process)
        process.wait(timeout=2)
    if status_file is not None:
        status_child, child_exit = _parse_status(status_file)
        child_pid = child_pid or status_child
    else:
        child_exit = process.returncode if process.returncode is not None and process.returncode >= 0 else None
    return ProcessResult(
        returncode=process.returncode,
        child_exit_code=child_exit,
        stdout=bytes(stdout_data),
        stderr=bytes(stderr_data),
        timed_out=timed_out,
        output_limit_hit=output_limit_hit,
        stderr_limit_hit=stderr_limit_hit,
        elapsed_seconds=time.monotonic() - start,
        child_pid=child_pid,
    )


def _read_bwrap_child_pid(status_file, process: subprocess.Popen, timeout: float) -> int:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        child_pid, _ = _parse_status(status_file)
        if child_pid is not None:
            return child_pid
        if process.poll() is not None:
            break
        time.sleep(0.02)
    raise BlockedError("bubblewrap_did_not_start_isolated_child")


def _open_fd_inventory(pid: int) -> tuple[tuple[int, str], ...]:
    """Read a stable, bounded inventory of descriptors held by the blocked sandbox child."""
    directory = Path(f"/proc/{pid}/fd")
    previous: tuple[tuple[int, str], ...] | None = None
    for _ in range(5):
        current = []
        try:
            paths = list(directory.iterdir())
            if any(not path.name.isdecimal() for path in paths):
                raise BlockedError("sandbox_fd_inventory_invalid_entry")
            paths.sort(key=lambda item: int(item.name))
            if len(paths) > 32:
                raise BlockedError("sandbox_fd_inventory_exceeds_rlimit")
            for path in paths:
                current.append((int(path.name), os.readlink(path)))
        except FileNotFoundError:
            time.sleep(0.01)
            continue
        except OSError:
            raise BlockedError("sandbox_fd_inventory_unavailable") from None
        inventory = tuple(current)
        if inventory == previous:
            return inventory
        previous = inventory
        time.sleep(0.01)
    raise BlockedError("sandbox_fd_inventory_unstable")


def _namespace_ids(pid: int) -> dict[str, str]:
    names = ("user", "pid", "net", "ipc", "uts", "mnt")
    result = {}
    try:
        for name in names:
            result[name] = os.readlink(f"/proc/{pid}/ns/{name}")
    except OSError:
        raise BlockedError("sandbox_namespace_evidence_unavailable") from None
    return result


def _verify_namespace_separation(pid: int) -> dict[str, tuple[str, str]]:
    parent = _namespace_ids("self")
    child = _namespace_ids(pid)
    differences = {}
    for name in ("user", "pid", "net", "ipc", "uts", "mnt"):
        if child[name] == parent[name]:
            raise BlockedError("sandbox_namespace_not_separated_" + name)
        differences[name] = (parent[name], child[name])
    return differences


def _parse_proc_limits(
    pid: int, *, cpu_soft_seconds: int = CPU_LIMIT_SECONDS, cpu_hard_seconds: int = CPU_LIMIT_SECONDS
) -> dict[str, tuple[str, str]]:
    try:
        lines = Path(f"/proc/{pid}/limits").read_text(encoding="ascii").splitlines()
    except OSError:
        raise BlockedError("sandbox_resource_limits_not_observable") from None
    expected = {
        "Max cpu time": (str(cpu_soft_seconds), "seconds"),
        "Max file size": (str(MAX_OTS_OUTPUT_BYTES), "bytes"),
        "Max open files": ("32", "files"),
        "Max address space": (str(MEMORY_LIMIT_BYTES), "bytes"),
    }
    observed = {}
    for label, (limit, units) in expected.items():
        match = next((line for line in lines if line.startswith(label)), None)
        if match is None:
            raise BlockedError("sandbox_resource_limit_missing_" + label.lower().replace(" ", "_"))
        fields = match.split()
        expected_limits = (
            [str(cpu_soft_seconds), str(cpu_hard_seconds)]
            if label == "Max cpu time"
            else [limit, limit]
        )
        if len(fields) < 5 or fields[-1] != units or fields[-3:-1] != expected_limits:
            raise BlockedError("sandbox_resource_limit_wrong_" + label.lower().replace(" ", "_"))
        observed[label] = (fields[-3], fields[-2])
    return observed


def _create_ots_output_file(temp_root: Path) -> Path:
    """Create one bounded, host-readable file for OTS's sanitized output."""
    output_path = None
    try:
        root = Path(temp_root).resolve(strict=True)
        if not root.is_dir():
            raise BlockedError("ots_output_temp_root_invalid")
        fd, name = tempfile.mkstemp(prefix="ots-output-", dir=root)
        output_path = Path(name)
        try:
            if sys.platform == "linux":
                os.fchmod(fd, 0o622)
        finally:
            os.close(fd)
        info = output_path.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1
            or output_path.resolve(strict=True).parent != root
            or (sys.platform == "linux" and not info.st_mode & stat.S_IWOTH)
        ):
            raise BlockedError("ots_output_file_preparation_failed")
        return output_path
    except BlockedError:
        if output_path is not None:
            output_path.unlink(missing_ok=True)
        raise
    except OSError:
        if output_path is not None:
            output_path.unlink(missing_ok=True)
        raise BlockedError("ots_output_file_preparation_failed") from None


def _validate_ots_output_file(output_path: Path, temp_root: Path) -> None:
    try:
        root = Path(temp_root).resolve(strict=True)
        info = output_path.lstat()
        resolved = output_path.resolve(strict=True)
    except OSError:
        raise BlockedError("ots_output_file_unavailable") from None
    if (
        not root.is_dir()
        or not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or resolved.parent != root
        or (sys.platform == "linux" and not info.st_mode & stat.S_IWOTH)
    ):
        raise BlockedError("ots_output_file_not_private_single_file")


def _read_ots_output_file(output_path: Path) -> bytes:
    try:
        path_info = output_path.lstat()
        if not stat.S_ISREG(path_info.st_mode) or path_info.st_nlink != 1:
            raise IntegrityError("ots_output_file_not_regular")
        flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(output_path, flags)
        with os.fdopen(fd, "rb") as handle:
            info = os.fstat(handle.fileno())
            if (
                not stat.S_ISREG(info.st_mode)
                or info.st_nlink != 1
                or (info.st_dev, info.st_ino) != (path_info.st_dev, path_info.st_ino)
            ):
                raise IntegrityError("ots_output_file_changed_during_open")
            if info.st_size > MAX_OTS_OUTPUT_BYTES:
                raise IntegrityError("ots_output_file_limit_exceeded")
            data = handle.read(MAX_OTS_OUTPUT_BYTES + 1)
            if len(data) != info.st_size or len(data) > MAX_OTS_OUTPUT_BYTES:
                raise IntegrityError("ots_output_file_size_changed_or_exceeded")
            return data
    except IntegrityError:
        raise
    except OSError:
        raise IntegrityError("ots_output_file_missing_or_unreadable") from None


def _sandbox_base_command(
    *,
    bwrap: str,
    prlimit: str,
    seccomp_fd: int,
    status_fd: int,
    mounts: list[tuple[Path, str]],
    library_dirs: list[str],
    cpu_seconds: int,
    cpu_hard_seconds: int,
    ots_output_file: Path | None = None,
) -> list[str]:
    command = [
        prlimit,
        f"--as={MEMORY_LIMIT_BYTES}",
        f"--cpu={cpu_seconds}:{cpu_hard_seconds}",
        f"--fsize={MAX_OTS_OUTPUT_BYTES}",
        "--nofile=32",
        "--core=0",
        "--",
        bwrap,
        "--unshare-user",
        "--disable-userns",
        "--unshare-pid",
        "--unshare-net",
        "--unshare-ipc",
        "--unshare-uts",
        "--uid",
        "65534",
        "--gid",
        "65534",
        "--cap-drop",
        "ALL",
        "--as-pid-1",
        "--die-with-parent",
        "--tmpfs",
        "/",
    ]
    directories = {"/", "/proc", "/dev", "/scratch", "/input", "/ots", "/bin", "/probe"}
    for _, target in mounts:
        parent = PurePosixPath(target).parent
        while str(parent) not in {"/", "."}:
            directories.add(str(parent))
            parent = parent.parent
    if ots_output_file is not None:
        directories.add(str(PurePosixPath(OTS_OUTPUT_CONTAINER_PATH).parent))
    for directory in sorted(directories, key=lambda item: (item.count("/"), item)):
        if directory != "/":
            command.extend(["--dir", directory])
    command.extend(["--proc", "/proc", "--dev", "/dev"])
    command.extend(["--size", str(MAX_SCRATCH_BYTES), "--tmpfs", "/scratch"])
    command.extend(["--chmod", "1777", "/scratch"])
    for source, target in sorted(mounts, key=lambda item: item[1]):
        command.extend(["--ro-bind", str(source), target])
    if ots_output_file is not None:
        # Bubblewrap must create the target node while the root tmpfs is writable.
        # Make the parent DAC-writable so the probe distinguishes filesystem
        # read-only enforcement from a permission-only denial. The non-recursive
        # root remount leaves only this exact file bind writable.
        command.extend(["--chmod", "0733", "/output"])
        command.extend(["--bind", str(ots_output_file), OTS_OUTPUT_CONTAINER_PATH])
    command.extend(["--remount-ro", "/"])
    command.extend(
        [
            "--chdir",
            "/scratch",
            "--clearenv",
            "--setenv",
            "HOME",
            "/nonexistent",
            "--setenv",
            "PATH",
            "/ots:/bin:/probe",
            "--setenv",
            "LANG",
            "C",
            "--setenv",
            "LC_ALL",
            "C",
        ]
    )
    if library_dirs:
        command.extend(["--setenv", "LD_LIBRARY_PATH", ":".join(library_dirs)])
    command.extend(["--seccomp", str(seccomp_fd), "--json-status-fd", str(status_fd)])
    return command


def _wait_generator_ready(process: subprocess.Popen, deadline: float) -> None:
    if process.stdout is None:
        raise BlockedError("synthetic_generator_readiness_pipe_missing")
    expected = b"READY\n"
    observed = b""
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while len(observed) < len(expected):
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise BlockedError("synthetic_generator_readiness_timeout")
            chunk = os.read(process.stdout.fileno(), len(expected) - len(observed))
            observed += chunk
            if not chunk or not expected.startswith(observed):
                raise BlockedError("synthetic_generator_readiness_invalid")


def run_sandboxed(
    *,
    bwrap: str,
    prlimit: str,
    temp_root: Path,
    mounts: list[tuple[Path, str]],
    library_dirs: list[str],
    command: list[str],
    timeout_seconds: float = WALL_LIMIT_SECONDS,
    cpu_seconds: int = CPU_LIMIT_SECONDS,
    cpu_hard_seconds: int | None = None,
    stdout_limit: int = MAX_OTS_OUTPUT_BYTES,
    stderr_limit: int = MAX_STDERR_BYTES,
    barrier: bool = False,
    generator_readiness: bool = False,
    input_data: bytes = b"",
    ots_output_file: Path | None = None,
) -> ProcessResult:
    if generator_readiness and not barrier:
        raise BlockedError("synthetic_generator_requires_barrier")
    if cpu_hard_seconds is None:
        cpu_hard_seconds = cpu_seconds
    if not 1 <= cpu_seconds <= cpu_hard_seconds <= CPU_LIMIT_SECONDS:
        raise BlockedError("sandbox_cpu_limit_configuration_invalid")
    if ots_output_file is not None:
        _validate_ots_output_file(ots_output_file, temp_root)
        if any(
            target in {"/output", OTS_OUTPUT_CONTAINER_PATH}
            or target.startswith(OTS_OUTPUT_CONTAINER_PATH + "/")
            for _, target in mounts
        ):
            raise BlockedError("ots_output_mount_collision")
    with tempfile.TemporaryFile(dir=temp_root) as seccomp_file, tempfile.TemporaryFile(
        dir=temp_root
    ) as status_file:
        seccomp_file.write(seccomp_bytes())
        seccomp_file.flush()
        seccomp_file.seek(0)
        seccomp_fd = seccomp_file.fileno()
        status_fd = status_file.fileno()
        os.set_inheritable(seccomp_fd, True)
        os.set_inheritable(status_fd, True)
        bwrap_command = _sandbox_base_command(
            bwrap=bwrap,
            prlimit=prlimit,
            seccomp_fd=seccomp_fd,
            status_fd=status_fd,
            mounts=mounts,
            library_dirs=library_dirs,
            cpu_seconds=cpu_seconds,
            cpu_hard_seconds=cpu_hard_seconds,
            ots_output_file=ots_output_file,
        )
        bwrap_command.extend(["--", *command])
        start = time.monotonic()
        namespace_evidence = None
        process_limits = None
        open_fds = None
        try:
            process = subprocess.Popen(
                bwrap_command,
                stdin=subprocess.PIPE if barrier else subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                close_fds=True,
                pass_fds=(seccomp_fd, status_fd),
                start_new_session=True,
            )
        except OSError:
            raise BlockedError("bubblewrap_or_prlimit_start_failed") from None
        try:
            child_pid = _read_bwrap_child_pid(status_file, process, min(3.0, timeout_seconds))
            if barrier:
                if generator_readiness:
                    _wait_generator_ready(process, start + min(3.0, timeout_seconds))
                namespace_evidence = _verify_namespace_separation(child_pid)
                process_limits = _parse_proc_limits(
                    child_pid,
                    cpu_soft_seconds=cpu_seconds,
                    cpu_hard_seconds=cpu_hard_seconds,
                )
                open_fds = _open_fd_inventory(child_pid)
                if generator_readiness and [fd for fd, _ in open_fds] != [0, 1, 2]:
                    raise BlockedError("synthetic_generator_open_fd_check_failed")
                if process.stdin is None:
                    raise BlockedError("sandbox_barrier_pipe_missing")
                process.stdin.write(b"GO\n")
                process.stdin.flush()
                process.stdin.close()
            result = _collect_process(
                process,
                start,
                timeout_seconds=timeout_seconds,
                stdout_limit=stdout_limit,
                stderr_limit=stderr_limit,
                status_file=status_file,
                child_pid=child_pid,
            )
            if barrier:
                result = replace(
                    result,
                    namespace_evidence=namespace_evidence,
                    process_limits=process_limits,
                    open_fds=open_fds,
                )
        except Exception as error:
            _kill_process_group(process)
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)
            try:
                failure = _collect_process(
                    process,
                    start,
                    timeout_seconds=1.0,
                    stdout_limit=MAX_HOST_OUTPUT,
                    stderr_limit=MAX_HOST_OUTPUT,
                    status_file=status_file,
                    child_pid=None,
                )
                emit(
                    "sandbox_start_failure",
                    reason=type(error).__name__,
                    bwrap_diagnostic=_safe_text(failure.stderr.decode("utf-8", errors="replace")),
                )
            except Exception:
                emit("sandbox_start_failure", reason=type(error).__name__, bwrap_diagnostic="unavailable")
            raise
    if result.child_pid is None:
        raise BlockedError("sandbox_child_pid_unavailable")
    return result


def _wait_child_gone(pid: int | None, timeout: float = 2.0) -> bool:
    if pid is None:
        return False
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if not Path(f"/proc/{pid}").exists():
            return True
        try:
            status = Path(f"/proc/{pid}/stat").read_text(encoding="ascii")
            if re.match(r"^\d+ \(.*\) Z ", status):
                time.sleep(0.05)
                continue
        except OSError:
            return True
        time.sleep(0.02)
    return not Path(f"/proc/{pid}").exists()


def _readelf_metadata(readelf: str, path: Path) -> tuple[str | None, list[str]]:
    try:
        program_headers = subprocess.run(
            [readelf, "-lW", str(path)],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
        dynamic = subprocess.run(
            [readelf, "-dW", str(path)],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise BlockedError("readelf_unavailable_or_timed_out") from None
    if program_headers.returncode != 0:
        raise IntegrityError("verified_elf_program_header_parse_failed")
    if dynamic.returncode not in {0, 1}:
        raise IntegrityError("verified_elf_dynamic_parse_failed")
    interpreter_match = re.search(r"Requesting program interpreter:\s*([^\]]+)", program_headers.stdout)
    needed = re.findall(r"\(NEEDED\).*?\[([^\]]+)\]", dynamic.stdout)
    return (interpreter_match.group(1).strip() if interpreter_match else None), needed


def _python_shared_library_overrides() -> dict[str, Path]:
    libdir_value = sysconfig.get_config_var("LIBDIR")
    if not isinstance(libdir_value, str) or not libdir_value:
        raise BlockedError("python_runtime_library_dir_unavailable")
    prefix = Path(sys.base_prefix).resolve(strict=True)
    libdir = Path(libdir_value).resolve(strict=True)
    if not libdir.is_dir():
        raise BlockedError("python_runtime_library_dir_unavailable")
    try:
        libdir.relative_to(prefix)
    except ValueError:
        raise BlockedError("python_runtime_library_dir_outside_prefix") from None

    names = {
        value
        for key in ("INSTSONAME", "LDLIBRARY")
        if isinstance((value := sysconfig.get_config_var(key)), str) and value
    }
    if not names or any(
        Path(name).name != name
        or not re.fullmatch(r"libpython[0-9.]+\.so(?:\.[0-9.]+)*", name)
        for name in names
    ):
        raise BlockedError("python_runtime_library_name_invalid")

    libraries: dict[str, Path] = {}
    for name in sorted(names):
        candidate = libdir / name
        if not candidate.is_file():
            continue
        resolved = candidate.resolve(strict=True)
        if not resolved.is_file():
            raise BlockedError("python_runtime_library_path_missing")
        try:
            resolved.relative_to(prefix)
        except ValueError:
            raise BlockedError("python_runtime_library_outside_prefix") from None
        libraries[name] = candidate
    if not libraries:
        raise BlockedError("python_runtime_shared_library_unavailable")
    return libraries


def runtime_mounts(
    readelf: str,
    binaries: list[tuple[Path, str]],
    *,
    library_overrides: dict[str, Path] | None = None,
) -> tuple[list[tuple[Path, str]], list[str], list[tuple[str, str]]]:
    loader_result = subprocess.run(
        ["ldconfig", "-p"],
        check=False,
        capture_output=True,
        text=True,
        timeout=5,
    )
    if loader_result.returncode != 0:
        raise BlockedError("ldconfig_cache_unavailable")
    library_map: dict[str, str] = {}
    for line in loader_result.stdout.splitlines():
        match = re.match(r"\s*(\S+)\s+\(([^)]*)\)\s+=>\s+(/[^\s]+)", line)
        if match and ("x86-64" in match.group(2) or "x86_64" in match.group(2)):
            library_map.setdefault(match.group(1), match.group(3))
    explicit_libraries: dict[str, str] = {}
    for name, path in (library_overrides or {}).items():
        if Path(name).name != name or Path(path).name != name:
            raise BlockedError("runtime_library_override_invalid")
        if not path.is_absolute() or not path.is_file():
            raise BlockedError("runtime_library_override_missing")
        explicit_libraries[name] = str(path)
    targets: dict[str, Path] = {}
    pending = [path for path, _ in binaries]
    visited: set[Path] = set()
    library_names: set[str] = set()
    while pending:
        binary = pending.pop()
        resolved_binary = binary.resolve(strict=True)
        if resolved_binary in visited:
            continue
        visited.add(resolved_binary)
        interpreter, needed = _readelf_metadata(readelf, resolved_binary)
        if interpreter:
            interpreter_path = Path(interpreter)
            if not interpreter_path.is_file():
                raise BlockedError("elf_interpreter_missing")
            targets[interpreter] = interpreter_path.resolve(strict=True)
        for name in needed:
            if name in {"linux-vdso.so.1", "linux-gate.so.1"}:
                continue
            library_names.add(name)
            selected = explicit_libraries.get(name) or library_map.get(name)
            if selected is None:
                raise BlockedError("runtime_library_missing_" + re.sub(r"[^A-Za-z0-9_.-]", "_", name))
            source = Path(selected)
            if not source.is_file():
                raise BlockedError("runtime_library_path_missing")
            targets[selected] = source.resolve(strict=True)
            pending.append(source.resolve(strict=True))
            if len(visited) + len(pending) > 128:
                raise BlockedError("runtime_dependency_graph_too_large")
    mounts = [(source, target) for target, source in targets.items()]
    library_dirs = sorted({str(Path(target).parent) for target in targets})
    hashes = []
    for target, source in sorted(targets.items()):
        hashes.append((Path(target).name, sha256_file(source)))
    for path, target in binaries:
        mounts.append((path, target))
    # Target names are deduplicated by _sandbox_base_command when they are equal.
    return mounts, library_dirs, hashes


# WOFF2 known-tag indices supported by the static TrueType profile.
_WOFF2_TAGS = {
    0: b"cmap", 1: b"head", 2: b"hhea", 3: b"hmtx", 4: b"maxp",
    5: b"name", 6: b"OS/2", 7: b"post", 8: b"cvt ", 9: b"fpgm",
    10: b"glyf", 11: b"loca", 12: b"prep", 17: b"gasp", 19: b"kern",
    25: b"BASE", 26: b"GDEF", 27: b"GPOS", 28: b"GSUB",
}
_WOFF2_REQUIRED_TAGS = frozenset(_WOFF2_TAGS[index] for index in (*range(8), 10, 11))
_WOFF2_HEADER = struct.Struct(">4s4sIHHIIHHIIIII")


def _read_woff2_uint_base128(data: bytes, offset: int) -> tuple[int, int]:
    value = 0
    for index in range(5):
        if offset >= len(data):
            raise IntegrityError("woff2_directory_truncated")
        octet = data[offset]
        offset += 1
        if index == 0 and octet == 0x80:
            raise IntegrityError("woff2_varint_noncanonical")
        value = (value << 7) | (octet & 0x7F)
        if value > 0xFFFFFFFF:
            raise IntegrityError("woff2_varint_overflow")
        if octet < 0x80:
            return value, offset
    raise IntegrityError("woff2_varint_unterminated")


def inspect_woff2_envelope(data: bytes) -> tuple[int, int]:
    """Return the table count and declared transformed stream size after prefiltering.

    No decompression or allocation from declared lengths. The stream still needs
    an isolated decoder and independent checks of reconstructed font data.
    """
    if not _WOFF2_HEADER.size < len(data) <= MAX_WOFF2_BYTES:
        raise IntegrityError("woff2_input_limit_exceeded")
    (
        signature, flavor, file_size, count, _reserved, nominal_sfnt, compressed,
        _major, _minor, *optional_blocks
    ) = _WOFF2_HEADER.unpack_from(data)
    if signature != b"wOF2" or flavor != b"\x00\x01\x00\x00":
        raise IntegrityError("woff2_static_truetype_required")
    if file_size != len(data) or not 1 <= compressed < len(data):
        raise IntegrityError("woff2_length_invalid")
    if not len(_WOFF2_REQUIRED_TAGS) <= count <= MAX_TABLES:
        raise IntegrityError("woff2_table_count_out_of_bounds")
    sfnt_directory_size = 12 + count * 16
    if not sfnt_directory_size <= nominal_sfnt <= MAX_SFNT_BYTES:
        raise IntegrityError("woff2_declared_sfnt_out_of_bounds")
    if any(optional_blocks):
        raise IntegrityError("woff2_optional_blocks_forbidden")

    # The compressed block and optional alignment must follow the directory.
    # Do not let a malformed directory read into the guaranteed compressed tail.
    directory_bound = len(data) - compressed
    directory = data[:directory_bound]
    offset = _WOFF2_HEADER.size
    original_total = sfnt_directory_size
    stream_total = 0
    transforms: dict[bytes, int] = {}
    for _ in range(count):
        if offset >= len(directory):
            raise IntegrityError("woff2_directory_truncated")
        flags = directory[offset]
        offset += 1
        tag = _WOFF2_TAGS.get(flags & 0x3F)
        transform = flags >> 6
        if tag is None:
            raise IntegrityError("woff2_table_outside_profile")
        if tag in transforms:
            raise IntegrityError("woff2_duplicate_table")
        # WOFF2 §5.5: in one face, other tables may separate glyf and loca.
        if tag == b"loca" and b"glyf" not in transforms:
            raise IntegrityError("woff2_glyf_loca_order_invalid")
        transforms[tag] = transform
        original_length, offset = _read_woff2_uint_base128(directory, offset)
        if not 0 < original_length <= MAX_SFNT_BYTES:
            raise IntegrityError("woff2_original_table_length_out_of_bounds")
        stored_length = original_length
        if tag in (b"glyf", b"loca"):
            if transform not in (0, 3):
                raise IntegrityError("woff2_transform_unsupported")
            transformed = transform == 0
        else:
            if transform != 0 and (tag != b"hmtx" or transform != 1):
                raise IntegrityError("woff2_transform_unsupported")
            transformed = transform != 0
        if transformed:
            stored_length, offset = _read_woff2_uint_base128(directory, offset)
            if tag == b"loca":
                if stored_length != 0 or transforms[b"glyf"] != 0:
                    raise IntegrityError("woff2_transformed_loca_invalid")
            elif stored_length == 0:
                raise IntegrityError("woff2_empty_transformed_table")
        original_total += (original_length + 3) & ~3
        stream_total += stored_length
        if original_total > MAX_SFNT_BYTES or stream_total > MAX_SFNT_BYTES:
            raise IntegrityError("woff2_table_lengths_out_of_bounds")

    if not _WOFF2_REQUIRED_TAGS.issubset(transforms):
        raise IntegrityError("woff2_required_table_missing")
    if transforms[b"glyf"] != transforms[b"loca"]:
        raise IntegrityError("woff2_glyf_loca_transform_mismatch")
    consumed = offset + compressed
    tail = data[consumed:]
    if tail and tail != b"\x00" * ((-consumed) % 4):
        raise IntegrityError("woff2_trailing_data_invalid")
    return count, stream_total


def inspect_sfnt(data: bytes) -> tuple[int, int]:
    if len(data) < 12 or len(data) > MAX_SFNT_BYTES:
        raise IntegrityError("sfnt_size_out_of_bounds")
    if data[:4] not in {b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1"}:
        raise IntegrityError("sfnt_signature_invalid")
    table_count = struct.unpack_from(">H", data, 4)[0]
    if table_count < 1 or table_count > MAX_TABLES:
        raise IntegrityError("sfnt_table_count_out_of_bounds")
    directory_end = 12 + table_count * 16
    if directory_end > len(data):
        raise IntegrityError("sfnt_directory_truncated")
    entries: dict[bytes, tuple[int, int]] = {}
    ranges = []
    for index in range(table_count):
        offset = 12 + index * 16
        tag = data[offset : offset + 4]
        table_offset, length = struct.unpack_from(">II", data, offset + 8)
        if tag in entries or table_offset < directory_end or table_offset + length > len(data):
            raise IntegrityError("sfnt_table_range_invalid")
        entries[tag] = (table_offset, length)
        if length:
            ranges.append((table_offset, table_offset + length))
    ranges.sort()
    if any(left[1] > right[0] for left, right in zip(ranges, ranges[1:])):
        raise IntegrityError("sfnt_table_overlap")
    maxp = entries.get(b"maxp")
    if maxp is None or maxp[1] < 6:
        raise IntegrityError("sfnt_maxp_missing_or_short")
    glyph_count = struct.unpack_from(">H", data, maxp[0] + 4)[0]
    if glyph_count < 1 or glyph_count > MAX_GLYPHS:
        raise IntegrityError("sfnt_glyph_count_out_of_bounds")
    return table_count, glyph_count


def _generator_command(python_path: Path) -> list[str]:
    return [
        str(python_path),
        "-I",
        "-S",
        "-B",
        "-c",
        GENERATOR_SOURCE,
        "/helpers",
        "/scratch/synthetic.woff2",
    ]


def build_synthetic_woff2(
    helper_roots: list[Path],
    output_path: Path,
    *,
    readelf: str,
    bwrap: str,
    prlimit: str,
    temp_root: Path,
    forbidden_roots: list[Path],
) -> tuple[int, str]:
    if resource is None or sys.platform != "linux":
        raise BlockedError("isolated_linux_generator_unavailable")
    helper_root = Path(os.path.commonpath([str(root) for root in helper_roots]))
    helper_root = helper_root.resolve(strict=True)
    python_path = Path(sys.executable).resolve(strict=True)
    stdlib = Path(sysconfig.get_path("stdlib")).resolve(strict=True)
    platstdlib = Path(sysconfig.get_path("platstdlib")).resolve(strict=True)
    if (
        not helper_root.is_dir()
        or not python_path.is_file()
        or not stdlib.is_dir()
        or not platstdlib.is_dir()
    ):
        raise BlockedError("isolated_generator_runtime_unavailable")
    resolved_temp_root = temp_root.resolve(strict=True)
    resolved_output = output_path.resolve(strict=False)
    try:
        helper_root.relative_to(resolved_temp_root)
        resolved_output.relative_to(resolved_temp_root)
    except ValueError:
        raise BlockedError("isolated_generator_temp_path_escape") from None
    brotli_extensions = sorted(helper_root.rglob("_brotli*.so"))
    if len(brotli_extensions) != 1:
        raise BlockedError("isolated_generator_brotli_extension_unavailable")
    extension = brotli_extensions[0].resolve(strict=True)
    try:
        extension_relative = extension.relative_to(helper_root).as_posix()
    except ValueError:
        raise BlockedError("isolated_generator_extension_outside_helpers") from None
    extension_target = "/helpers/" + extension_relative
    dynamic_module_dir = platstdlib / "lib-dynload"
    native_modules = []
    for module_name in ("_struct", "_hashlib"):
        candidates = sorted(dynamic_module_dir.glob(module_name + "*.so"))
        if len(candidates) != 1:
            raise BlockedError("isolated_generator_python_module_unavailable_" + module_name)
        native_modules.append(candidates[0].resolve(strict=True))
    dynamic_binaries = [(path, str(path)) for path in native_modules]
    python_libraries = _python_shared_library_overrides()
    runtime_files, library_dirs, runtime_hashes = runtime_mounts(
        readelf,
        [
            (python_path, str(python_path)),
            (extension, extension_target),
            *dynamic_binaries,
        ],
        library_overrides=python_libraries,
    )
    mounts_by_target = {
        target: source
        for source, target in runtime_files
        if target != extension_target
        and not any(
            Path(target) == root or root in Path(target).parents
            for root in {stdlib, platstdlib}
        )
    }
    mounts_by_target[str(stdlib)] = stdlib
    mounts_by_target[str(platstdlib)] = platstdlib
    mounts_by_target["/helpers"] = helper_root
    generator_mounts = [
        (source, target) for target, source in sorted(mounts_by_target.items())
    ]
    resolved_forbidden = [root.resolve(strict=True) for root in forbidden_roots]
    if len(generator_mounts) > 64:
        raise BlockedError("isolated_generator_mount_inventory_exceeded")
    if any(
        target == "/"
        or target == "/proc"
        or target == "/dev"
        or target == "/scratch"
        or target.startswith(("/home/", "/root/", "/workspace/", "/run/secrets/"))
        for _, target in generator_mounts
    ):
        raise BlockedError("isolated_generator_mount_policy_violation")
    for source, target in generator_mounts:
        resolved_source = source.resolve(strict=True)
        if target == "/helpers":
            if resolved_source != helper_root:
                raise BlockedError("isolated_generator_helper_mount_mismatch")
            continue
        if any(
            resolved_source == forbidden or forbidden in resolved_source.parents
            for forbidden in resolved_forbidden
        ):
            raise BlockedError("isolated_generator_host_path_mount_rejected")
    try:
        result = run_sandboxed(
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            mounts=generator_mounts,
            library_dirs=library_dirs,
            command=_generator_command(python_path),
            timeout_seconds=WALL_LIMIT_SECONDS,
            stdout_limit=MAX_WOFF2_BYTES,
            stderr_limit=MAX_STDERR_BYTES,
            barrier=True,
            generator_readiness=True,
        )
    except PreflightError:
        raise
    child_reaped = _wait_child_gone(result.child_pid)
    if (
        result.returncode != 0
        or result.child_exit_code != 0
        or result.timed_out
        or result.output_limit_hit
        or result.stderr_limit_hit
        or not 48 <= len(result.stdout) <= MAX_WOFF2_BYTES
        or result.open_fds is None
        or [fd for fd, _ in result.open_fds] != [0, 1, 2]
        or result.process_limits is None
        or result.process_limits.get("Max cpu time") != (str(CPU_LIMIT_SECONDS), str(CPU_LIMIT_SECONDS))
        or result.namespace_evidence is None
        or set(result.namespace_evidence) != {"user", "pid", "net", "ipc", "uts", "mnt"}
        or not child_reaped
    ):
        emit(
            "synthetic_fixture_generator_isolation_failure",
            return_code=result.returncode,
            child_exit_code=result.child_exit_code,
            timed_out=result.timed_out,
            output_limit_hit=result.output_limit_hit,
            stderr_limit_hit=result.stderr_limit_hit,
            stdout_bytes=len(result.stdout),
            stderr_bytes=len(result.stderr),
            diagnostic=_safe_diagnostic(result.stderr.decode("utf-8", errors="replace")),
            mounts_count=len(generator_mounts),
            runtime_libraries=len(runtime_hashes),
            child_reaped=child_reaped,
            descriptor_numbers=[fd for fd, _ in result.open_fds] if result.open_fds is not None else None,
            limits_observed=result.process_limits is not None,
            namespace_names=sorted(result.namespace_evidence or {}),
        )
        raise BlockedError("synthetic_woff2_isolated_generation_failed")
    output_path.write_bytes(result.stdout)
    size = len(result.stdout)
    digest = sha256_file(output_path)
    emit(
        "synthetic_fixture_generated",
        format="WOFF2",
        bytes=size,
        sha256=digest,
        tables_expected=3,
        glyphs_expected=3,
        source="generated_by_pinned_fontTools_and_Brotli",
        filesystem="minimal_tmpfs_root_only_runtime_read_only_and_scratch",
        network="unshared_and_seccomp_denied",
        credentials_and_checkout="not_mounted_and_environment_cleared",
        runtime_library_count=len(runtime_hashes),
        runtime_library_digests=[
            {"name": name, "sha256": digest} for name, digest in runtime_hashes
        ],
        child_reaped=True,
    )
    return size, digest


def fixture_negatives(valid: bytes) -> dict[str, bytes]:
    if len(valid) < 48 or valid[:4] != b"wOF2":
        raise IntegrityError("synthetic_fixture_header_invalid")
    bad_magic = bytearray(valid)
    bad_magic[0:4] = b"BAD!"
    bad_structure = bytearray(valid)
    struct.pack_into(">H", bad_structure, 12, 0xFFFF)  # Impossible table directory for this bounded fixture.
    return {
        "bad_magic": bytes(bad_magic),
        "truncated": valid[:-1],
        "trailing_byte": valid + b"\x00",
        "invalid_structure": bytes(bad_structure),
    }


def _extract_wheel_runtime(roots: list[Path], base_dir: Path) -> Path:
    shared = base_dir / "helpers"
    shared.mkdir(mode=0o700)
    for root in roots:
        for child in root.iterdir():
            target = shared / child.name
            if target.exists():
                raise IntegrityError("helper_wheel_layout_collision")
            shutil.move(str(child), str(target))
    return shared


def _bounded_tool_output(command: list[str], timeout: float = 5.0) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise BlockedError("required_runner_tool_unavailable") from None
    if result.returncode != 0:
        raise BlockedError("required_runner_tool_version_unavailable")
    return _safe_text((result.stdout or result.stderr).strip()[:MAX_HOST_OUTPUT])


def _verify_checkout_context() -> tuple[str, str]:
    pr_number = os.environ.get("PR_NUMBER", "")
    pr_head = os.environ.get("PR_HEAD_SHA", "")
    if pr_number != "10" or not re.fullmatch(r"[0-9a-f]{40}", pr_head):
        raise BlockedError("workflow_pr_context_missing_or_wrong")
    try:
        effective = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, timeout=5).strip()
        subprocess.run(["git", "cat-file", "-e", f"{pr_head}^{{commit}}"], check=True, timeout=5)
        ancestry = subprocess.run(
            ["git", "merge-base", "--is-ancestor", pr_head, effective],
            check=False,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        raise BlockedError("workflow_git_provenance_unavailable") from None
    if ancestry.returncode != 0:
        raise BlockedError("workflow_checkout_does_not_contain_pr_head")
    emit("ci_provenance", effective_checkout_sha=effective, pull_request_head_sha=pr_head, pr_number=pr_number)
    return effective, pr_head


def _self_test_integrity_gates(temp_root: Path) -> None:
    calls = 0

    def forbidden_executor(_: Path) -> None:
        nonlocal calls
        calls += 1

    mismatches = (
        ("archive_digest", b"archive", len(b"archive"), "0" * 64),
        ("executable_digest", b"executable", len(b"executable"), "f" * 64),
    )
    for label, payload, size, digest in mismatches:
        path = temp_root / ("negative-" + label)
        path.write_bytes(payload)
        try:
            execute_only_after_verification(path, size, digest, forbidden_executor)
        except IntegrityError:
            pass
        else:
            raise PreflightError("integrity_negative_was_accepted")
        if calls != 0:
            raise PreflightError("integrity_negative_reached_executor")
        emit("negative_integrity_gate", case=label, expected="reject_before_execution", observed="rejected", executor_calls=calls)
    path = temp_root / "negative-archive-path.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("../escape", b"x")
    try:
        validate_zip_layout(path, {"safe": (1, "file")}, maximum_uncompressed_bytes=8)
    except IntegrityError:
        pass
    else:
        raise PreflightError("unsafe_archive_path_was_accepted")
    if calls != 0:
        raise PreflightError("unsafe_archive_reached_executor")
    emit("negative_integrity_gate", case="unsafe_archive_path", expected="reject_before_execution", observed="rejected", executor_calls=calls)


PROBE_SCRIPT = r"""
read -r gate || exit 70
[[ "$gate" == "GO" ]] || exit 71
set +e
uid_value=
euid_value=
cap_value=
nnp_value=
seccomp_value=
while IFS= read -r line; do
  case "$line" in
    Uid:*) read -r _ uid_value euid_value _ _ <<< "$line" ;;
    CapEff:*) read -r _ cap_value <<< "$line" ;;
    NoNewPrivs:*) read -r _ nnp_value <<< "$line" ;;
    Seccomp:*) read -r _ seccomp_value <<< "$line" ;;
  esac
done < /proc/self/status
[[ "$uid_value" == "65534" && "$euid_value" == "65534" ]] || exit 72
[[ "$cap_value" == "0000000000000000" ]] || exit 73
[[ "$nnp_value" == "1" && "$seccomp_value" == "2" ]] || exit 74
[[ ! -v GITHUB_TOKEN && ! -v ACTIONS_RUNTIME_TOKEN && ! -v ACTIONS_ID_TOKEN_REQUEST_TOKEN ]] || exit 75
[[ ! -e "$1" && ! -r "$1" && ! -e "$2" && ! -r "$2" ]] || exit 76
[[ ! -e /home && ! -e /workspace && ! -e /root && ! -e /run/secrets ]] || exit 77
[[ -r /input/font.woff2 && ! -w /input/font.woff2 ]] || exit 78
if printf x >> /input/font.woff2 2>/dev/null; then exit 79; fi
if printf x > /probe/write-test 2>/dev/null; then exit 84; fi
printf x > /scratch/sentinel || exit 80
[[ "$(< /scratch/sentinel)" == "x" ]] || exit 81
# RLIMIT_NOFILE is independently read back as 32, so scan every possible
# non-standard descriptor without opening /proc/self/fd for a directory glob.
for (( fd = 3; fd < 32; fd++ )); do
  if [[ -L "/proc/self/fd/$fd" ]]; then
    printf 'PROBE_FD_OPEN fd=%s\n' "$fd"
    exit 82
  fi
done
# Record glob candidates and check whether each symlink is still live when
# consumed; do not treat a stale directory entry as an open file descriptor.
for fd_path in /proc/self/fd/*; do
  case "$fd_path" in
    /proc/self/fd/0|/proc/self/fd/1|/proc/self/fd/2) ;;
    *)
      fd_number="${fd_path##*/}"
      if [[ -L "$fd_path" ]]; then
        printf 'PROBE_FD_GLOB_OPEN fd=%s\n' "$fd_number"
        exit 82
      fi
      printf 'PROBE_FD_GLOB_STALE fd=%s\n' "$fd_number"
      ;;
  esac
done
index=0
scratch_limited=0
while (( index < 8 )); do
  if printf '%180000s' '' > "/scratch/fill-$index" 2>/dev/null; then
    index=$((index + 1))
  else
    scratch_limited=1
    break
  fi
done
[[ "$scratch_limited" == "1" ]] || exit 83
for item in /scratch/fill-*; do : > "$item"; done
echo SANDBOX_PROBE_OK
"""


FD_NEGATIVE_SCRIPT = r"""
read -r gate || exit 70
[[ "$gate" == "GO" ]] || exit 71
exec 3</dev/null || exit 88
for (( fd = 3; fd < 32; fd++ )); do
  if [[ -L "/proc/self/fd/$fd" ]]; then
    printf 'FD_NEGATIVE_DETECTED fd=%s target_open=yes\n' "$fd"
    exit 82
  fi
done
exit 86
"""


LEGACY_FD_GLOB_SCRIPT = r"""
read -r gate || exit 70
[[ "$gate" == "GO" ]] || exit 71
for fd_path in /proc/self/fd/*; do
  case "$fd_path" in
    /proc/self/fd/0|/proc/self/fd/1|/proc/self/fd/2) ;;
    *)
      fd_number="${fd_path##*/}"
      if [[ -L "$fd_path" ]]; then
        target_open=yes
      else
        target_open=no
      fi
      printf 'LEGACY_FD_GLOB_CANDIDATE fd=%s target_open=%s\n' "$fd_number" "$target_open"
      exit 82
      ;;
  esac
done
echo LEGACY_FD_GLOB_CLEAR
"""


PROBE_EXIT_REASONS = {
    70: "probe_barrier_input_missing",
    71: "probe_barrier_value_invalid",
    72: "sandbox_uid_mismatch",
    73: "sandbox_capabilities_present",
    74: "sandbox_no_new_privs_or_seccomp_missing",
    75: "credential_environment_present",
    76: "checkout_or_home_accessible",
    77: "host_directory_present",
    78: "input_not_read_only",
    79: "input_write_succeeded",
    80: "scratch_not_writable",
    81: "scratch_readback_failed",
    82: "unexpected_open_file_descriptor",
    83: "scratch_limit_not_enforced",
    84: "probe_mount_write_succeeded",
}


def _validate_legacy_fd_glob_reproduction(result: ProcessResult) -> str:
    child_gone = _wait_child_gone(result.child_pid)
    inherited_fds = [fd for fd, _ in result.open_fds] if result.open_fds is not None else None
    candidate_match = re.fullmatch(
        rb"LEGACY_FD_GLOB_CANDIDATE fd=([0-9]+) target_open=(yes|no)\n",
        result.stdout,
    )
    namespace_names = set(result.namespace_evidence or {})
    failure_reasons = []
    if result.timed_out:
        failure_reasons.append("reproduction_timed_out")
    if result.output_limit_hit:
        failure_reasons.append("reproduction_stdout_limit_exceeded")
    if result.stderr_limit_hit:
        failure_reasons.append("reproduction_stderr_limit_exceeded")
    if result.child_exit_code is None:
        failure_reasons.append("reproduction_child_exit_status_unavailable")
    elif result.returncode != result.child_exit_code:
        failure_reasons.append("reproduction_wrapper_child_status_mismatch")
    if result.open_fds is None:
        failure_reasons.append("reproduction_fd_inventory_unavailable")
    elif inherited_fds != [0, 1, 2]:
        failure_reasons.append("reproduction_inherited_fd_inventory_not_standard_only")
    if result.process_limits is None:
        failure_reasons.append("reproduction_process_limits_unavailable")
    if namespace_names != {"user", "pid", "net", "ipc", "uts", "mnt"}:
        failure_reasons.append("reproduction_namespace_evidence_incomplete")
    if not child_gone:
        failure_reasons.append("reproduction_child_not_reaped")
    if failure_reasons:
        fd_targets = (
            [{"fd": fd, "target": _safe_diagnostic(target)} for fd, target in result.open_fds]
            if result.open_fds is not None
            else None
        )
        emit(
            "legacy_fd_glob_diagnostic",
            expected={
                "wrapper_child_status_match": True,
                "timed_out": False,
                "output_limit_hit": False,
                "stderr_limit_hit": False,
                "open_fds": [0, 1, 2],
                "process_limits": "available",
                "namespace_names": ["user", "pid", "net", "ipc", "uts", "mnt"],
                "child_reaped": True,
            },
            observed={
                "failure_reasons": failure_reasons,
                "wrapper_exit_code": result.returncode,
                "child_exit_code": result.child_exit_code,
                "timed_out": result.timed_out,
                "output_limit_hit": result.output_limit_hit,
                "stderr_limit_hit": result.stderr_limit_hit,
                "stdout_bytes": len(result.stdout),
                "stdout": _safe_diagnostic(result.stdout.decode("utf-8", errors="replace")),
                "stderr_bytes": len(result.stderr),
                "stderr": _safe_diagnostic(result.stderr.decode("utf-8", errors="replace")),
                "open_fds": fd_targets,
                "process_limits": result.process_limits,
                "namespace_names": sorted(namespace_names),
                "child_reaped": child_gone,
            },
        )
        raise BlockedError("legacy_fd_glob_diagnostic_isolation_failed")
    if result.child_exit_code == 0 and result.stdout == b"LEGACY_FD_GLOB_CLEAR\n":
        conclusion = "no_nonstandard_procfs_glob_candidate_observed"
        candidate_fd = None
        candidate_state = None
    elif result.child_exit_code == 82 and candidate_match is not None:
        candidate_fd = int(candidate_match.group(1))
        candidate_state = candidate_match.group(2).decode("ascii")
        if candidate_fd in inherited_fds:
            emit(
                "legacy_fd_glob_diagnostic",
                expected={"candidate_fd_not_in_pre_go_inventory": True},
                observed={
                    "candidate_fd": candidate_fd,
                    "candidate_target_open": candidate_state,
                    "pre_go_open_fds": inherited_fds,
                },
            )
            raise BlockedError("legacy_fd_glob_candidate_was_inherited")
        conclusion = "legacy_predicate_rejects_shell_created_glob_candidate"
    else:
        emit(
            "legacy_fd_glob_diagnostic",
            expected={"child_exit_code": 0, "clear_marker": True},
            observed={
                "wrapper_exit_code": result.returncode,
                "child_exit_code": result.child_exit_code,
                "candidate_line_observed": candidate_match is not None,
                "stdout": _safe_diagnostic(result.stdout.decode("utf-8", errors="replace")),
                "stderr": _safe_diagnostic(result.stderr.decode("utf-8", errors="replace")),
            },
        )
        raise BlockedError("legacy_fd_glob_diagnostic_result_unexpected")
    emit(
        "legacy_fd_glob_reproduction",
        pre_go_open_fds=inherited_fds,
        child_exit_code=result.child_exit_code,
        candidate_fd=candidate_fd,
        candidate_target_open=candidate_state,
        child_reaped=child_gone,
        conclusion=conclusion,
        old_predicate="every_nonstandard_procfs_glob_path_is_treated_as_inherited_fd",
    )
    return conclusion


def _validate_probe_output(result: ProcessResult) -> None:
    expected = b"SANDBOX_PROBE_OK"
    child_gone = _wait_child_gone(result.child_pid)
    fd_numbers = [fd for fd, _ in result.open_fds] if result.open_fds is not None else None
    fd_targets = (
        [{"fd": fd, "target": _safe_diagnostic(target)} for fd, target in result.open_fds]
        if result.open_fds is not None
        else None
    )
    if result.timed_out:
        failure_reason = "probe_timeout"
    elif result.output_limit_hit:
        failure_reason = "probe_stdout_limit_exceeded"
    elif result.stderr_limit_hit:
        failure_reason = "probe_stderr_limit_exceeded"
    elif result.child_exit_code is None:
        failure_reason = "probe_child_exit_status_unavailable"
    elif result.child_exit_code != 0:
        failure_reason = PROBE_EXIT_REASONS.get(
            result.child_exit_code, "probe_child_exit_unmapped"
        )
    elif result.returncode != 0:
        failure_reason = "bubblewrap_runner_exit_nonzero"
    elif expected not in result.stdout:
        failure_reason = "probe_success_marker_missing"
    elif fd_numbers != [0, 1, 2]:
        failure_reason = "sandbox_open_fd_inventory_not_standard_only"
    elif not child_gone:
        failure_reason = "sandbox_child_not_reaped"
    else:
        failure_reason = None
    if failure_reason is not None:
        stdout_text = result.stdout.decode("ascii", errors="replace")[:MAX_HOST_OUTPUT]
        stale_fd_candidates = [
            int(fd)
            for fd in re.findall(r"(?m)^PROBE_FD_GLOB_STALE fd=(\d+)$", stdout_text)
        ]
        emit(
            "isolation_probe_diagnostic",
            expected={
                "runner_exit_code": 0,
                "child_exit_code": 0,
                "timed_out": False,
                "output_limit_hit": False,
                "stderr_limit_hit": False,
                "success_marker": True,
                "open_fds": [0, 1, 2],
                "child_reaped": True,
            },
            observed={
                "failure_reason": failure_reason,
                "runner_exit_code": result.returncode,
                "child_exit_code": result.child_exit_code,
                "child_exit_reason": PROBE_EXIT_REASONS.get(result.child_exit_code),
                "timed_out": result.timed_out,
                "output_limit_hit": result.output_limit_hit,
                "stderr_limit_hit": result.stderr_limit_hit,
                "success_marker": expected in result.stdout,
                "stdout_bytes": len(result.stdout),
                "stderr_bytes": len(result.stderr),
                "stale_fd_candidates": stale_fd_candidates,
                "open_fds": fd_targets,
                "child_reaped": child_gone,
                "stderr": _safe_diagnostic(
                    result.stderr.decode("utf-8", errors="replace")[:1_000]
                ),
            },
        )
        raise BlockedError("runner_isolation_probe_failed")


def _run_ots_case(
    *,
    label: str,
    fixture_path: Path,
    ots_path: Path,
    mounts: list[tuple[Path, str]],
    library_dirs: list[str],
    bwrap: str,
    prlimit: str,
    temp_root: Path,
    expected_accept: bool,
) -> tuple[int, int, int]:
    verify_artifact(ots_path, OTS_BINARY_BYTES, OTS_BINARY_SHA256)
    fixture_size = fixture_path.stat().st_size
    if fixture_size > MAX_WOFF2_BYTES:
        raise IntegrityError("woff2_input_limit_exceeded")
    current_mounts = [(source, target) for source, target in mounts if target != "/input/font.woff2"]
    current_mounts.append((fixture_path, "/input/font.woff2"))
    output_file = _create_ots_output_file(temp_root)
    try:
        result = run_sandboxed(
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            mounts=current_mounts,
            library_dirs=library_dirs,
            command=["/ots/ots-sanitize", "/input/font.woff2", OTS_OUTPUT_CONTAINER_PATH],
            ots_output_file=output_file,
        )
        child_gone = _wait_child_gone(result.child_pid)
        if (
            result.timed_out
            or result.output_limit_hit
            or result.stderr_limit_hit
            or not child_gone
        ):
            raise BlockedError("ots_execution_limit_or_cleanup_failed")
        if result.child_exit_code is None or result.returncode != result.child_exit_code:
            emit(
                "ots_child_status_diagnostic",
                expected={
                    "child_exit_code_present": True,
                    "wrapper_exit_code_matches_child": True,
                    "child_reaped": True,
                },
                observed={
                    "runner_exit_code": result.returncode,
                    "child_exit_code": result.child_exit_code,
                    "child_reaped": child_gone,
                    "timed_out": result.timed_out,
                    "output_limit_hit": result.output_limit_hit,
                    "stderr_limit_hit": result.stderr_limit_hit,
                    "stdout_bytes": len(result.stdout),
                    "stdout": _safe_diagnostic(
                        result.stdout.decode("utf-8", errors="replace")[:1_000]
                    ),
                    "stderr_bytes": len(result.stderr),
                    "stderr": _safe_diagnostic(
                        result.stderr.decode("utf-8", errors="replace")[:1_000]
                    ),
                },
            )
            raise BlockedError("ots_child_exit_status_unavailable_or_mismatch")
        exit_code = result.child_exit_code
        output = _read_ots_output_file(output_file)
    finally:
        try:
            output_file.unlink(missing_ok=True)
        except OSError:
            raise BlockedError("ots_output_cleanup_failed") from None
    accepted_output = False
    table_count = 0
    glyph_count = 0
    if output:
        try:
            table_count, glyph_count = inspect_sfnt(output)
            accepted_output = True
        except IntegrityError:
            accepted_output = False
    observed_accept = exit_code == 0 and accepted_output
    case_pass = (
        exit_code == 0 and accepted_output
        if expected_accept
        else exit_code != 0 and not accepted_output
    )
    failure_reasons = []
    if expected_accept and exit_code != 0:
        failure_reasons.append("positive_fixture_exit_code_nonzero")
    if expected_accept and not accepted_output:
        failure_reasons.append("positive_fixture_sanitized_sfnt_missing_or_invalid")
    if not expected_accept and exit_code == 0:
        failure_reasons.append("negative_fixture_exit_code_zero")
    if not expected_accept and accepted_output:
        failure_reasons.append("negative_fixture_left_accepted_sfnt")
    emit(
        "ots_fixture_case",
        case=label,
        command=["/ots/ots-sanitize", "/input/font.woff2", OTS_OUTPUT_CONTAINER_PATH],
        expected="accept" if expected_accept else "reject",
        observed="accept" if observed_accept else "reject",
        exit_code=exit_code,
        input_bytes=fixture_size,
        output_mount_target=OTS_OUTPUT_CONTAINER_PATH,
        output_mount_scope="single_precreated_file_only",
        output_bytes=len(output) if accepted_output else 0,
        captured_output_bytes=len(output),
        accepted_output_bytes=len(output) if accepted_output else 0,
        output_sha256=hashlib.sha256(output).hexdigest() if accepted_output else None,
        partial_output_discarded=bool(output) and not accepted_output,
        accepted_output=accepted_output,
        case_pass=case_pass,
        failure_reasons=failure_reasons,
        tables=table_count if accepted_output else 0,
        glyphs=glyph_count if accepted_output else 0,
        stdout_bytes=len(result.stdout),
        stdout_diagnostic=_safe_diagnostic(
            result.stdout.decode("utf-8", errors="replace")[:1_000]
        ),
        diagnostic=_safe_text(result.stderr.decode("utf-8", errors="replace")[:1_000]),
    )
    if not case_pass:
        raise PreflightError("ots_fixture_expectation_mismatch_" + label)
    if not expected_accept and accepted_output:
        raise PreflightError("negative_ots_case_left_accepted_output")
    return exit_code or 0, len(output) if accepted_output else 0, table_count


def _validate_missing_executable_result(result: ProcessResult) -> None:
    child_gone = _wait_child_gone(result.child_pid)
    failure_reasons = []
    expected_diagnostic = (
        b"execvp " in result.stderr and b"No such file or directory" in result.stderr
    )
    if result.returncode != 1:
        failure_reasons.append("missing_executable_wrapper_exit_mismatch")
    if result.child_exit_code is not None:
        failure_reasons.append("missing_executable_unexpected_child_status")
    if not expected_diagnostic:
        failure_reasons.append("missing_executable_diagnostic_mismatch")
    if result.stdout:
        failure_reasons.append("missing_executable_stdout_not_empty")
    if result.timed_out:
        failure_reasons.append("missing_executable_timed_out")
    if result.output_limit_hit:
        failure_reasons.append("missing_executable_stdout_limit_exceeded")
    if result.stderr_limit_hit:
        failure_reasons.append("missing_executable_stderr_limit_exceeded")
    if not child_gone:
        failure_reasons.append("missing_executable_child_not_reaped")
    if failure_reasons:
        emit(
            "sandbox_missing_executable_diagnostic",
            expected={
                "wrapper_exit_code": 1,
                "child_exit_code": None,
                "execvp_not_found_diagnostic": True,
                "stdout_bytes": 0,
                "timed_out": False,
                "output_limit_hit": False,
                "stderr_limit_hit": False,
                "child_reaped": True,
            },
            observed={
                "failure_reasons": failure_reasons,
                "wrapper_exit_code": result.returncode,
                "child_exit_code": result.child_exit_code,
                "stdout_bytes": len(result.stdout),
                "stdout": _safe_diagnostic(result.stdout.decode("utf-8", errors="replace")),
                "stderr_bytes": len(result.stderr),
                "stderr": _safe_diagnostic(result.stderr.decode("utf-8", errors="replace")),
                "timed_out": result.timed_out,
                "output_limit_hit": result.output_limit_hit,
                "stderr_limit_hit": result.stderr_limit_hit,
                "child_reaped": child_gone,
            },
        )
        raise PreflightError("missing_executable_case_failed")
    emit(
        "sandbox_missing_executable",
        expected_wrapper_exit=1,
        observed_wrapper_exit=result.returncode,
        child_exit_code=result.child_exit_code,
        execvp_not_found_diagnostic=expected_diagnostic,
        accepted_output=False,
        diagnostic=_safe_diagnostic(result.stderr.decode("utf-8", errors="replace")),
    )


def _validate_cpu_limit_result(result: ProcessResult) -> None:
    child_gone = _wait_child_gone(result.child_pid)
    signal_names = {
        SIGXCPU_EXIT_CODE: "SIGXCPU_SOFT_LIMIT",
        SIGKILL_EXIT_CODE: "SIGKILL_HARD_LIMIT",
    }
    observed_signal = signal_names.get(result.child_exit_code)
    failure_reasons = []
    if observed_signal is None:
        failure_reasons.append("cpu_limit_child_exit_mismatch")
    if result.child_exit_code == SIGKILL_EXIT_CODE and result.elapsed_seconds < 1.5:
        failure_reasons.append("cpu_limit_hard_kill_before_hard_limit")
    if result.timed_out:
        failure_reasons.append("cpu_limit_wall_timeout")
    if result.output_limit_hit:
        failure_reasons.append("cpu_limit_stdout_limit_exceeded")
    if result.stderr_limit_hit:
        failure_reasons.append("cpu_limit_stderr_limit_exceeded")
    if not 0.5 <= result.elapsed_seconds <= 3.5:
        failure_reasons.append("cpu_limit_elapsed_out_of_bounds")
    if result.stdout:
        failure_reasons.append("cpu_limit_unexpected_stdout")
    if result.stderr:
        failure_reasons.append("cpu_limit_unexpected_stderr")
    expected_limits = ("1", "2")
    if result.process_limits is None:
        failure_reasons.append("cpu_limit_process_limits_unavailable")
    elif result.process_limits.get("Max cpu time") != expected_limits:
        failure_reasons.append("cpu_limit_soft_hard_mismatch")
    if not child_gone:
        failure_reasons.append("cpu_limit_child_not_reaped")
    observed = {
        "failure_reasons": failure_reasons,
        "wrapper_exit_code": result.returncode,
        "child_exit_code": result.child_exit_code,
        "timed_out": result.timed_out,
        "output_limit_hit": result.output_limit_hit,
        "stderr_limit_hit": result.stderr_limit_hit,
        "stdout_bytes": len(result.stdout),
        "stderr_bytes": len(result.stderr),
        "elapsed_seconds": round(result.elapsed_seconds, 3),
        "process_limits": result.process_limits,
        "child_reaped": child_gone,
    }
    expected = {
        "child_exit_codes": {
            str(SIGXCPU_EXIT_CODE): "SIGXCPU_SOFT_LIMIT",
            str(SIGKILL_EXIT_CODE): "SIGKILL_HARD_LIMIT",
        },
        "timed_out": False,
        "output_limit_hit": False,
        "stderr_limit_hit": False,
        "elapsed_seconds_between": [0.5, 3.5],
        "hard_kill_elapsed_seconds_at_least": 1.5,
        "stdout_bytes": 0,
        "stderr_bytes": 0,
        "process_limits": {"Max cpu time": expected_limits},
        "child_reaped": True,
    }
    if failure_reasons:
        emit("sandbox_cpu_limit_diagnostic", expected=expected, observed=observed)
        raise BlockedError("sandbox_cpu_limit_or_cleanup_failed")
    emit(
        "sandbox_cpu_limit",
        expected_soft_seconds=1,
        expected_hard_seconds=2,
        observed_elapsed_seconds=round(result.elapsed_seconds, 2),
        observed_child_exit=result.child_exit_code,
        observed_signal=observed_signal,
        observed_soft_hard=expected_limits,
        result="cpu_limit_signal_enforced",
        child_reaped=child_gone,
    )


def _run_limit_tests(
    *,
    mounts: list[tuple[Path, str]],
    library_dirs: list[str],
    bwrap: str,
    prlimit: str,
    temp_root: Path,
) -> None:
    def run(mode: str, **kwargs) -> ProcessResult:
        return run_sandboxed(
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            mounts=mounts,
            library_dirs=library_dirs,
            command=["/probe/limit-probe", mode],
            **kwargs,
        )

    output_file = _create_ots_output_file(temp_root)
    try:
        output_mount = run_sandboxed(
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            mounts=mounts,
            library_dirs=library_dirs,
            command=["/probe/limit-probe", "output-file"],
            stdout_limit=1_024,
            stderr_limit=1_024,
            ots_output_file=output_file,
        )
        expected_output = b"SYNTHETIC_OUTPUT_MOUNT_OK"
        if (
            output_mount.returncode != 0
            or output_mount.child_exit_code != 0
            or output_mount.timed_out
            or output_mount.output_limit_hit
            or output_mount.stderr_limit_hit
            or output_mount.stdout != b"OUTPUT_FILE_WRITE_OK_OUTPUT_SIBLING_BLOCKED\n"
            or output_file.read_bytes() != expected_output
            or not _wait_child_gone(output_mount.child_pid)
        ):
            raise BlockedError("sandbox_single_file_output_mount_probe_failed")
        emit(
            "sandbox_single_file_output_mount",
            expected="exact_file_writable_sibling_creation_blocked_with_EROFS",
            observed="exact_file_writable_sibling_creation_blocked_with_EROFS",
            output_bytes=len(expected_output),
            output_sha256=hashlib.sha256(expected_output).hexdigest(),
            child_reaped=True,
        )
    finally:
        try:
            output_file.unlink(missing_ok=True)
        except OSError:
            raise BlockedError("sandbox_single_file_output_mount_cleanup_failed") from None

    for mode, sentinel in (
        ("network", b"NETWORK_BLOCKED"),
        ("fork", b"DESCENDANT_BLOCKED"),
        ("memory", b"MEMORY_LIMIT_ENFORCED"),
    ):
        result = run(mode)
        if (
            result.returncode != 0
            or result.child_exit_code != 0
            or result.timed_out
            or result.output_limit_hit
            or sentinel not in result.stdout
            or not _wait_child_gone(result.child_pid)
        ):
            raise BlockedError("sandbox_control_probe_failed_" + mode)
        emit(
            "sandbox_control_probe",
            case=mode,
            expected="blocked",
            observed="blocked",
            exit_code=result.child_exit_code,
            stdout=_safe_text(result.stdout.decode("ascii", errors="replace")),
        )

    unexpected_fd = run_sandboxed(
        bwrap=bwrap,
        prlimit=prlimit,
        temp_root=temp_root,
        mounts=mounts,
        library_dirs=library_dirs,
        command=["/bin/bash", "--noprofile", "--norc", "-c", FD_NEGATIVE_SCRIPT],
        barrier=True,
    )
    if (
        unexpected_fd.child_exit_code != 82
        or unexpected_fd.stdout != b"FD_NEGATIVE_DETECTED fd=3 target_open=yes\n"
        or unexpected_fd.timed_out
        or unexpected_fd.output_limit_hit
        or unexpected_fd.stderr_limit_hit
        or unexpected_fd.open_fds is None
        or [fd for fd, _ in unexpected_fd.open_fds] != [0, 1, 2]
        or not _wait_child_gone(unexpected_fd.child_pid)
    ):
        raise BlockedError("sandbox_open_fd_negative_control_failed")
    emit(
        "sandbox_open_fd_negative_control",
        expected="reject_synthetic_open_fd_3",
        observed="rejected",
        child_exit_code=unexpected_fd.child_exit_code,
        child_fd_inventory_before_go=[
            {"fd": fd, "target": _safe_diagnostic(target)}
            for fd, target in unexpected_fd.open_fds
        ],
        child_reaped=True,
    )

    output = run("output", stdout_limit=MAX_OTS_OUTPUT_BYTES, timeout_seconds=4.0)
    if not output.output_limit_hit or output.timed_out or not _wait_child_gone(output.child_pid):
        raise BlockedError("sandbox_stdout_limit_or_cleanup_failed")
    emit(
        "sandbox_output_limit",
        expected_bytes=MAX_OTS_OUTPUT_BYTES,
        observed_bytes_captured=len(output.stdout),
        result="process_group_terminated",
        child_gone=True,
    )

    failure = run("fail")
    if failure.child_exit_code != 7 or failure.timed_out or failure.stdout != b"SYNTHETIC_CHILD_FAILURE\n":
        raise PreflightError("synthetic_child_failure_exit_not_preserved")
    if not _wait_child_gone(failure.child_pid):
        raise BlockedError("failed_child_survived")
    emit("sandbox_child_failure", expected_exit=7, observed_exit=failure.child_exit_code, accepted_output=False)

    missing = run_sandboxed(
        bwrap=bwrap,
        prlimit=prlimit,
        temp_root=temp_root,
        mounts=mounts,
        library_dirs=library_dirs,
        command=["/ots/missing-ots-sanitize", "/input/font.woff2"],
    )
    _validate_missing_executable_result(missing)

    cpu = run_sandboxed(
        bwrap=bwrap,
        prlimit=prlimit,
        temp_root=temp_root,
        mounts=mounts,
        library_dirs=library_dirs,
        command=[
            "/bin/bash",
            "--noprofile",
            "--norc",
            "-c",
            'read -r gate || exit 70; [[ "$gate" == "GO" ]] || exit 71; exec /probe/limit-probe cpu',
        ],
        cpu_seconds=1,
        cpu_hard_seconds=2,
        timeout_seconds=4.0,
        barrier=True,
    )
    _validate_cpu_limit_result(cpu)

    wall = run("sleep", timeout_seconds=1.0)
    if not wall.timed_out or not _wait_child_gone(wall.child_pid):
        raise BlockedError("sandbox_wall_timeout_or_process_group_cleanup_failed")
    emit(
        "sandbox_wall_timeout",
        configured_seconds=1,
        observed_elapsed_seconds=round(wall.elapsed_seconds, 2),
        result="process_group_killed",
        child_gone=True,
    )


def _runner_preflight() -> tuple[str, str, str, str, str]:
    if sys.platform != "linux" or platform.machine().lower() not in {"x86_64", "amd64"}:
        raise BlockedError("runner_must_be_linux_x86_64")
    if os.geteuid() == 0:
        raise BlockedError("runner_must_not_be_root")
    required = {}
    for name in ("bwrap", "prlimit", "readelf", "ldconfig", "cc", "bash"):
        executable = shutil.which(name)
        if executable is None:
            raise BlockedError("required_runner_tool_missing_" + name)
        required[name] = executable
    bwrap_version = _bounded_tool_output([required["bwrap"], "--version"])
    prlimit_version = _bounded_tool_output([required["prlimit"], "--version"])
    cc_version = _bounded_tool_output([required["cc"], "--version"])
    kernel = platform.release()
    image = os.environ.get("ImageOS", "not-reported") + "/" + os.environ.get("ImageVersion", "not-reported")
    emit(
        "runner",
        github_image=image,
        kernel=kernel,
        architecture=platform.machine(),
        python=platform.python_version(),
        uid=os.geteuid(),
        bwrap=bwrap_version,
        prlimit=prlimit_version,
        compiler=cc_version.splitlines()[0] if cc_version else "not-reported",
        filesystem_isolation="minimal_tmpfs_root_no_workspace_mount",
    )
    effective, pr_head = _verify_checkout_context()
    return required["bwrap"], required["prlimit"], required["readelf"], required["cc"], effective


def _compile_probe(compiler: str, temp_root: Path) -> Path:
    source = temp_root / "limit_probe.c"
    binary = temp_root / "limit_probe"
    source.write_text(LIMIT_PROBE_SOURCE, encoding="utf-8", newline="\n")
    result = run_bounded_host(
        [compiler, "-O2", "-Wall", "-Wextra", "-Werror", str(source), "-o", str(binary)],
        timeout_seconds=20,
        output_limit=MAX_HOST_OUTPUT,
        env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C"},
    )
    if result.returncode != 0 or result.timed_out or result.output_limit_hit or not binary.is_file():
        raise BlockedError("preinstalled_c_compiler_could_not_build_limit_probe")
    binary.chmod(0o555)
    emit("limit_probe_compiled", compiler=compiler, sha256=sha256_file(binary), bytes=binary.stat().st_size)
    return binary


def _prepare_ots(archive_path: Path, temp_root: Path) -> Path:
    verify_artifact(archive_path, OTS_ARCHIVE_BYTES, OTS_ARCHIVE_SHA256)
    emit("ots_archive_verified", bytes=OTS_ARCHIVE_BYTES, sha256=OTS_ARCHIVE_SHA256, order="hash_before_open")
    members = validate_zip_layout(
        archive_path,
        ARCHIVE_MEMBERS,
        maximum_uncompressed_bytes=9 * 1024 * 1024,
        maximum_members=8,
    )
    ots_path = temp_root / "ots-sanitize"
    result = extract_verified_member(
        archive_path,
        members["ots-9.3.0-Linux/ots-sanitize"],
        ots_path,
        OTS_BINARY_BYTES,
        OTS_BINARY_SHA256,
    )
    idempotent_hash = hashlib.sha256()
    idempotent_size = 0
    with zipfile.ZipFile(archive_path, "r") as archive:
        with archive.open(members["ots-9.3.0-Linux/ots-idempotent"]) as source:
            while True:
                chunk = source.read(64 * 1024)
                if not chunk:
                    break
                idempotent_hash.update(chunk)
                idempotent_size += len(chunk)
    if (idempotent_size, idempotent_hash.hexdigest()) != (
        OTS_IDEMPOTENT_BYTES,
        OTS_IDEMPOTENT_SHA256,
    ):
        raise IntegrityError("ots_idempotent_size_or_sha256_mismatch")
    architecture, interpreter = validate_elf_x86_64(ots_path)
    emit(
        "ots_executable_verified",
        bytes=result[0],
        sha256=result[1],
        architecture=architecture,
        embedded_version="9.3.0",
        interpreter=interpreter or "static",
        idempotent_executable="hash_verified_not_executed",
    )
    return ots_path


def _run() -> int:
    global CURRENT_STAGE
    CURRENT_STAGE = "runner_preflight"
    bwrap, prlimit, readelf, compiler, effective_sha = _runner_preflight()
    runner_temp = os.environ.get("RUNNER_TEMP")
    if not runner_temp or not Path(runner_temp).is_dir():
        raise BlockedError("runner_temp_missing")
    checkout = Path(os.environ.get("GITHUB_WORKSPACE", "")).resolve(strict=True)
    home = Path.home().resolve()
    with tempfile.TemporaryDirectory(prefix="goodz-c1-ci-001-", dir=runner_temp) as temp_name:
        temp_root = Path(temp_name)
        temp_root.chmod(0o700)
        CURRENT_STAGE = "pinned_tool_acquisition"
        archive_path = temp_root / "ots-9.3.0-Linux.zip"
        download_fixed(
            OTS_URL,
            archive_path,
            OTS_ARCHIVE_BYTES,
            OTS_ARCHIVE_SHA256,
            {"github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"},
            "ots-9.3.0-linux-archive",
        )
        fonttools_wheel = temp_root / "fonttools-4.60.1-py3-none-any.whl"
        brotli_wheel = temp_root / "Brotli-1.1.0-cp312-cp312-manylinux_x86_64.whl"
        download_fixed(
            FONTTOOLS_URL,
            fonttools_wheel,
            FONTTOOLS_BYTES,
            FONTTOOLS_SHA256,
            {"files.pythonhosted.org"},
            "fonttools-4.60.1-wheel",
        )
        download_fixed(
            BROTLI_URL,
            brotli_wheel,
            BROTLI_BYTES,
            BROTLI_SHA256,
            {"files.pythonhosted.org"},
            "brotli-1.1.0-wheel",
        )

        CURRENT_STAGE = "archive_and_executable_integrity"
        ots_path = _prepare_ots(archive_path, temp_root)
        CURRENT_STAGE = "temporary_helpers_and_synthetic_fixture"
        fonttools_root = validate_wheel(
            fonttools_wheel, FONTTOOLS_BYTES, FONTTOOLS_SHA256, "fontTools"
        )
        brotli_root = validate_wheel(
            brotli_wheel, BROTLI_BYTES, BROTLI_SHA256, "Brotli"
        )
        helper_root = _extract_wheel_runtime([fonttools_root, brotli_root], temp_root)
        fixture_path = temp_root / "synthetic-positive.woff2"
        first_fixture = build_synthetic_woff2(
            [helper_root],
            fixture_path,
            readelf=readelf,
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            forbidden_roots=[checkout, home],
        )
        second_fixture_path = temp_root / "synthetic-positive-repeat.woff2"
        second_fixture = build_synthetic_woff2(
            [helper_root],
            second_fixture_path,
            readelf=readelf,
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            forbidden_roots=[checkout, home],
        )
        if fixture_path.read_bytes() != second_fixture_path.read_bytes():
            raise PreflightError("synthetic_woff2_generation_not_reproducible")
        emit(
            "synthetic_fixture_reproducibility",
            expected="byte_identical",
            observed="byte_identical",
            first_sha256=first_fixture[1],
            second_sha256=second_fixture[1],
        )
        fixture_bytes = fixture_path.read_bytes()
        envelope_tables, declared_stream_bytes = inspect_woff2_envelope(fixture_bytes)
        negatives = fixture_negatives(fixture_bytes)
        for label, payload in negatives.items():
            try:
                inspect_woff2_envelope(payload)
            except IntegrityError:
                continue
            raise IntegrityError("woff2_envelope_accepted_negative_" + label)
        emit(
            "woff2_envelope_verified",
            tables=envelope_tables,
            declared_transformed_bytes=declared_stream_bytes,
            rejected_cases=list(negatives),
        )
        second_fixture_path.unlink()

        CURRENT_STAGE = "sandbox_runtime_preparation"
        probe_path = _compile_probe(compiler, temp_root)
        runtime_files, library_dirs, library_hashes = runtime_mounts(
            readelf,
            [
                (ots_path, "/ots/ots-sanitize"),
                (probe_path, "/probe/limit-probe"),
                (Path(shutil.which("bash") or ""), "/bin/bash"),
            ],
        )
        emit(
            "sandbox_runtime_libraries",
            count=len(library_hashes),
            items=[{"name": name, "sha256": digest} for name, digest in library_hashes],
            libraries_resolved_by="readelf_DT_NEEDED_and_ldconfig_cache_without_executing_OTS",
        )
        probe_mounts = runtime_files + [(fixture_path, "/input/font.woff2")]
        CURRENT_STAGE = "isolation_probe"
        probe_command = [
            "/bin/bash",
            "--noprofile",
            "--norc",
            "-c",
            PROBE_SCRIPT,
            "isolation-probe",
            str(checkout),
            str(home),
        ]
        probe = run_sandboxed(
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            mounts=probe_mounts,
            library_dirs=library_dirs,
            command=probe_command,
            barrier=True,
        )
        _validate_probe_output(probe)
        CURRENT_STAGE = "legacy_fd_glob_failure_reproduction"
        legacy_fd_result = run_sandboxed(
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            mounts=probe_mounts,
            library_dirs=library_dirs,
            command=[
                "/bin/bash",
                "--noprofile",
                "--norc",
                "-c",
                LEGACY_FD_GLOB_SCRIPT,
            ],
            barrier=True,
            stdout_limit=1_024,
            stderr_limit=1_024,
        )
        _validate_legacy_fd_glob_reproduction(legacy_fd_result)
        if probe.namespace_evidence is None or probe.process_limits is None:
            raise BlockedError("sandbox_isolation_evidence_not_preserved")
        child_namespace_ids = probe.namespace_evidence
        limits = probe.process_limits
        observed_open_fds = [
            {"fd": fd, "target": _safe_diagnostic(target)}
            for fd, target in (probe.open_fds or ())
        ]
        probe_stdout = probe.stdout.decode("ascii", errors="replace")[:MAX_HOST_OUTPUT]
        stale_fd_candidates = [
            int(fd)
            for fd in re.findall(r"(?m)^PROBE_FD_GLOB_STALE fd=(\d+)$", probe_stdout)
        ]
        emit(
            "isolation_probe_fd_evidence",
            expected_open_fds=[0, 1, 2],
            observed_open_fds=observed_open_fds,
            stale_procfs_glob_candidates=stale_fd_candidates,
            candidate_open_state="symlink_absent_when_consumed",
        )
        emit(
            "isolation_verified",
            namespaces={key: {"runner": values[0], "sandbox": values[1]} for key, values in child_namespace_ids.items()},
            limits=limits,
            probe_exit_code=probe.child_exit_code,
            probe_elapsed_seconds=round(probe.elapsed_seconds, 3),
            user="65534",
            cap_eff="0",
            no_new_privs="1",
            seccomp="2",
            network="socket_and_connect_syscalls_denied_plus_unshared_network_namespace",
            checkout_and_home="not_mounted_and_unreadable",
            input="read_only_mount_write_attempt_denied",
            root="read_only_minimal_tmpfs",
            writable_paths=["/scratch"],
            inherited_fds=observed_open_fds,
            scratch_bytes=MAX_SCRATCH_BYTES,
            descendant_syscalls="clone_fork_vfork_clone3_denied",
            cleanup="sandbox_child_reaped",
        )

        CURRENT_STAGE = "integrity_negative_controls"
        _self_test_integrity_gates(temp_root)
        CURRENT_STAGE = "resource_and_failure_probes"
        _run_limit_tests(
            mounts=probe_mounts,
            library_dirs=library_dirs,
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
        )

        CURRENT_STAGE = "ots_synthetic_corpus"
        positive = _run_ots_case(
            label="valid_synthetic_woff2",
            fixture_path=fixture_path,
            ots_path=ots_path,
            mounts=probe_mounts,
            library_dirs=library_dirs,
            bwrap=bwrap,
            prlimit=prlimit,
            temp_root=temp_root,
            expected_accept=True,
        )
        negative_codes = {}
        for label, payload in negatives.items():
            path = temp_root / ("synthetic-" + label + ".woff2")
            path.write_bytes(payload)
            path.chmod(0o666)
            code, output_bytes, _ = _run_ots_case(
                label=label,
                fixture_path=path,
                ots_path=ots_path,
                mounts=probe_mounts,
                library_dirs=library_dirs,
                bwrap=bwrap,
                prlimit=prlimit,
                temp_root=temp_root,
                expected_accept=False,
            )
            if output_bytes != 0:
                raise PreflightError("negative_case_left_valid_sfnt")
            negative_codes[label] = code
        emit(
            "ots_run_complete",
            ots_sha256=OTS_BINARY_SHA256,
            effective_checkout_sha=effective_sha,
            positive_exit=positive[0],
            positive_sfnt_bytes=positive[1],
            positive_tables=positive[2],
            negative_cases=len(negative_codes),
            negatives=negative_codes,
            outputs_bounded=True,
        )
    emit("result", status="PASS", ci_criteria="CI01-CI04 runner evidence")
    return 0


CURRENT_STAGE = "runner_preflight"


def main() -> int:
    try:
        return _run()
    except BlockedError as error:
        emit("result", status="BLOCKED", stage=CURRENT_STAGE, reason=error)
        return 2
    except IntegrityError as error:
        emit("result", status="FAIL", stage=CURRENT_STAGE, reason=error)
        return 1
    except PreflightError as error:
        emit("result", status="FAIL", stage=CURRENT_STAGE, reason=error)
        return 1
    except Exception as error:  # fail closed without printing host paths or network URLs
        emit("result", status="FAIL", reason="unexpected_" + type(error).__name__)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
