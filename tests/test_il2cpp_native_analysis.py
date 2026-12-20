import unittest

from tools.il2cpp_native_diff import compare_section, differing_runs, merge_runs
from tools.il2cpp_method_map import compare_method_maps


class NativeDiffTests(unittest.TestCase):
    def test_differing_runs(self):
        self.assertEqual(differing_runs(b"abcXXfY", b"abc12f3"), [(3, 5), (6, 7)])

    def test_merge_runs_respects_gap(self):
        self.assertEqual(merge_runs([(1, 3), (5, 8), (20, 21)], 2), [(1, 8), (20, 21)])

    def test_compare_section_reports_va_and_changed_bytes(self):
        left = {"size": 8, "address": 0x1000, "sha256": "a", "data": b"abcdefgh"}
        right = {"size": 8, "address": 0x1000, "sha256": "b", "data": b"abXdeYgh"}
        report = compare_section(left, right, 0)
        self.assertEqual(report["different_bytes"], 2)
        self.assertEqual(report["raw_differing_runs"], 2)
        self.assertEqual(report["regions"][0]["start_va"], "0x1002")
        self.assertEqual(report["regions"][1]["end_va_exclusive"], "0x1006")


class MethodMapTests(unittest.TestCase):
    def test_compares_target_class_and_native_ranges(self):
        original = {
            "Player$$GetGold": {"address": 0x1000, "signature": "int GetGold()"},
            "Player$$SetGold": {"address": 0x1010, "signature": "void SetGold()"},
            "Ship$$Repair": {"address": 0x2000, "signature": "void Repair()"},
        }
        modified = {
            "Player$$GetGold": {"address": 0x1000, "signature": "int GetGold()"},
            "Player$$SetGold": {"address": 0x1020, "signature": "void SetGold()"},
            "Ship$$Repair": {"address": 0x2000, "signature": "void Repair()"},
        }
        report = compare_method_maps(original, modified, ["Player", "Ship"], [(0x1010, 0x1030)])
        self.assertEqual(report["classes"]["Player"]["address_changed"], 1)
        self.assertEqual(report["method_entries_in_changed_ranges"][0]["name"], "Player$$SetGold")


if __name__ == "__main__":
    unittest.main()
