import tempfile
import unittest
from pathlib import Path

from tools.unity_project_inventory import inventory


class UnityProjectInventoryTests(unittest.TestCase):
    def test_counts_assets_and_build_scenes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            assets = root / "Assets"
            project = root / "ExportedProject"
            (assets / "Resources" / "ships").mkdir(parents=True)
            (assets / "_Scenes").mkdir()
            (assets / "Scripts" / "Assembly-CSharp").mkdir(parents=True)
            (assets / "Resources" / "ships" / "Ship_brig.prefab").write_text("prefab")
            (assets / "Resources" / "ships" / "Ship_brig.prefab.meta").write_text("meta")
            (assets / "_Scenes" / "sea.unity").write_text("scene")
            (assets / "Scripts" / "Assembly-CSharp" / "Ship.cs").write_text("class Ship {}")
            (project / "ProjectSettings").mkdir(parents=True)
            (project / "ProjectSettings" / "EditorBuildSettings.asset").write_text(
                "m_Scenes:\n  - enabled: 1\n    path: Assets/_Scenes/sea.unity\n"
            )

            result = inventory(assets, project)

            self.assertEqual(result["total_file_count_including_meta"], 4)
            self.assertEqual(result["payload_file_count_excluding_meta"], 3)
            self.assertEqual(result["scene_count"], 1)
            self.assertEqual(result["prefab_count"], 1)
            self.assertEqual(result["ship_prefab_count"], 1)
            self.assertEqual(result["assembly_csharp_script_count"], 1)
            self.assertEqual(result["build_scene_order"], ["Assets/_Scenes/sea.unity"])


if __name__ == "__main__":
    unittest.main()
