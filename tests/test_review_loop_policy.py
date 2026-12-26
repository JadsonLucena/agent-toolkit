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

    def test_team_activation_sizes_later_rounds_by_round_risk(self):
        skill = read("contexts/review/skills/coordinate-review-team/SKILL.md")
        self.assertIn("Round 2+ first-pass specialists follow `round_risk_profile` and `round_concerns`", skill)
        self.assertIn("cumulative R3 PASS still requires the isolated verifier", skill)
        self.assertIn("still-reachable cumulative concern", skill)

    def test_review_contract_records_round_identity(self):
        contract = read("contracts/review-evidence.md")
        for expected in ("round_risk_profile", "round_concerns", "round_risk_rationale"):
            self.assertIn(expected, contract)


if __name__ == "__main__":
    unittest.main()
