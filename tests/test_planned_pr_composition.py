"""Composition-boundary tests; synthetic host, no real publication or attestation."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from adapters.github import planned_pr
from adapters.delivery.plans import PlanError


class PlannedPRCompositionTests(unittest.TestCase):
    def setUp(self):
        self.repo = Path.cwd()
        self.plan = Mock()
        self.event = {"repository_ref": "r", "head_ref": "feature", "base_ref": "main",
                      "head_sha": "b" * 40, "base_sha": "a" * 40}
        self.receipt = {"repository": "org/repo", "head_sha": "b" * 40,
                        "base_sha": "a" * 40, "signed_review_verified": True,
                        "checks_passed": ["lint", "tests"]}
        self.plan.authorize_pr.return_value = {"repository": "r",
                                             "head_sha": "b" * 40, "base_sha": "a" * 40}
        self.url = "https://github.com/org/repo/pull/99"
        self.observe = Mock(side_effect=lambda event, result: {
            **event, "remote_pr_ref": result["created_pr_url"]})
        self.bind = Mock(return_value="org/repo")

    def call(self):
        return planned_pr.publish_planned_pr(
            self.plan, self.event, repository_binding=self.bind, observe_pr=self.observe,
            repo=self.repo, base_ref="main", head_ref="feature",
            evidence_path=Path("review.json"), signature_path=Path("review.sig"),
            trust_policy_path=Path("policy.json"), title="Fixture", body_file=Path("body.md"))

    def fake_guard(self, *args, authorize, **kwargs):
        authorize(deepcopy(self.receipt))
        return deepcopy(self.receipt), Mock()

    def run_case(self, *, guard=None, result=None):
        if result is None:
            result = {"status": "passed", **self.receipt, "created_pr_url": self.url,
                      "remote_verified": True, "pr_number": 99}
        with patch.object(planned_pr.guarded_pr, "_prepare_guard", side_effect=guard or self.fake_guard), \
                patch.object(planned_pr.guarded_pr, "_publish_verified", return_value=result) as publish:
            outcome = self.call()
            return outcome, publish.call_count

    def test_review_failure_blocks_before_effect(self):
        def failed(*args, **kwargs):
            raise planned_pr.guarded_pr.GateError("review failed")
        outcome, calls = self.run_case(guard=failed)
        self.assertEqual("blocked", outcome["status"])
        self.assertEqual(0, calls)
        self.plan.confirm_pr.assert_not_called()

    def test_wrong_sha_and_repository_block(self):
        self.plan.authorize_pr.return_value["head_sha"] = "c" * 40
        outcome, calls = self.run_case()
        self.assertEqual(("blocked", 0), (outcome["status"], calls))
        self.plan.authorize_pr.return_value["head_sha"] = "b" * 40
        self.bind.return_value = "other/repo"
        outcome, calls = self.run_case()
        self.assertEqual(("blocked", 0), (outcome["status"], calls))

    def test_revocation_after_checks_blocks_effect(self):
        valid = self.plan.authorize_pr.return_value
        self.plan.authorize_pr.side_effect = [valid, PlanError("approval revoked")]
        outcome, calls = self.run_case()
        self.assertEqual(("blocked", 0), (outcome["status"], calls))

    def test_confirm_after_remote_verification(self):
        outcome, calls = self.run_case()
        self.assertEqual(("passed", 1), (outcome["status"], calls))
        self.assertTrue(outcome["plan_confirmed"])
        self.plan.confirm_pr.assert_called_once_with(self.repo, {**self.event, "remote_pr_ref": self.url})

    def test_unknown_effect_is_never_replayed(self):
        outcome, calls = self.run_case(result={"status": "creation_failed_or_unknown"})
        self.assertEqual(("creation_failed_or_unknown", 1), (outcome["status"], calls))
        self.observe.assert_not_called()
        self.plan.confirm_pr.assert_not_called()

    def test_confirmation_failure_retains_created_url(self):
        self.plan.confirm_pr.side_effect = PlanError("remote changed")
        outcome, calls = self.run_case()
        self.assertEqual(("created_unverified", 1), (outcome["status"], calls))
        self.assertEqual(self.url, outcome["created_pr_url"])
