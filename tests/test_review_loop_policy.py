"""Structural regressions for the review/verification loop policy.

These assertions lock canonical wording. They cannot prove host behavior.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class ReviewLoopPolicyTests(unittest.TestCase):
    def test_review_continuity_scopes_every_round_to_modified_impact(self):
        rule = read("contexts/review/rules/code-review.md")
        continuity = rule.split("### Review Continuity", 1)[1].split("### Risk Profile Triggers", 1)[0]
        for expected in (
            "Round 1 investigation covers the impact of `base..H1`",
            "Round 2+ investigation covers `Hprev..Hcurr`",
            "open finding anchors",
            "round_risk_profile",
            "round_concerns",
            "cumulative `risk_profile` never drops",
            "first-pass specialists follow the round identity",
            "isolated R3 verifier",
            "no coverage credit for unexamined paths",
            "documentation_assessment",
            "specification_conformance",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, continuity)
        self.assertNotIn("must require a full current Review for publication", continuity)
        self.assertNotIn("use full investigation when equivalent continuity cannot be established", continuity)
        self.assertNotIn("investigate the complete requested change; if that cannot be completed", continuity)
        self.assertIn("modified impact", continuity)

    def test_team_activation_sizes_later_rounds_by_round_risk(self):
        skill = read("contexts/review/skills/coordinate-review-team/SKILL.md")
        self.assertIn("Round 2+ first-pass specialists follow `round_risk_profile` and `round_concerns`", skill)
        self.assertIn("cumulative R3 PASS still requires the isolated verifier", skill)
        self.assertIn("still-reachable cumulative concern", skill)

    def test_review_contract_records_round_identity(self):
        contract = read("contracts/review-evidence.md")
        for expected in ("round_risk_profile", "round_concerns", "round_risk_rationale", "review_round"):
            self.assertIn(expected, contract)

    def test_git_publication_uses_affected_scope_unless_invalidated(self):
        git_rule = read("contexts/git/rules/git.md")
        pr_rule = read("contexts/git/rules/pull-request.md")
        self.assertIn("every round, including Round 1 and publication", git_rule)
        self.assertIn("closed invalidation trigger", git_rule)
        self.assertIn("affected-scope checks for that round", pr_rule)
        self.assertNotIn("Partial per-round checks do not establish full verification", pr_rule)
        self.assertNotIn("Require current **full** applicable project pipeline evidence", git_rule)

    def test_delivery_triage_cap_and_incomplete_completion(self):
        rule = read("contexts/delivery/rules/delivery.md")
        self.assertIn("one correction batch", rule)
        self.assertIn("hard cap of 3 Review rounds", rule)
        self.assertIn("INCOMPLETE coverage gets one completion pass", rule)
        self.assertIn("not reclassified as FAIL", rule)

    def test_later_rounds_limit_which_new_findings_may_block(self):
        rule = read("contexts/review/rules/code-review.md")
        gate = rule.split("### Later-Round Blocking Eligibility", 1)[1].split("\n### ", 1)[0]
        for expected in ("still-open prior blocker", "`delta`", "`coverage-gap`", "`late-critical`",
                         "exploitable security", "data loss or corruption",
                         "does not block", "never dropped"):
            with self.subTest(expected=expected):
                self.assertIn(expected, gate)
        integrity = rule.split("## Finding Integrity and Decision", 1)[1]
        self.assertIn("concrete trigger and a realistic consequence", integrity)
        self.assertIn("eligible to block in the current round", integrity)

    def test_contract_records_later_round_eligibility(self):
        contract = read("contracts/review-evidence.md")
        for expected in ("`round_eligibility`", "`critical_consequence`", "`exploitable-security`",
                         "`data-loss-or-corruption`", "`contract-or-acceptance-break`"):
            with self.subTest(expected=expected):
                self.assertIn(expected, contract)

    def test_delivery_closes_the_batch_and_hands_the_last_failure_to_the_user(self):
        rule = read("contexts/delivery/rules/delivery.md")
        self.assertIn("every confirmed in-scope blocker together with its direct consumers", rule)
        self.assertIn("Round 2 verifies the corrections and their regressions", rule)
        self.assertIn("A FAIL in Round 3 stops the loop", rule)
        self.assertIn("late nonblocking findings", rule)

    def test_explicit_draft_waiver_is_user_only_and_adapter_stays_strict(self):
        pr_rule = read("contexts/git/rules/pull-request.md")
        delivery = read("contexts/delivery/rules/delivery.md")
        adapter = read("adapters/github/guarded_pr.py")
        self.assertIn("explicit user-only Draft waiver", pr_rule)
        self.assertIn("name the waived items", pr_rule)
        self.assertIn("cannot be inferred", pr_rule)
        self.assertIn("does not carry forward", pr_rule)
        self.assertIn("explicit user-only Draft waiver", delivery)
        git_rule = read("contexts/git/rules/git.md")
        self.assertNotIn("stop the affected commit, PR-purpose push or remote PR creation decision (including Draft) and report the blocker, unless an explicit user-only Draft waiver applies", git_rule)
        floor = pr_rule.split("## Pre-Creation Quality Gate", 1)[1].split("## Template Precedence", 1)[0]
        self.assertIn("unless an explicit user-only Draft waiver applies", floor)
        self.assertIn("all PRs including Draft require --evidence and --signature", adapter)
        self.assertNotIn("def guard_unsigned_draft(", adapter)

    def test_minimal_test_selection_prefers_individual_cases_and_keeps_ci_full(self):
        git_rule = read("contexts/git/rules/git.md")
        testing_rule = read("contexts/testing/rules/testing.md")
        agents_md = read("AGENTS.md")
        ci = read(".github/workflows/engcraft-validation.yml")
        self.assertIn("smallest necessary executable test unit", git_rule)
        self.assertIn("A whole test file is not the default", git_rule)
        self.assertIn("smallest necessary set of affected test cases", testing_rule)
        self.assertIn("case-level selectors", testing_rule)
        self.assertIn("smallest necessary affected test cases", agents_md)
        self.assertIn("mandatory in CI rather than as a default local step", agents_md)
        self.assertIn("python3 -m unittest discover -s tests -v", ci)


if __name__ == "__main__":
    unittest.main()
