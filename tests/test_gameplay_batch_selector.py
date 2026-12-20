#!/usr/bin/env python3
"""Regression tests for gameplay batch selection and disassembler prefixes."""
from __future__ import annotations
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "select_gameplay_disassembly_batches.py"

class BatchSelectorTests(unittest.TestCase):
    def test_qualified_class_prefix_matches_disassembler_contract(self):
        fixture = {
            "ScriptMethod": [
                {"Name": "HNG.Player$$Init", "Address": 4096},
                {"Name": "HNG.Player$$Save", "Address": 4100},
                {"Name": "HNG.Market$$Buy", "Address": 8192},
                {"Name": "UnityEngine.Object$$ToString", "Address": 12288},
            ]
        }
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "script.json"
            output = base / "manifest.json"
            source.write_text(json.dumps(fixture), encoding="utf-8")
            subprocess.run([
                sys.executable, str(SCRIPT), str(source), "--groups",
                "persistence_progression", "economy_trade", "--out", str(output)
            ], check=True, cwd=ROOT, capture_output=True, text=True)
            manifest = json.loads(output.read_text(encoding="utf-8"))
        persistence = manifest["groups"]["persistence_progression"]["classes"]
        self.assertEqual(len(persistence), 1)
        self.assertEqual(persistence[0]["class_prefix"], "HNG.Player$$")
        self.assertEqual(persistence[0]["method_records"], 2)
        self.assertEqual(persistence[0]["min_address"], "0x1000")
        self.assertEqual(persistence[0]["max_address"], "0x1004")
        economy = manifest["groups"]["economy_trade"]["classes"]
        self.assertEqual(economy[0]["class_prefix"], "HNG.Market$$")

if __name__ == "__main__":
    unittest.main()
