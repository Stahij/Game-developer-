import json
import tempfile
import unittest
from pathlib import Path

from tools.resolve_il2cpp_calls_full_metadata import analyze, build_address_index


class FullMetadataResolverTests(unittest.TestCase):
    def test_address_index_preserves_aliases_without_duplicates(self):
        methods = [
            {"Name": "A$$Run", "Address": 4096},
            {"Name": "B$$Run", "Address": 4096},
            {"Name": "A$$Run", "Address": 4096},
            {"Name": "C$$Go", "Address": 8192},
            {"Name": "Zero$$NoAddress", "Address": 0},
        ]
        self.assertEqual(build_address_index(methods), {
            4096: ["A$$Run", "B$$Run"],
            8192: ["C$$Go"],
        })

    def test_duplicate_address_is_reported_as_ambiguous(self):
        metadata = {"ScriptMethod": [
            {"Name": "A$$Run", "Address": 4096},
            {"Name": "B$$Run", "Address": 4096},
            {"Name": "C$$Unique", "Address": 8192},
        ]}
        disassembly = """## Caller$$Go @ 0x3000
  3000: 94000400 bl 0x4000
  3004: 940002ff bl 0x2000
  3008: 940003fe bl 0x3000
"""
        edges, summary = analyze(metadata, disassembly)
        self.assertEqual([edge["classification"] for edge in edges], [
            "ambiguous_metadata_address", "non_metadata_target", "non_metadata_target"
        ])
        self.assertEqual(json.loads(edges[0]["target_method_candidates"]), ["A$$Run", "B$$Run"])
        self.assertEqual(edges[0]["target_method"], "")
        self.assertEqual(summary["metadata_duplicate_address_count"], 1)
        self.assertEqual(summary["unique_ambiguous_metadata_targets"], 1)
        self.assertEqual(summary["unique_non_metadata_targets"], 2)

    def test_unique_metadata_target_and_selected_batch_classification(self):
        metadata = {"ScriptMethod": [
            {"Name": "A$$Run", "Address": 4096},
            {"Name": "B$$Call", "Address": 8192},
        ]}
        disassembly = """## A$$Run @ 0x1000
  1000: 94000400 bl 0x2000
  1004: 94000401 bl 0x3000
## B$$Call @ 0x2000
  2000: d65f03c0 ret
"""
        edges, summary = analyze(metadata, disassembly)
        self.assertEqual(edges[0]["classification"], "selected_batch_method")
        self.assertEqual(edges[0]["target_method"], "B$$Call")
        self.assertEqual(edges[1]["classification"], "non_metadata_target")
        self.assertEqual(summary["direct_bl_calls"], 2)
        self.assertEqual(summary["unique_metadata_targets"], 1)


if __name__ == "__main__":
    unittest.main()
