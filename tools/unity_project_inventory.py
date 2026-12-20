#!/usr/bin/env python3
"""Create a reproducible inventory of an AssetRipper-exported Unity project."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


def files_with_suffix(root: Path, suffix: str) -> list[Path]:
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == suffix.lower())


def inventory(assets: Path, project_root: Path | None = None) -> dict[str, Any]:
    if not assets.is_dir():
        raise FileNotFoundError(assets)
    all_files = sorted(p for p in assets.rglob("*") if p.is_file())
    payload_files = [p for p in all_files if p.suffix != ".meta"]
    scenes = files_with_suffix(assets, ".unity")
    prefabs = files_with_suffix(assets, ".prefab")
    scripts = files_with_suffix(assets / "Scripts" / "Assembly-CSharp", ".cs")
    audio = [p for p in payload_files if p.suffix.lower() in {".ogg", ".wav", ".mp3", ".aiff", ".flac"}]
    category_dirs = [
        "AnimationClip", "AnimatorController", "AudioClip", "Avatar", "Font",
        "GameObject", "Material", "Mesh", "MonoBehaviour", "Plugins",
        "Resources", "Scripts", "Shader", "Sprite", "TextAsset", "Texture2D",
    ]
    category_counts: dict[str, int] = {}
    for name in category_dirs:
        directory = assets / name
        category_counts[name] = sum(1 for p in directory.rglob("*") if p.is_file() and p.suffix != ".meta") if directory.exists() else 0

    build_settings: list[str] = []
    settings_file = (project_root / "ProjectSettings" / "EditorBuildSettings.asset") if project_root else None
    if settings_file and settings_file.is_file():
        for line in settings_file.read_text(encoding="utf-8", errors="replace").splitlines():
            stripped = line.strip()
            if stripped.startswith("path:"):
                build_settings.append(stripped.split(":", 1)[1].strip())

    ship_prefabs = sorted(p.relative_to(assets).as_posix() for p in prefabs if "Resources/ships/" in p.as_posix())
    mission_prefabs = sorted(p.relative_to(assets).as_posix() for p in prefabs if "Resources/area/Mission" in p.as_posix())
    sailor_prefabs = sorted(p.relative_to(assets).as_posix() for p in prefabs if "Resources/sailors/prefabs/" in p.as_posix())
    text_assets = sorted(p.relative_to(assets).as_posix() for p in payload_files if p.suffix.lower() in {".txt", ".json", ".auto"})
    return {
        "schema_version": 1,
        "assets_root": str(assets),
        "total_file_count_including_meta": len(all_files),
        "payload_file_count_excluding_meta": len(payload_files),
        "payload_bytes": sum(p.stat().st_size for p in payload_files),
        "extension_counts": dict(sorted(Counter(p.suffix.lower() or "[no extension]" for p in payload_files).items())),
        "unity_category_counts": category_counts,
        "scene_count": len(scenes),
        "scenes": [p.relative_to(assets).as_posix() for p in scenes],
        "build_scene_order": build_settings,
        "prefab_count": len(prefabs),
        "ship_prefab_count": len(ship_prefabs),
        "ship_prefabs": ship_prefabs,
        "mission_prefab_count": len(mission_prefabs),
        "mission_prefabs": mission_prefabs,
        "sailor_prefab_count": len(sailor_prefabs),
        "sailor_prefabs": sailor_prefabs,
        "assembly_csharp_script_count": len(scripts),
        "assembly_csharp_scripts": [p.name for p in scripts],
        "audio_file_count": len(audio),
        "text_and_config_files": text_assets,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets", type=Path, help="ExportedProject/Assets directory")
    parser.add_argument("--project-root", type=Path, help="ExportedProject directory, for build settings")
    parser.add_argument("--output", type=Path, required=True, help="JSON output path")
    args = parser.parse_args()
    result = inventory(args.assets, args.project_root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in (
        "total_file_count_including_meta", "payload_file_count_excluding_meta",
        "payload_bytes", "unity_category_counts", "scene_count", "prefab_count",
        "ship_prefab_count", "mission_prefab_count", "sailor_prefab_count",
        "assembly_csharp_script_count", "audio_file_count",
    )}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
