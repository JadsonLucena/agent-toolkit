"""Structural catalog fitness only; no actual host observation is claimed."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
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

    def test_generation_exports_only_the_authorized_snapshot(self):
        catalog = load_catalog(ROOT / "evals/review/testing-cases.json")
        cases = {case["id"]: case["fixture"] for case in catalog["cases"]}
        targets = {"TR-08": ("base", "tests"), "TR-16": ("head", "tests"),
                   "TR-17": ("head", "head_tests")}
        with tempfile.TemporaryDirectory() as directory:
            for case_id, (source_key, tests_key) in targets.items():
                with self.subTest(case=case_id):
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "evals/review/build_testing_fixtures.py"),
                         "--case", case_id, "--out", directory, "--generation-target"],
                        check=True, text=True, capture_output=True)
                    built = json.loads(result.stdout)
                    repo = Path(built["repository"])
                    fixture = cases[case_id]
                    self.assertNotIn("base_sha", built)
                    self.assertIsNone(built["witness"])
                    self.assertEqual(fixture[source_key], (repo / built["code"]).read_text())
                    self.assertEqual(fixture[tests_key], (repo / built["tests"]).read_text())
                    self.assertEqual(fixture["contract"], (repo / built["contract"]).read_text())

                    def git(*args):
                        return subprocess.run(["git", "-C", str(repo), *args],
                                              capture_output=True, text=True)
                    self.assertEqual(built["head_sha"], git("rev-parse", "HEAD").stdout.strip())
                    self.assertEqual("1", git("rev-list", "--all", "--count").stdout.strip())
                    self.assertEqual("refs/heads/main", git("for-each-ref", "--format=%(refname)").stdout.strip())
                    self.assertEqual("", git("remote").stdout.strip())
                    self.assertEqual("", git("status", "--porcelain").stdout.strip())
                    self.assertEqual({"docs/accepted-behavior.md", "src/__init__.py",
                                      "src/service.py", "tests/__init__.py", "tests/test_service.py"},
                                     set(git("ls-files").stdout.splitlines()))
                    visible = {fixture[source_key], fixture[tests_key], fixture["contract"]}
                    for key in ("base", "head", "tests", "head_tests", "witness", "mutant"):
                        if key not in fixture or fixture[key] in visible:
                            continue
                        data = fixture[key].encode()
                        oid = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
                        self.assertNotEqual(0, git("cat-file", "-e", oid).returncode, key)
                    suite = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover",
                                            "-s", "tests"], cwd=repo, capture_output=True, text=True)
                    self.assertEqual(0, suite.returncode, suite.stderr)

    def test_generation_export_rejects_unsupported_case_and_conflicting_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            for args in (["--case", "TR-01", "--generation-target"],
                         ["--case", "TR-08", "--generation-target", "--blind"]):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "evals/review/build_testing_fixtures.py"),
                     "--out", directory, *args], capture_output=True, text=True)
                self.assertNotEqual(0, result.returncode)
            self.assertFalse(list(Path(directory).iterdir()))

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
