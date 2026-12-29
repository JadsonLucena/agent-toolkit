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
            "Before any remote publication to open a PR",
            "first non-force topic-branch push",
            "before creating any remote PR, including a Draft",
            "contexts/review/skills/review-change/SKILL.md",
            "contracts/review-evidence.md",
            "implementation evidence, not a Code Review verdict",
            "request to review and open a PR does not satisfy this floor",
            "passing applicable project tests and lint",
            "review_status=PASS",
            "complete coverage",
            "exact intended head/base",
            "Missing, failed, incomplete, stale or uncorroborated evidence blocks both the PR-purpose push and remote creation",
            "Do not publish a Draft to bypass",
            "same explicit PR-creation request authorizes requesting",
            "Review-owned, read-only evaluation",
            "Local preparation is allowed without this floor",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, gate)
        self.assertIn("not required for ready", gate)  # signed gate != advisory requirement

    def test_git_create_routes_review_and_has_no_draft_bypass(self):
        command = read("contexts/git/commands/create-pr.md")
        skill = read("contexts/git/skills/manage-pull-request/SKILL.md")
        workflow = skill.split("```mermaid", 1)[1].split("```", 1)[0]
        self.assertIn("Before any PR-purpose push and before creating either a ready PR or a Draft", command)
        self.assertIn("without a second authorization", command)
        self.assertIn('Verify --> ReviewCheck', workflow)
        self.assertIn('ReviewCheck -->|Missing or stale| RequestReview["Review: request read-only Review-owned evaluation (advisory)"]', workflow)
        self.assertIn('ReviewCheck -->|Yes, current evidence| AcceptanceHandoff', workflow)
        self.assertIn('ReviewCheck -->|FAIL or unresolved INCOMPLETE| AcceptanceHandoff', workflow)
        self.assertNotIn('ReviewCheck -->|FAIL or unresolved INCOMPLETE| ReviewGap', workflow)
        self.assertNotIn('/review/code-review', workflow)
        self.assertIn('Review-owned evaluation', workflow)
        self.assertIn('RequestReview --> AcceptanceHandoff', workflow)
        self.assertIn('AcceptanceHandoff --> ReviewResult', workflow)
        self.assertIn('ReviewResult -->|No or unavailable| ReviewGap', workflow)
        self.assertIn('ReviewGap -->|create| Blocked', workflow)
        self.assertIn('ExistingPR -->|none| InspectDiff', workflow)
        self.assertNotIn('ExistingPR -->|none| Gate', workflow)
        self.assertIn('Gate -->|create: passed pre-publication checks and Review;', workflow)
        self.assertIn('PrePublishPlanGate -->|No| Blocked', workflow)
        self.assertIn('PrePublishPlanGate -->|Yes| EnsureHead', workflow)
        self.assertIn('FinalPlanGate -->|No| Blocked', workflow)
        self.assertIn('FinalPlanGate -->|Yes| CreateRemotePR', workflow)
        self.assertIn("The author's tests, lint, coverage and implementation-time diff reread do not satisfy", skill)
        self.assertIn("neither does a chat PASS or a to-do/plan line", skill)

    def test_delivery_and_git_checks_protect_draft_publication(self):
        git_rule = read("contexts/git/rules/git.md")
        delivery_rule = read("contexts/delivery/rules/delivery.md")
        delivery_skill = read("contexts/delivery/skills/coordinate-delivery/SKILL.md")
        self.assertIn("including Draft", git_rule)
        self.assertIn("remote Draft PR", delivery_rule)
        self.assertIn("same mandatory pre-publication tests/lint and Code Review", delivery_rule)
        self.assertIn("explicit user-only Draft waiver", delivery_rule)
        self.assertIn("stop before any PR-purpose push", delivery_skill)
        self.assertIn("before remote PR creation (including Draft)", delivery_skill)
        self.assertIn("before the push", git_rule)
        self.assertIn("never retroactively authorize the push", git_rule)
        self.assertIn("Missing or invalid evidence blocks both operations", git_rule)
        self.assertNotIn("pre-PR checks/review remain mandatory at creation", git_rule)
        agent = read("contexts/git/agents/git-engineer.md")
        self.assertIn("Block PR-purpose push and remote Draft or ready creation", agent)

    def test_prepare_accepts_advisory_without_claiming_gate_independence(self):
        command = read("contexts/git/commands/prepare-pr.md")
        invocation = command.split("## Invocation", 1)[1].split("## Uses", 1)[0]
        inputs = command.split("## Inputs", 1)[1].split("## Output", 1)[0]
        output = command.split("## Output", 1)[1].split("## Boundary", 1)[0]
        self.assertNotIn("independent code-review evidence", command.lower())
        self.assertNotIn("independent code review status", command.lower())
        self.assertIn("contracts/review-evidence.md", invocation)
        self.assertIn("Advisory does not require a separate reviewer session or gate attestation", invocation)
        self.assertIn("a gate claim still requires both", invocation)
        self.assertIn("PR-purpose push and remote PR creation (ready or Draft)", invocation)
        self.assertIn("Pre-Creation Quality Gate", invocation)
        self.assertIn("does not authorize push", invocation)
        self.assertIn("actual review profile, target identity and coverage", inputs)
        self.assertIn("Code Review verdict/profile, target identity, coverage", output)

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
        workflow = read(".github/workflows/engcraft-validation.yml")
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
