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
        self.assertEqual(len(module.load_catalog(catalog)["cases"]), 19)
        self.assertIn("evals/security-engineering/cases.json", read(".github/workflows/toolkit-validation.yml"))

if __name__ == "__main__":
    unittest.main()
