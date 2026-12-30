"""Structural checks of the conditional publication contract; not host enforcement."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class ConditionalDeliveryPublicationTests(unittest.TestCase):
    def test_exact_scope_and_independent_approval(self):
        section = read("contracts/backlog-publication.md").split(
            "## Conditional delivery batches", 1
        )[1].split("## Effect Evidence", 1)[0]
        for invariant in (
            "identity, version and digest", "own stable identity/digest",
            "criterion/source identity", "check-only", "plan alone",
            "actual Review Evidence record", "concurrency evidence",
            "verified missing associations", "unchanged eligible subset",
            "revoked/stale authority", "No monitoring loop",
        ):
            with self.subTest(invariant=invariant):
                self.assertIn(invariant, section)
        self.assertIn("does not authorize new entries, unchecks, deletions, card transitions, or comments", section)
        self.assertIn("current contract-eligible Review PASS on the exact candidate", section)
        self.assertIn("does not satisfy this default milestone, even if a Draft is verified", section)
        plan = read("contracts/design-plan.md")
        self.assertIn("plan-only approval and explicit combined approval", plan)
        self.assertIn("trusted evidence binds it to both exact presented payloads", plan)

    def test_resume_does_not_bypass_approval_or_force_mutation(self):
        skill = read("contexts/requirements/skills/backlog-publication/SKILL.md")
        graph = skill.split("stateDiagram-v2", 1)[1].split("```", 1)[0]
        incoming = re.findall(r"(?m)^ +(\w+) --> (\w+): ([^\n]+)", graph)
        self.assertEqual(["BatchGate"], [a for a, b, _ in incoming if b == "ApplyBatch"])
        self.assertIn("BoundaryGate --> RevalidateBatch: boundary current and verified original conditional approval and handoff", graph)
        self.assertIn("AwaitPR --> RevalidateBatch: approved milestone and matching PR observed when required", graph)
        self.assertIn("BatchGate --> Complete: no eligible mutation", graph)
        self.assertIn("PreparePreview --> Complete: equivalent observed or no proposed material mutation", graph)

    def test_direct_and_composed_paths_report_tracker_results(self):
        for command in ("contexts/delivery/commands/implement.md",
                        "contexts/git/commands/create-pr.md",
                        "contexts/git/commands/fix-pr.md"):
            output = read(command).split("## Output", 1)[1].split("## Boundary", 1)[0]
            with self.subTest(command=command):
                self.assertIn("checklist", output)
                self.assertIn("association", output)
                self.assertIn("Backlog Publication", output)
                self.assertIn("pending", output)
        feedback = read("contexts/git/skills/handle-pr-feedback/SKILL.md")
        self.assertIn("Confirm -->|verified| TrackerHandoff", feedback)
        self.assertIn("TrackerHandoff --> Select", feedback)
        self.assertIn("FAIL or INCOMPLETE", feedback)
        git_rule = read("contexts/git/rules/pull-request.md")
        self.assertIn("verified equivalent, verified missing and unknown", git_rule)
        self.assertIn("created, updated or equivalent existing remote PR", git_rule)

    def test_new_behavioral_rubrics_are_controls_not_observations(self):
        catalogs = {
            "delivery/cases.json": {"AC-DEL-08", "AC-DEL-09", "AC-DEL-10",
                                    "AC-DEL-11", "AC-DEL-12", "DA-DEL-07", "PR-FIX-native-plan"},
            "security/cases.json": {"SEC-16", "SEC-17", "SEC-18", "SEC-19"},
            "review/cases.json": {"RV-ICR-04", "RV-ICR-05"},
            "testing/cases.json": {"TESTGEN-11", "TESTGEN-12"},
        }
        for catalog, ids in catalogs.items():
            cases = {case["id"]: case for case in json.loads(read("evals/" + catalog))["cases"]}
            for case_id in ids:
                with self.subTest(case=case_id):
                    case = cases[case_id]
                    self.assertTrue(case["fixture"]["setup"])
                    self.assertEqual({"presence", "absence"}, {c["mode"] for c in case["checks"]})
                    self.assertNotIn("observations", case)
