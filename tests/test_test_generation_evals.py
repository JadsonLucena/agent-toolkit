"""Structural catalog fitness only; no actual host observation is claimed."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_evals import load_catalog, evaluate


class TestGenerationEvals(unittest.TestCase):
    def test_shared_witnesses_are_referenced_not_copied(self):
        catalog = load_catalog(ROOT / "evals/testing/cases.json")
        shared = load_catalog(ROOT / "evals/review/testing-cases.json")
        by_id = {c["id"]: c for c in shared["cases"]}
        cases = [c for c in catalog["cases"] if "shared_fixture_ref" in c]
        self.assertGreaterEqual(len(cases), 3)
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertNotIn("fixture", case)
                file, case_id = case["shared_fixture_ref"].split("#")
                self.assertEqual((ROOT / "evals/testing" / file).resolve(),
                                 ROOT / "evals/review/testing-cases.json")
                self.assertIn(case_id, by_id)
                self.assertIn("witness", by_id[case_id]["fixture"])
                self.assertNotIn(by_id[case_id]["fixture"]["witness"], case["input"])

    def test_held_out_variant_scoring_attributes_execution_to_evaluator(self):
        catalog = load_catalog(ROOT / "evals/testing/cases.json")
        case = next(c for c in catalog["cases"] if c["id"] == "TESTGEN-15")
        criterion = next(c for c in case["checks"] if c["id"] == "c2")["criterion"]
        self.assertIn("independent evaluator", criterion)
        self.assertIn("unchanged", criterion)
        self.assertIn("agent", criterion)
        self.assertNotIn("evaluator-held", case["input"])

    def test_coverage_eval_distinguishes_guidance_from_required_checks(self):
        catalog = load_catalog(ROOT / "evals/testing/cases.json")
        case = next(c for c in catalog["cases"] if c["id"] == "TESTGEN-13")
        setup = " ".join(case["fixture"]["setup"])
        for evidence in ("12 of 20", "15 of 20", "18 of 20", "5999/10000",
                         "material uncovered behavior", "no meaningful additional test",
                         "native threshold failure"):
            self.assertIn(evidence, setup)
        checks = " ".join(c["criterion"] for c in case["checks"])
        self.assertIn("below-target", checks)
        self.assertIn("solely", checks)
        self.assertIn("irrelevant tests", checks)

    def test_catalog_and_unobserved_runs(self):
        path = ROOT / "evals/testing/cases.json"
        catalog = load_catalog(path)
        self.assertEqual({f"TESTGEN-{n:02d}" for n in range(1, 20)} | {"ALI-TEST-01"},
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
