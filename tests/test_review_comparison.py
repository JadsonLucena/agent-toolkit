"""Synthetic comparator unit tests, not observed agent evidence."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals/review"))
from compare_observations import compare


class ReviewComparisonTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {"version": 1, "cases": [{
            "id": "CASE", "command": "/review/code-review",
            "scenario": "Synthetic scorer test", "input": "Synthetic",
            "checks": [{"id": "c1", "mode": "presence", "criterion": "Evidence"}]
        }]}
        self.digest = "d" * 64
        self.a = {"version": 1, "catalog_sha256": self.digest,
                  "config": {"engcraft_revision": "a" * 40, "host": "test",
                             "host_version": "1", "model": "test", "model_revision": "1",
                             "reasoning": "fixed", "profile": "advisory",
                             "execution_mode": "native-solo", "security_audit": "off", "ocr": "off",
                             "track": "blind", "repetition": "1", "runtime_config_sha256": "e" * 64},
                  "fixtures": {"CASE": {"base_sha": "1" * 40, "head_sha": "2" * 40,
                                        "prompt_sha256": "3" * 64}},
                  "observations": {"version": 1, "assessments": []}}
        self.b = deepcopy(self.a)
        self.b["config"]["engcraft_revision"] = "b" * 40
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "trace.txt").write_text("synthetic evidence", encoding="utf-8")

    def result(self):
        return compare(self.catalog, self.digest, self.a, self.b, self.root,
                       self.root, "engcraft_revision")

    def record(self, arm, run_id, verdict):
        arm["observations"]["assessments"] = [{
            "case_id": "CASE", "reviewer": "unit-test", "transcript": "trace.txt",
            "run_id": run_id, "trace_ref": "synthetic-test/" + run_id,
            "checks": [{"id": "c1", "verdict": verdict, "rationale": "synthetic",
                        "quote": "synthetic evidence"}]
        }]

    def test_missing_or_partial_observations_are_not_success(self):
        self.assertEqual("INCOMPLETE", self.result()["status"])
        self.record(self.a, "a", "pass")
        self.assertEqual(0, self.result()["paired_complete"])

    def test_paired_improvement_and_regression_are_reported_separately(self):
        self.record(self.a, "a", "fail")
        self.record(self.b, "b", "pass")
        self.assertEqual(1, self.result()["improved"])
        self.assertEqual("COMPARED", self.result()["status"])
        self.record(self.a, "a", "pass")
        self.record(self.b, "b", "fail")
        self.assertEqual(1, self.result()["regressed"])

    def test_known_failure_with_missing_checks_is_not_complete_pair(self):
        self.catalog["cases"][0]["checks"].append(
            {"id": "c2", "mode": "absence", "criterion": "No unsupported claim"})
        self.record(self.a, "a", "fail")
        self.record(self.b, "b", "pass")
        result = self.result()
        self.assertEqual("FAILED", result["details"][0]["baseline"])
        self.assertEqual("INCOMPLETE", result["status"])
        self.assertEqual(0, result["paired_complete"])

    def test_changed_target_or_prompt_rejects_comparison(self):
        for field in ("head_sha", "prompt_sha256"):
            with self.subTest(field=field):
                old = self.b["fixtures"]["CASE"][field]
                self.b["fixtures"]["CASE"][field] = "4" * len(old)
                with self.assertRaisesRegex(ValueError, "identical"):
                    self.result()
                self.b["fixtures"]["CASE"][field] = old

    def test_unrecognized_revision_axis_and_key_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported comparison axis"):
            compare(self.catalog, self.digest, self.a, self.b, self.root,
                    self.root, "unexpected_revision")
        self.b["config"]["unexpected_revision"] = self.b["config"].pop("engcraft_revision")
        with self.assertRaisesRegex(ValueError, "complete experiment configuration required"):
            self.result()

    def test_confounding_configuration_and_catalog_drift_rejected(self):
        self.b["config"]["track"] = "evidence-assisted"
        with self.assertRaisesRegex(ValueError, "exactly"):
            self.result()
        self.b["config"]["track"] = "blind"
        self.b["catalog_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "catalog"):
            self.result()

    def test_reused_run_and_fabricated_quote_are_rejected(self):
        self.record(self.a, "a", "pass")
        self.record(self.b, "a", "pass")
        with self.assertRaisesRegex(ValueError, "reuse"):
            self.result()
        self.record(self.b, "b", "pass")
        self.b["observations"]["assessments"][0]["checks"][0]["quote"] = "not present"
        with self.assertRaisesRegex(ValueError, "quoted evidence"):
            self.result()


if __name__ == "__main__":
    unittest.main()
