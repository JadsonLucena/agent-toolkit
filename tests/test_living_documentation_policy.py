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


if __name__ == "__main__":
    unittest.main()
