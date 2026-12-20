#!/usr/bin/env python3
"""Reconstruct Unity split serialized files and produce an original-package inventory.

Only Python's standard library is required. The tool never modifies its input directory.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any

SPLIT_RE = re.compile(r"^(?P<base>.+)\.split(?P<index>\d+)$")
UNITY_VERSIONS = ("5", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "6000")


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def unity_header(path: Path) -> dict[str, Any]:
    """Read conservative header facts without pretending to parse the object table."""
    with path.open("rb") as stream:
        head = stream.read(64)
    result: dict[str, Any] = {
        "header_hex_64": head.hex(),
        "serialized_file_version_be": None,
        "engine_version": None,
        "format": "unknown",
    }
    if len(head) >= 16:
        version = struct.unpack_from(">I", head, 8)[0]
        if 5 <= version <= 30:
            result["serialized_file_version_be"] = version
            result["format"] = "Unity serialized-file header candidate"
    for match in re.finditer(rb"(?:5|2017|2018|2019|2020|2021|2022|2023|6000)\.[0-9][^\x00]{0,40}", head):
        try:
            candidate = match.group(0).decode("ascii")
        except UnicodeDecodeError:
            continue
        if any(candidate.startswith(v + ".") for v in UNITY_VERSIONS):
            result["engine_version"] = candidate
            break
    if head.startswith(b"UnityFS"):
        result["format"] = "UnityFS bundle"
    elif head.startswith(b"UnityRaw"):
        result["format"] = "UnityRaw bundle"
    elif head.startswith(b"UnityWeb"):
        result["format"] = "UnityWeb bundle"
    return result


def classify(path: Path, header: dict[str, Any]) -> str:
    name = path.name
    if name.endswith(".resource"):
        return "Unity resource stream"
    if name.endswith(".assets") or name in {
        "globalgamemanagers", "level0", "level1", "level2", "level3",
        "level4", "level5", "level6", "level7", "level8",
    }:
        return "Unity serialized asset candidate"
    if "bundle" in header["format"].lower():
        return header["format"]
    return "opaque Unity data / unidentified"


def reconstruct(data_dir: Path, output_dir: Path) -> dict[str, Any]:
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Unity Data directory does not exist: {data_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    groups: dict[str, dict[int, Path]] = {}
    ordinary: list[Path] = []
    for path in sorted(data_dir.iterdir()):
        if not path.is_file():
            continue
        match = SPLIT_RE.match(path.name)
        if match:
            groups.setdefault(match.group("base"), {})[int(match.group("index"))] = path
        else:
            ordinary.append(path)

    reconstructed: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for base, indexed in sorted(groups.items()):
        indices = sorted(indexed)
        expected = list(range(indices[-1] + 1)) if indices else []
        if indices != expected:
            errors.append({
                "base": base,
                "error": "non-contiguous split indices",
                "found": indices,
                "expected": expected,
            })
            continue
        destination = output_dir / base
        temp = destination.with_suffix(destination.suffix + ".partial")
        digest = hashlib.sha256()
        total = 0
        try:
            with temp.open("wb") as target:
                for index in indices:
                    with indexed[index].open("rb") as source:
                        while chunk := source.read(1024 * 1024):
                            target.write(chunk)
                            digest.update(chunk)
                            total += len(chunk)
            temp.replace(destination)
        except OSError as exc:
            temp.unlink(missing_ok=True)
            errors.append({"base": base, "error": str(exc)})
            continue
        header = unity_header(destination)
        reconstructed.append({
            "file": base,
            "parts": [indexed[i].name for i in indices],
            "part_count": len(indices),
            "size": total,
            "sha256": digest.hexdigest(),
            "classification": classify(destination, header),
            **header,
        })

    files: list[dict[str, Any]] = []
    for path in ordinary:
        header = unity_header(path)
        files.append({
            "file": path.name,
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
            "classification": classify(path, header),
            **header,
        })
    counts: dict[str, int] = {}
    for item in files + reconstructed:
        key = item["classification"]
        counts[key] = counts.get(key, 0) + 1
    report = {
        "schema_version": 1,
        "input_directory": str(data_dir),
        "reconstructed_directory": str(output_dir),
        "ordinary_file_count": len(files),
        "split_group_count": len(groups),
        "reconstructed_split_group_count": len(reconstructed),
        "total_indexed_file_count": len(files) + len(reconstructed),
        "classification_counts": dict(sorted(counts.items())),
        "errors": errors,
        "ordinary_files": files,
        "reconstructed_files": reconstructed,
    }
    (output_dir / "unity-data-inventory.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path, help="Path to extracted Unity assets/bin/Data")
    parser.add_argument("--output", type=Path, required=True,
                        help="Output directory for reconstructed files and JSON inventory")
    args = parser.parse_args()
    report = reconstruct(args.data_dir, args.output)
    print(json.dumps({key: report[key] for key in (
        "ordinary_file_count", "split_group_count", "reconstructed_split_group_count",
        "total_indexed_file_count", "classification_counts", "errors",
    )}, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
