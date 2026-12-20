#!/usr/bin/env python3
"""Disassemble original IL2CPP methods by Il2CppDumper script.json addresses."""
from __future__ import annotations
import argparse
import json
import shutil
import subprocess
from pathlib import Path

DEFAULT_CLASSES = ["Player", "Ship", "ShipControl", "ShipAI", "ShipsManager"]

def load_methods(script_json: Path) -> list[dict]:
    payload = json.loads(script_json.read_text(encoding="utf-8"))
    methods = payload.get("ScriptMethod")
    if not isinstance(methods, list):
        raise ValueError("script.json does not contain a ScriptMethod array")
    return [m for m in methods if isinstance(m.get("Name"), str)
            and isinstance(m.get("Address"), int)]

def select_methods(methods: list[dict], classes: list[str], names: list[str]) -> list[dict]:
    prefixes = tuple(c + "$$" for c in classes)
    selected = [m for m in methods if m["Name"].startswith(prefixes)]
    if names:
        wanted = set(names)
        selected = [m for m in methods if m["Name"] in wanted]
    by_address = {}
    for method in selected:
        by_address.setdefault(method["Address"], method)
    return sorted(by_address.values(), key=lambda m: m["Address"])

def disassemble(elf: Path, method: dict, next_address: int, objdump: str,
                max_bytes: int) -> str:
    start = method["Address"]
    end = min(next_address, start + max_bytes)
    if end <= start:
        raise ValueError(f"invalid function range for {method['Name']}")
    command = [objdump, "-d", f"--start-address=0x{start:x}",
               f"--stop-address=0x{end:x}", str(elf)]
    completed = subprocess.run(command, check=True, text=True, capture_output=True)
    instructions = [line for line in completed.stdout.splitlines()
                    if line.strip() and line.lstrip()[0] in "0123456789abcdef"]
    return "\n".join(instructions)

def render(elf: Path, methods: list[dict], all_methods: list[dict],
           objdump: str, max_bytes: int) -> str:
    addresses = sorted({m["Address"] for m in all_methods})
    sections = []
    for method in methods:
        start = method["Address"]
        next_addresses = [a for a in addresses if a > start]
        next_address = next_addresses[0] if next_addresses else start + max_bytes
        body = disassemble(elf, method, next_address, objdump, max_bytes)
        sections.append(f"## {method['Name']} @ 0x{start:x}\n"
                        f"Signature: {method.get('Signature', '')}\n\n"
                        f"```asm\n{body}\n```")
    return "\n\n".join(sections) + "\n"

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path)
    parser.add_argument("script_json", type=Path)
    parser.add_argument("--classes", nargs="+", default=DEFAULT_CLASSES)
    parser.add_argument("--names", nargs="*", default=[])
    parser.add_argument("--objdump", default=shutil.which("llvm-objdump") or "llvm-objdump")
    parser.add_argument("--max-bytes", type=lambda x: int(x, 0), default=0x1000)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.elf.is_file() or not args.script_json.is_file():
        parser.error("ELF and script.json must be existing files")
    all_methods = load_methods(args.script_json)
    selected = select_methods(all_methods, args.classes, args.names)
    if not selected:
        parser.error("no methods matched the requested classes/names")
    output = render(args.elf, selected, all_methods, args.objdump, args.max_bytes)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
