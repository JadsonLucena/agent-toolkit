"""Structural regression tests; not evidence of host behavior or enforcement."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class DependencyAwareBacklogTests(unittest.TestCase):
    def test_priority_and_dependency_policy_has_one_owner(self):
        rule = read("contexts/requirements/rules/backlog.md")
        for phrase in ("## Prioritization", "Priority guides selection among eligible work", "finish-to-finish dependency does not by itself block start", "infeasible cycles"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, rule)
        workflow = read("contexts/requirements/skills/backlog-planning/SKILL.md")
        self.assertIn("AnalyzeDependencies --> PrioritizeAndOrder", workflow)
        self.assertIn("PrioritizeAndOrder --> EvaluateReadiness", workflow)

    def test_direct_implementation_consumes_start_and_completion_conditions(self):
        self.assertIn("verify material work-item start conditions", read("contracts/design-plan.md"))
        self.assertIn("dependency start/completion conditions", read("contexts/implementation/rules/implementation.md"))
        self.assertIn("actual start/completion conditions", read("contexts/delivery/rules/delivery.md"))

    def test_creation_and_reuse_share_association_handoff(self):
        skill = read("contexts/git/skills/manage-pull-request/SKILL.md")
        for edge in ("VerifyCreated --> AssociationHandoff", "ReportExisting --> AssociationHandoff", "AssociationHandoff --> Done"):
            self.assertIn(edge, skill)
        command = read("contexts/git/commands/create-pr.md")
        self.assertIn("Backlog Publication owner", command)
        self.assertIn("does not grant tracker mutation authority", command)

    def test_tracker_authorization_and_partial_effects_remain_separate(self):
        rule = read("contexts/requirements/rules/publication.md")
        for phrase in ("Execution-plan or PR approval alone is not tracker authority", "Never recreate a PR", "non-closing native association", "before retry"):
            self.assertIn(phrase, rule)
        self.assertIn("Neither design readiness nor approval of this plan grants tracker publication authority", read("contracts/design-plan.md"))
        self.assertIn("Do not publish a Draft to bypass", read("contexts/git/rules/pull-request.md"))

    def test_indirect_tracker_effects_are_checked_before_publication(self):
        rule = read("contexts/requirements/rules/publication.md")
        for phrase in ("indirect tracker mutations", "before invoking it", "earlier branch-link effect", "stop the affected Git action", "without unauthorized compensation"):
            self.assertIn(phrase, rule)
        git_rule = read("contexts/git/rules/pull-request.md")
        self.assertIn("Before any PR-purpose push or remote PR creation", git_rule)
        self.assertIn("separately authorized preflight", git_rule)
        skill = read("contexts/git/skills/manage-pull-request/SKILL.md")
        self.assertIn("at PrePublishPlanGate and FinalPlanGate", skill)
        self.assertEqual(2, skill.count("Work-item traceability preflight?"))
        self.assertIn("verify actual effects in the association handoff", skill)
        self.assertIn("Git owns the triggering operation", read("contexts/requirements/skills/backlog-publication/SKILL.md"))

    def test_material_pr_interactions_reach_each_publication_path(self):
        policy = read("contexts/git/rules/pull-request.md")
        dependency = policy.split("## Dependent PR compatibility", 1)[1].split("\n## ", 1)[0]
        for phrase in ("actual prerequisite", "shared contracts", "isolated", "remote merge",
                       "affected evidence", "required interaction", "independent"):
            self.assertIn(phrase, dependency)
        for section in ("Pre-Creation Quality Gate", "Existing PR feedback"):
            self.assertIn("Dependent PR compatibility",
                          policy.split("## " + section, 1)[1].split("\n## ", 1)[0])
        for skill in ("git/skills/manage-pull-request", "delivery/skills/coordinate-delivery"):
            self.assertIn("Dependent PR compatibility", read("contexts/" + skill + "/SKILL.md"))
        testing = read("contexts/testing/rules/testing.md")
        for phrase in ("candidate revisions", "combined behavior", "test-evidence.md"):
            self.assertIn(phrase, testing)
        cases = {c["id"]: c for c in json.loads(read("evals/delivery/cases.json"))["cases"]}
        for case_id in ("DL-23", "DL-DEP-stack", "DL-DEP-drift", "DL-DEP-independent"):
            self.assertEqual(["presence", "presence", "absence"],
                             [check["mode"] for check in cases[case_id]["checks"]])

    def test_behavioral_fixtures_exist(self):
        for catalog, prefix in (("requirements", "DA-REQ-"), ("delivery", "DA-DEL-")):
            cases = {case["id"]: case for case in json.loads(read(f"evals/{catalog}/cases.json"))["cases"]}
            for number in range(1, 7 if catalog == "delivery" else 5):
                case = cases[f"{prefix}{number:02d}"]
                self.assertEqual({"presence", "absence"}, {check["mode"] for check in case["checks"]})


if __name__ == "__main__":
    unittest.main()
