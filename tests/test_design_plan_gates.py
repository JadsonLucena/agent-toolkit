"""Structural fitness checks; live agent behavior requires host traces."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DesignPlanGateTests(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_design_readiness_is_distinct_from_execution_approval(self):
        text = self.read("contexts/design/skills/design-solution/SKILL.md")
        graph = text.split("```mermaid", 1)[1].split("```", 1)[0]
        self.assertIn("Design --> Evaluate", graph)
        self.assertIn("Evaluate --> Gate", graph)
        self.assertIn("Gate -->|Yes| Ready", graph)
        self.assertNotIn("Persist", graph)
        self.assertNotIn("Approval", graph)
        self.assertIn("Standalone read-only Design neither persists an execution plan nor requests execution approval", text)
        contract = self.read("contracts/design-plan.md")
        self.assertIn("Delivery owns composition", contract)
        self.assertIn("Persist the proposed exact version/digest", contract)
        self.assertIn("Record explicit human approval after presentation", contract)
        self.assertIn("stops edits, not read-only assessment", contract)

    def test_direct_entry_uses_shared_composition_without_mandatory_design(self):
        for path in (
            "contexts/implementation/rules/implementation.md",
            "contexts/testing/rules/testing.md",
        ):
            text = self.read(path)
            self.assertIn("shared read-only", text)
            self.assertIn("material technical decisions", text)
        self.assertIn("No mandatory Coordinator intermediary",
                      self.read("contexts/implementation/commands/implement-slice.md"))
        testing = self.read("contexts/testing/skills/generate-tests/SKILL.md")
        self.assertIn("PlanGate -->|No| Compose", testing)
        self.assertIn("Compose --> Stop", testing)

    def test_execution_only_drift_does_not_reopen_technical_design(self):
        text = self.read("contracts/design-plan.md")
        self.assertIn("Material execution-only drift returns to the responsible planning owner", text)
        self.assertIn("technical design drift also requires evaluated updated Solution Design", text)
        self.assertIn("Do not reopen unaffected technical decisions", text)
        self.assertIn("new plan approval", text)

    def test_edit_gates(self):
        implementation = self.read("contexts/implementation/skills/implement-slice/SKILL.md")
        testing = self.read("contexts/testing/skills/generate-tests/SKILL.md")
        self.assertIn("ApprovedPlan -->|No or missing| ComposePlan", implementation)
        self.assertIn("ComposePlan --> Block", implementation)
        self.assertIn("ApprovedPlan -->|Yes| Plan", implementation)
        self.assertIn("PlanGate -->|No| Compose", testing)
        self.assertIn("Compose --> Stop", testing)
        self.assertIn("PlanGate -->|Yes| Generate", testing)

    def test_approved_test_generation_preserves_owning_rule_mapping(self):
        testing = self.read("contexts/testing/skills/generate-tests/SKILL.md")
        graph = testing.split("```mermaid", 1)[1].split("```", 1)[0]
        self.assertIn(
            'PlanGate -->|Yes| Generate["Test Structure and Design and Test Doubles in testing.md"]',
            graph,
        )
        self.assertIn('PlanGate -->|No| Compose', graph)
        self.assertIn('Compose --> Stop["Stop pending approval or missing evidence"]', graph)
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

    def test_publication_revalidates_before_each_remote_effect(self):
        pr = self.read("contexts/git/skills/manage-pull-request/SKILL.md")
        self.assertIn("CreationGate -->|authorized and publishable| PrePublishPlanGate", pr)
        self.assertIn("PrePublishPlanGate -->|Yes| EnsureHead", pr)
        self.assertIn("PrePublishPlanGate -->|No| Blocked", pr)
        self.assertNotIn("CreationGate -->|authorized and publishable| EnsureHead", pr)
        self.assertIn("VerifyRemoteHead --> FinalPlanGate", pr)
        self.assertIn("FinalPlanGate -->|Yes| CreateRemotePR", pr)

    def test_conflict_resolution_reconciles_before_initial_and_revised_patch(self):
        skill = self.read("contexts/git/skills/resolve-merge-conflicts/SKILL.md")
        self.assertIn("Permission -->|yes| PlanCheck", skill)
        self.assertIn("PlanCheck -->|Yes| Apply", skill)
        self.assertIn("PlanCheck -->|No or material drift| Reconcile", skill)
        self.assertIn("Reconcile --> Blocked", skill)
        self.assertIn("Revise --> PlanCheck", skill)
        self.assertNotIn("Permission -->|yes| Apply", skill)
        self.assertIn("Permission -->|no: diagnose| ReportPlan", skill)

    def test_delivery_has_approval_transition(self):
        text = self.read("contexts/delivery/skills/coordinate-delivery/references/transition-contract.md")
        self.assertIn("| T04A |", text)
        self.assertIn("verified explicit approval after presentation", text)
