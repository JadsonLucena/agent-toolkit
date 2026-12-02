"""Structural regressions; no claim of observed LLM behavior."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "contexts/review"
ROLES = ("specification", "correctness", "security", "reliability", "architecture", "testing")


class InvestigationContinuityTests(unittest.TestCase):
    def test_specialists_declare_only_the_specialist_output(self):
        for role in ROLES:
            with self.subTest(role=role):
                text = (REVIEW / "agents" / f"{role}-reviewer.md").read_text()
                uses = text.split("## Uses", 1)[1].split("## ", 1)[0]
                self.assertIn("Output contract: `contracts/review-specialist-evidence.md`", uses)
                self.assertIn("Lead-owned verdict contract (reference only): `contracts/review-evidence.md`", uses)
                self.assertNotIn("Output contract: `contracts/review-evidence.md`", uses)

    def test_native_or_omitted_lenses_have_canonical_methods(self):
        skill = (REVIEW / "skills/review-change/SKILL.md").read_text()
        method = skill.split("## Investigation continuity across execution modes", 1)[1].split("## Output", 1)[0]
        for role, reference in {
            "Specification": "references/specification-review.md",
            "Correctness": "references/correctness-review.md",
            "Security": "references/security-investigation.md",
            "Reliability": "references/reliability-review.md",
            "Architecture": "references/architecture-review.md",
            "Testing": "references/testing-review.md",
        }.items():
            with self.subTest(role=role):
                self.assertIn(f"* {role}:", method)
                self.assertIn(reference, method)
                self.assertTrue((REVIEW / "skills/review-change" / reference).is_file())
        self.assertNotIn("../../agents/", method)
        self.assertIn("omitted by the risk cap", method)
        self.assertIn("native-solo", method)
        self.assertIn("installed", method)
        self.assertIn("Do not fabricate", method)
        self.assertIn("single Lead verdict", method)
        lead = (REVIEW / "agents/code-reviewer.md").read_text()
        self.assertIn("Investigation continuity across execution modes", lead)

    def test_shared_methods_owned_by_skill_not_agent_personas(self):
        for role, reference, heading in (
            ("architecture", "architecture-review.md", "## Investigation Reference"),
            ("testing", "testing-review.md", "## Risk-Scoped Investigation Method"),
        ):
            with self.subTest(role=role):
                path = REVIEW / "skills/review-change/references" / reference
                agent = (REVIEW / "agents" / f"{role}-reviewer.md").read_text()
                self.assertIn(str(path.relative_to(ROOT)), agent)
                self.assertIn(heading, path.read_text())
                self.assertNotIn(heading, agent)
                self.assertIn("Lead", path.read_text())


if __name__ == "__main__":
    unittest.main()
