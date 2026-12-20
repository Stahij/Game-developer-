import json
import tempfile
import unittest
from pathlib import Path

from tools.unity_split_reconstruct import reconstruct


class UnitySplitReconstructTests(unittest.TestCase):
    def test_reconstructs_contiguous_parts_in_numeric_order(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "Data"
            output = root / "out"
            source.mkdir()
            (source / "level1.split1").write_bytes(b"world")
            (source / "level1.split0").write_bytes(b"hello ")
            (source / "globalgamemanagers").write_bytes(b"ordinary")

            report = reconstruct(source, output)

            self.assertEqual((output / "level1").read_bytes(), b"hello world")
            self.assertEqual(report["split_group_count"], 1)
            self.assertEqual(report["reconstructed_split_group_count"], 1)
            self.assertEqual(report["ordinary_file_count"], 1)
            self.assertEqual(report["errors"], [])
            saved = json.loads((output / "unity-data-inventory.json").read_text())
            self.assertEqual(saved["reconstructed_files"][0]["file"], "level1")

    def test_reports_missing_split_part_without_creating_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "Data"
            output = root / "out"
            source.mkdir()
            (source / "level2.split0").write_bytes(b"first")
            (source / "level2.split2").write_bytes(b"third")

            report = reconstruct(source, output)

            self.assertEqual(report["reconstructed_split_group_count"], 0)
            self.assertEqual(report["errors"][0]["error"], "non-contiguous split indices")
            self.assertFalse((output / "level2").exists())


if __name__ == "__main__":
    unittest.main()
