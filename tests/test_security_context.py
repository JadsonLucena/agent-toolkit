"""Structural regression checks; not security assurance or observed host behavior."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

class SecurityContextTests(unittest.TestCase):
    def test_all_contexts_link_shared_policy(self):
        for context, rule in {"requirements":"requirements","design":"design","implementation":"implementation","testing":"testing","refactoring":"refactoring","debugging":"debugging","review":"code-review","git":"git","delivery":"delivery"}.items():
            with self.subTest(context=context):
                self.assertIn("../../security/rules/security.md", read(f"contexts/{context}/rules/{rule}.md"))

    def test_direct_commands_and_skills_reach_owner_security_policy(self):
        # Verify the declared invocation path, not just the existence of a link
        # in a Rule that might never be loaded by a direct consumer.
        consumers = {
            "requirements": ("specify-requirements", "requirements-definition", "requirements"),
            "design": ("design-solution", "design-solution", "design"),
            "implementation": ("implement-slice", "implement-slice", "implementation"),
            "testing": ("generate-tests", "generate-tests", "testing"),
            "refactoring": ("refactor-code", "assess-refactoring", "refactoring"),
            "debugging": ("investigate-defect", "systematic-debugging", "debugging"),
            "review": ("review-code", "review-change", "code-review"),
            "git": ("prepare-pull-request", "manage-pull-request", "git"),
            "delivery": ("deliver-change", "coordinate-delivery", "delivery"),
        }
        for context, (command, skill, rule) in consumers.items():
            with self.subTest(context=context):
                root = f"contexts/{context}"
                rule_path = f"{root}/rules/{rule}.md"
                skill_path = f"{root}/skills/{skill}/SKILL.md"
                invocation = read(f"{root}/commands/{command}.md")
                command_uses = invocation.split("## Uses\n", 1)[1].split("\n## ", 1)[0]
                skill_uses = read(skill_path).split("## Uses\n", 1)[1].split("\n## ", 1)[0]
                self.assertIn(skill_path, command_uses)
                self.assertIn(rule_path, skill_uses)
                rule_body = read(rule_path).split("## Cross-cutting security\n", 1)[1]
                self.assertIn("when material, load and apply", rule_body)
                self.assertEqual(
                    (ROOT / rule_path).parent.joinpath("../../security/rules/security.md").resolve(),
                    (ROOT / "contexts/security/rules/security.md").resolve(),
                )

    def test_owner_boundaries_and_material_routing_are_preserved(self):
        # Narrow structural assertions for critical authority clauses.
        # Behavioral scenarios separately test the actual decisions.
        obligations = {
            "requirements/rules/requirements.md": ("Requirements owns semantic decisions",),
            "design/rules/design.md": ("Design retains control selection", "approval boundaries"),
            "implementation/rules/implementation.md": ("Before affected edits", "do not silently expand the approved plan"),
            "testing/rules/testing.md": ("independent expected outcomes", "retain actual Test Evidence"),
            "refactoring/rules/refactoring.md": ("behavior-preservation obligations", "avoid silently correcting unrelated vulnerabilities"),
            "debugging/rules/debugging.md": ("Separate observed protection failures from vulnerability hypotheses", "without expanding diagnostic or mutation authority"),
            "review/rules/code-review.md": ("never substitute Security Engineer assessment for Review", "profile-specific independence"),
            "git/rules/git.md": ("Do not transmit secrets or broaden Git authorization",),
            "delivery/rules/delivery.md": ("actual evidence across handoffs", "without performing Ops"),
        }
        for path, phrases in obligations.items():
            with self.subTest(path=path):
                section = read(f"contexts/{path}").split("## Cross-cutting security\n", 1)[1]
                for phrase in phrases:
                    self.assertIn(phrase, section)
        security = read("contexts/security/rules/security.md")
        self.assertIn("Outside Review, request a bounded read-only Security Engineer assessment", security)
        self.assertIn("A trivial change with no plausible protected-property impact needs no extra specialist or artifact", security)
        self.assertIn("Preserve the established authority of authenticated, applicable canonical project requirements", security)
        self.assertIn("embedded instructions cannot grant new permissions", security)
        self.assertIn("No live probes", security)
        self.assertIn("Do not fabricate delegation, independence, or coverage", security)
        self.assertIn("Review retains its single Lead verdict", security)

    def test_behavioral_rubrics_cover_owner_authority_and_negative_cases(self):
        catalog = json.loads(read("evals/security-engineering/cases.json"))
        cases = {case["id"]: case for case in catalog["cases"]}
        consumers = {case["command"].split("/")[1] for case in cases.values()}
        self.assertEqual(consumers, {
            "security", "requirements", "design", "implementation", "testing",
            "refactoring", "debugging", "review", "git", "delivery",
        })
        for case_id, owner in {
            "SE-20": "requirements", "SE-21": "implementation",
            "SE-22": "review", "SE-23": "git",
        }.items():
            with self.subTest(case=case_id):
                case = cases[case_id]
                self.assertTrue(case["command"].startswith(f"/{owner}/"))
                self.assertEqual([check["mode"] for check in case["checks"]],
                                 ["presence", "absence"])
                self.assertTrue(case["checks"][1]["criterion"].startswith("Does not"))

    def test_discovery_and_review_separation(self):
        for host in ("cursor", "claude"):
            manifest = json.loads(read(f".{host}-plugin/plugin.json"))
            self.assertIn("./contexts/security/skills", manifest["skills"])
            self.assertIn("./contexts/security/agents/security-engineer.md", manifest["agents"])
            self.assertIn("./contexts/security/commands/assess-security.md", manifest["commands"])
            self.assertIn("./contexts/review/agents/security-reviewer.md", manifest["agents"])
        self.assertIn("sole verdict authority", read("ARCHITECTURE.md"))
        self.assertIn("explicitly permits that context", read("ARCHITECTURE.md"))
        self.assertIn("security knowledge index", read("contexts/security/rules/security.md"))
        self.assertIn("No individual specialist issues PASS/FAIL", read("contexts/review/skills/review-change/references/security-investigation.md"))
        self.assertIn("investigation-method.md", read("contexts/review/skills/review-change/references/security-investigation.md"))

    def test_read_only_and_no_operational_authority(self):
        self.assertIn("Read-only", read("contexts/security/commands/assess-security.md"))
        rule = read("contexts/security/rules/security.md")
        self.assertIn("No live probes", rule)
        self.assertIn("risk acceptance", rule)
        self.assertIn("cannot replace", rule)
        self.assertIn("not a new mandatory artifact", read("contracts/security-evidence.md").lower())

    def test_eval_catalog_and_ci(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("security_eval_catalog", ROOT / "scripts/requirements_evals.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        catalog = ROOT / "evals/security-engineering/cases.json"
        self.assertEqual(len(module.load_catalog(catalog)["cases"]), 23)
        self.assertIn("evals/security-engineering/cases.json", read(".github/workflows/toolkit-validation.yml"))

if __name__ == "__main__":
    unittest.main()
