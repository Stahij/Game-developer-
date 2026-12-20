import unittest

from tools.apk_inventory import compare


class ApkInventoryTests(unittest.TestCase):
    def test_compares_identical_changed_added_and_removed_entries(self):
        left = {"path": "original.apk", "entries": {
            "same.bin": {"sha256": "a", "size": 1},
            "changed.bin": {"sha256": "b", "size": 2},
            "removed.bin": {"sha256": "c", "size": 3},
        }}
        right = {"path": "mod.apk", "entries": {
            "same.bin": {"sha256": "a", "size": 1},
            "changed.bin": {"sha256": "d", "size": 2},
            "added.bin": {"sha256": "e", "size": 4},
        }}
        result = compare(left, right)
        self.assertEqual(result["identical"], ["same.bin"])
        self.assertEqual([row["path"] for row in result["different"]], ["changed.bin"])
        self.assertEqual(result["only_left"], ["removed.bin"])
        self.assertEqual(result["only_right"], ["added.bin"])


if __name__ == "__main__":
    unittest.main()
