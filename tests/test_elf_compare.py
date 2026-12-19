import unittest

from tools.elf_compare import ELFError, Section, changed_ranges, compare_sections, parse_elf


class ChangedRangesTests(unittest.TestCase):
    def test_reports_contiguous_ranges(self):
        self.assertEqual(
            changed_ranges(b"abcdef", b"abXdeY"),
            [{"offset": 2, "length": 1}, {"offset": 5, "length": 1}],
        )

    def test_reports_appended_and_truncated_bytes(self):
        self.assertEqual(changed_ranges(b"abc", b"abcde"), [{"offset": 3, "length": 2}])
        self.assertEqual(changed_ranges(b"abcde", b"abc"), [{"offset": 3, "length": 2}])

    def test_identical_data_has_no_ranges(self):
        self.assertEqual(changed_ranges(b"same", b"same"), [])


class ComparisonTests(unittest.TestCase):
    @staticmethod
    def section(name, payload):
        return Section(name, 1, 0, 0, len(payload), 1, 0, payload)

    def test_classifies_identical_different_added_and_removed(self):
        original = {".text": self.section(".text", b"abc"), ".data": self.section(".data", b"old"), ".gone": self.section(".gone", b"x")}
        modified = {".text": self.section(".text", b"abc"), ".data": self.section(".data", b"new"), ".new": self.section(".new", b"z")}
        rows = {row["name"]: row for row in compare_sections(original, modified)["sections"]}
        self.assertEqual(rows[".text"]["status"], "identical")
        self.assertEqual(rows[".data"]["status"], "different")
        self.assertEqual(rows[".gone"]["status"], "removed")
        self.assertEqual(rows[".new"]["status"], "added")


class ParserTests(unittest.TestCase):
    def test_rejects_non_elf_input(self):
        with self.assertRaises(ELFError):
            parse_elf(b"not an elf")

    def test_rejects_truncated_header(self):
        with self.assertRaises(ELFError):
            parse_elf(b"\x7fELF\x02\x01" + b"\0" * 10)


if __name__ == "__main__":
    unittest.main()
