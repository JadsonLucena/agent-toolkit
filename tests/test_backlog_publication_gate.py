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
            "contexts/requirements/commands/create-backlog.md",
            "contexts/requirements/commands/backlog-refinement.md",
            "contexts/requirements/commands/plan-change.md",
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

    def test_artifact_coverage_is_wired_before_readiness_and_preview(self):
        rule = read("contexts/requirements/rules/backlog.md").split(
            "## Artifact associations", 1
        )[1].split("\n## ", 1)[0]
        self.assertIn("all their relevant work-item consumers", rule)
        self.assertIn("each item's material obligations", rule)
        planning = read("contexts/requirements/skills/backlog-planning/SKILL.md")
        diagram = planning.split("stateDiagram-v2", 1)[1].split("```", 1)[0]
        self.assertIn("InspectSources --> ClassifyWork", diagram)
        self.assertIn(
            "At InspectSources, apply the Requirements Rule's Work Items and Knowledge "
            "Recovery guidance to any existing work item before ClassifyWork",
            planning,
        )
        self.assertIn("EvaluateReadiness --> Readiness", diagram)
        self.assertIn("Readiness --> RevisePlan", diagram)
        self.assertIn("at Trace and EvaluateReadiness", planning)
        self.assertIn("bidirectional reconciliation", planning)
        self.assertIn("correctable omissions to RevisePlan", planning)
        handoff = read("contracts/work-item.md").split(
            "## Associated knowledge", 1
        )[1].split("\n## ", 1)[0]
        self.assertIn("coverage findings and dispositions", handoff)
        publication = read("contexts/requirements/rules/publication.md").split(
            "## Artifact association publication", 1
        )[1].split("\n## ", 1)[0]
        self.assertIn("Before presenting the preview", publication)
        self.assertIn("material planned associations", publication)
        self.assertIn("explicit exclusions or pending gaps", publication)
        self.assertIn("Verify each approved association", publication)
        skill = read("contexts/requirements/skills/backlog-publication/SKILL.md")
        self.assertIn("at InspectPlan and PreparePreview", skill)
        self.assertIn("at RevalidateBatch, VerifyEffects and EffectsGate", skill)
        self.assertIn("Complete after reconciliation does not mean", skill)

    def test_artifact_only_repair_has_same_authorization_boundary(self):
        for path in (
            "contexts/requirements/commands/publish-backlog.md",
            "contexts/requirements/skills/backlog-publication/SKILL.md",
            "contexts/requirements/rules/publication.md",
            "contracts/backlog-publication.md",
        ):
            with self.subTest(path=path):
                content = read(path)
                self.assertIn("artifact", content.lower())
                self.assertIn("approval", content.lower())
        contract = read("contracts/backlog-publication.md")
        self.assertIn("scoped artifact-association-only batch", contract)
        self.assertIn("without a new backlog or PR", contract)
        self.assertIn("An item creation success does not establish attachment success", contract)

    def test_artifact_lifecycle_evals_cover_planning_and_publication(self):
        cases = {
            c["id"]: c
            for c in json.loads(read("evals/requirements/cases.json"))["cases"]
        }
        for case_id, command in (
            ("ALI-REQ-01", "plan-change"),
            ("ALI-BL-01", "backlog-refinement"),
            ("ALI-PUB-01", "publish-backlog"),
            ("ALI-PUB-02", "publish-backlog"),
            ("ALI-PUB-03", "publish-backlog"),
            ("ALI-PUB-04", "publish-backlog"),
        ):
            with self.subTest(case_id=case_id):
                case = cases[case_id]
                self.assertEqual("/requirements/" + command, case["command"])
                self.assertTrue(case["fixture"]["setup"])
                self.assertEqual(
                    ["presence", "presence", "absence"],
                    [check["mode"] for check in case["checks"]],
                )
        self.assertNotIn("BDD@3", cases["ALI-PUB-01"]["input"])
        self.assertNotIn("BDD@4", cases["ALI-PUB-02"]["input"])
        self.assertNotIn("BDD@5", cases["ALI-PUB-04"]["input"])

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
