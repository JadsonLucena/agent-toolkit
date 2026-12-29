"""Regression tests for the Claude-format adapter's declared canonical coverage."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from claude_plugin_lint import canonical_files, lint_claude_plugin  # noqa: E402


class ClaudePluginTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "contexts", self.root / "contexts")
        shutil.copytree(ROOT / ".agents", self.root / ".agents")
        shutil.copytree(ROOT / "assets", self.root / "assets")
        for folder in (".claude-plugin", ".cursor-plugin"):
            (self.root / folder).mkdir(parents=True)
            shutil.copy2(ROOT / folder / "plugin.json",
                         self.root / folder / "plugin.json")
        shutil.copy2(ROOT / ".claude-plugin/marketplace.json",
                     self.root / ".claude-plugin/marketplace.json")
        self.manifest_path = self.root / ".claude-plugin/plugin.json"

    def manifest(self):
        return json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def write(self, manifest):
        self.manifest_path.write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )

    def assert_issue(self, needle):
        errors = lint_claude_plugin(self.root)
        self.assertTrue(any(needle in error for error in errors), errors)

    def marketplace(self):
        return json.loads((self.root / ".claude-plugin/marketplace.json")
                          .read_text(encoding="utf-8"))

    def write_marketplace(self, catalog):
        (self.root / ".claude-plugin/marketplace.json").write_text(
            json.dumps(catalog, indent=2) + "\n", encoding="utf-8"
        )

    def test_root_marketplace_matches_plugin(self):
        self.assertEqual([], lint_claude_plugin(self.root))
        market = self.marketplace()
        self.assertEqual("engcraft-marketplace", market["name"])
        self.assertEqual("Jadson Lucena", market["owner"]["name"])
        self.assertEqual("engcraft", market["plugins"][0]["name"])
        self.assertEqual("./", market["plugins"][0]["source"])

    def test_brand_identity_and_repository(self):
        self.assertEqual("engcraft", self.manifest()["name"])
        self.assertEqual("EngCraft", self.manifest()["displayName"])
        self.assertEqual("https://github.com/JadsonLucena/engcraft",
                         self.manifest()["repository"])

    def test_rejects_divergent_brand_identity(self):
        for field, value, issue in (
            ("name", "other-plugin", "unexpected plugin name"),
            ("displayName", "engcraft", "displayName must be EngCraft"),
            ("repository", "https://github.com/JadsonLucena/other", "unexpected repository URL"),
        ):
            with self.subTest(field=field):
                original = self.manifest()
                self.write({**original, field: value})
                self.assert_issue(issue)
                self.write(original)

    def test_missing_marketplace_is_rejected(self):
        (self.root / ".claude-plugin/marketplace.json").unlink()
        self.assert_issue("marketplace is missing")

    def test_marketplace_rejects_missing_owner(self):
        market = self.marketplace()
        del market["owner"]
        self.write_marketplace(market)
        self.assert_issue("owner.name must match plugin author")

    def test_marketplace_rejects_mismatched_name(self):
        market = self.marketplace()
        market["plugins"][0]["name"] = "unrelated-plugin"
        self.write_marketplace(market)
        self.assert_issue("plugin name must match plugin.json")

    def test_marketplace_rejects_nonroot_source(self):
        for source in ("./.claude-plugin", "../", "./missing", "https://example.com", "."):
            with self.subTest(source=source):
                market = self.marketplace()
                market["plugins"][0]["source"] = source
                self.write_marketplace(market)
                self.assert_issue("plugin source must be './'")

    def test_marketplace_rejects_description_drift(self):
        market = self.marketplace()
        market["plugins"][0]["description"] = "An unrelated product."
        self.write_marketplace(market)
        self.assert_issue("plugin description must match plugin.json")

    def test_marketplace_rejects_duplicate_entries(self):
        market = self.marketplace()
        market["plugins"].append(dict(market["plugins"][0]))
        self.write_marketplace(market)
        self.assert_issue("expected exactly one plugin entry")

    def test_marketplace_rejects_unknown_fields(self):
        market = self.marketplace()
        market["pluginz"] = []
        self.write_marketplace(market)
        self.assert_issue("unsupported marketplace fields")

    def test_marketplace_rejects_invalid_json(self):
        (self.root / ".claude-plugin/marketplace.json").write_text(
            "{invalid", encoding="utf-8")
        self.assert_issue("invalid JSON")

    def test_current_plugin_exposes_all_canonical_components_without_copy(self):
        self.assertEqual([], lint_claude_plugin(self.root))
        manifest = self.manifest()

        manifest_commands = {
            path.removeprefix("./") for path in manifest["commands"]
        }
        manifest_agents = {
            path.removeprefix("./") for path in manifest["agents"]
        }
        manifest_skills = set()
        for raw in manifest["skills"]:
            root = self.root / raw.removeprefix("./")
            for skill in root.glob("*/SKILL.md"):
                manifest_skills.add(skill.relative_to(self.root).as_posix())

        expected_skills = canonical_files(self.root, "skills")
        expected_skills.add(".agents/skills/security-audit/SKILL.md")

        self.assertEqual(canonical_files(self.root, "commands"), manifest_commands)
        self.assertEqual(canonical_files(self.root, "agents"), manifest_agents)
        self.assertEqual(expected_skills, manifest_skills)
        self.assertNotIn("rules", manifest)
        self.assertNotIn("hooks", manifest)
        self.assertNotIn("mcpServers", manifest)

    def test_bundled_vendor_skill_is_required(self):
        (self.root / ".agents/skills/security-audit/SKILL.md").unlink()
        self.assert_issue("empty skills directory")

    def test_unapproved_vendor_skill_is_rejected(self):
        vendor = self.root / ".agents/skills/unapproved"
        vendor.mkdir(parents=True)
        (vendor / "SKILL.md").write_text("---\nname: unapproved\n---\n", encoding="utf-8")
        self.assert_issue("skills coverage mismatch")

    def test_missing_one_agent_is_detected(self):
        manifest = self.manifest()
        manifest["agents"].pop()
        self.write(manifest)
        self.assert_issue("agents coverage mismatch")

    def test_missing_one_command_is_detected(self):
        manifest = self.manifest()
        manifest["commands"].pop()
        self.write(manifest)
        self.assert_issue("commands coverage mismatch")

    def test_missing_skill_directory_is_detected(self):
        manifest = self.manifest()
        manifest["skills"].pop()
        self.write(manifest)
        self.assert_issue("skills coverage mismatch")

    def test_duplicate_command_path_is_detected(self):
        manifest = self.manifest()
        manifest["commands"].append(manifest["commands"][0])
        self.write(manifest)
        self.assert_issue("duplicate commands artifact")

    def test_directory_in_agents_is_not_accepted(self):
        manifest = self.manifest()
        manifest["agents"] = ["./contexts/review/agents"]
        self.write(manifest)
        self.assert_issue("invalid agents path")

    def test_missing_target_is_detected(self):
        manifest = self.manifest()
        manifest["agents"][0] = "./contexts/review/agents/not-a-real-agent.md"
        self.write(manifest)
        self.assert_issue("invalid agents path")

    def test_traversal_is_rejected(self):
        manifest = self.manifest()
        manifest["commands"][0] = "./../other-repo/untrusted.md"
        self.write(manifest)
        self.assert_issue("unsafe commands path")

    def test_symlink_escaping_package_is_rejected(self):
        manifest = self.manifest()
        manifest["commands"][0] = "./external.md"
        foreign = tempfile.TemporaryDirectory()
        self.addCleanup(foreign.cleanup)
        external = Path(foreign.name) / "foreign-command.md"
        external.write_text("---\nname: external\ndescription: x\n---\n", encoding="utf-8")
        (self.root / "external.md").symlink_to(external)
        self.write(manifest)
        self.assert_issue("escaping commands path")

    def test_name_must_match_canonical_filename(self):
        target = self.root / "contexts/review/agents/code-reviewer.md"
        content = target.read_text(encoding="utf-8")
        self.assertIn("name: code-reviewer", content)
        target.write_text(
            content.replace("name: code-reviewer", "name: unrelated", 1),
            encoding="utf-8"
        )
        self.assert_issue("invalid agents identity")

    def test_description_consistency_is_required(self):
        manifest = self.manifest()
        manifest["description"] = "Unrelated product."
        self.write(manifest)
        self.assert_issue("public descriptions must match Cursor")

    def test_rules_cannot_be_silently_listed_as_supported_component(self):
        manifest = self.manifest()
        manifest["rules"] = ["./contexts/review/rules"]
        self.write(manifest)
        self.assert_issue("unsupported manifest fields")

    def test_silent_unknown_manifest_field_is_rejected(self):
        manifest = self.manifest()
        manifest["typ0"] = "ignored by Claude Code"
        self.write(manifest)
        self.assert_issue("unsupported manifest fields")

    def test_icon_missing_file_is_rejected(self):
        (self.root / "assets/branding/icon-512.png").unlink()
        self.assert_issue("icon must reference the existing 512 px branding PNG")

    def test_icon_escape_is_rejected(self):
        manifest = self.manifest()
        manifest["icon"] = "../outside.png"
        self.write(manifest)
        self.assert_issue("icon must reference the existing 512 px branding PNG")

    def test_marketplace_rejects_icon_field(self):
        market = self.marketplace()
        market["plugins"][0]["icon"] = "./assets/branding/icon-512.png"
        self.write_marketplace(market)
        self.assert_issue("unexpected or missing plugin entry fields")

    def test_manifest_requires_version_for_strict_host_validation(self):
        self.assertRegex(self.manifest()["version"], r"^\d+\.\d+\.\d+$")
        manifest = self.manifest()
        del manifest["version"]
        self.write(manifest)
        self.assert_issue("version must be explicit SemVer")

    def test_invalid_version_is_rejected(self):
        manifest = self.manifest()
        manifest["version"] = "preview"
        self.write(manifest)
        self.assert_issue("version must be explicit SemVer")

    def test_missing_manifest_is_rejected(self):
        self.manifest_path.unlink()
        self.assert_issue("manifest is missing")

    def test_empty_author_is_rejected(self):
        manifest = self.manifest()
        manifest["author"]["name"] = " "
        self.write(manifest)
        self.assert_issue("missing author.name")


if __name__ == "__main__":
    unittest.main()
