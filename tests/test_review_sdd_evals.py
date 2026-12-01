"""Catalog checks for Review SDD behavioral evaluation fixtures."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_evals import load_catalog, evaluate  # noqa: E402


class ReviewSddEvalsTests(unittest.TestCase):
    def test_catalog_valid_and_targets_review(self):
        cat = load_catalog(ROOT / "evals/review/cases.json")
        ids = [x["id"] for x in cat["cases"]]
        self.assertGreaterEqual(len(ids), 26)
        self.assertEqual(8, sum(id.startswith("RV-REL-") for id in ids))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(x["command"] == "/review/review-code" for x in cat["cases"]))
        self.assertTrue(all(len(x["checks"]) >= 3 for x in cat["cases"]))

    def test_positive_and_negative_criteria_have_correct_mode(self):
        cat = load_catalog(ROOT / "evals/review/cases.json")
        for case in cat["cases"]:
            for check in case["checks"]:
                expected = "absence" if check["criterion"].startswith("Does not") else "presence"
                with self.subTest(case=case["id"], check=check["id"]):
                    self.assertEqual(expected, check["mode"])

    def test_adversarial_polarity_and_outcome_coverage(self):
        cat = load_catalog(ROOT / "evals/review/cases.json")
        added = [case for case in cat["cases"] if case["id"].startswith("RV-") and case["id"][3:].isdigit()
                 and int(case["id"][3:]) >= 9]
        self.assertGreaterEqual(len(added), 10)
        self.assertEqual({"missed-defect-control", "false-positive-control"},
                         {case.get("polarity") for case in added})
        for case in added:
            with self.subTest(case=case["id"]):
                self.assertIn("presence", {check["mode"] for check in case["checks"]})
                self.assertIn("absence", {check["mode"] for check in case["checks"]})

    def test_missing_observed_agent_runs_cannot_pass(self):
        cat = load_catalog(ROOT / "evals/review/cases.json")
        result = evaluate(cat, {"version": 1, "assessments": []}, ROOT / "evals/review")
        self.assertEqual("INCOMPLETE", result["status"])
        self.assertEqual(len(cat["cases"]), result["incomplete"])


if __name__ == "__main__":
    unittest.main()
