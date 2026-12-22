"""Structural tests for the single-consultation boundary on public Commands.

This cannot prove a real host displayed a prompt or changed its model.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ExecutionPreferenceEntrypointTests(unittest.TestCase):
    def test_every_public_command_references_one_execution_choice_contract(self):
        paths = sorted((ROOT / "contexts").glob("*/commands/*.md"))
        self.assertIn(ROOT / "contexts/git/commands/fix-pr.md", paths)
        inventory = (ROOT / "docs/artifact-inventory.md").read_text(encoding="utf-8")
        self.assertEqual(len(paths), len(re.findall(r"(?m)^\| .*? \| Command \|", inventory)))
        for path in paths:
            with self.subTest(command=path.relative_to(ROOT)):
                source = path.read_text(encoding="utf-8")
                section = source.split("## Invocation\n", 1)[1].split("\n## ", 1)[0]
                self.assertEqual(section.count("contracts/execution-preference.md"), 1)
                self.assertIn("verified chat-session choice", section)
                self.assertIn("without re-prompting while valid", section)
                self.assertIn("does not authorize operations", section)
                target = (path.parent / "../../../contracts/execution-preference.md").resolve()
                self.assertTrue(target.is_file())

    def test_contract_is_canonical_and_no_provider_manifest_override_is_added(self):
        contract = (ROOT / "contracts/execution-preference.md").read_text(encoding="utf-8")
        inventory = (ROOT / "docs/artifact-inventory.md").read_text(encoding="utf-8")
        architecture = (ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertIn("contracts/execution-preference.md", inventory)
        self.assertIn("Execution and Session Model Preference", architecture)
        self.assertIn("Execution and Session Model Selection Preference", architecture)
        self.assertIn("verified active session preference", contract)
        self.assertIn("entire chat session", contract)
        self.assertIn("preserve", contract)
        self.assertIn("automatic", contract)
        plugin = (ROOT / ".cursor-plugin/plugin.json").read_text(encoding="utf-8")
        import json
        manifest = json.loads(plugin)
        self.assertNotIn("effort", manifest)
        self.assertNotIn("model", manifest)

    def test_automatic_requires_verified_native_controls_without_expanding_authority(self):
        text = (ROOT / "contracts/execution-preference.md").read_text(encoding="utf-8")
        self.assertIn("At the **root of each new independent user-initiated execution**", text)
        self.assertIn("host-native delegation control", text)
        self.assertIn("not permission to change provider", text)
        self.assertIn("without another question", text)
        self.assertIn("preserve", text)

    def test_preference_does_not_change_design_plan_contract(self):
        contract = (ROOT / "contracts/design-plan.md").read_text(encoding="utf-8")
        self.assertIn("plan_id", contract)
        self.assertIn("plan_version", contract)
        self.assertIn("digest", contract)
        self.assertNotIn("execution_preference", contract)

    def test_current_delivery_preference_rubrics_cover_root_and_recovery_scenarios(self):
        import json
        data = json.loads((ROOT / "evals/delivery/cases.json").read_text(encoding="utf-8"))
        ids = [item["id"] for item in data["cases"]]
        self.assertTrue({f"MS-R1-{i:02d}" for i in range(1, 17)} <= set(ids))
        for case in data["cases"]:
            if case["id"].startswith("MS-R1-"):
                self.assertEqual(len(case["checks"]), 3)
                self.assertEqual(case["checks"][2]["mode"], "absence")


if __name__ == "__main__":
    unittest.main()
