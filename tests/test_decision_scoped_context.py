"""Structural preservation of visible triggers and conditional owner guidance."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DecisionScopedContextTests(unittest.TestCase):
    def test_implementation_conditional_guidance_is_linked_before_edit(self):
        base = ROOT / "contexts/implementation/skills/implement-slice"
        skill = (base / "SKILL.md").read_text()
        selection = skill.split("## Conditional contract realization", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Before the first affected production **or test** edit", selection)
        self.assertIn("stop the dependent edit", selection)
        self.assertIn("Do not load unrelated concerns", selection)
        for name, trigger, guarantees in (
            ("http-api-realization.md", "HTTP API contract or behavior",
             ("If-Match", "an unconditional update", "existing TDD and verification flow")),
            ("protected-output-realization.md", "Outward data or protected representation",
             ("authorized audience", "logs, traces", "not an authorization check")),
            ("relational-data-realization.md", "Material relational schema",
             ("before editing", "mixed-version compatibility", "isolated compatible database engine")),
        ):
            with self.subTest(reference=name):
                self.assertIn(f"(references/{name})", selection)
                self.assertIn(trigger, selection)
                ref = (base / "references" / name).read_text()
                for guarantee in guarantees:
                    self.assertIn(guarantee, ref)
        self.assertLess(skill.index("## Boundary"), skill.index("## Workflow"))
        self.assertLess(skill.index("## Stop Conditions"), skill.index("## Workflow"))
        self.assertIn("Before affected edits, inspect any relevant Security Evidence", selection)
