#!/usr/bin/env python3
"""Compare ELF section contents without third-party dependencies.

The utility reports section hashes, sizes and byte-level changed ranges.
It does not infer the purpose of a binary modification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


class ELFError(ValueError):
    """Raised when an input is not a supported, well-formed ELF file."""


@dataclass(frozen=True)
class Section:
    name: str
    section_type: int
    flags: int
    offset: int
    size: int
    alignment: int
    entry_size: int
    data: bytes

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()


def _unpack(fmt: str, data: bytes, offset: int, context: str) -> tuple[Any, ...]:
    size = struct.calcsize(fmt)
    if offset < 0 or offset + size > len(data):
        raise ELFError(f"Truncated ELF while reading {context}")
    return struct.unpack_from(fmt, data, offset)


def parse_elf(data: bytes) -> dict[str, Section]:
    if len(data) < 16 or data[:4] != b"\x7fELF":
        raise ELFError("Input does not have an ELF magic header")
    elf_class, encoding = data[4], data[5]
    if elf_class not in (1, 2):
        raise ELFError(f"Unsupported ELF class: {elf_class}")
    if encoding not in (1, 2):
        raise ELFError(f"Unsupported ELF byte order: {encoding}")
    endian = "<" if encoding == 1 else ">"
    if elf_class == 2:
        header = _unpack(endian + "HHIQQQIHHHHHH", data, 16, "ELF64 header")
        shoff, shentsize, shnum, shstrndx = header[5], header[10], header[11], header[12]
        section_fmt = endian + "IIQQQQIIQQ"
    else:
        header = _unpack(endian + "HHIIIIIHHHHHH", data, 16, "ELF32 header")
        shoff, shentsize, shnum, shstrndx = header[5], header[10], header[11], header[12]
        section_fmt = endian + "IIIIIIIIII"
    expected = struct.calcsize(section_fmt)
    if shentsize < expected:
        raise ELFError(f"Section header entry size {shentsize} is smaller than {expected}")
    if shoff == 0 or shnum == 0:
        raise ELFError("ELF has no section header table or uses unsupported extended numbering")
    if shoff + shentsize * shnum > len(data):
        raise ELFError("Section header table extends beyond end of file")
    if shstrndx >= shnum:
        raise ELFError("Section-name string table index is out of range")

    headers = []
    for index in range(shnum):
        values = _unpack(section_fmt, data, shoff + index * shentsize, f"section header {index}")
        if elf_class == 2:
            name_off, section_type, flags, _addr, offset, size, _link, _info, alignment, entry_size = values
        else:
            name_off, section_type, flags, _addr, offset, size, _link, _info, alignment, entry_size = values
        headers.append((name_off, section_type, flags, offset, size, alignment, entry_size))

    str_header = headers[shstrndx]
    str_offset, str_size = str_header[3], str_header[4]
    if str_offset + str_size > len(data):
        raise ELFError("Section-name string table extends beyond end of file")
    strings = data[str_offset:str_offset + str_size]

    result: dict[str, Section] = {}
    for index, (name_off, section_type, flags, offset, size, alignment, entry_size) in enumerate(headers):
        if name_off >= len(strings) and name_off != 0:
            raise ELFError(f"Section {index} has an invalid name offset")
        end = strings.find(b"\0", name_off)
        if end < 0:
            raise ELFError(f"Section {index} has an unterminated name")
        name = strings[name_off:end].decode("utf-8", errors="replace")
        # SHT_NOBITS occupies memory but has no bytes in the file.
        if section_type == 8:
            section_data = b""
        else:
            if offset + size > len(data):
                raise ELFError(f"Section {name!r} extends beyond end of file")
            section_data = data[offset:offset + size]
        if name in result:
            name = f"{name}#{index}"
        result[name] = Section(name, section_type, flags, offset, size, alignment, entry_size, section_data)
    return result


def changed_ranges(left: bytes, right: bytes) -> list[dict[str, int]]:
    """Return contiguous differing byte ranges, including appended/truncated bytes."""
    limit = max(len(left), len(right))
    ranges: list[dict[str, int]] = []
    start: int | None = None
    for index in range(limit):
        differs = index >= len(left) or index >= len(right) or left[index] != right[index]
        if differs and start is None:
            start = index
        elif not differs and start is not None:
            ranges.append({"offset": start, "length": index - start})
            start = None
    if start is not None:
        ranges.append({"offset": start, "length": limit - start})
    return ranges


def compare_sections(original: dict[str, Section], modified: dict[str, Section]) -> dict[str, Any]:
    names = sorted(set(original) | set(modified))
    rows = []
    for name in names:
        a, b = original.get(name), modified.get(name)
        if a is None:
            status, ranges = "added", []
        elif b is None:
            status, ranges = "removed", []
        elif a.data == b.data and a.size == b.size:
            status, ranges = "identical", []
        else:
            status, ranges = "different", changed_ranges(a.data, b.data)
        rows.append({
            "name": name,
            "status": status,
            "original_size": a.size if a else None,
            "modified_size": b.size if b else None,
            "original_sha256": a.sha256 if a else None,
            "modified_sha256": b.sha256 if b else None,
            "changed_ranges": ranges,
        })
    return {"format": "elf-section-comparison-v1", "sections": rows}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="Original ELF file")
    parser.add_argument("modified", type=Path, help="Modified ELF file")
    parser.add_argument("-o", "--output", type=Path, help="Write JSON report to this path")
    args = parser.parse_args(argv)
    try:
        original = parse_elf(args.original.read_bytes())
        modified = parse_elf(args.modified.read_bytes())
        report = compare_sections(original, modified)
    except (OSError, ELFError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
