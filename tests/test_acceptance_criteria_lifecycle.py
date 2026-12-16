"""Structural wiring regressions; not proof of live agent behavior."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class AcceptanceCriteriaLifecycleTests(unittest.TestCase):
    def test_recovery_and_provenance_are_canonical(self):
        req = read("contracts/requirements.md")
        for phrase in ("established (authorized source)", "derived (faithful refinement", "proposed (not yet accepted)", "source-scoped identity"):
            self.assertIn(phrase, req)
        rule = read("contexts/requirements/rules/requirements.md")
        self.assertIn("no explicit acceptance criteria", rule)
        self.assertIn("Do not infer desired behavior from existing code or tests", rule)
        self.assertIn("allow independently authorized decisions", rule)
        self.assertIn("Acceptance checklist planning", read("contexts/requirements/rules/backlog.md"))
        self.assertIn("Acceptance checklist planning", read("contexts/requirements/skills/backlog-planning/SKILL.md"))
        self.assertIn("including direct entry", read("contracts/design-plan.md"))

    def test_assessment_is_distinct_from_check_and_verdict(self):
        contract = read("contracts/review-evidence.md")
        for phrase in ("specification_conformance.obligations", "satisfied`, `violated` or `unverified", "PASS, FAIL or INCOMPLETE", "A global PASS never marks every criterion", "No tracker mutation"):
            self.assertIn(phrase, contract)
        self.assertIn("each applicable condition", read("contexts/review/rules/code-review.md"))
        self.assertIn("Do not invoke tracker mutation from Review", read("contexts/review/skills/review-change/SKILL.md"))
        self.assertIn("review command itself remains read-only", read("contexts/review/commands/review-code.md"))
        self.assertIn("Testing does not mark", read("contexts/testing/rules/testing.md"))
        self.assertIn("do not mark technical-conformance checklist", read("contexts/implementation/rules/implementation.md"))

    def test_authorized_publication_is_separate_and_concurrency_safe(self):
        policy = read("contexts/requirements/rules/publication.md")
        for phrase in ("native checklist", "Markdown task list", "current, sufficient evidence", "renewed approval", "conditional/versioned write", "Verify each resulting entry", "not a fabricated check or additional technical gate"):
            self.assertIn(phrase, policy)
        contract = read("contracts/backlog-publication.md")
        self.assertIn("expected current entry identity/content/state", contract)
        self.assertIn("Approval of implementation, Review or a PR is not tracker authority", contract)
        skill = read("contexts/requirements/skills/backlog-publication/SKILL.md")
        self.assertIn("checklist-only handoff", skill)
        self.assertIn("No PR identity is required", skill)
        self.assertIn("approval, batch revalidation and effect states", skill)
        self.assertIn("acceptance-checklist handoff", read("contexts/requirements/commands/publish-backlog.md"))

    def test_incremental_and_later_evidence_is_not_assumed(self):
        rule = read("contexts/delivery/rules/delivery.md")
        self.assertIn("immediately", rule)
        self.assertIn("actual combined evidence", rule)
        self.assertIn("attributable operational or stakeholder evidence", rule)
        self.assertIn("not a new stage or PR gate", rule)
        pub = read("contexts/requirements/rules/publication.md")
        self.assertIn("unrelated review scope alone does not invalidate it", pub)
        self.assertIn("superseded or abandoned target", pub)
        self.assertIn("scoped unchecks", pub)
        self.assertIn("reviewed candidate as delivered behavior", pub)

    def test_all_review_callers_route_scoped_handoff(self):
        self.assertIn("For direct invocations", read("contexts/review/commands/review-code.md"))
        self.assertIn("On every applicable Review return", read("contexts/delivery/skills/coordinate-delivery/SKILL.md"))
        self.assertIn("immediately after Review returns", read("contexts/git/skills/manage-pull-request/SKILL.md"))
        self.assertIn("does not grant tracker authority", read("contexts/git/skills/manage-pull-request/SKILL.md"))

    def test_git_review_paths_cannot_bypass_acceptance_handoff(self):
        skill = read("contexts/git/skills/manage-pull-request/SKILL.md")
        diagram = skill.split("```mermaid", 1)[1].split("```", 1)[0]
        edges = {}
        for line in diagram.splitlines():
            match = re.match(r"^ *([A-Za-z][A-Za-z0-9_]*)[^>]*?-->(?:[|][^|]*[|])? *([A-Za-z][A-Za-z0-9_]*)", line)
            if match:
                origin, target = match.groups()
                edges.setdefault(origin, set()).add(target)

        def reachable(start, excluded=()):
            visited, pending = set(), [start]
            while pending:
                node = pending.pop()
                if node in visited or node in excluded:
                    continue
                visited.add(node)
                pending.extend(edges.get(node, ()))
            return visited

        # Both existing Review outcomes, and every returned Review, converge
        # before the technical result is decided. A pending handoff is not a gate.
        self.assertEqual({"AcceptanceHandoff", "RequestReview"}, edges["ReviewCheck"])
        self.assertEqual({"AcceptanceHandoff"}, edges["RequestReview"])
        self.assertEqual({"ReviewResult"}, edges["AcceptanceHandoff"])
        self.assertEqual({"SelectTemplate", "ReviewGap"}, edges["ReviewResult"])
        self.assertEqual({"PreparedDraft", "Blocked"}, edges["ReviewGap"])
        for start in ("ReviewCheck", "RequestReview"):
            with self.subTest(start=start):
                self.assertIn("AcceptanceHandoff", reachable(start))
                self.assertFalse({"ReviewResult", "SelectTemplate", "ReviewGap", "PreparedDraft", "Blocked", "CreateRemotePR", "Done"} & reachable(start, {"AcceptanceHandoff"}))
        self.assertNotIn("CreateRemotePR", reachable("ReviewGap"))
        self.assertIn("CreateRemotePR", reachable("SelectTemplate"))
        self.assertIn("not a tracker-success decision", skill)
        self.assertIn("known FAIL or unresolved INCOMPLETE remains blocked", skill)

    def test_behavioral_rubrics_are_unique_and_not_results(self):
        for catalog, prefix, count in (("requirements", "AC-REQ-", 5), ("review", "AC-REV-", 4), ("delivery", "AC-DEL-", 7)):
            cases = json.loads(read(f"evals/{catalog}/cases.json"))["cases"]
            ids = [case["id"] for case in cases]
            self.assertEqual(len(ids), len(set(ids)))
            for n in range(1, count + 1):
                case = next(c for c in cases if c["id"] == f"{prefix}{n:02d}")
                self.assertEqual({"presence", "absence"}, {c["mode"] for c in case["checks"]})
                self.assertGreaterEqual(len(case["checks"]), 3)
                self.assertNotIn("result", case)


if __name__ == "__main__":
    unittest.main()
