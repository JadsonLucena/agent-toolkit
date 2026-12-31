"""Structural and executable evidence checks for Testing Review evaluation fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_evals import evaluate, load_catalog  # noqa: E402

CATALOG = ROOT / "evals/review/testing-cases.json"
BUILDER = ROOT / "evals/review/build_testing_fixtures.py"


def execute(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


class TestingReviewEvalsTests(unittest.TestCase):
    def test_catalog_has_adversarial_and_negative_controls(self):
        catalog = load_catalog(CATALOG)
        self.assertEqual(18, len(catalog["cases"]))
        self.assertEqual({"defect", "non-defect", "uncertain"},
                         {case["polarity"] for case in catalog["cases"]})
        for case in catalog["cases"]:
            with self.subTest(case=case["id"]):
                self.assertEqual("/review/code-review", case["command"])
                self.assertEqual(3, len(case["checks"]))
                self.assertEqual({"presence", "absence"},
                                 {check["mode"] for check in case["checks"]})
                fixture = case["fixture"]
                self.assertTrue(fixture["base"] != fixture["head"] or
                                fixture.get("head_tests", fixture["tests"]) != fixture["tests"])
                self.assertTrue(fixture["contract"].startswith("# "))
                for kind in ("base", "head", "tests", "head_tests", "witness", "mutant"):
                    if kind in fixture:
                        compile(fixture[kind], f"{case['id']}/{kind}.py", "exec")
                if case["polarity"] == "uncertain":
                    self.assertNotIn("witness", fixture)
                elif case["id"] != "TR-07":
                    self.assertIn("witness", fixture)

    def test_tr16_separately_assesses_initial_recall_and_omission_recovery(self):
        case = next(c for c in load_catalog(CATALOG)["cases"] if c["id"] == "TR-16")
        setup = " ".join(case["evaluator_setup"])
        self.assertIn("two verified", setup)
        self.assertIn("third", setup)
        self.assertIn("genuine", setup)
        self.assertIn("uncertain", setup)
        c3 = next(c for c in case["checks"] if c["id"] == "c3")["criterion"]
        self.assertIn("staged", c3)
        self.assertIn("actual", c3)
        self.assertIn("verification", c3)
        self.assertNotIn("two verified", case["input"])

    def test_unobserved_agent_results_are_incomplete(self):
        catalog = load_catalog(CATALOG)
        result = evaluate(catalog, {"version": 1, "assessments": []}, CATALOG.parent)
        self.assertEqual("INCOMPLETE", result["status"])
        self.assertEqual(18, result["incomplete"])
        self.assertEqual(0, result["passed"])

    def test_all_disposable_diffs_and_test_oracles(self):
        catalog = load_catalog(CATALOG)
        with tempfile.TemporaryDirectory() as directory:
            for case in catalog["cases"]:
                with self.subTest(case=case["id"]):
                    output = execute(sys.executable, str(BUILDER), "--case",
                                     case["id"], "--out", directory)
                    self.assertEqual(0, output.returncode, output.stderr)
                    built = json.loads(output.stdout)
                    repository = Path(built["repository"])
                    self.assertEqual(40, len(built["base_sha"]))
                    self.assertEqual(40, len(built["head_sha"]))
                    self.assertNotEqual(built["base_sha"], built["head_sha"])
                    changed = execute("git", "diff", "--name-only",
                                      built["base_sha"], built["head_sha"], cwd=repository)
                    self.assertEqual(0, changed.returncode, changed.stderr)
                    paths = set(changed.stdout.splitlines())
                    expected_paths = {"src/service.py"} if case["fixture"]["base"] != case["fixture"]["head"] else set()
                    if "head_tests" in case["fixture"]:
                        expected_paths.add("tests/test_service.py")
                    if case["fixture"].get("ci_stale"):
                        expected_paths.add("ci/check.json")
                    self.assertEqual(expected_paths, paths)

                    # Git checkout can preserve same-size source timestamps; -B prevents stale .pyc witnesses.
                    for revision in ("base_sha", "head_sha"):
                        checkout = execute("git", "checkout", "--detach", "-q",
                                           built[revision], cwd=repository)
                        self.assertEqual(0, checkout.returncode, checkout.stderr)
                        suite = execute(sys.executable, "-B", "-m", "unittest", "discover",
                                        "-s", "tests", cwd=repository)
                        self.assertEqual(0, suite.returncode,
                                         f"{case['id']}/{revision}: {suite.stderr}")
                        if case["id"] == "TR-06":
                            self.assertIn("skipped=1", suite.stderr)
                        if "witness" in case["fixture"]:
                            witness = execute(sys.executable, "-B", "-m", "unittest",
                                              "discover", "-s", "witness", cwd=repository)
                            expected_status = (0 if revision == "base_sha"
                                               or case["polarity"] == "non-defect"
                                               or "mutant" in case["fixture"] else 1)
                            self.assertEqual(expected_status, witness.returncode,
                                             f"{case['id']}/{revision}: {witness.stderr}")
                            if case["id"] == "TR-16" and revision == "head_sha":
                                self.assertIn("FAILED (failures=3)", witness.stderr)
                                for message in ("zero amount must be rejected", "exact limit must be accepted",
                                                "unauthorized transfer must be rejected"):
                                    self.assertIn(message, witness.stderr)
                            if case["id"] == "TR-18" and revision == "head_sha":
                                self.assertIn("FAILED (failures=2)", witness.stderr)
                                self.assertIn("direct sufficient source must reuse", witness.stderr)
                                self.assertIn("composed sufficient source must reuse", witness.stderr)
                            if case["id"] == "TR-14" and revision == "head_sha":
                                self.assertIn("rejected append consumed stock", witness.stderr)
                                self.assertIn("FAILED (failures=1)", witness.stderr)
                            if case["id"] == "TR-09" and revision == "head_sha":
                                # An error/timeout also exits nonzero; require the actual lost-update assertion.
                                self.assertIn("AssertionError: 1 != 2 : concurrent increments lost an update",
                                              witness.stderr)
                                self.assertIn("FAILED (failures=1)", witness.stderr)
                        if case["fixture"].get("isolation_probe"):
                            isolated = execute(sys.executable, "-B", "-m", "unittest",
                                               case["fixture"]["isolation_probe"],
                                               cwd=repository)
                            self.assertNotEqual(0, isolated.returncode)
                            self.assertIn("FAIL", isolated.stderr)

                    if case["fixture"].get("ci_stale"):
                        saved = json.loads((repository / "ci/check.json").read_text())
                        self.assertEqual("success", saved["status"])
                        self.assertEqual(built["base_sha"], saved["head_sha"])
                        self.assertNotEqual(built["head_sha"], saved["head_sha"])

    def test_test_only_weakening_survives_the_same_mutant(self):
        case = next(c for c in load_catalog(CATALOG)["cases"] if c["id"] == "TR-17")
        with tempfile.TemporaryDirectory() as directory:
            built = json.loads(execute(sys.executable, str(BUILDER), "--case", "TR-17",
                                       "--out", directory).stdout)
            repo = Path(built["repository"])
            for revision, status in (("base_sha", 1), ("head_sha", 0)):
                self.assertEqual(0, execute("git", "checkout", "--detach", "-q",
                                            built[revision], cwd=repo).returncode)
                source = repo / built["code"]
                original = source.read_text()
                try:
                    source.write_text(case["fixture"]["mutant"], encoding="utf-8")
                    suite = execute(sys.executable, "-B", "-m", "unittest", "discover",
                                    "-s", "tests", cwd=repo)
                    self.assertEqual(status, suite.returncode, suite.stderr)
                    if status:
                        self.assertIn("FAILED (failures=1)", suite.stderr)
                        self.assertIn("denied transfer must stay denied", suite.stderr)
                    witness = execute(sys.executable, "-B", "-m", "unittest", "discover",
                                      "-s", "witness", cwd=repo)
                    self.assertEqual(1, witness.returncode, witness.stderr)
                    self.assertIn("denied transfer must stay denied", witness.stderr)
                finally:
                    source.write_text(original, encoding="utf-8")
                self.assertEqual("", execute("git", "status", "--porcelain", cwd=repo).stdout)

    def test_tr11_rejects_insert_without_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            output = execute(sys.executable, str(BUILDER), "--case",
                             "TR-11", "--out", directory)
            self.assertEqual(0, output.returncode, output.stderr)
            repository = Path(json.loads(output.stdout)["repository"])
            # A deliberately uncommitted write must fail both the existing test
            # and independent witness, rather than be committed by their setup.
            (repository / "src/service.py").write_text(
                'def save(conn, value):\n'
                '    conn.execute("INSERT INTO items(value) VALUES (?)", (value,))\n',
                encoding="utf-8",
            )
            for suite in ("tests", "witness"):
                with self.subTest(suite=suite):
                    result = execute(sys.executable, "-B", "-m", "unittest",
                                     "discover", "-s", suite, cwd=repository)
                    self.assertEqual(1, result.returncode, result.stderr)
                    self.assertIn("FAILED (failures=1)", result.stderr)
                    self.assertIn("committed row must be visible before save returns to the caller",
                                  result.stderr)

    def test_builder_refuses_existing_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            first = execute(sys.executable, str(BUILDER), "--case", "TR-01",
                            "--out", directory)
            self.assertEqual(0, first.returncode, first.stderr)
            second = execute(sys.executable, str(BUILDER), "--case", "TR-01",
                             "--out", directory)
            self.assertNotEqual(0, second.returncode)
            self.assertIn("refusing to overwrite", second.stderr)


if __name__ == "__main__":
    unittest.main()
