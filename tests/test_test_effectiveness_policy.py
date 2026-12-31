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
        for requirement in ("60%", "75%", "90%", "new or changed executable lines", "unknown",
                            "existing applicable", "not global", "Do not change",
                            "non-applicable", "unverified", "no rounding"):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, policy)
        for path in (IMPLEMENT, GENERATE, EVIDENCE, "contexts/git/rules/git.md",
                     "contexts/review/rules/code-review.md"):
            for band in ("60%", "75%", "90%"):
                self.assertNotIn(band, read(path), path)

    def test_internal_coverage_reference_does_not_override_test_quality_or_project_gates(self):
        policy = read(RULE).split("## Code Coverage Policy", 1)[1].split("\n## ", 1)[0]
        for phrase in ("acceptable", "commendable", "exemplary", "Goodhart",
                       "not a blocking threshold", "below the internal reference",
                       "solely", "native checks", "material verification obligations"):
            self.assertIn(phrase, policy)
        self.assertIn("not a mandatory threshold", read(EVIDENCE))
        self.assertIn("below-target", read(EVIDENCE))
        self.assertIn("do not manufacture tests", read(REFERENCE))

    def test_quality_planning_resolves_obligations_before_approval(self):
        plan = read("contracts/design-plan.md")
        composition = plan.split("## Cross-context planning composition", 1)[1].split("\n## ", 1)[0]
        self.assertIn("../contexts/testing/rules/testing.md", composition)
        self.assertIn("effectiveness obligations before approval", composition)
        self.assertIn("pre-edit plan gate before dependent edits", read(IMPLEMENT))
        self.assertIn("user or verifiably delegated decision authority", read(RULE))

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

    def test_acceptance_and_differential_mutation_share_testing_policy(self):
        policy = read(RULE)
        for term in ("Acceptance test-driven development", "before implementation",
                     "source owner", "Differential Mutation Testing", "affected dependents",
                     "material surviving", "not a fixed mutation score"):
            self.assertIn(term, policy)
        tdd = read("contexts/implementation/skills/test-driven-development/SKILL.md")
        self.assertIn("#test-structure-and-design", tdd)
        for consumer in (IMPLEMENT, GENERATE):
            self.assertIn("#differential-mutation-testing", read(consumer))
        reference = read(REFERENCE)
        for term in ("discardable", "unmutated baseline", "one plausible mutation",
                     "working tree", "index", "timeout", "no-coverage",
                     "diagnose", "Restore", "material surviving"):
            self.assertIn(term, reference)

    def test_mutation_evidence_reuses_the_same_handoff(self):
        contract = read(EVIDENCE)
        semantics, handoff = contract.split("## Consumer-ready handoff", 1)
        for field in ("mutation_evidence", "baseline_verification_ref", "mutant_id",
                      "property_ref", "verification_ref", "disposition"):
            self.assertIn(f"`{field}`", semantics)
        self.assertIn("`mutation_evidence`", handoff)
        for path in ("contracts/review-evidence.md", "contracts/review-specialist-evidence.md"):
            self.assertNotIn("mutation_evidence", read(path))
