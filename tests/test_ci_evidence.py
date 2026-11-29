from __future__ import annotations

import unittest

import ci_evidence


def _inventory(category: str = "MIT", license_name: object = "MIT") -> dict[str, list[dict[str, object]]]:
    return {
        category: [
            {
                "name": "synthetic-package",
                "versions": ["1.2.3"],
                "license": license_name,
                "paths": ["synthetic-package"],
            }
        ]
    }


class LicenseInventoryTests(unittest.TestCase):
    def test_accepts_actual_pnpm_record_shape_and_license_expression(self) -> None:
        inventory = _inventory(
            "Apache-2.0 AND LGPL-3.0-or-later",
            "Apache-2.0 AND LGPL-3.0-or-later",
        )

        count, categories = ci_evidence.summarize_license_inventory(inventory)

        self.assertEqual(count, 1)
        self.assertEqual(categories, {"Apache-2.0 AND LGPL-3.0-or-later": 1})

    def test_accepts_linux_split_lgpl_category(self) -> None:
        inventory = _inventory("LGPL-3.0-or-later", "LGPL-3.0-or-later")

        count, categories = ci_evidence.summarize_license_inventory(inventory)

        self.assertEqual(count, 1)
        self.assertEqual(categories, {"LGPL-3.0-or-later": 1})

    def test_rejects_empty_inventory(self) -> None:
        with self.assertRaises(ValueError):
            ci_evidence.summarize_license_inventory({})

    def test_rejects_empty_category(self) -> None:
        with self.assertRaises(ValueError):
            ci_evidence.summarize_license_inventory({"MIT": []})

    def test_rejects_unknown_category(self) -> None:
        for category in ("UNKNOWN", "Custom-License-1.0"):
            with self.subTest(category=category):
                with self.assertRaises(ValueError):
                    ci_evidence.summarize_license_inventory(_inventory(category, category))

    def test_rejects_missing_or_blank_package_license(self) -> None:
        for license_name in (None, "", "   ", "NoAssertion"):
            with self.subTest(license_name=license_name):
                with self.assertRaises(ValueError):
                    ci_evidence.summarize_license_inventory(_inventory("MIT", license_name))

    def test_rejects_package_license_category_mismatch(self) -> None:
        with self.assertRaises(ValueError):
            ci_evidence.summarize_license_inventory(_inventory("MIT", "ISC"))

    def test_rejects_incomplete_pnpm_package_schema(self) -> None:
        record = _inventory()["MIT"][0]
        record.pop("paths")

        with self.assertRaises(ValueError):
            ci_evidence.summarize_license_inventory({"MIT": [record]})


if __name__ == "__main__":
    unittest.main()
