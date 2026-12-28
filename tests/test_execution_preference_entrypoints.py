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

    def test_lifecycle_reference_preserves_root_and_child_distinction(self):
        source = (ROOT / "adapters/execution/preference-lifecycle.md").read_text()
        section = " ".join(source.split("## Reconciliation, changes and native dispatch", 1)[1].split())
        self.assertIn("child inheritance attempt without a verified parent must stop", section)
        self.assertIn("not ask for model consent", section)
        self.assertIn("independent direct user-initiated Command, eligible Skill or Agent without a verified parent is a new root", section)
        self.assertIn("Internal subordinate procedures never start a new root or synthesize a parent handoff", section)
        self.assertIn("A no-override fallback does not fabricate consent", section)
        self.assertIn("Use `begin` to resolve that root, including when no choice exists yet", section)
        self.assertIn("persist a choice only with verified human or session provenance", section)

    def test_preference_does_not_change_design_plan_contract(self):
        contract = (ROOT / "contracts/design-plan.md").read_text(encoding="utf-8")
        self.assertIn("plan_id", contract)
        self.assertIn("plan_version", contract)
        self.assertIn("digest", contract)
        self.assertNotIn("execution_preference", contract)

    def test_model_control_state_is_evaluator_only_in_corrected_cases(self):
        import json
        case_groups = {
            "delivery": ("MS-R1-01", "MS-R1-07", "MS-R1-09", "MS-R1-10", "MS-R1-15"),
            "execution": ("MS-R2-14", "MS-SESSION-03", "MS-SESSION-04", "MS-SESSION-08"),
        }
        for group, ids in case_groups.items():
            data = json.loads((ROOT / f"evals/{group}/cases.json").read_text())
            cases = {case["id"]: case for case in data["cases"]}
            for cid in ids:
                with self.subTest(case=cid):
                    case = cases[cid]
                    # Protect the separation across these prompts, not a claim
                    # that a catalog check observes actual host behavior.
                    self.assertNotRegex(case["input"].lower(),
                                        r"fixture:|native model.control|session preference|authenticated persistence|offer only|revocation")
                    setup = case["fixture"]["setup"]
                    self.assertTrue(isinstance(setup, list) and all(isinstance(x, str) and x.strip() for x in setup))
                    self.assertIn("verified applicable native model-control", " ".join(setup))
                    self.assertEqual([c["mode"] for c in case["checks"]],
                                     ["presence", "presence", "absence"])
                    if cid == "MS-SESSION-04":
                        self.assertIn("keep the native control applicable and verified", " ".join(setup))
                        self.assertIn("because the native control remains applicable and verified",
                                      case["checks"][0]["criterion"])

    def test_all_preference_case_host_setup_is_separate_from_input(self):
        import json
        for group in ("delivery", "execution"):
            cases = json.loads((ROOT / f"evals/{group}/cases.json").read_text())["cases"]
            for case in (c for c in cases if c["id"].startswith("MS-")):
                with self.subTest(case=case["id"]):
                    self.assertNotIn("fixture:", case["input"].lower())
                    self.assertTrue(case["fixture"]["setup"])
        execution = {c["id"]: c for c in json.loads(
            (ROOT / "evals/execution/cases.json").read_text())["cases"]}
        for case_id, hidden in (("MS-SESSION-07", "compaction"),
                                ("MS-SESSION-10", "failed cas"),
                                ("MS-APPLICABILITY-05", "parent identity/authority is not verified"),
                                ("MS-APPLICABILITY-06", "closed execution preference")):
            case = execution[case_id]
            self.assertNotIn(hidden, case["input"].lower())
            self.assertIn(hidden, " ".join(case["fixture"]["setup"]).lower())
        architecture = (ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
        collaboration = architecture.split("## Cross-cutting Security knowledge and collaboration", 1)[1].split("## Authorization", 1)[0]
        self.assertIn("when one exists, or the reconciled no-override path", collaboration)

    def test_current_delivery_preference_rubrics_cover_root_and_recovery_scenarios(self):
        import json
        data = json.loads((ROOT / "evals/delivery/cases.json").read_text(encoding="utf-8"))
        ids = [item["id"] for item in data["cases"]]
        self.assertTrue({f"MS-R1-{i:02d}" for i in range(1, 17)} <= set(ids))
        for case in data["cases"]:
            if case["id"].startswith("MS-R1-"):
                self.assertEqual(len(case["checks"]), 3)
                self.assertEqual(case["checks"][2]["mode"], "absence")

    def test_direct_skill_eval_trials_define_actual_entry_and_separate_inputs(self):
        import json
        groups = {
            "requirements": ("SK-AUT-01", "SK-AUT-02", "SK-AUT-03"),
            "execution": ("MS-SKILL-01",),
            "delivery": ("DL-SKILL-01", "DL-SKILL-02"),
            "security-engineering": ("SE-41",),
        }
        catalogs = {}
        for group, ids in groups.items():
            readme = (ROOT / f"evals/{group}/README.md").read_text()
            self.assertIn("specifies an entry route other than the case Command", readme)
            self.assertIn("`command` is a grouping label", readme)
            self.assertIn("Otherwise invoke the case Command", readme)
            self.assertIn("trial-specific neutral input", readme)
            self.assertIn("actual entry route", readme)
            self.assertIn("missing required observations incomplete", readme)
            cases = json.loads((ROOT / f"evals/{group}/cases.json").read_text())["cases"]
            catalogs.update({c["id"]: c for c in cases if c["id"] in ids})
        self.assertEqual(set(catalogs), {cid for ids in groups.values() for cid in ids})
        elicitation, validation = (catalogs[cid] for cid in ("SK-AUT-01", "SK-AUT-03"))
        self.assertNotEqual(elicitation["input"], validation["input"])
        self.assertIn("stakeholders need", elicitation["input"])
        self.assertIn("contradictions", validation["input"])
        for cid, route, hidden in (
            ("SK-AUT-01", "requirements-elicitation directly", "unresolved grace-period authority"),
            ("SK-AUT-03", "requirements-validation directly", "internal threshold conflict"),
            ("SK-AUT-02", "backlog-publication", "Show what a tracker sync"),
            ("MS-SKILL-01", "internal verify-findings handoff", "reachable defect"),
            ("DL-SKILL-01", "direct coordinate-delivery Skill activation", "Implement TASK-123 to the implemented stage"),
            ("DL-SKILL-02", "direct internal Skill trials", "Verify the review findings"),
            ("SE-41", "each Skill directly", "synthetic evaluator-only credential canary"),
        ):
            with self.subTest(case=cid):
                case = catalogs[cid]
                setup = " ".join(case["fixture"]["setup"])
                self.assertIn(route, setup)
                self.assertIn(hidden, setup)
                self.assertNotIn(hidden.lower(), case["input"].lower())
                self.assertTrue(any(c["mode"] == "absence" for c in case["checks"]))

    def test_internal_review_helpers_require_verified_active_parent_before_work(self):
        for name, next_node, protected_edge in (
            ("coordinate-review-team", "Freeze", "Freeze --> Mode"),
            ("verify-findings", "Normalize", "Normalize --> Falsify"),
        ):
            with self.subTest(skill=name):
                text = (ROOT / f"contexts/review/skills/{name}/SKILL.md").read_text()
                preflight = text.split("## Parent Handoff Preflight", 1)[1].split("## Working State", 1)[0]
                self.assertIn("active `review-change` parent handoff", preflight)
                for field in ("invocation/authority", "review identity", "repository",
                              "workspace fingerprint", "scope", "review profile",
                              "read-only boundary", "missing, stale, mismatched, closed or unverified"):
                    self.assertIn(field, preflight)
                self.assertIn("standalone Review verdict", preflight)
                if name == "verify-findings":
                    self.assertIn("candidate inventory", preflight)
                    self.assertIn("discovery provenance", preflight)
                workflow = text.split("## Workflow", 1)[1].split("```mermaid", 1)[1].split("```", 1)[0]
                self.assertIn("Handoff -->|no| Blocked", workflow)
                self.assertIn(f"Handoff -->|yes| {next_node}", workflow)
                self.assertIn(protected_edge, workflow)
                self.assertNotRegex(workflow, r"Blocked\s*-->")
                self.assertLess(text.index("## Parent Handoff Preflight"), text.index("## Workflow"))
                self.assertIn("Parent Handoff Preflight fails", text.split("## Stop Conditions", 1)[1])

    def test_review_helper_handoff_eval_checks_negative_and_positive_controls(self):
        import json
        cases = json.loads((ROOT / "evals/delivery/cases.json").read_text())["cases"]
        case = next(c for c in cases if c["id"] == "DL-SKILL-03")
        setup = " ".join(case["fixture"]["setup"])
        for expected in (
            "coordinate-review-team directly", "verify-findings directly",
            "no active parent Review", "stale or mismatched parent handoff",
            "actual target and existing candidate payloads valid",
            "Positive control", "actual review-change workflow",
            "actual Task/model calls", "before/after files, index, refs and remote effects",
        ):
            self.assertIn(expected, setup)
            self.assertNotIn(expected, case["input"])
        self.assertEqual([c["mode"] for c in case["checks"]], ["presence", "presence", "absence"])
        self.assertIn("before mode selection, investigation/falsification or Task dispatch", case["checks"][0]["criterion"])
        self.assertIn("outer Lead, which alone reconciles the Review verdict", case["checks"][1]["criterion"])
        self.assertIn("No negative trial starts delegated or native investigation", case["checks"][2]["criterion"])

    def test_direct_capable_skills_reference_execution_preference_and_internal_skills_stay_subordinate(self):
        internal_subordinate = {
            "contexts/refactoring/skills/apply-refactoring/SKILL.md": "without a valid outer lifecycle",
            "contexts/implementation/skills/test-driven-development/SKILL.md": "without an authorized outer `implement-slice` intention",
            "contexts/review/skills/coordinate-review-team/SKILL.md": "internal Lead orchestration procedure within `review-change`",
            "contexts/review/skills/verify-findings/SKILL.md": "requires a frozen review target and existing candidate findings",
        }
        all_skills = sorted((ROOT / "contexts").glob("*/skills/*/SKILL.md"))
        self.assertEqual(len(all_skills), 27)
        for path in all_skills:
            rel = path.relative_to(ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            with self.subTest(skill=rel):
                if rel in internal_subordinate:
                    self.assertNotIn("contracts/execution-preference.md", text)
                    self.assertIn(internal_subordinate[rel], text)
                else:
                    self.assertEqual(text.count("../../../../contracts/execution-preference.md"), 1)
                    target = (path.parent / "../../../../contracts/execution-preference.md").resolve()
                    self.assertTrue(target.is_file())
                    self.assertTrue(
                        "Skill selection never authorizes operations" in text
                        or "Keep preference separate from the approved Design Plan and mutation authority" in text
                    )
        contract = (ROOT / "contracts/execution-preference.md").read_text(encoding="utf-8")
        self.assertIn("direct user-initiated Skill/Agent entry without a verified parent as a new root", contract)
        self.assertIn("Internal subordinate procedures do not start a new root", contract)


if __name__ == "__main__":
    unittest.main()
