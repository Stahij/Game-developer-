import tempfile
import unittest
from pathlib import Path

from tools.il2cpp_native_diff import ELFError, read_elf_sections


class ELFParserTests(unittest.TestCase):
    def test_rejects_non_elf_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "not-elf.bin"
            path.write_bytes(b"not an ELF binary")
            with self.assertRaises(ELFError):
                read_elf_sections(path)


if __name__ == "__main__":
    unittest.main()
