"""Delivery structural tests with explicit safety/completeness invariant baseline.

These assertions cannot prove behavior of a real agent host: see evals/delivery.
They intentionally avoid coupling policy regression to Mermaid node names.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = "contexts/delivery/skills/coordinate-delivery/SKILL.md"
RULE = "contexts/delivery/rules/delivery.md"
AGENT = "contexts/delivery/agents/delivery-coordinator.md"
COMMAND = "contexts/delivery/commands/implement.md"
TRANSITIONS = "contexts/delivery/skills/coordinate-delivery/references/transition-contract.md"
PREPUBLICATION = "contexts/delivery/skills/coordinate-delivery/references/pre-publication-handoffs.md"
PRODUCT_COVERAGE = "contexts/delivery/skills/coordinate-delivery/references/product-slice-coverage.md"

# Invariant -> canonical source -> required evidence/stop semantics.
TRANSITION_BASELINE = {
    "authorization": (RULE, ("operation-specific authorization", "Default to read-only assessment", "A stage transition must not broaden permissions")),
    "freshness": (RULE, ("source baseline", "Invalidate only affected", "material handoff")),
    "pre-plan": (RULE, ("before the first implementation mutation", "read-only", "PR Boundary")),
    "commit": (RULE, ("create-semantic-commits/SKILL.md", "verified commit SHA or blocker")),
    "review": (RULE, ("single Code Review verdict", "review_profile=advisory", "PASS")),
    "draft": (RULE, ("remote Draft PR", "same mandatory pre-publication tests/lint and Code Review", "explicit user-only Draft waiver", "local `draft` preparation")),
    "publication": (RULE, ("terminal", "pr-created", "Do not monitor", "association handoff")),
    "slice-completeness": (RULE, ("candidate revision", "cross-PR", "Product Slice still incomplete")),
    "recovery": (RULE, ("Checkpoints cannot undo", "no material progress")),
    "outcome": (RULE, ("business problem", "outcome")),
}

def doc(path):
    return (ROOT / path).read_text(encoding="utf-8")

class DeliveryContextTests(unittest.TestCase):
    def test_transition_baseline_remains_in_canonical_rules(self):
        for obligation, (path, anchors) in TRANSITION_BASELINE.items():
            content = doc(path).lower()
            for anchor in anchors:
                with self.subTest(obligation=obligation, anchor=anchor):
                    self.assertIn(anchor.lower(), content)

    def test_five_responsibilities_and_compact_graph(self):
        skill, agent = doc(SKILL), doc(AGENT)
        graph = re.search(r"(?s)"+chr(96)*3+"mermaid\\n(.*?)"+chr(96)*3, skill)
        self.assertIsNotNone(graph)
        diagram = graph.group(1)
        self.assertLessEqual(len(diagram.splitlines()), 18)
        for step in ("1. Inspect", "2. Select", "3. Pass", "4. Verify", "5. Supported"):
            self.assertIn(step, diagram)
        for edge in ("Reached -->|Yes| Done", "Specialist --> Reconcile",
                     "Decide -->|Verified progress; more work| Inspect",
                     "Decide -->|Actionable new evidence or changed safe strategy| Inspect",
                     "Decide -->|Unsafe, unverified, no progress or bounds reached| Block"):
            self.assertIn(edge, diagram)
        for label in ("**Inspect:**", "**Select:**", "**Handoff:**", "**Reconcile:**", "**Decide:**"):
            self.assertIn(label, agent)

    def test_owner_routing_is_composed_not_duplicated(self):
        skill, agent = doc(SKILL), doc(AGENT)
        for owner in ("Requirements", "Design", "Implementation", "Testing", "Review", "Git"):
            self.assertIn(owner, skill)
            self.assertIn(owner, agent)
        for stage in ("planned", "designed", "implemented", "reviewed", "pr-prepared", "pr-created"):
            self.assertIn(stage, doc(COMMAND))
            self.assertIn(stage, skill)
        self.assertRegex(skill, r"Review (?:retains|owns) the (?:sole|single) technical verdict")
        self.assertIn("not a substitute Review verdict", agent)

    def test_no_implicit_authorization(self):
        command, rule = doc(COMMAND).lower(), doc(RULE).lower()
        for token in ("read-only", "target_stage", "authorization"):
            self.assertIn(token, command)
        self.assertIn("a target stage alone does not authorize code mutation", command)
        self.assertIn("never implies push", command)
        self.assertIn("once implementation mutation is authorized", command)
        self.assertIn("operation-specific authorization", rule)

    def test_intent_resolution_and_entry_point_invariance(self):
        command, skill = doc(COMMAND), doc(SKILL)
        self.assertIn("unambiguous natural-language intent", command)
        self.assertIn("implement → `implemented`", command)
        self.assertIn("focused clarification", command)
        self.assertIn("Communicate the resolved target", command)
        self.assertIn("reconcile the relevant available prior handoff", skill)
        self.assertIn("Entry-Point Invariance and Cross-Invocation Continuity", doc(RULE))
        git = doc("contexts/git/skills/manage-pull-request/SKILL.md")
        self.assertIn("Known blockers", git)
        self.assertIn("Missing history does not mandate a Delivery replay", git)

    def test_explicit_implement_default_does_not_expand_authority(self):
        command, skill = doc(COMMAND), doc(SKILL)
        for marker in ("default to `target_stage=implemented`", "/implement TASK-123",
                       "explicit read-only assessment request remains read-only",
                       "task ID alone without an explicit invocation",
                       "still-applicable explicitly retained prior target for a genuine resumption",
                       "The default selects a stage, not blanket mutation authority",
                       "approved durable `contracts/design-plan.md` before source/test/documentation/configuration edits"):
            self.assertIn(marker.lower(), command.lower())
        self.assertIn("including its explicit invocation default", skill)
        self.assertIn("without resolved delivery intent", skill)
        self.assertIn("never implies push", command)

    def test_implement_end_to_end_discovery(self):
        command = doc(COMMAND).lower()
        self.assertIn("requirements and backlog through design", command)
        self.assertIn("code review, and pull requests", command)
        self.assertIn("target_stage=pr-created", command)
        self.assertIn("separate authorization", command)

    def test_requirements_composition_routes_to_owner_not_host_command(self):
        skill = doc(SKILL)
        self.assertIn("applicable canonical Requirements Skills", skill)
        self.assertIn("not an internal dependency or an assumed host alias", skill)
        self.assertNotIn("/requirements/plan", skill)

    def test_preimplementation_plan_and_verified_commits_survive(self):
        skill = doc(SKILL)
        self.assertIn("Before any implementation mutation of a composite initiative", skill)
        self.assertIn("PR Boundary", skill)
        self.assertIn("actual verified commit SHA or explicit blocked/uncommitted state", skill)
        self.assertIn("create-semantic-commits/SKILL.md", doc(RULE))

    def test_review_publication_and_draft_gates_survive(self):
        skill = doc(SKILL) + doc(PREPUBLICATION)
        for marker in ("collect missing authorized checks", "including applicable build",
                       "contexts/git/rules/git.md", "affected scope for every round, including Round 1 and publication",
                       "full-pipeline fallback only after a closed invalidation trigger", "review-change/SKILL.md",
                       "contracts/review-evidence.md", "exact final head/base and requested-change inventory",
                       "stop before any PR-purpose push", "before remote PR creation (including Draft)",
                       "pr-prepared", "pr-created", "stop after verification"):
            self.assertIn(marker, skill)
        self.assertIn("review_profile=advisory", doc(RULE))
        for transition in ("T06", "T08"):
            row = next(line for line in doc(TRANSITIONS).splitlines()
                       if line.startswith(f"| {transition} |"))
            self.assertIn("push", row)
            self.assertIn("PR creation", row)

    def test_advisory_review_does_not_claim_attested_independence(self):
        skill, rule = doc(SKILL), doc(RULE)
        advisory = next(line for line in rule.splitlines()
                        if "An `advisory` review may run in the author session" in line)
        for marker in ("must execute", "review-change/SKILL.md", "contracts/review-evidence.md",
                       "not coverage or source investigation", "actually separate reviewer session"):
            self.assertIn(marker, advisory)
        self.assertNotIn("An `advisory` review may be self-performed", rule)
        self.assertIn("externally attested `gate`", rule)
        self.assertNotIn("independent Code Review", skill + rule)
        self.assertNotIn("independent Review", skill + rule)

    def test_remote_branch_and_existing_pr_guards_survive(self):
        skill = doc(PREPUBLICATION)
        self.assertIn("(references/pre-publication-handoffs.md)", doc(SKILL))
        for marker in ("source branch exists on the correct remote",
                       "If unpublished, Git may perform only",
                       "always reverify remote identity before creation",
                       "existing published PR", "resume the existing PR",
                       "Never implicitly convert an existing Draft to ready"):
            self.assertIn(marker, skill)

    def test_creation_is_terminal_for_new_and_existing_prs(self):
        for source in (COMMAND, RULE, SKILL, TRANSITIONS, PREPUBLICATION, PRODUCT_COVERAGE):
            with self.subTest(source=source):
                self.assertNotRegex(doc(source), r"`integrated`|target_stage=integrated|integrated stage")
        rows = [line.split("|") for line in doc(TRANSITIONS).splitlines()
                if line.startswith(("| T08 |", "| T09 |"))]
        self.assertEqual(2, len(rows))
        for row in rows:
            self.assertIn("head/base", row[4])
            self.assertIn("stop", row[5].lower())
            self.assertIn("pr-created", row[5])
            self.assertNotRegex(row[5], r"merge|approve|post-PR")
        self.assertIn("unsupported target", doc(COMMAND))
        self.assertIn("no polling", doc(PREPUBLICATION))
        self.assertIn("unknown", rows[0][6])
        for marker in ("Product Slice technical verification", "business/stakeholder acceptance",
                       "outcome observation"):
            self.assertIn(marker, doc(PRODUCT_COVERAGE))

    def test_selective_context_and_recovery_remain_explicit(self):
        skill, agent = doc(SKILL).lower(), doc(AGENT).lower()
        for marker in ("context_id", "change_boundary_ref", "scenario_refs",
                       "source_baseline_ref", "on demand",
                       "referenced, actually retrieved, and verified",
                       "block only the dependent decision"):
            self.assertIn(marker, skill)
        self.assertIn("critical guarantees", agent)
        self.assertIn("checkpoint persisted", agent)
        self.assertIn("does **not** define a new context-packet contract", skill)

    def test_optional_delegation_preserves_mandatory_review_and_scope(self):
        policy = doc(RULE)
        self.assertIn("optional delegation", policy)
        self.assertIn("mandatory Review", policy)
        for phrase in ("completion criteria", "authoritative sources", "restrictions",
                       "new evidence", "remaining gap"):
            self.assertIn(phrase, doc(SKILL).split("## Slice-Scoped Context Handoffs")[1])
        for owner in (AGENT, "contexts/git/agents/git-engineer.md"):
            report = doc(owner).split("## Reporting", 1)[1].split("\n## ", 1)[0]
            for phrase in ("requested", "observed", "unavailable", "decision"):
                self.assertIn(phrase, report)

    def test_transition_contract_has_complete_conditional_outcomes(self):
        transition_doc = doc(TRANSITIONS)
        self.assertIn("(references/transition-contract.md)", doc(SKILL))
        section = re.search(r"(?ms)^## Transition Contract\n(.*?)(?=^## |\Z)", transition_doc)
        self.assertIsNotNone(section)
        lines = [line for line in section.group(1).splitlines()
                 if line.startswith("| T") and line.count("|") == 7]
        rows = {}
        for line in lines:
            fields = [field.strip() for field in line.strip().strip("|").split("|")]
            self.assertEqual(6, len(fields), line)
            identifier, condition, owner, evidence, success, failure = fields
            self.assertNotIn(identifier, rows, "duplicate transition id")
            self.assertTrue(all((condition, owner, evidence, success, failure)))
            self.assertGreaterEqual(len(evidence.split()), 6)
            self.assertGreaterEqual(len(failure.split()), 6)
            rows[identifier] = {
                "condition": condition, "owner": owner,
                "evidence": evidence, "success": success, "failure": failure,
            }
        self.assertEqual({f"T{i:02d}" for i in range(1, 13)} | {"T04A"}, set(rows))
        self.assertIn("do not run every row as a mandatory sequence", section.group(1).lower())
        self.assertIn("not a second implementation", section.group(1))

    def test_transitions_retain_review_publication_and_recovery_boundaries(self):
        section = re.search(r"(?ms)^## Transition Contract\n(.*?)(?=^## |\Z)", doc(TRANSITIONS)).group(1)
        rows = {
            parts[0]: parts[1:]
            for line in section.splitlines() if line.startswith("| T")
            for parts in [[x.strip() for x in line.strip().strip("|").split("|")]]
        }
        # A row's columns are: condition, owner, evidence, success, failure.
        for ident, fields in {
            "T04": ("before first code mutation", "Git", "PR Boundary", "Delivery", "Block"),
            "T03": ("material technical design", "Design", "evaluation", "designed", "unresolved"),
            "T04A": ("before any implementation", "Delivery-owned", "verified explicit approval", "authorized implementation", "Stop before edit"),
            "T05": ("authorized bounded intention", "Implementation", "commit SHA", "implemented", "failed/unverified"),
            "T06": ("reviewed stage", "Code Review", "tests/lint", "reviewed", "self-review"),
            "T07": ("pr-prepared", "Git", "T06", "pr-prepared", "Draft"),
            "T08": ("after T07", "Git", "create authorization", "pr-created", "non-force"),
            "T09": ("already exists", "Git", "head/base", "existing PR", "Draft"),
            "T10": ("Whole Product Slice", "Delivery", "cross-PR", "business acceptance", "incomplete"),
            "T11": ("uncertain side effect", "specialist", "external effect", "reconciliation", "unsafe replay"),
        }.items():
            for column, expected in enumerate(fields):
                with self.subTest(transition=ident, column=column):
                    self.assertIn(expected.lower(), rows[ident][column].lower())

    def test_context_is_registered(self):
        self.assertIn("| Delivery | "+chr(96)+"rules/delivery.md"+chr(96)+" | Rule |", doc("docs/artifact-inventory.md"))
        self.assertIn('"Delivery"', doc("scripts/engcraft_lint.py"))

    def test_direct_skill_entry_does_not_inherit_command_default_or_authority(self):
        self.assertIn("never inheriting a Command-only invocation default by inference", doc(RULE))
        self.assertIn("without inferring Command-only defaults", doc(AGENT))
        self.assertIn("never inherit the Command's invocation default by inference", doc(SKILL))
        expectations = {
            "contexts/requirements/skills/backlog-planning/SKILL.md": "On direct entry without an externally selected mode",
            "contexts/requirements/skills/backlog-publication/SKILL.md": "Direct or implicit Skill selection never approves",
            "contexts/git/skills/manage-pull-request/SKILL.md": "Direct or implicit Skill selection never authorizes `create`",
            "contexts/git/skills/create-semantic-commits/SKILL.md": "direct or implicit Skill selection alone grants neither staging nor commit permission",
            "contexts/git/skills/manage-branch-work/SKILL.md": "limit execution to read-only state and policy diagnosis",
            "contexts/testing/skills/generate-tests/SKILL.md": "verify explicit test-edit authorization before `PlanGate`",
            "contexts/implementation/skills/implement-slice/SKILL.md": "do not infer it from explicit or implicit Skill activation",
            "contexts/review/skills/review-change/SKILL.md": "On direct entry without an explicit profile, default to `review_profile=advisory`",
        }
        for rel, marker in expectations.items():
            with self.subTest(skill=rel):
                self.assertIn(marker, doc(rel))

if __name__ == "__main__":
    unittest.main()
