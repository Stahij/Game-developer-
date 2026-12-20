#!/usr/bin/env python3
"""Compare named sections in two ELF64 little-endian binaries and report changed byte ranges."""
from __future__ import annotations
import argparse, hashlib, json, struct
from pathlib import Path
from typing import Any

ELF_HEADER = struct.Struct("<16sHHIQQQIHHHHHH")
ELF_SECTION = struct.Struct("<IIQQQQIIQQ")

class ELFError(ValueError):
    """Raised when an input is not a supported ELF64 little-endian file."""

def read_elf_sections(path: Path) -> dict[str, dict[str, Any]]:
    data = path.read_bytes()
    if len(data) < ELF_HEADER.size:
        raise ELFError(f"{path}: file is shorter than an ELF header")
    header = ELF_HEADER.unpack_from(data)
    ident = header[0]
    if ident[:4] != b"\x7fELF" or ident[4] != 2 or ident[5] != 1:
        raise ELFError(f"{path}: expected ELF64 little-endian input")
    if header[2] != 183:
        raise ELFError(f"{path}: expected AArch64 (e_machine=183), got {header[2]}")
    shoff, shentsize, shnum, shstrndx = header[6], header[11], header[12], header[13]
    if shentsize < ELF_SECTION.size or shnum == 0 or shstrndx >= shnum:
        raise ELFError(f"{path}: invalid or unsupported section table")
    if shoff + shentsize * shnum > len(data):
        raise ELFError(f"{path}: section table exceeds file size")
    entries = [ELF_SECTION.unpack_from(data, shoff + i * shentsize) for i in range(shnum)]
    names_entry = entries[shstrndx]
    names = data[names_entry[4]:names_entry[4] + names_entry[5]]
    result = {}
    for entry in entries:
        name_off, section_type, _flags, address, offset, size = entry[:6]
        if name_off >= len(names) or section_type == 8:
            continue
        name_end = names.find(b"\0", name_off)
        if name_end < 0:
            continue
        name = names[name_off:name_end].decode("utf-8", errors="replace")
        if not name:
            continue
        if offset + size > len(data):
            raise ELFError(f"{path}: section {name} exceeds file size")
        payload = data[offset:offset + size]
        result[name] = {"address": address, "offset": offset, "size": size,
                        "sha256": hashlib.sha256(payload).hexdigest(), "data": payload}
    return result

def differing_runs(left: bytes, right: bytes) -> list[tuple[int, int]]:
    if len(left) != len(right):
        raise ValueError("section payload sizes differ; byte offsets are not directly comparable")
    runs, start = [], None
    for index, (a, b) in enumerate(zip(left, right)):
        if a != b and start is None:
            start = index
        elif a == b and start is not None:
            runs.append((start, index)); start = None
    if start is not None:
        runs.append((start, len(left)))
    return runs

def merge_runs(runs: list[tuple[int, int]], max_gap: int) -> list[tuple[int, int]]:
    if max_gap < 0:
        raise ValueError("max_gap must be non-negative")
    merged = []
    for start, end in runs:
        if merged and start - merged[-1][1] <= max_gap:
            merged[-1][1] = end
        else:
            merged.append([start, end])
    return [(start, end) for start, end in merged]

def compare_section(original: dict[str, Any], modified: dict[str, Any], max_gap: int) -> dict[str, Any]:
    if original["size"] != modified["size"] or original["address"] != modified["address"]:
        raise ValueError("section sizes or virtual addresses differ")
    left, right = original["data"], modified["data"]
    runs = differing_runs(left, right)
    groups = merge_runs(runs, max_gap)
    base = original["address"]
    def serialize(start: int, end: int) -> dict[str, Any]:
        return {"section_offset": start, "start_va": f"0x{base + start:x}",
                "end_va_exclusive": f"0x{base + end:x}", "length": end - start}
    return {"size": len(left), "original_sha256": original["sha256"],
            "modified_sha256": modified["sha256"],
            "different_bytes": sum(end - start for start, end in runs),
            "raw_differing_runs": len(runs), "merged_regions": len(groups),
            "merge_gap_bytes": max_gap, "regions": [serialize(*x) for x in groups],
            "raw_runs": [serialize(*x) for x in runs]}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path); parser.add_argument("modified", type=Path)
    parser.add_argument("--sections", nargs="+", default=[".text"])
    parser.add_argument("--merge-gap", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    original, modified = read_elf_sections(args.original), read_elf_sections(args.modified)
    report = {"format": "il2cpp-native-diff-v1", "original": str(args.original),
              "modified": str(args.modified), "sections": {}}
    for name in args.sections:
        if name not in original or name not in modified:
            raise SystemExit(f"section {name!r} is missing from one input")
        report["sections"][name] = compare_section(original[name], modified[name], args.merge_gap)
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
