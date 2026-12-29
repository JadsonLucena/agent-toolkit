"""Negative and positive regressions for structural architecture checks."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from engcraft_lint import lint_engcraft  # noqa: E402


class EngCraftLintTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "contexts", self.root / "contexts")
        shutil.copytree(ROOT / ".agents", self.root / ".agents")
        shutil.copytree(ROOT / "contracts", self.root / "contracts")
        if (ROOT / "evals").is_dir():
            shutil.copytree(ROOT / "evals", self.root / "evals")
        if (ROOT / "adapters").is_dir():
            shutil.copytree(ROOT / "adapters", self.root / "adapters",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for plugin_dir in (".cursor-plugin", ".claude-plugin"):
            if (ROOT / plugin_dir).is_dir():
                shutil.copytree(ROOT / plugin_dir, self.root / plugin_dir)
        shutil.copytree(ROOT / "docs", self.root / "docs")
        shutil.copytree(ROOT / "assets", self.root / "assets")
        shutil.copy2(ROOT / "LICENSE", self.root / "LICENSE")
        for name in ("ARCHITECTURE.md", "README.md", "AGENTS.md", "CONTRIBUTING.md"):
            shutil.copy2(ROOT / name, self.root / name)
        # Mirror the CI workflow referenced by AGENTS.md in the test repository.
        workflow = Path(".github/workflows/engcraft-validation.yml")
        (self.root / workflow).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / workflow, self.root / workflow)

    def change(self, path, old, new):
        target = self.root / path
        text = target.read_text(encoding="utf-8")
        self.assertIn(old, text)
        target.write_text(text.replace(old, new, 1), encoding="utf-8")

    def change_invocation(self, path, old, new):
        target = self.root / path
        text = target.read_text(encoding="utf-8")
        before, heading, rest = text.partition("\n## Invocation\n")
        self.assertTrue(heading, "missing Invocation section")
        invocation, next_heading, after = rest.partition("\n## Uses\n")
        self.assertTrue(next_heading, "missing Uses section after Invocation")
        self.assertIn(old, invocation)
        # The linter checks Invocation, not references elsewhere in the command.
        # Remove every occurrence there so duplicated references cannot mask a mutation.
        target.write_text(before + heading + invocation.replace(old, new)
                          + next_heading + after, encoding="utf-8")

    def assert_error(self, needle):
        errors = lint_engcraft(self.root)
        self.assertTrue(any(needle in error for error in errors), errors)

    def test_current_canonical_repository_passes(self):
        self.assertEqual([], lint_engcraft(self.root))

    def test_only_approved_vendor_skill_is_exposed_by_cursor(self):
        self.assertEqual([], lint_engcraft(self.root))
        vendor = self.root / ".agents/skills/unapproved"
        vendor.mkdir(parents=True)
        (vendor / "SKILL.md").write_text("---\nname: unapproved\n---\n", encoding="utf-8")
        # The parent directory is manifest-listed; rogue children are rejected.
        self.assert_error("noncanonical skills artifact")

    def test_refactoring_composition_cannot_reenter_outer_lifecycle(self):
        path = "contexts/refactoring/skills/apply-refactoring/SKILL.md"
        target = self.root / path
        target.write_text(target.read_text() + "\n## Composes\n\n* `contexts/implementation/skills/implement-slice/SKILL.md`\n")
        self.assert_error("unauthorized cross-context composition")
        self.assert_error("forbidden outer lifecycle dependency")

    def test_refactoring_relative_and_indirect_reentry_rejected(self):
        path = "contexts/refactoring/skills/apply-refactoring/SKILL.md"
        target = self.root / path
        original = target.read_text(encoding="utf-8")
        for link in (
            "[Restart](../../../implementation/skills/implement-slice/SKILL.md#workflow)",
            "[Delegate](../../agents/refactoring-engineer.md)",
            "[Delegate](../../../implementation/agents/implementation-engineer.md)",
        ):
            with self.subTest(link=link):
                target.write_text(original + "\n" + link + "\n", encoding="utf-8")
                self.assert_error("forbidden outer lifecycle dependency")
        target.write_text(original, encoding="utf-8")
        self.assertEqual([], lint_engcraft(self.root))

    def test_refactoring_missing_declared_composition_is_rejected(self):
        self.change("contexts/implementation/skills/implement-slice/SKILL.md",
                    "## Composes", "## Removed composition")
        self.assert_error("missing declared composition")

    def test_debugging_is_canonical_and_covered_by_cursor(self):
        # The new context must be recognized by both matrix ownership
        # and optional plugin discovery, not treated as an unknown directory.
        self.assertEqual([], lint_engcraft(self.root))
        target = self.root / "contexts/debugging/agents/debugging-investigator.md"
        target.unlink()
        self.assert_error("ownership entry points to missing artifact")

    def test_debugging_missing_cursor_rule_is_rejected(self):
        self.change(
            ".cursor-plugin/plugin.json",
            '"./contexts/debugging/rules/debugging.md",',
            "",
        )
        self.assert_error("rules coverage mismatch")

    def test_debugging_missing_matrix_owner_is_rejected(self):
        self.change(
            "docs/artifact-inventory.md",
            "| Debugging | `rules/debugging.md` | Rule |",
            "| Debugging | `rules/unknown.md` | Rule |",
        )
        self.assert_error("missing ownership entry")

    def test_pr_fallback_reference_is_linked_and_lazy(self):
        path = "contexts/git/skills/manage-pull-request/SKILL.md"
        self.assertEqual([], lint_engcraft(self.root))
        self.change(path, "(references/pull-request-template.md)",
                    "(references/missing-template.md)")
        self.assert_error("unlinked supporting Skill reference")
        self.assert_error("broken Markdown link references/missing-template.md")

    def test_delivery_skill_reference_is_linked_and_lazy(self):
        self.assertEqual([], lint_engcraft(self.root))
        path = "contexts/delivery/skills/coordinate-delivery/references/transition-contract.md"
        self.assertTrue((self.root / path).is_file())
        self.change("contexts/delivery/skills/coordinate-delivery/SKILL.md",
                    "(references/transition-contract.md)",
                    "(references/incorrect-contract.md)")
        self.assert_error("unlinked supporting Skill reference")
        self.assert_error("broken Markdown link references/incorrect-contract.md")

    def test_unowned_skill_reference_is_rejected(self):
        target = self.root / "contexts/delivery/skills/unknown-skill/references/orphan.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("# Orphan", encoding="utf-8")
        self.assert_error("invalid canonical artifact location")

    def test_debugging_reference_docs_are_noncanonical_and_linked(self):
        self.assertEqual([], lint_engcraft(self.root))
        target = self.root / "contexts/debugging/skills/systematic-debugging/references/causal-tracing.md"
        self.assertTrue(target.is_file())
        target.unlink()
        self.assert_error("broken Markdown link references/causal-tracing.md")

    def test_reliability_reference_is_lazily_linked(self):
        self.assertEqual([], lint_engcraft(self.root))
        path = "contexts/review/skills/review-change/references/reliability-review.md"
        self.assertTrue((self.root / path).is_file())
        self.change(
            "contexts/review/skills/review-change/SKILL.md",
            "(references/reliability-review.md)",
            "(references/missing-reliability-review.md)",
        )
        self.assert_error("broken Markdown link references/missing-reliability-review.md")

    def test_unowned_debugging_markdown_is_rejected(self):
        target = self.root / "contexts/debugging/undocumented.md"
        target.write_text("# Unexpected", encoding="utf-8")
        self.assert_error("invalid canonical artifact location")

    def test_missing_repository_agent_instructions(self):
        (self.root / "AGENTS.md").unlink()
        self.assert_error("AGENTS.md: missing repository agent instructions")

    def test_missing_ci_workflow_reference_is_reported(self):
        (self.root / ".github/workflows/engcraft-validation.yml").unlink()
        self.assert_error("broken Markdown link .github/workflows/engcraft-validation.yml")

    def test_missing_optional_adapter_documentation_is_reported(self):
        (self.root / "adapters" / "ocr" / "README.md").unlink()
        self.assert_error("broken Markdown link ../adapters/ocr/README.md")

    def test_broken_canonical_reference(self):
        self.change(
            "contexts/requirements/skills/requirements-definition/SKILL.md",
            "contexts/requirements/skills/example-discovery/SKILL.md",
            "contexts/requirements/skills/never-existed/SKILL.md",
        )
        self.assert_error("broken reference")

    def test_skill_cannot_depend_on_command(self):
        self.change(
            "contexts/requirements/skills/requirements-definition/SKILL.md",
            "## Uses\n",
            "## Uses\n\n* Command: \x60contexts/requirements/commands/plan.md\x60\n",
        )
        self.assert_error("forbidden dependency Skill -> Command")

    def test_missing_command_section(self):
        self.change("contexts/git/commands/commit.md", "## Boundary\n", "## Scope\n")
        self.assert_error("invalid command shape")

    def test_duplicate_canonical_owner(self):
        target = self.root / "docs/artifact-inventory.md"
        content = target.read_text(encoding="utf-8")
        line = "| Git | \x60rules/git.md\x60 | Rule |"
        match = next(row for row in content.splitlines() if row.startswith(line))
        target.write_text(content + "\n" + match + "\n", encoding="utf-8")
        self.assert_error("duplicate canonical ownership")

    def test_read_only_boundary_regression(self):
        # Do not mutate the new discovery frontmatter: only the canonical
        # Invocation and Boundary sections define actual authorization.
        self.change(
            "contexts/git/commands/plan-prs.md",
            "Invocation authorizes read-only analysis",
            "Invocation authorizes non-mutating analysis",
        )
        self.change(
            "contexts/git/commands/plan-prs.md",
            "This command is read-only.",
            "This command is non-mutating.",
        )
        self.assert_error("planning must remain read-only")

    def test_review_context_is_canonical(self):
        self.assertEqual([], lint_engcraft(self.root))
        self.assertTrue((self.root / "contexts/review/agents/code-reviewer.md").is_file())

    def test_review_command_requires_runtime_bootstrap(self):
        self.change(
            "contexts/review/commands/code-review.md",
            "Mandatory semantics; optional adapter",
            "Manual preparation optional",
        )
        self.assert_error("missing mandatory host-neutral review preparation")

    def test_no_ocr_override_is_not_optional_policy(self):
        self.change(
            "contexts/review/commands/code-review.md",
            "`--no-ocr` (or equivalent host-native setting)",
            "`--no-helper`",
        )
        self.assert_error("missing native-only --no-ocr override")

    def test_review_workflow_requires_context_before_analysis(self):
        self.change(
            "contexts/review/skills/review-change/SKILL.md",
            "Mandatory host-neutral preparation",
            "Optional, unordered preparation",
        )
        self.assert_error("review must bootstrap context before analysis")

    def test_review_command_cannot_become_mutating(self):
        self.change(
            "contexts/review/commands/code-review.md",
            "Invocation authorizes read-only inspection",
            "Invocation authorizes inspection",
        )
        self.assert_error("review invocation must remain read-only")

    def test_skill_requires_name_and_description(self):
        target = self.root / "contexts/git/skills/create-semantic-commits/SKILL.md"
        text = target.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        target.write_text(text.split("---\n", 2)[-1], encoding="utf-8")
        self.assert_error("name and description frontmatter")

    def test_preimplementation_pr_strategy_rule_cannot_be_removed(self):
        self.change(
            "contexts/git/rules/pull-request.md",
            "before the first implementation mutation",
            "after all implementation is complete",
        )
        self.assert_error("missing pre-implementation PR strategy")

    def test_pr_skill_must_assess_strategy_before_mode(self):
        self.change(
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "AssessStrategy[\"Pre-Implementation PR Strategy in pull-request.md\"]",
            "UnplannedShortcut[\"Skip PR strategy\"]",
        )
        self.assert_error("missing PR strategy assessment before mode selection")

    def test_git_agent_must_route_composite_pr_planning(self):
        self.change(
            "contexts/git/agents/git-engineer.md",
            "Apply **Pre-Implementation PR Strategy**",
            "Ignore **Pre-Implementation PR Strategy**",
        )
        self.assert_error("missing composite PR planning handoff")

    def test_ready_pr_does_not_require_signed_gate(self):
        self.change(
            "contexts/git/rules/pull-request.md",
            "not required for ready",
            "required for ready",
        )
        self.assert_error("signed gate must not be required for ready")

    def test_pr_creation_requires_review_policy_reference(self):
        self.change_invocation(
            "contexts/git/commands/create-pr.md",
            "contexts/git/rules/pull-request.md",
            "optional analysis",
        )
        self.assert_error("missing pre-PR quality gate for contexts/git/rules/pull-request.md")

    def test_pr_creation_requires_pr_workflow_reference(self):
        self.change_invocation(
            "contexts/git/commands/create-pr.md",
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "optional procedure",
        )
        self.assert_error("missing pre-PR quality gate for contexts/git/skills/manage-pull-request/skill.md")

    def test_shared_gate_policy_is_required(self):
        self.change(
            "contexts/git/rules/git.md",
            "## Shared Quality-Gate Discovery and Evidence",
            "## Unshared Checks",
        )
        self.assert_error("missing shared quality-gate policy")

    def test_precommit_must_reference_shared_policy(self):
        self.change(
            "contexts/git/skills/create-semantic-commits/SKILL.md",
            "shared quality-gate discovery and evidence policy",
            "local ad-hoc verification",
        )
        self.assert_error("pre-commit must reuse shared quality-gate policy")

    def test_prepr_hook_discovery_cannot_be_removed(self):
        self.change(
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "Pre-Creation Quality Gate",
            "local checklist",
        )
        self.assert_error("missing pre-PR check discovery or execution")

    def test_prepr_requires_quality_gate_reference(self):
        self.change_invocation(
            "contexts/git/commands/create-pr.md",
            "Pre-Creation Quality Gate",
            "local checklist",
        )
        self.assert_error("missing pre-PR quality gate for pre-creation quality gate")

    def test_review_team_lead_cannot_drop_coordination(self):
        self.change(
            "contexts/review/agents/code-reviewer.md",
            "coordinate-review-team/SKILL.md",
            "omitted-coordination.md",
        )
        self.assert_error("missing team-lead coordination")

    def test_review_workflow_cannot_drop_collaboration_skill(self):
        self.change(
            "contexts/review/skills/review-change/SKILL.md",
            "coordinate-review-team/SKILL.md",
            "not-a-team-SKILL.md",
        )
        self.assert_error("missing collaborative review skill composition")

    def test_team_messaging_and_fallback_are_required(self):
        self.change(
            "contexts/review/skills/coordinate-review-team/SKILL.md",
            "## Collaboration Protocol",
            "## Absent Protocol",
        )
        self.assert_error("missing team collaboration protocol")

    def test_review_team_requires_r3_proportional_n(self):
        self.change(
            "contexts/review/skills/coordinate-review-team/SKILL.md",
            "R3 | 3–5 relevant roles",
            "R3 | unlimited roles",
        )
        self.assert_error("missing team collaboration, proportional N or relay policy")

    def test_review_team_requires_task_resume(self):
        self.change(
            "contexts/review/skills/coordinate-review-team/SKILL.md",
            "`Task+resume`",
            "`arbitrary sequential review`",
        )
        self.assert_error("missing team collaboration, proportional N or relay policy")

    def test_team_specialists_are_canonical(self):
        self.assertEqual([], lint_engcraft(self.root))
        specialist_paths = (
            "specification-reviewer", "correctness-reviewer", "security-reviewer",
            "reliability-reviewer", "testing-reviewer", "architecture-reviewer",
            "finding-verifier",
        )
        for name in specialist_paths:
            self.assertTrue((self.root / "contexts" / "review" / "agents" / f"{name}.md").is_file())

    def test_review_contract_cannot_be_removed_from_architecture(self):
        self.change(
            "docs/artifact-inventory.md",
            "| Cross-context | `contracts/review-evidence.md` | Contract |",
            "| Removed | `contracts/review-evidence.md` | Contract |",
        )
        self.assert_error("missing ownership entry for contracts/review-evidence.md")

    def test_command_dependency_in_skill_workflow_is_rejected(self):
        self.change(
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "## Workflow",
            "## Workflow\n\nRoute \x60/review/code-review\x60 to satisfy the gate.",
        )
        self.assert_error("forbidden internal dependency on Command /review/code-review")

    def test_command_dependency_in_rule_body_is_rejected(self):
        self.change(
            "contexts/git/rules/pull-request.md",
            "## Pre-Creation Quality Gate",
            "## Pre-Creation Quality Gate\n\nInvoke \x60/review/code-review\x60 directly.",
        )
        self.assert_error("forbidden internal dependency on Command /review/code-review")

    def test_ordinary_path_or_url_does_not_create_command_dependency(self):
        self.change(
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "## Workflow",
            "## Workflow\n\nReference \x60contexts/review/commands/code-review.md\x60 only as a source.",
        )
        self.assertEqual([], lint_engcraft(self.root))

    def test_stale_qualified_command_reference_is_rejected(self):
        self.change(
            "contexts/git/commands/create-pr.md",
            "## Invocation",
            "## Invocation\n\nInvoke \x60/review/nonexistent-command\x60 for the gate.",
        )
        self.assert_error("unknown Command reference /review/nonexistent-command")

    def test_stale_flat_command_reference_is_rejected(self):
        self.change(
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "## Workflow",
            "## Workflow\n\nInvoke \x60/nonexistent-command\x60 to satisfy the gate.",
        )
        self.assert_error("unknown Command reference /nonexistent-command")

    def test_brand_qualified_command_suffix_is_validated(self):
        self.change(
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "## Workflow",
            "## Workflow\n\nThe \x60/nonexistent-command\x60 EngCraft Command.",
        )
        self.assert_error("unknown Command reference /nonexistent-command")

    def test_current_flat_command_dependency_is_rejected(self):
        self.change(
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "## Workflow",
            "## Workflow\n\nInvoke \x60/code-review\x60 to satisfy the gate.",
        )
        self.assert_error("forbidden internal dependency on Command /code-review")

    def test_command_reference_lint_preserves_non_invocation_references(self):
        self.change(
            "contexts/git/skills/manage-pull-request/SKILL.md",
            "## Workflow",
            "## Workflow\n\nReference \x60/review/code-review.md\x60 and "
            "\x60/review/nonexistent-command.md\x60 as illustrative paths; "
            "\x60https://example.org/review/code-review\x60 is a URL; "
            "\x60/review/status\x60 is an API route; "
            "\x60generate-tests\x60 is a Skill identifier.",
        )
        self.assertEqual([], lint_engcraft(self.root))

    def test_catalog_command_reference_must_resolve(self):
        path = self.root / "evals/delivery/cases.json"
        catalog = json.loads(path.read_text(encoding="utf-8"))
        catalog["cases"][0]["command"] = "/delivery/nonexistent-command"
        path.write_text(json.dumps(catalog), encoding="utf-8")
        self.assert_error("unknown Command reference /delivery/nonexistent-command")

    def test_independent_verdict_label_is_rejected_for_advisory_pr(self):
        self.change(
            "contexts/git/commands/create-pr.md",
            "## Output",
            "## Output\n\n* independent review verdict;",
        )
        self.assert_error("advisory Code Review cannot be called independent")

    def test_cycle_between_skills(self):
        self.change(
            "contexts/requirements/skills/example-discovery/SKILL.md",
            "## Uses\n",
            "## Uses\n\n* Skill: \x60contexts/requirements/skills/requirements-definition/SKILL.md\x60\n",
        )
        self.assert_error("cyclic Skill -> Skill")


    def test_metadata_names_and_descriptions_are_unique(self):
        self.assertEqual([], lint_engcraft(self.root))

    def test_metadata_description_cannot_be_blank(self):
        path = "contexts/requirements/skills/requirements-definition/SKILL.md"
        content = (self.root / path).read_text(encoding="utf-8")
        original = next(line for line in content.splitlines()
                        if line.startswith("description: "))
        self.change(path, original, 'description: "   "')
        self.assert_error("metadata description must not be empty")

    def test_skill_description_official_maximum_without_optional_plugin(self):
        path = "contexts/requirements/skills/requirements-definition/SKILL.md"
        original = next(line for line in (self.root / path).read_text().splitlines()
                        if line.startswith("description: "))
        (self.root / ".cursor-plugin/plugin.json").unlink()
        self.change(path, original, 'description: "' + 'a' * 1024 + '"')
        self.assertEqual([], lint_engcraft(self.root))
        self.change(path, 'description: "' + 'a' * 1024 + '"',
                    'description: "' + 'a' * 1025 + '"')
        self.assert_error("Skill description exceeds 1024 characters")

    def test_skill_name_official_maximum_is_checked(self):
        path = "contexts/requirements/skills/requirements-definition/SKILL.md"
        self.change(path, "name: requirements-definition", "name: " + "a" * 65)
        self.assert_error("Skill name exceeds 64 characters")

    def test_inventory_is_required_independently_of_architecture(self):
        (self.root / "docs/artifact-inventory.md").unlink()
        self.assert_error("missing canonical artifact matrix")

    def test_metadata_descriptions_must_not_be_copied_between_artifacts(self):
        source = self.root / "contexts/review/agents/security-reviewer.md"
        target = "contexts/review/agents/correctness-reviewer.md"
        content = (self.root / target).read_text(encoding="utf-8")
        old = next(line for line in content.splitlines()
                   if line.startswith("description: "))
        source_line = next(line for line in source.read_text(encoding="utf-8").splitlines()
                           if line.startswith("description: "))
        self.change(target, old, source_line)
        self.assert_error("duplicate metadata description")

    def test_public_skill_names_remain_unique_across_contexts(self):
        # Preserve same file/directory names in this fixture; a duplicate
        # public name in another context would collide in host skill discovery.
        source = self.root / "contexts/design/skills/design-solution/SKILL.md"
        destination = self.root / "contexts/requirements/skills/design-solution/SKILL.md"
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        self.assert_error("duplicate Skill public name")

    def test_command_frontmatter_must_match_public_filename(self):
        self.change("contexts/review/commands/code-review.md",
                    "name: code-review", "name: unrelated-command")
        self.assert_error("invalid portable Command name")

    def test_command_frontmatter_is_required(self):
        self.change("contexts/testing/commands/write-tests.md",
                    "name: write-tests", "command: write-tests")
        self.assert_error("missing portable Command name/description frontmatter")

    def test_command_description_is_discovery_metadata(self):
        path = "contexts/git/commands/commit.md"
        content = (self.root / path).read_text(encoding="utf-8")
        description = next(line for line in content.splitlines()
                           if line.startswith("description: "))
        self.change(path, description, 'description: "Create authorized atomic Git commits."')
        self.assertEqual([], lint_engcraft(self.root))

    def test_requirements_skills_have_domain_qualified_public_names(self):
        for name in ("requirements-definition", "requirements-validation"):
            path = self.root / "contexts/requirements/skills" / name / "SKILL.md"
            self.assertTrue(path.is_file())
            self.assertIn(f"name: {name}", path.read_text(encoding="utf-8"))
        self.assertEqual([], lint_engcraft(self.root))

    def test_architecture_has_one_exhaustive_artifact_inventory(self):
        document = (self.root / "ARCHITECTURE.md").read_text(encoding="utf-8")
        structure = document.split("## Canonical Structure", 1)[1].split(
            "## Optional Vendor Adapters", 1)[0]
        self.assertIn("exhaustive canonical inventory", structure)
        self.assertIn("[Artifact Matrix](docs/artifact-inventory.md)", structure)
        self.assertNotIn("| Context | Artifact | Type |", document)
        self.assertIn("| Context | Artifact | Type |",
                      (self.root / "docs/artifact-inventory.md").read_text(encoding="utf-8"))
        self.assertIn("references/<detail>.md", structure)
        self.assertIn("review/templates/<report>.md", structure)
        # Lint already compares the single matrix with all discovered files,
        # and validates the Cursor manifest; a second hard-coded tree drifts.
        self.assertEqual([], lint_engcraft(self.root))

    def test_cursor_plugin_manifest_covers_canonical_sources(self):
        self.assertEqual([], lint_engcraft(self.root))
        self.assertTrue((self.root / ".cursor-plugin/plugin.json").is_file())

    def test_cursor_marketplace_targets_root_plugin_without_copy(self):
        self.assertEqual([], lint_engcraft(self.root))
        marketplace = self.root / ".cursor-plugin/marketplace.json"
        self.assertTrue(marketplace.is_file())

    def test_cursor_marketplace_declares_owner(self):
        import json
        path = self.root / ".cursor-plugin/marketplace.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual("JadsonLucena", manifest["owner"]["name"])
        self.assertEqual([], lint_engcraft(self.root))

    def test_cursor_marketplace_rejects_missing_owner(self):
        import json
        path = self.root / ".cursor-plugin/marketplace.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        del manifest["owner"]
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.assert_error("owner.name must be a non-empty string")

    def test_cursor_marketplace_rejects_missing_owner_name(self):
        import json
        path = self.root / ".cursor-plugin/marketplace.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["owner"] = {}
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.assert_error("owner.name must be a non-empty string")

    def test_cursor_marketplace_rejects_blank_owner_name(self):
        import json
        path = self.root / ".cursor-plugin/marketplace.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["owner"]["name"] = "  "
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.assert_error("owner.name must be a non-empty string")

    def test_cursor_marketplace_rejects_invalid_owner_shape(self):
        import json
        path = self.root / ".cursor-plugin/marketplace.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["owner"] = "not an object"
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.assert_error("owner.name must be a non-empty string")

    def test_cursor_marketplace_rejects_missing_manifest(self):
        (self.root / ".cursor-plugin/marketplace.json").unlink()
        self.assert_error("required for folder marketplace import")

    def test_cursor_marketplace_description_must_match_plugin(self):
        import json
        path = self.root / ".cursor-plugin/marketplace.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["plugins"][0]["description"] = "Unrelated capability."
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.assert_error("plugin description must match plugin.json")

    def test_cursor_marketplace_rejects_divergent_source(self):
        self.change(".cursor-plugin/marketplace.json",
                    '"source": "."', '"source": "./plugins/copied-engcraft"')
        self.assert_error("expected one root plugin with source '.'")

    def test_cursor_logo_missing_file_is_rejected(self):
        (self.root / "assets/branding/icon-compact.svg").unlink()
        self.assert_error("logo must reference the existing compact branding SVG")

    def test_cursor_logo_escape_is_rejected(self):
        self.change(".cursor-plugin/plugin.json", "assets/branding/icon-compact.svg", "../outside.svg")
        self.assert_error("logo must reference the existing compact branding SVG")

    def test_cursor_marketplace_logo_must_match_plugin(self):
        self.change(".cursor-plugin/marketplace.json", "assets/branding/icon-compact.svg", "assets/branding/icon.svg")
        self.assert_error("plugin logo must match plugin.json")

    def test_cursor_plugin_rejects_path_escape(self):
        self.change(".cursor-plugin/plugin.json",
                    "./contexts/review/skills", "../outside")
        self.assert_error("unsafe plugin path")

    def test_cursor_plugin_rejects_missing_context(self):
        self.change(".cursor-plugin/plugin.json",
                    "./contexts/review/commands/code-review.md",
                    "./contexts/missing/commands/code-review.md")
        self.assert_error("missing plugin path")
        self.assert_error("commands coverage mismatch")

    def test_cursor_plugin_rejects_agent_directory_in_array(self):
        self.change(".cursor-plugin/plugin.json",
                    "./contexts/review/agents/code-reviewer.md",
                    "./contexts/review/agents")
        self.assert_error("agents requires explicit file paths")

    def test_cursor_plugin_rejects_command_directory_in_array(self):
        self.change(".cursor-plugin/plugin.json",
                    "./contexts/review/commands/code-review.md",
                    "./contexts/review/commands")
        self.assert_error("commands requires explicit file paths")

    def test_cursor_agent_identity_must_match_file(self):
        self.change("contexts/review/agents/code-reviewer.md",
                    "name: code-reviewer", "name: not-code-reviewer")
        self.assert_error("invalid portable Agent name/description frontmatter")

    def test_cursor_agent_cannot_add_host_execution_metadata(self):
        self.change("contexts/review/agents/code-reviewer.md",
                    '---\n\n# Code Reviewer', 'model: cursor\n---\n\n# Code Reviewer')
        self.assert_error("invalid portable Agent name/description frontmatter")

    def test_cursor_plugin_lists_every_canonical_rule_once(self):
        self.assertEqual([], lint_engcraft(self.root))
        import json
        manifest = json.loads(
            (self.root / ".cursor-plugin/plugin.json").read_text(encoding="utf-8")
        )
        actual = set(manifest["rules"])
        expected = {
            "./" + path.relative_to(self.root).as_posix()
            for path in (self.root / "contexts").glob("*/rules/*.md")
        }
        self.assertEqual(expected, actual)

    def test_cursor_plugin_rejects_missing_canonical_rule(self):
        target = self.root / ".cursor-plugin/plugin.json"
        import json
        manifest = json.loads(target.read_text(encoding="utf-8"))
        manifest["rules"].remove("./contexts/git/rules/gitflow.md")
        target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.assert_error("rules coverage mismatch")

    def test_cursor_plugin_rejects_duplicate_rule(self):
        target = self.root / ".cursor-plugin/plugin.json"
        import json
        manifest = json.loads(target.read_text(encoding="utf-8"))
        manifest["rules"].append("./contexts/review/rules/code-review.md")
        target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.assert_error("duplicate rules artifact")

    def test_cursor_rule_requires_description(self):
        self.change("contexts/requirements/rules/tailoring.md",
                    "description: ", "undocumented: ")
        self.assert_error("invalid Cursor Rule frontmatter")

    def test_cursor_rules_remain_not_always_applied(self):
        self.change("contexts/git/rules/gitflow.md",
                    "alwaysApply: false", "alwaysApply: true")
        self.assert_error("invalid Cursor Rule frontmatter")

    def test_cursor_rejects_rule_directory_in_array(self):
        self.change(".cursor-plugin/plugin.json",
                    "./contexts/testing/rules/testing.md",
                    "./contexts/testing/rules")
        self.assert_error("rules requires explicit file paths")

    def test_cursor_rule_pilot_cannot_be_always_on(self):
        self.change("contexts/review/rules/code-review.md",
                    "alwaysApply: false", "alwaysApply: true")
        self.assert_error("invalid Cursor Rule frontmatter")


if __name__ == "__main__":
    unittest.main()
