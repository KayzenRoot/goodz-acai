from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import rebuild_compare as compare


class RebuildCompareSafetyTests(unittest.TestCase):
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
