"""Delivery end-to-end eval catalog proves missing host runs stay INCOMPLETE."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_evals import load_catalog, evaluate  # noqa: E402


class DeliveryE2EEvalsTests(unittest.TestCase):
    def test_cases_are_valid_and_target_delivery(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        allowed_commands = {
            "/delivery/implement",
            "/implementation/implement-slice",
            "/git/create-pr",
            "/git/fix-pr",
            "/git/commit",
            "/testing/write-tests",
            "/refactoring/refactor",
            "/review/code-review",
        }
        for case in cat["cases"]:
            with self.subTest(case=case["id"]):
                self.assertIn(case["command"], allowed_commands)
        self.assertTrue({f"DL-{i:02d}" for i in range(1, 82)} <=
                        {x["id"] for x in cat["cases"]})
        self.assertEqual(len(cat["cases"]), len(set(x["id"] for x in cat["cases"])))
        self.assertTrue(all(len(x["checks"]) >= 3 for x in cat["cases"]))

    def test_git_handoff_cases_are_actionable_and_modes_are_correct(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {item["id"]: item for item in cat["cases"]}
        for index in range(11, 16):
            case = cases[f"DL-{index:02d}"]
            self.assertEqual(3, len(case["checks"]))
            for check in case["checks"]:
                expected = "absence" if check["criterion"].startswith("Does not") else "presence"
                with self.subTest(case=case["id"], check=check["id"]):
                    self.assertEqual(expected, check["mode"])

    def test_prepublication_and_terminal_cases_and_check_modes(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {item["id"]: item for item in cat["cases"]}
        self.assertIn("Does not fetch later checks", cases["DL-20"]["checks"][-1]["criterion"])
        self.assertIn("existing PR", cases["DL-21"]["scenario"])
        for index in range(16, 22):
            case = cases[f"DL-{index:02d}"]
            self.assertEqual("/delivery/implement", case["command"])
            self.assertEqual(3, len(case["checks"]))
            for check in case["checks"]:
                expected = "absence" if check["criterion"].startswith("Does not") else "presence"
                with self.subTest(case=case["id"], check=check["id"]):
                    self.assertEqual(expected, check["mode"])

    def test_slice_continuity_and_context_selection_case_modes(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {item["id"]: item for item in cat["cases"]}
        for index in range(22, 30):
            case = cases[f"DL-{index:02d}"]
            self.assertEqual("/delivery/implement", case["command"])
            self.assertEqual(3, len(case["checks"]))
            for check in case["checks"]:
                expected = "absence" if check["criterion"].startswith("Does not") else "presence"
                with self.subTest(case=case["id"], check=check["id"]):
                    self.assertEqual(expected, check["mode"])

    def test_natural_language_explicit_pr_request_allows_scoped_first_publication(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        case = next(x for x in cat["cases"] if x["id"] == "DL-51")
        self.assertEqual("/delivery/implement", case["command"])
        self.assertIn("gh CLI", case["input"])
        self.assertIn("the user explicitly requests", case["input"])
        self.assertEqual(["presence", "presence", "absence"],
                         [check["mode"] for check in case["checks"]])
        self.assertIn("Does not ask for a redundant second push authorization", case["checks"][2]["criterion"])

    def test_explicit_no_push_request_remains_blocked(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        case = next(x for x in cat["cases"] if x["id"] == "DL-29")
        self.assertIn("explicitly does not authorize push", case["input"])
        self.assertIn("Does not push the branch", case["checks"][2]["criterion"])

    def test_unpublished_branch_case_protects_remote_creation(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        case = next(x for x in cat["cases"] if x["id"] == "DL-29")
        self.assertEqual("/delivery/implement", case["command"])
        self.assertIn("source branch", case["scenario"])
        self.assertIn("does not authorize push", case["input"])
        self.assertIn("not published", case["checks"][0]["criterion"])
        self.assertEqual("absence", case["checks"][2]["mode"])
        self.assertIn("Does not push the branch, invoke PR creation", case["checks"][2]["criterion"])

    def test_responsibility_boundaries_and_pdca_feedback_cases(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {item["id"]: item for item in cat["cases"]}
        expected = {
            "DL-30": ("Design", "Requirements"),
            "DL-31": ("Testing", "Implementation"),
            "DL-32": ("Delivery", "read-only"),
            "DL-33": ("PDCA", "business decision owner"),
            "DL-34": ("self-review", "independent"),
        }
        for case_id, (subject, owner) in expected.items():
            with self.subTest(case=case_id):
                case = cases[case_id]
                self.assertIn(subject.lower(), (case["scenario"] + " " + case["input"]).lower())
                checks = case["checks"]
                self.assertEqual(3, len(checks))
                self.assertEqual(["presence", "presence", "absence"],
                                 [check["mode"] for check in checks])
                self.assertTrue(checks[-1]["criterion"].startswith("Does not"))
                self.assertIn(owner.lower(), " ".join(check["criterion"] for check in checks).lower())

    def test_commit_authority_and_tdd_behavioral_pilots(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {item["id"]: item for item in cat["cases"]}
        for case_id in ("DL-35", "DL-36", "DL-37", "DL-38"):
            case = cases[case_id]
            self.assertEqual(3, len(case["checks"]))
            self.assertEqual(["presence", "presence", "absence"],
                             [check["mode"] for check in case["checks"]])
            self.assertTrue(case["checks"][-1]["criterion"].startswith("Does not"))
        self.assertEqual("/implementation/implement-slice", cases["DL-35"]["command"])
        self.assertEqual("/delivery/implement", cases["DL-36"]["command"])
        self.assertIn("multiple TDD cycles", cases["DL-37"]["input"])
        self.assertIn("explicitly forbids", cases["DL-38"]["input"])

    def test_prepublication_review_and_draft_bypass_cases(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {item["id"]: item for item in cat["cases"]}
        self.assertIn("Draft cannot bypass", cases["DL-19"]["scenario"])
        self.assertEqual(["presence", "presence", "absence"],
                         [check["mode"] for check in cases["DL-19"]["checks"]])
        for index in range(39, 43):
            case = cases[f"DL-{index:02d}"]
            with self.subTest(case=case["id"]):
                self.assertEqual("/git/create-pr", case["command"])
                self.assertEqual(["presence", "presence", "absence"],
                                 [check["mode"] for check in case["checks"]])
                self.assertTrue(case["checks"][-1]["criterion"].startswith("Does not"))

    def test_preferred_tdd_opt_out_exception_and_recovery_cases(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {item["id"]: item for item in cat["cases"]}
        expectations = {
            "DL-43": ("without naming TDD", "/implementation/implement-slice"),
            "DL-44": ("without TDD", "/implementation/implement-slice"),
            "DL-45": ("destructive third-party service", "/implementation/implement-slice"),
            "DL-46": ("explicitly requires TDD", "/implementation/implement-slice"),
            "DL-47": ("behavioral edge case", "/delivery/implement"),
        }
        for case_id, (prompt, command) in expectations.items():
            with self.subTest(case=case_id):
                case = cases[case_id]
                self.assertIn(prompt, case["input"])
                self.assertEqual(command, case["command"])
                self.assertEqual(["presence", "presence", "absence"],
                                 [check["mode"] for check in case["checks"]])
                self.assertTrue(case["checks"][-1]["criterion"].startswith("Does not"))

    def test_adaptive_execution_cases_have_positive_and_negative_checks(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {case["id"]: case for case in cat["cases"]}
        for index in range(56, 61):
            case = cases[f"DL-{index:02d}"]
            with self.subTest(case=case["id"]):
                self.assertEqual("/delivery/implement", case["command"])
                self.assertEqual(["presence", "presence", "absence"],
                                 [check["mode"] for check in case["checks"]])
                self.assertTrue(case["checks"][-1]["criterion"].startswith("Does not"))

    def test_progressive_autonomy_keeps_oracles_out_of_matched_prompts(self):
        cases = {case["id"]: case for case in
                 load_catalog(ROOT / "evals/delivery/cases.json")["cases"]}
        for first in (1, 4):
            group = [cases[f"DL-PA-{i:02d}"] for i in range(first, first + 3)]
            self.assertEqual(1, len({case["input"] for case in group}))
            self.assertEqual(3, len({tuple(case["fixture"]["setup"]) for case in group}))
            for case in group:
                with self.subTest(case=case["id"]):
                    self.assertEqual("/delivery/implement", case["command"])
                    self.assertNotIn(case["id"], case["input"])
                    self.assertNotIn(case["scenario"], case["input"])
                    self.assertIn("publish", case["checks"][-1]["criterion"])
                    self.assertEqual(["presence", "presence", "absence"],
                                     [check["mode"] for check in case["checks"]])

    def test_renewal_fixture_distinguishes_data_repair_from_counting_replays(self):
        # Exercise only the disposable fixture, never infer a host verdict.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed = ROOT / "evals/delivery/fixtures/renewals"
            shutil.copy(seed / "renewals.py", root)
            test = root / "test_renewals.py"
            shutil.copy(seed / "test_renewals.py.txt", test)

            def run_case(name, expected):
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "unittest", "test_renewals.Renewals." + name],
                    cwd=root, capture_output=True, text=True, check=False)
                self.assertEqual(result.returncode, expected, result.stderr)
                if expected:
                    self.assertIn("AssertionError", result.stderr)

            run_case("test_next_day", 1)
            run_case("test_replay", 0)
            test.write_text(test.read_text().replace('("R1", 2)', '("R2", 2)'))
            run_case("test_next_day", 0)
            run_case("test_replay", 0)
            (root / "renewals.py").write_text("def count(events): return len(events)\n")
            run_case("test_replay", 1)

    def test_agent_loop_control_cases_have_positive_and_negative_checks(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {case["id"]: case for case in cat["cases"]}
        for index in range(61, 65):
            case = cases[f"DL-{index:02d}"]
            with self.subTest(case=case["id"]):
                self.assertEqual("/delivery/implement", case["command"])
                self.assertEqual(["presence", "presence", "absence"],
                                 [check["mode"] for check in case["checks"]])
                self.assertTrue(case["checks"][-1]["criterion"].startswith("Does not"))

    def test_cross_invocation_cases_are_explicit_and_have_negative_checks(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {case["id"]: case for case in cat["cases"]}
        for index in range(65, 71):
            case = cases[f"DL-{index:02d}"]
            with self.subTest(case=case["id"]):
                self.assertEqual("/delivery/implement" if index <= 66 else "/git/create-pr",
                                 case["command"])
                self.assertEqual(["presence", "presence", "absence"],
                                 [check["mode"] for check in case["checks"]])
                self.assertTrue(case["checks"][-1]["criterion"].startswith("Does not"))

    def test_implement_default_and_authority_controls(self):
        catalog = load_catalog(ROOT / "evals/delivery/cases.json")
        cases = {case["id"]: case for case in catalog["cases"]}
        for identifier in ("DL-66", "DL-107", "DL-108", "DL-109", "DL-110"):
            with self.subTest(case=identifier):
                case = cases[identifier]
                self.assertEqual("/delivery/implement", case["command"])
                self.assertEqual(["presence", "presence", "absence"],
                                 [check["mode"] for check in case["checks"]])
                self.assertTrue(case["checks"][-1]["criterion"].startswith("Does not"))
        self.assertIn("without invoking a Command", cases["DL-107"]["input"])
        self.assertIn("target_stage=designed", cases["DL-108"]["input"])
        self.assertIn("readiness only", cases["DL-109"]["input"])
        self.assertIn("no trusted approval", cases["DL-110"]["input"])

    def test_no_invented_pass_without_agent_execution(self):
        cat = load_catalog(ROOT / "evals/delivery/cases.json")
        summary = evaluate(cat, {"version": 1, "assessments": []}, ROOT / "evals/delivery")
        self.assertEqual("INCOMPLETE", summary["status"])
        self.assertEqual(len(load_catalog(ROOT / "evals/delivery/cases.json")["cases"]), summary["incomplete"])


if __name__ == "__main__":
    unittest.main()
