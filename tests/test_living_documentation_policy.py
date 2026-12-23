"""Structural regression checks; do not establish observed agent behavior."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class LivingDocumentationPolicyTests(unittest.TestCase):
    def test_shared_policy_and_modeling_reference(self):
        architecture = (ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertEqual(architecture.count("## Minimal Living Documentation"), 1)
        for term in ("SRS / requirements", "SDD / software design", "ADR / decision", "Native interface contracts", "Mermaid", "single semantic authority", "No compulsory full-document loading", "discover applicable documentary conventions", "Behavioral tests can serve as executable specifications"):
            self.assertIn(term, architecture)
        for term in ("### Preferred artifact formats", "Markdown (`.md`)", "Gherkin (`.feature`)", "YAML (`.yaml`", "Required native notation/format"):
            self.assertIn(term, architecture)
        modeling = (ROOT / "contexts/design/skills/design-solution/references/design-modeling.md").read_text(encoding="utf-8")
        self.assertIn("ARCHITECTURE.md#minimal-living-documentation", modeling)
        self.assertIn("A happy-path sequence alone is insufficient", modeling)


    def test_source_discovery_and_consultation_are_wired_into_design(self):
        architecture = (ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertIn("before judging sufficiency", architecture)
        recovery = (ROOT / "contexts/requirements/rules/requirements.md").read_text(
            encoding="utf-8"
        ).split("### Work Items and Knowledge Recovery", 1)[1]
        self.assertIn("For any work item", recovery)
        self.assertIn("its permitted attachments and links", recovery)
        self.assertIn("material gaps in discovery, access, freshness or content", recovery)
        design = (ROOT / "contexts/design/rules/design.md").read_text(encoding="utf-8")
        readiness = design.split("### Work-item readiness", 1)[1].split("\n## ", 1)[0]
        self.assertIn("regardless of whether its description appears sufficient", readiness)
        self.assertIn("Do not require formal SRS", readiness)
        skill = (ROOT / "contexts/design/skills/design-solution/SKILL.md").read_text(
            encoding="utf-8"
        )
        diagram = skill.split("flowchart TD", 1)[1].split("```", 1)[0]
        self.assertIn("Sources --> Drivers", diagram)
        self.assertIn("Evaluate --> Gate", diagram)
        self.assertIn("Gate -->|Requirements ambiguity| Clarify", diagram)
        self.assertIn("At Sources, apply the Design Rule's Work-item readiness", skill)
        self.assertIn("At Evaluate and Gate, apply Design Evaluation", skill)
        contract = (ROOT / "contracts/design-evidence.md").read_text(encoding="utf-8")
        self.assertIn("actual consultation or supported reuse", contract)
        self.assertIn("merely known references", contract)
        self.assertIn("Material contradictions or unknowns block the affected design", contract)

    def test_direct_entry_reuses_discovery_without_new_owner(self):
        design_plan = (ROOT / "contracts/design-plan.md").read_text(encoding="utf-8")
        composition = design_plan.split("## Cross-context planning composition", 1)[1]
        self.assertIn("For work-item inputs", composition)
        self.assertIn("before judging sufficiency", composition)
        testing = (ROOT / "contexts/testing/rules/testing.md").read_text(encoding="utf-8")
        traceability = testing.split("## Scenario Traceability", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Before deriving tests from a work item", traceability)
        self.assertIn("discover relevant authorized associated knowledge, including direct entry", traceability)
        self.assertIn("ARCHITECTURE.md#minimal-living-documentation", traceability)

        review = (ROOT / "contexts/review/rules/code-review.md").read_text(encoding="utf-8")
        durable = review.split("* **Durable obligations and representation:**", 1)[1].split("\n\n", 1)[0]
        self.assertIn(
            "When a work item is supplied, discover its relevant authorized associations "
            "under those principles, including direct review entry.",
            durable,
        )
        self.assertIn("ARCHITECTURE.md#minimal-living-documentation", durable)


if __name__ == "__main__":
    unittest.main()
