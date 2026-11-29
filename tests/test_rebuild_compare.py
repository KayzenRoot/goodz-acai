from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

import rebuild_compare as compare


class RebuildCompareSafetyTests(unittest.TestCase):
    def test_manifest_summary_hashes_full_manifest_and_totals_exported_bytes(self) -> None:
        first_hash = hashlib.sha256(b"first").hexdigest()
        second_hash = hashlib.sha256(b"second").hexdigest()
        content = (
            "path\tbytes\tsha256\n"
            f"a.txt\t5\t{first_hash}\n"
            f"nested/b.txt\t6\t{second_hash}\n"
        ).encode("utf-8")

        summary = compare._manifest_summary(content)

        self.assertEqual(summary, (hashlib.sha256(content).hexdigest(), 2, 11))

    def test_manifest_summary_rejects_unordered_or_malformed_rows(self) -> None:
        content = (
            "path\tbytes\tsha256\n"
            "z.txt\t1\t" + "0" * 64 + "\n"
            "a.txt\t1\t" + "1" * 64 + "\n"
        ).encode("utf-8")

        with self.assertRaises(ValueError):
            compare._manifest_summary(content)

    def test_manifest_must_be_outside_the_repository(self) -> None:
        self.assertFalse(
            compare._manifest_is_safe(compare.ROOT / "package.json", must_exist=True)
        )

        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "manifest.tsv"
            manifest.write_text("path\tbytes\tsha256\n", encoding="utf-8")
            self.assertTrue(compare._manifest_is_safe(manifest, must_exist=True))

    def test_rebuild_cleanup_rejects_unapproved_directory(self) -> None:
        with self.assertRaises(ValueError):
            compare._remove_generated_directory("docs")

    def test_rebuild_requires_the_exact_source_commit(self) -> None:
        self.assertFalse(compare._git_state_matches("0" * 40))


if __name__ == "__main__":
    unittest.main()
