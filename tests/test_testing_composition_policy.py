"""Structural regression: direct TDD and generation share one quality policy."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestingCompositionPolicyTests(unittest.TestCase):
    def test_shared_rule_owns_interaction_and_oracle_criteria(self):
        rule = (ROOT / "contexts/testing/rules/testing.md").read_text()
        section = rule.split("## Test Structure and Design", 1)[1].split("## ", 1)[0]
        for term in ("material invariants span", "Cartesian enumeration",
                     "independently of implementation", "inventing an oracle"):
            self.assertIn(term, section)
        for path in (
            "contexts/testing/skills/generate-tests/SKILL.md",
            "contexts/implementation/skills/test-driven-development/SKILL.md",
        ):
            skill = (ROOT / path).read_text()
            self.assertIn("contexts/testing/rules/testing.md", skill)
            self.assertNotIn("redundant Cartesian enumeration", skill)
