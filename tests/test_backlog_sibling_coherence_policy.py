"""Structural regressions for backlog sibling coherence and coordination.

These checks verify canonical policy wiring and evaluation coverage. They do not
claim that a live agent will always decompose work correctly; behavioral claims
require observed executions of the requirements evaluation cases.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


class BacklogSiblingCoherencePolicyTests(unittest.TestCase):
    def test_rule_rejects_peer_overlap_and_physical_decomposition(self):
        rule = read("contexts/requirements/rules/backlog.md")
        section = rule.split("## Sibling Coherence and Coordination", 1)[1].split(
            "## Use-Case and Journey Slicing", 1
        )[0]
        for token in (
            "non-overlapping intents",
            "comparable semantic level",
            "semantic containment",
            "explicit parent or coordination item",
            "same repository",
            "material delivery, ownership, compatibility, or rollback boundary",
            "invalid, unsafe, or misleading intermediate state",
            "verification",
        ):
            with self.subTest(token=token):
                self.assertIn(token.lower(), section.lower())

    def test_planning_state_checks_siblings_before_dependencies_and_readiness(self):
        skill = read("contexts/requirements/skills/backlog-planning/SKILL.md")
        diagram = skill.split("stateDiagram-v2", 1)[1].split("```", 1)[0]
        self.assertIn("Trace --> CheckSiblingCoherence", diagram)
        self.assertIn("CheckSiblingCoherence --> AnalyzeDependencies", diagram)
        self.assertIn("AnalyzeDependencies --> PrioritizeAndOrder", diagram)
        self.assertIn("PrioritizeAndOrder --> EvaluateReadiness", diagram)
        self.assertLess(
            diagram.index("CheckSiblingCoherence --> AnalyzeDependencies"),
            diagram.index("AnalyzeDependencies --> PrioritizeAndOrder"),
        )
        self.assertLess(
            diagram.index("AnalyzeDependencies --> PrioritizeAndOrder"),
            diagram.index("PrioritizeAndOrder --> EvaluateReadiness"),
        )
        self.assertIn("Sibling Coherence and Coordination at CheckSiblingCoherence", skill)

    def test_contract_can_preserve_work_role_and_relationships(self):
        contract = read("contracts/work-item.md")
        for token in (
            "`work_kind`",
            "`delivery`",
            "`verification`",
            "parent or coordination relationship",
            "verification relationship",
        ):
            with self.subTest(token=token):
                self.assertIn(token, contract)

    def test_evals_falsify_overlap_location_and_verification_failures(self):
        cases = {
            c["id"]: c
            for c in json.loads(read("evals/requirements/cases.json"))["cases"]
        }
        for case_id in ("PL-02", "PL-03", "PL-04", "PL-05"):
            with self.subTest(case_id=case_id):
                case = cases[case_id]
                self.assertEqual("/requirements/create-backlog", case["command"])
                self.assertEqual(
                    {"presence", "absence"},
                    {check["mode"] for check in case["checks"]},
                )
        self.assertIn("semantically contains", cases["PL-02"]["scenario"])
        self.assertIn("Same endpoint", cases["PL-03"]["scenario"])
        self.assertIn("Repository boundaries", cases["PL-04"]["scenario"])
        self.assertIn("Verification work", cases["PL-05"]["scenario"])


if __name__ == "__main__":
    unittest.main()
