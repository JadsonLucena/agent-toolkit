"""Structural tests for the universal pre-publication PR quality gate.

A real Code Review and completed checks are separate host observations;
these tests cannot establish that a model executed them.
"""

from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import json
import unittest
from unittest.mock import patch

from adapters.github import guarded_pr

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class PrPrepublicationReviewTests(unittest.TestCase):
    def test_git_policy_requires_tests_and_review_before_any_remote_pr(self):
        rule = read("contexts/git/rules/pull-request.md")
        gate = rule.split("## Pre-Creation Quality Gate", 1)[1].split("## Template Precedence", 1)[0]
        for expected in (
            "Before creating any remote pull request, including a Draft",
            "passing applicable project tests and lint",
            "review_status=PASS",
            "complete coverage",
            "exact intended head/base",
            "Missing, failed, incomplete, stale or uncorroborated evidence blocks remote creation",
            "Do not publish a Draft to bypass",
            "same explicit PR-creation request authorizes requesting",
            "read-only Review evaluation",
            "Local preparation is allowed without this floor",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, gate)
        self.assertIn("not required for ready", gate)  # signed gate != advisory requirement

    def test_git_create_routes_review_and_has_no_draft_bypass(self):
        command = read("contexts/git/commands/create-pull-request.md")
        skill = read("contexts/git/skills/manage-pull-request/SKILL.md")
        workflow = skill.split("```mermaid", 1)[1].split("```", 1)[0]
        self.assertIn("Before creating either a ready PR or a Draft", command)
        self.assertIn("without a second authorization", command)
        self.assertIn('Verify --> ReviewCheck', workflow)
        self.assertIn('ReviewCheck -->|Missing or stale| RequestReview["Review: request read-only Review-owned evaluation (advisory)"]', workflow)
        self.assertIn('ReviewCheck -->|FAIL or unresolved INCOMPLETE| ReviewGap', workflow)
        self.assertNotIn('ReviewCheck -->|FAIL or unresolved INCOMPLETE| ReviewGap[', workflow)
        self.assertNotIn('/review/review-code', workflow)
        self.assertIn('Review-owned evaluation', workflow)
        self.assertIn('RequestReview --> ReviewResult', workflow)
        self.assertIn('ReviewResult -->|No or unavailable| ReviewGap', workflow)
        self.assertIn('ReviewGap -->|create| Blocked', workflow)
        self.assertIn('ExistingPR -->|none| InspectDiff', workflow)
        self.assertNotIn('ExistingPR -->|none| Gate', workflow)
        self.assertIn('Gate -->|create: passed pre-publication checks and Review;', workflow)

    def test_delivery_and_git_checks_protect_draft_publication(self):
        git_rule = read("contexts/git/rules/git.md")
        delivery_rule = read("contexts/delivery/rules/delivery.md")
        delivery_skill = read("contexts/delivery/skills/coordinate-delivery/SKILL.md")
        self.assertIn("including Draft", git_rule)
        self.assertIn("remote Draft PR", delivery_rule)
        self.assertIn("same mandatory pre-publication tests/lint and Code Review", delivery_rule)
        self.assertIn("no remote PR (including Draft)", delivery_skill)

    def test_optional_adapter_no_longer_publishes_unsigned_drafts(self):
        adapter = read("adapters/github/guarded_pr.py")
        self.assertNotIn("def guard_unsigned_draft(", adapter)
        self.assertIn("all PRs including Draft require --evidence and --signature", adapter)
        self.assertIn("verify_signature(evidence_bytes, signature_bytes", adapter)
        self.assertIn("evidence_bytes = read_bytes(evidence_path)", adapter)

        # Exercise the CLI authorization boundary instead of depending on a
        # particular spelling of the internal guard call. No SSH or remote
        # tools are needed for this negative-path test.
        args = ["--base", "main", "--head", "feature", "--trust-policy", "policy.json",
                "--create", "--title", "Fixture", "--body-file", "body.md"]
        for draft in ([], ["--draft"]):
            for evidence in ([], ["--evidence", "review.json", "--signature", "review.sig"]):
                with self.subTest(draft=bool(draft), evidence=bool(evidence)):
                    out = StringIO()
                    with patch.object(guarded_pr, "_prepare_guard",
                                      side_effect=guarded_pr.GateError("fixture gate denied")) as prepare, \
                            patch.object(guarded_pr, "_publish_verified") as publish, redirect_stdout(out):
                        rc = guarded_pr.main(args + draft + evidence)
                    self.assertEqual(2, rc)
                    self.assertEqual("blocked", json.loads(out.getvalue())["status"])
                    publish.assert_not_called()
                    if evidence:
                        prepare.assert_called_once()
                        self.assertEqual("fixture gate denied", json.loads(out.getvalue())["reason"])
                    else:
                        prepare.assert_not_called()
                        self.assertIn("--evidence and --signature", json.loads(out.getvalue())["reason"])

    def test_ci_runs_once_on_ubuntu_for_pull_requests(self):
        workflow = read(".github/workflows/toolkit-validation.yml")
        event_block = workflow.split("on:", 1)[1].split("permissions:", 1)[0]
        self.assertEqual("pull_request:", event_block.strip())
        jobs = workflow.split("jobs:", 1)[1].split("    steps:", 1)[0]
        self.assertEqual(
            ["lint-and-test:", "name: lint-and-test (ubuntu-latest)", "runs-on: ubuntu-latest"],
            [line.strip() for line in jobs.splitlines() if line.strip()],
        )
        self.assertNotIn("macos-latest", workflow)
        self.assertNotIn("matrix:", workflow)


if __name__ == "__main__":
    unittest.main()
