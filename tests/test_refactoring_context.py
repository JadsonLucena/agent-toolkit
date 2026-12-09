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
        for n in (52, 53, 54, 55, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106):
            self.assertIn(f"DL-{n}", cases)
            self.assertEqual(["presence", "presence", "absence"],
                             [c["mode"] for c in cases[f"DL-{n}"]["checks"]])

    def test_preservation_obligations_and_candidate_traceability(self):
        apply = read("contexts/refactoring/skills/apply-refactoring/SKILL.md")
        assess = read("contexts/refactoring/skills/assess-refactoring/SKILL.md")
        contract = read("contracts/refactoring-evidence.md")
        for marker in ("representative existing tests", "covers and does not cover",
                       "before the first structural edit", "original structural problem",
                       "safely reverse", "without erasing unrelated work",
                       "material unexpected dependencies", "fresh approval"):
            self.assertIn(marker.lower(), apply.lower())
        self.assertIn("For each material candidate", assess)
        self.assertIn("For each material opportunity", contract)
        self.assertIn("observed structural benefit", contract)

    def test_knowledge_application_is_not_delegation(self):
        for p in ("implement-slice", "test-driven-development"):
            body = read(f"contexts/implementation/skills/{p}/SKILL.md")
            self.assertIn("actually load and apply the canonical Refactoring Rule", body)
        cases = {c["id"]: c for c in json.loads(read("evals/routing/cases.json"))["cases"]}
        for name in ("skill-refactor-structural-no-red", "skill-refactor-repeated-automation",
                     "skill-refactor-tdd-material"):
            self.assertIn("apply-refactoring", cases[name]["allowed_companions"])
            self.assertNotIn("apply-refactoring", cases[name]["expected"])
        # Routing measures observed activation, not procedure application.
        protocol = read("evals/routing/README.md")
        self.assertIn("does not make the material procedure optional", protocol)
        self.assertIn("DL-106", protocol)
        self.assertIn("DL-101", protocol)
        for name in ("skill-refactor-tdd-green", "skill-refactor-trivial-native"):
            self.assertIn("apply-refactoring", cases[name]["allowed_companions"])
            self.assertNotIn("apply-refactoring", cases[name]["expected"])
        behavior = cases["skill-refactor-behavior-change"]
        self.assertIn("apply-refactoring", behavior["allowed_companions"])
        self.assertNotIn("apply-refactoring", behavior["forbidden"])
        self.assertIn("after GREEN", behavior["prompt"])

    def test_direct_refactor_preserves_host_presentation_and_approval(self):
        command = read("contexts/refactoring/commands/refactor-code.md")
        for marker in ("Host plan presentation and approval", "native human-visible surface",
                       "accessible fallback", "exact version/digest", "stale or unbound approval"):
            self.assertIn(marker, command)
        cases = {c["id"]: c for c in json.loads(read("evals/delivery/cases.json"))["cases"]}
        self.assertEqual("Host-neutral native plan presentation and execution", cases["DL-87"]["scenario"])
        self.assertEqual("Failed native presentation is not capability absence", cases["DL-92"]["scenario"])
        self.assertEqual("/refactoring/refactor-code", cases["DL-94"]["command"])
        self.assertIn("native surface", cases["DL-94"]["checks"][0]["criterion"])
        self.assertIn("stale or unbound approval", cases["DL-94"]["checks"][0]["criterion"])
        self.assertIn("after GREEN", cases["DL-101"]["checks"][0]["criterion"])

    def test_outer_no_change_path_preserves_commit_and_dependency_boundaries(self):
        outer = read("contexts/implementation/skills/implement-slice/SKILL.md")
        contract = read("contracts/design-plan.md")
        self.assertIn("Gate -->|Yes| NetChange", outer)
        self.assertIn("NetChange -->|Yes| CommitAuthority", outer)
        self.assertIn("NoChange -->|No remaining dependent work or plan obligations| Done", outer)
        self.assertIn("ReplanNoChange --> Block", outer)
        for marker in ("whole intention", "empty staged diff", "untracked state",
                       "Do not create an empty commit", "required planned result remains unsatisfied"):
            self.assertIn(marker, outer)
        self.assertIn("not a guard completion event or carry-forward commit", contract)
        self.assertIn("Do not bypass the guard", contract)
        transition = read("contexts/delivery/skills/coordinate-delivery/references/transition-contract.md")
        self.assertIn("verified whole-intention no-change evidence", transition)
        self.assertIn("never silently combine atomic intentions or fabricate commit coverage", transition)

    def test_inner_outcome_and_incremental_benefit_paths(self):
        inner = read("contexts/refactoring/skills/apply-refactoring/SKILL.md")
        outer = read("contexts/implementation/skills/implement-slice/SKILL.md")
        tdd = read("contexts/implementation/skills/test-driven-development/SKILL.md")
        self.assertIn("achieves intended structural benefit within approved intention?", inner)
        self.assertIn("Benefit -->|No, unsafe or unresolved| Stop", inner)
        self.assertIn("Reverse -->|Verified and no further justified change| Return", inner)
        self.assertIn("Outcome -->|Incomplete, blocked, assessment only or unresolved| Block", outer)
        self.assertIn("RefactorOutcome -->|No, incomplete, blocked or assessment only| Stop", tdd)
        self.assertIn("Fix --> RefactorOutcome", tdd)
        self.assertIn("even if tests remain green", tdd)
        self.assertIn("A REFACTOR no-op preserves legitimate RED/GREEN changes", tdd)
        self.assertIn("workflow owns approval verification", read(
            "contexts/implementation/skills/implement-slice/references/refactoring.md"))
        self.assertIn("Implementation owns execution-detail decisions", read(
            "contexts/design/skills/design-solution/references/refactoring-options.md"))
