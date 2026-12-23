"""Structural catalog fitness only; no actual host observation is claimed."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_evals import load_catalog, evaluate


class TestGenerationEvals(unittest.TestCase):
    def test_catalog_and_unobserved_runs(self):
        path = ROOT / "evals/testing/cases.json"
        catalog = load_catalog(path)
        self.assertEqual({f"TESTGEN-{n:02d}" for n in range(1, 11)} | {"ALI-TEST-01"},
                         {c["id"] for c in catalog["cases"]})
        self.assertEqual({"/testing/write-tests", "/implementation/implement-slice"},
                         {c["command"] for c in catalog["cases"]})
        self.assertEqual(len(catalog["cases"]), len({c["id"] for c in catalog["cases"]}))
        for case in catalog["cases"]:
            self.assertEqual(["presence", "presence", "absence"],
                             [check["mode"] for check in case["checks"]])
        result = evaluate(catalog, {"version": 1, "assessments": []}, path.parent)
        self.assertEqual("INCOMPLETE", result["status"])
        self.assertEqual(len(catalog["cases"]), result["incomplete"])
