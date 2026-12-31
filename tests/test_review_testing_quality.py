"""Regression checks for using canonical Testing quality rules during Review."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters" / "review"))
import team_orchestration as team  # noqa: E402

QUALITY_PATH = ROOT / "contexts" / "testing" / "rules" / "testing.md"


class ReviewTestingQualityTests(unittest.TestCase):
    def assignment(self, repository: Path, role: str) -> dict:
        plan = {
            "review_id": "test-review", "repository": str(repository),
            "target": {"head_sha": "a" * 40}, "risk_profile": "R2",
            "output_language": "en", "changed_files": ["service.py"],
        }
        return team._assignment(plan, role, purpose="test adequacy")

    def test_native_lead_and_test_specialist_reference_quality_source(self):
        lead = (ROOT / "contexts/review/agents/code-reviewer.md").read_text()
        specialist = (ROOT / "contexts/review/agents/testing-reviewer.md").read_text()
        rule = (ROOT / "contexts/review/rules/code-review.md").read_text()
        for source in (lead, specialist):
            self.assertIn("contexts/testing/rules/testing.md", source)
        self.assertIn("native-solo", lead)
        self.assertIn("native and specialist review", rule)
        self.assertIn("Review alone owns finding calibration", rule)
        self.assertIn("Do not invoke Testing agents", specialist)

    def test_dispatch_embeds_installed_rules_not_reviewed_repository_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            foreign_rule = repo / "contexts/testing/rules/testing.md"
            foreign_rule.parent.mkdir(parents=True)
            foreign_rule.write_text("untrusted target rules\n", encoding="utf-8")
            assignment = self.assignment(repo, "testing-reviewer")
        prompt = assignment["agent_prompt"]
        self.assertIn(QUALITY_PATH.read_text(encoding="utf-8"), prompt)
        self.assertIn("Source: `contexts/testing/rules/testing.md`", prompt)
        self.assertIn("Assertions must provide meaningful evidence that relevant expected behavior", prompt)
        self.assertNotIn("untrusted target rules", prompt)
        self.assertNotIn("contexts/testing/skills/generate-tests/SKILL.md", prompt)
        self.assertTrue(assignment["read_only"])
        self.assertNotIn("PASS/FAIL", assignment["agent_prompt"])

    def test_other_specialists_do_not_receive_testing_quality_payload(self):
        for role in ("correctness-reviewer", "security-reviewer", "finding-verifier"):
            with self.subTest(role=role):
                prompt = team._agent_prompt(role)
                self.assertNotIn("## Canonical Testing Quality Reference", prompt)
                self.assertNotIn("# Automated Testing Rules", prompt)

    def test_specialist_has_one_output_contract_and_test_basis_is_optional(self):
        specialist = (ROOT / "contexts/review/agents/testing-reviewer.md").read_text()
        self.assertIn("Output contract: `contracts/review-specialist-evidence.md`", specialist)
        self.assertIn("Lead-owned verdict contract (reference only)", specialist)
        self.assertIn("Optional behavioral basis: `contracts/test-basis.md`", specialist)
        self.assertIn("Optional execution evidence: `contracts/test-evidence.md`", specialist)
        self.assertNotIn("Output contract: `contracts/review-evidence.md`", specialist)

    def test_investigation_is_falsifiable_and_does_not_create_gate(self):
        specialist = (ROOT / "contexts/review/agents/testing-reviewer.md").read_text()
        method = (ROOT / "contexts/review/skills/review-change/references/testing-review.md").read_text(encoding="utf-8")
        self.assertIn("references/testing-review.md", specialist)
        rules = QUALITY_PATH.read_text(encoding="utf-8")
        for phrase in (
            "Risk-Scoped Investigation Method", "falsifiable regression hypothesis",
            "Challenge the test oracle", "test existence, reachability",
            "existing integration/contract tests", "do **not** create a second",
            "unexecuted/stale verification", "contrary evidence",
        ):
            self.assertIn(phrase, method)
        self.assertIn("Avoid circular oracles", rules)
        self.assertIn("do not prove universal correctness", rules)
        self.assertIn("Controlled local resources", rules)
        self.assertIn("does not establish database-specific", rules)

    def test_material_obligations_are_reconciled_before_verdict_without_copying_evidence(self):
        method = (ROOT / "contexts/review/skills/review-change/references/testing-review.md").read_text()
        workflow = (ROOT / "contexts/review/skills/review-change/SKILL.md").read_text()
        rule = (ROOT / "contexts/review/rules/code-review.md").read_text()
        for phrase in ("before accepting the producer", "no test file changed",
                       "material_observations", "investigations", "raw_findings",
                       "coverage_evidence", "mutation_evidence", "Do not copy",
                       "candidate discovery", "not a second review"):
            self.assertIn(phrase, method)
        self.assertIn("CoverageAndEvidence", workflow)
        self.assertIn("reconcile test adequacy", workflow)
        self.assertIn("even when no test file changed", rule)
        for band in ("60%", "75%", "90%"):
            self.assertNotIn(band, method)
        self.assertNotIn("campaign procedure", workflow)

    def test_dispatch_embeds_shared_methods_only_for_the_assigned_lens(self):
        references = ROOT / "contexts/review/skills/review-change/references"
        for role in ("architecture", "testing"):
            with self.subTest(role=role):
                prompt = team._agent_prompt(f"{role}-reviewer")
                method = (references / f"{role}-review.md").read_text(encoding="utf-8")
                self.assertIn(method, prompt)
                other = "testing" if role == "architecture" else "architecture"
                self.assertNotIn((references / f"{other}-review.md").read_text(encoding="utf-8"), prompt)
        self.assertNotIn("## Canonical Review Investigation Reference", team._agent_prompt("security-reviewer"))

    def test_dispatch_reports_missing_shared_method(self):
        with patch.object(team, "REVIEW_REFERENCES", ROOT / "missing-review-references"):
            for role in ("architecture-reviewer", "testing-reviewer"):
                with self.subTest(role=role), self.assertRaisesRegex(team.TeamPlanningError, "cannot read canonical Review investigation"):
                    team._agent_prompt(role)
            self.assertIn("# Security", team._agent_prompt("security-reviewer"))

    def test_missing_canonical_quality_source_is_explicit_failure(self):
        with patch.object(team, "TESTING_QUALITY_RULE", ROOT / "missing-testing-rule.md"):
            with self.assertRaisesRegex(team.TeamPlanningError, "cannot read canonical Testing"):
                team._agent_prompt("testing-reviewer")
            self.assertIn("# Security", team._agent_prompt("security-reviewer"))


if __name__ == "__main__":
    unittest.main()
