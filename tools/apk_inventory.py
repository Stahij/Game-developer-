#!/usr/bin/env python3
"""Compare APK/XAPK ZIP entries by SHA-256 without modifying source archives."""
from __future__ import annotations
import argparse
import hashlib
import json
import zipfile
from pathlib import Path


def inspect_archive(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        entries = {}
        for info in archive.infolist():
            if info.is_dir():
                continue
            data = archive.read(info.filename)
            entries[info.filename] = {
                "size": info.file_size,
                "compressed_size": info.compress_size,
                "sha256": hashlib.sha256(data).hexdigest(),
            }
    return {"path": str(path), "entries": entries}


def compare(left: dict, right: dict) -> dict:
    a, b = left["entries"], right["entries"]
    common = set(a) & set(b)
    return {
        "left": left["path"],
        "right": right["path"],
        "identical": sorted(name for name in common if a[name]["sha256"] == b[name]["sha256"]),
        "different": [
            {"path": name, "left": a[name], "right": b[name]}
            for name in sorted(common) if a[name]["sha256"] != b[name]["sha256"]
        ],
        "only_left": sorted(set(a) - set(b)),
        "only_right": sorted(set(b) - set(a)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    result = compare(inspect_archive(args.left), inspect_archive(args.right))
    print(f"Identical entries: {len(result['identical'])}")
    print(f"Different entries: {len(result['different'])}")
    print(f"Only in left: {len(result['only_left'])}")
    print(f"Only in right: {len(result['only_right'])}")
    for item in result["different"]:
        print(f"DIFF {item['path']} ({item['left']['size']} -> {item['right']['size']} bytes)")
    if args.json:
        args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
