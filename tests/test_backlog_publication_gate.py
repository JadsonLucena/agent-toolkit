"""Structural regressions for aggregate scope reconciliation and backlog publication.

These checks verify canonical ownership, wiring and evaluation coverage. They do
not prove that a host enforces approval boundaries or that a provider mutation
is transactional; behavioral claims require observed host/tool executions.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


class BacklogPublicationGateTests(unittest.TestCase):
    def test_requirements_preserve_original_and_current_boundary(self):
        rule = read("contexts/requirements/rules/requirements.md")
        section = rule.split("## Change Boundary and Scope Drift", 1)[1].split(
            "## Business Events and Business Response", 1
        )[0]
        for token in (
            "Original Change Boundary",
            "Current Change Boundary",
            "necessary consequence",
            "missing critical guarantee",
            "separate change candidate",
            "aggregate delta",
        ):
            with self.subTest(token=token):
                self.assertIn(token, section)

    def test_publication_rule_defines_preview_and_batch_bound_authorization(self):
        rule = read("contexts/requirements/rules/publication.md")
        for token in (
            "Aggregate Boundary Gate",
            "Change Publication Preview",
            "Boundary Delta",
            "Work Breakdown",
            "Delivery / Coordination Footprint",
            "External Mutation Summary",
            "Mutation Authorization Scope",
            "semantic mutation batch",
            "Pure serialization",
            "Effect Integrity",
        ):
            with self.subTest(token=token):
                self.assertIn(token, rule)

    def test_publication_skill_gates_mutation_after_preview(self):
        skill = read("contexts/requirements/skills/backlog-publication/SKILL.md")
        diagram = skill.split("stateDiagram-v2", 1)[1].split("```", 1)[0]
        for edge in (
            "InspectPlan --> ReconcileBoundary",
            "BoundaryGate --> NeedBoundaryConfirmation",
            "BoundaryGate --> PreparePreview",
            "PresentPreview --> ApprovalGate",
            "ApprovalGate --> RevalidateBatch",
            "BatchGate --> ApplyBatch",
            "ApplyBatch --> VerifyEffects",
        ):
            with self.subTest(edge=edge):
                self.assertIn(edge, diagram)
        self.assertLess(
            diagram.index("PresentPreview --> ApprovalGate"),
            diagram.index("BatchGate --> ApplyBatch"),
        )

    def test_planning_commands_do_not_authorize_tracker_mutation(self):
        for path in (
            "contexts/requirements/commands/build-backlog.md",
            "contexts/requirements/commands/refine-backlog.md",
            "contexts/requirements/commands/specify-and-plan-change.md",
        ):
            with self.subTest(path=path):
                content = read(path)
                self.assertIn("publish-backlog", content)
                self.assertIn("mutation", content.lower())

    def test_contract_separates_preview_authorization_and_effects(self):
        contract = read("contracts/backlog-publication.md")
        for token in (
            "`boundary_delta`",
            "`mutation_batch`",
            "`authorization_state`",
            "approved semantic payload",
            "Effect Evidence",
            "Unknown external effects",
        ):
            with self.subTest(token=token):
                self.assertIn(token, contract)

    def test_behavioral_evals_cover_scope_preview_staleness_and_serialization(self):
        cases = {
            c["id"]: c
            for c in json.loads(read("evals/requirements/cases.json"))["cases"]
        }
        for case_id in ("PL-06", "PL-07", "PL-08", "PL-09"):
            with self.subTest(case_id=case_id):
                case = cases[case_id]
                self.assertEqual("/requirements/publish-backlog", case["command"])
                self.assertEqual(
                    {"presence", "absence"},
                    {check["mode"] for check in case["checks"]},
                )

    def test_canonical_inventory_and_plugins_expose_publication(self):
        architecture = read("docs/artifact-inventory.md")
        cursor = read(".cursor-plugin/plugin.json")
        claude = read(".claude-plugin/plugin.json")
        for token in (
            "`rules/publication.md`",
            "`skills/backlog-publication/SKILL.md`",
            "`commands/publish-backlog.md`",
            "`contracts/backlog-publication.md`",
        ):
            self.assertIn(token, architecture)
        self.assertIn("./contexts/requirements/commands/publish-backlog.md", cursor)
        self.assertIn("./contexts/requirements/rules/publication.md", cursor)
        self.assertIn("./contexts/requirements/commands/publish-backlog.md", claude)


if __name__ == "__main__":
    unittest.main()
