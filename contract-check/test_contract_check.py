import tempfile
import unittest
from pathlib import Path

from contract_check import compare, load


class TestContractCheck(unittest.TestCase):
    def setUp(self):
        self.old = {"schema": {"sku": "string", "quantity": "integer"}, "required_fields": ["sku", "quantity"]}

    def test_order_and_explicit_default_are_equivalent(self):
        new = {"schema": {"quantity": "integer", "sku": "string"}, "required_fields": ["quantity", "sku"],
               "options": {"remove_duplicates": False}}
        report = compare(self.old, new)
        self.assertEqual(report["status"], "unchanged")
        self.assertEqual(report["previous_contract_sha256"], report["proposed_contract_sha256"])

    def test_shape_type_required_and_normalization_change(self):
        new = {"schema": {"sku": "string", "quantity": "number", "region": "string"},
               "required_fields": ["sku", "region"], "options": {"trim_strings": True}}
        report = compare(self.old, new)
        self.assertEqual(report["status"], "review_required")
        self.assertEqual(report["review_reasons"], [
            "exact_csv_header_changed", "new_presence_requirements", "output_presence_guarantee_relaxed",
            "field_type_changed", "processing_behavior_changed",
        ])
        self.assertEqual([item["column"] for item in report["column_changes"]], ["quantity", "region"])
        self.assertNotEqual(report["previous_contract_sha256"], report["proposed_contract_sha256"])

    def test_invalid_spec_rejected(self):
        for new in ({"schema": {}, "required_fields": []}, self.old | {"required_fields": ["missing"]},
                    self.old | {"options": {"trim_strings": 1}}, self.old | {"records": []}):
            with self.subTest(new=new), self.assertRaises(ValueError):
                compare(self.old, new)

    def test_duplicate_keys_and_large_input_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.json"
            for raw in ('{"schema": {}, "schema": {}}', " " * 32769):
                with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                    path.write_text(raw)
                    load(path)


if __name__ == "__main__":
    unittest.main()
