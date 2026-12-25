"""Structural regressions for falsifiable Change Boundary discovery classification.

These checks validate canonical policy wiring and eval coverage. They do not
prove that a live model classifies every discovery correctly.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


class RequirementsScopeClassificationPolicyTests(unittest.TestCase):
    def test_rule_requires_counterfactual_exclusion_before_material_classification(self):
        rule = read("contexts/requirements/rules/requirements.md")
        section = rule.split("### Counterfactual Scope Classification", 1)[1].split(
            "Individual scope decisions", 1
        )[0]
        for token in (
            "If this discovery were excluded from the Current Change Boundary",
            "necessary consequence",
            "missing critical guarantee",
            "separate change candidate",
            "clarification",
            "keep the classification unresolved",
            "implementation proximity",
            "not sufficient evidence",
        ):
            with self.subTest(token=token):
                self.assertIn(token, section)

    def test_elicitation_applies_counterfactual_during_reconciliation(self):
        skill = read("contexts/requirements/skills/requirements-elicitation/SKILL.md")
        protocol = skill.split("### Decision-frontier interview protocol", 1)[1].split(
            "## Output", 1
        )[0]
        self.assertIn("Counterfactual Scope Classification", protocol)
        self.assertIn("excluding it would prevent the original objective", protocol)
        self.assertIn("keep the classification unresolved", protocol)
        self.assertIn("implementation proximity as proof", protocol)

    def test_contract_preserves_counterfactual_basis_and_uncertainty(self):
        contract = read("contracts/requirements.md")
        for token in (
            "`scope_classification_basis`",
            "exclusion assumption",
            "Original Change Boundary objective",
            "critical guarantee",
            "unresolved facts",
        ):
            with self.subTest(token=token):
                self.assertIn(token, contract)

    def test_behavioral_cases_cover_separate_consequence_guarantee_and_unknown(self):
        cases = {
            c["id"]: c
            for c in json.loads(read("evals/requirements/cases.json"))["cases"]
        }
        expected = {
            "EL-19": "separate",
            "EL-20": "Necessary",
            "EL-21": "Critical",
            "EL-22": "Uncertain",
        }
        for case_id, marker in expected.items():
            with self.subTest(case_id=case_id):
                case = cases[case_id]
                self.assertEqual("/requirements/gather-requirements", case["command"])
                self.assertIn(marker.lower(), case["scenario"].lower())
                self.assertEqual(
                    {"presence", "absence"},
                    {check["mode"] for check in case["checks"]},
                )


if __name__ == "__main__":
    unittest.main()
