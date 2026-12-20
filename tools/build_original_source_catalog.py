#!/usr/bin/env python3
"""Build a complete symbol/method catalog from an Il2CppDumper-Pro script.json.

This does not recreate original C# method bodies: IL2CPP has erased comments,
local names and original source layout. It preserves every recovered method
symbol, signature and native address for subsequent native analysis.
"""
from __future__ import annotations
import argparse, collections, csv, hashlib, json
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("script_json", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads(args.script_json.read_text(encoding="utf-8"))
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    methods = data.get("ScriptMethod", [])
    strings = data.get("ScriptString", [])
    metadata = data.get("ScriptMetadata", [])
    metadata_methods = data.get("ScriptMetadataMethod", [])
    rows = []
    type_counts = collections.Counter()
    namespace_counts = collections.Counter()
    for method in methods:
        name = method.get("Name", "")
        owner = name.split("$$", 1)[0].rsplit(".", 1)[0] if "$$" in name else name.rsplit(".", 1)[0]
        namespace = owner.rsplit(".", 1)[0] if "." in owner else ""
        type_counts[owner] += 1
        namespace_counts[namespace] += 1
        rows.append((f"0x{int(method.get('Address', 0)):X}", name, method.get("Signature", ""),
                     method.get("TypeSignature", ""), owner, namespace))
    rows.sort(key=lambda row: (row[4], row[1], row[0]))
    with (out / "methods.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\\t", lineterminator="\\n")
        writer.writerow(["native_address", "method_name", "signature", "type_signature",
                         "declaring_type_guess", "namespace_guess"])
        writer.writerows(rows)
    with (out / "types-and-metadata.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\\t", lineterminator="\\n")
        writer.writerow(["address", "name", "signature"])
        for item in metadata:
            writer.writerow([f"0x{int(item.get('Address', 0)):X}", item.get("Name", ""), item.get("Signature", "")])
    with (out / "strings.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\\t", lineterminator="\\n")
        writer.writerow(["address", "value"])
        for item in strings:
            writer.writerow([f"0x{int(item.get('Address', 0)):X}", item.get("Value", "")])
    summary = {
        "format": "Il2CppDumper-Pro script.json catalog",
        "methods_total": len(methods),
        "methods_with_native_address": sum(bool(item.get("Address")) for item in methods),
        "methods_without_native_address": sum(not item.get("Address") for item in methods),
        "unique_method_names": len({item.get("Name", "") for item in methods}),
        "types_or_metadata_entries": len(metadata),
        "string_entries": len(strings),
        "metadata_method_entries": len(metadata_methods),
        "declaring_type_guesses": len(type_counts),
        "namespace_guesses": len(namespace_counts),
        "top_namespaces": namespace_counts.most_common(50),
        "largest_types": type_counts.most_common(100),
        "source_recovery_limit": (
            "Native IL2CPP symbols and signatures are recoverable; original C# bodies, comments, "
            "local variable names and source layout are not present in this metadata. "
            "Native disassembly and semantic reconstruction are required."
        ),
        "input_sha256": hashlib.sha256(args.script_json.read_bytes()).hexdigest(),
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in (
        "methods_total", "methods_with_native_address", "methods_without_native_address",
        "unique_method_names", "types_or_metadata_entries", "string_entries",
        "metadata_method_entries", "declaring_type_guesses", "namespace_guesses"
    )}, indent=2))
    return 0 if summary["methods_without_native_address"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
