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
        self.assertEqual({"TESTGEN-01", "TESTGEN-02", "TESTGEN-03", "TESTGEN-04"},
                         {c["id"] for c in catalog["cases"]})
        self.assertEqual({"/testing/generate-tests", "/implementation/implement-slice"},
                         {c["command"] for c in catalog["cases"]})
        result = evaluate(catalog, {"version": 1, "assessments": []}, path.parent)
        self.assertEqual("INCOMPLETE", result["status"])
        self.assertEqual(4, result["incomplete"])
