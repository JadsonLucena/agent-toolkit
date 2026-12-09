"""Static ownership and composition regressions; not observed host behavior."""
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class RefactoringContextTests(unittest.TestCase):
    def test_canonical_specialist_and_evidence(self):
        command = read("contexts/refactoring/commands/refactor-code.md")
        agent = read("contexts/refactoring/agents/refactoring-engineer.md")
        assess = read("contexts/refactoring/skills/assess-refactoring/SKILL.md")
        apply = read("contexts/refactoring/skills/apply-refactoring/SKILL.md")
        contract = read("contracts/refactoring-evidence.md")
        self.assertIn("absent or ambiguous mutation intent, remain read-only", command)
        self.assertIn("obtain explicit approval after presentation", command)
        self.assertIn("existing outer", agent)
        self.assertIn("Read-only with respect to code", assess)
        self.assertIn("Never invoke implement-slice or TDD", apply)
        self.assertIn("never begin the next intention", apply)
        self.assertIn("Reconcile --> Start", apply)
        self.assertIn("Reenter the authority/baseline gate on any retry", apply)
        self.assertIn("human-approved plan", apply)
        self.assertIn("not that integrated Implementation", contract)
        self.assertIn("no mandatory JSON schema", contract)

    def test_consumer_edges_and_read_only_review(self):
        for p in ("implement-slice", "test-driven-development"):
            body = read(f"contexts/implementation/skills/{p}/SKILL.md")
            self.assertIn("## Composes", body)
            self.assertIn("contexts/refactoring/skills/apply-refactoring/SKILL.md", body)
        review = read("contexts/review/skills/review-change/references/refactoring-review.md")
        self.assertIn("Never invoke the mutating transformation procedure", review)
        self.assertIn("as a claim to corroborate", review)
        self.assertFalse((ROOT / "contexts/implementation/skills/implement-slice/references/automated-code-transformation.md").exists())

    def test_delegated_apply_does_not_restart_outer_lifecycle(self):
        cases = {c["id"]: c for c in json.loads(read("evals/routing/cases.json"))["cases"]}
        delegated = cases["skill-refactor-delegated-apply"]
        self.assertEqual(["apply-refactoring"], delegated["expected"])
        self.assertIn("implement-slice", delegated["forbidden"])
        self.assertIn("create-semantic-commits", delegated["forbidden"])
        for name in ("skill-refactor-design-knowledge", "skill-refactor-testing-only"):
            self.assertIn("apply-refactoring", cases[name]["forbidden"])

    def test_manifest_registration(self):
        for p in (".cursor-plugin/plugin.json", ".claude-plugin/plugin.json"):
            m = json.loads(read(p))
            self.assertIn("./contexts/refactoring/skills", m["skills"])
            self.assertIn("./contexts/refactoring/agents/refactoring-engineer.md", m["agents"])
            self.assertIn("./contexts/refactoring/commands/refactor-code.md", m["commands"])
        cursor = json.loads(read(".cursor-plugin/plugin.json"))
        self.assertIn("./contexts/refactoring/rules/refactoring.md", cursor["rules"])

    def test_delivery_catalog_preserves_prior_and_new_cases(self):
        cases = {c["id"]: c for c in json.loads(read("evals/delivery/cases.json"))["cases"]}
        for n in (52, 53, 54, 55, 83, 84, 85, 86, 93, 94, 95, 96, 97):
            self.assertIn(f"DL-{n}", cases)
            self.assertEqual(["presence", "presence", "absence"],
                             [c["mode"] for c in cases[f"DL-{n}"]["checks"]])
