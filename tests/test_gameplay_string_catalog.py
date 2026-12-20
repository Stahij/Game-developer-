import unittest
from tools.extract_gameplay_string_catalog import extract

class GameplayStringCatalogTests(unittest.TestCase):
    def test_classifies_gameplay_identifiers_and_source_paths(self):
        rows, summary = extract([
            {"offset": 1, "text": "GetTotalSellCargoValue"},
            {"offset": 2, "text": r"\\Assets\\Scripts\\Cargo.cs"},
            {"offset": 3, "text": "UnityEngine.Transform"},
            {"offset": 4, "text": "SaveGame"},
        ])
        self.assertEqual(summary["matched_entries"], 3)
        self.assertEqual(summary["source_path_entries"], 1)
        self.assertIn("economy_trade", rows[0]["categories"])
        self.assertTrue(rows[1]["is_source_path"])
        self.assertIn("persistence", rows[2]["categories"])

    def test_categories_can_overlap_without_losing_source_offset(self):
        rows, _ = extract([{"offset": 77, "text": "SaveCargo"}])
        self.assertEqual(rows[0]["offset"], 77)
        self.assertEqual(set(rows[0]["categories"].split(";")), {"economy_trade", "persistence"})

if __name__ == "__main__":
    unittest.main()
