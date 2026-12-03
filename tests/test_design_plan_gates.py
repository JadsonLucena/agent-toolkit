"""Structural fitness checks; live agent behavior requires host traces."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DesignPlanGateTests(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_design_presents_before_approval(self):
        text = self.read("contexts/design/skills/design-solution/SKILL.md")
        self.assertIn("Compose --> Persist", text)
        self.assertIn("Persist --> Approval", text)
        self.assertIn("Approval -->|Pending/rejected/unavailable| Block", text)

    def test_edit_gates(self):
        implementation = self.read("contexts/implementation/skills/implement-slice/SKILL.md")
        testing = self.read("contexts/testing/skills/generate-tests/SKILL.md")
        self.assertIn("ApprovedPlan -->|No or missing| Block", implementation)
        self.assertIn("ApprovedPlan -->|Yes| Plan", implementation)
        self.assertIn("PlanGate -->|No| Stop", testing)
        self.assertIn("PlanGate -->|Yes| Generate", testing)

    def test_approved_test_generation_preserves_owning_rule_mapping(self):
        testing = self.read("contexts/testing/skills/generate-tests/SKILL.md")
        graph = testing.split("```mermaid", 1)[1].split("```", 1)[0]
        self.assertIn(
            'PlanGate -->|Yes| Generate["Test Structure and Design and Test Doubles in testing.md"]',
            graph,
        )
        self.assertIn('PlanGate -->|No| Stop["Stop with approval or evidence blocker"]', graph)
        self.assertNotIn('Stop["Test Structure', graph)
        self.assertIn("DeveloperAlert -->|Can continue safely| PlanGate", graph)
        self.assertIn("Diagnose -->|Test-artifact defect can be fixed| PlanGate", graph)

    def test_commit_and_pr_gates(self):
        commit = self.read("contexts/git/skills/create-semantic-commits/SKILL.md")
        pr = self.read("contexts/git/skills/manage-pull-request/SKILL.md")
        self.assertIn("PlanConformance --> Blocked", commit)
        self.assertIn("BindCommit --> Blocked", commit)
        self.assertIn("FinalPlanGate -->|No| Blocked", pr)
        self.assertIn("FinalPlanGate -->|Yes| CreateRemotePR", pr)

    def test_delivery_has_approval_transition(self):
        text = self.read("contexts/delivery/skills/coordinate-delivery/references/transition-contract.md")
        self.assertIn("| T04A |", text)
        self.assertIn("verified explicit approval after presentation", text)
