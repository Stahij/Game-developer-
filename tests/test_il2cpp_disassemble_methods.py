import unittest

from tools.il2cpp_disassemble_methods import select_methods


class MethodSelectionTests(unittest.TestCase):
    def setUp(self):
        self.methods = [
            {"Address": 0x1000, "Name": "Player$$GetGold", "Signature": "int GetGold()"},
            {"Address": 0x1010, "Name": "Ship$$GetHP", "Signature": "float GetHP()"},
            {"Address": 0x1020, "Name": "ShipAI$$Update", "Signature": "void Update()"},
            {"Address": 0x1030, "Name": "Player$$GetGold", "Signature": "int GetGold()"},
        ]

    def test_selects_only_requested_classes_and_deduplicates_addresses(self):
        selected = select_methods(self.methods, ["Player", "ShipAI"], [])
        self.assertEqual([m["Address"] for m in selected], [0x1000, 0x1020, 0x1030])

    def test_exact_name_filter_overrides_class_filter(self):
        selected = select_methods(self.methods, ["Ship"], ["ShipAI$$Update"])
        self.assertEqual([m["Name"] for m in selected], ["ShipAI$$Update"])


if __name__ == "__main__":
    unittest.main()
