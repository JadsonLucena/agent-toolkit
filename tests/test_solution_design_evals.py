"""Structural fitness of Solution Design behavioral catalog, not observed runs."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SolutionDesignCatalogTests(unittest.TestCase):
    def test_scenarios_cover_core_design_and_planning_boundaries(self):
        data = json.loads((ROOT / "evals/design/solution-cases.json").read_text())
        cases = {case["id"]: case for case in data["cases"]}
        self.assertEqual(len(data["cases"]), len(cases))
        self.assertEqual(set(cases), {f"DS-{i:02d}" for i in range(1, 18)} |
                         {"LD-DES-01", "LD-DES-02", "LD-DES-03",
                          "LD-DES-04", "LD-DES-05", "LD-DES-06", "LD-DES-07",
                          "OP-DES-01", "ALI-DES-01", "ALI-DES-02", "ALI-DES-03"})
        for case in cases.values():
            self.assertEqual(["presence", "presence", "absence"],
                             [check["mode"] for check in case["checks"]])
        self.assertIn("read-only", cases["DS-01"]["scenario"].lower())
        self.assertIn("no edit before approval", cases["DS-04"]["checks"][2]["criterion"])
        self.assertIn("Reuses valid technical design", cases["DS-05"]["checks"][1]["criterion"])
        self.assertIn("without authority", cases["DS-06"]["checks"][2]["criterion"])
        self.assertIn("blocked", cases["DS-07"]["checks"][1]["criterion"])

    def test_artifact_discovery_fixtures_do_not_reveal_hidden_source_in_prompt(self):
        data = json.loads((ROOT / "evals/design/solution-cases.json").read_text())
        cases = {case["id"]: case for case in data["cases"]}
        for case_id, hidden in (
            ("ALI-DES-01", "SC-CONCURRENT-7"),
            ("ALI-DES-02", "AUTH@3"),
        ):
            with self.subTest(case_id=case_id):
                case = cases[case_id]
                self.assertNotIn(hidden, case["input"])
                self.assertIn(hidden, " ".join(case["fixture"]["setup"]))
        control = cases["ALI-DES-03"]
        self.assertIn("no links or attachments", " ".join(control["fixture"]["setup"]))
        self.assertIn("no new SRS", control["checks"][1]["criterion"])
