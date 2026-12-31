"""Structural regression checks; agent behavior requires the effectiveness evals."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
RULE = "contexts/testing/rules/testing.md"
REFERENCE = "contexts/testing/skills/generate-tests/references/test-effectiveness.md"
EVIDENCE = "contracts/test-evidence.md"
IMPLEMENT = "contexts/implementation/skills/implement-slice/SKILL.md"
GENERATE = "contexts/testing/skills/generate-tests/SKILL.md"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class TestEffectivenessPolicyTests(unittest.TestCase):
    def test_coverage_policy_has_single_owner_and_no_consumer_config_change(self):
        rule = read(RULE)
        self.assertIn("## Code Coverage Policy", rule)
        policy = rule.split("## Code Coverage Policy", 1)[1].split("\n## ", 1)[0]
        for requirement in ("90%", "new or changed executable lines", "unknown",
                            "existing applicable", "not global", "Do not change",
                            "non-applicable", "unverified", "no rounding"):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, policy)
        for path in (IMPLEMENT, GENERATE, EVIDENCE, "contexts/git/rules/git.md",
                     "contexts/review/rules/code-review.md"):
            self.assertNotIn("90%", read(path), path)

    def test_execution_paths_apply_canonical_policy_without_a_new_invocation(self):
        for path in (IMPLEMENT, GENERATE):
            doc = read(path)
            self.assertIn("test-effectiveness.md", doc)
            self.assertIn("#code-coverage-policy", doc)
        self.assertIn("expected RED", read(GENERATE))
        self.assertIn("## Coverage verification", read(REFERENCE))
        self.assertIn("Git-only", read("contexts/git/rules/git.md"))

    def test_coverage_handoff_is_the_existing_test_evidence(self):
        contract = read(EVIDENCE)
        self.assertIn("## Coverage Evidence", contract)
        self.assertIn("`coverage_evidence`", contract.split("## Consumer-ready handoff", 1)[1])
        for field in ("policy_source_ref", "policy_state", "metric", "scope",
                      "threshold", "covered_count", "eligible_count", "observed_value",
                      "verification_ref", "disposition"):
            self.assertIn(f"`{field}`", contract)
        self.assertNotIn("coverage_evidence", read("contracts/review-evidence.md"))
        self.assertNotIn("coverage_evidence", read("contracts/review-specialist-evidence.md"))
