"""Structural regressions for operational work; not observed host behavior."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class OperationalWorkLifecycleTests(unittest.TestCase):
    def test_decomposition_and_closure_have_one_planning_owner(self):
        rule = read("contexts/requirements/rules/backlog.md")
        section = rule.split("## Operational work and lifecycle closure", 1)[1].split("## Prioritization", 1)[0]
        for phrase in ("distinct planned subtask", "whether manual or automated", "Reuse and link an equivalent existing item", "including temporary code-only", "separate linked lifecycle closure item", "visible linked follow-up", "contingency rollback", "Planning does not create external cards"):
            self.assertIn(phrase, section)
        skill = read("contexts/requirements/skills/backlog-planning/SKILL.md")
        self.assertIn("During ShapeSlices and scoped refinement of late discoveries", skill)
        self.assertIn("before sibling coherence, dependency analysis and prioritization", skill)
        self.assertIn("AnalyzeDependencies --> PrioritizeAndOrder", skill)
        self.assertIn("PrioritizeAndOrder --> EvaluateReadiness", skill)

    def test_contract_distinguishes_intent_from_actual_state(self):
        contract = read("contracts/work-item.md")
        for phrase in ("planned versus observed effects", "separate lifecycle closure work-item reference", "verifiable exit condition", "secret values", "lifecycle association alone does not establish a hard completion dependency"):
            self.assertIn(phrase, contract)
        self.assertIn("Neither item publication nor batch approval authorizes", read("contracts/backlog-publication.md"))

    def test_shared_execution_conditions_apply_to_direct_entry(self):
        plan = read("contracts/design-plan.md")
        for phrase in ("including direct entry and late discovery", "before affected edits", "Before activating a temporary intervention", "stop the dependent activation until reconciled", "an ephemeral plan or chat reminder does not", "cannot establish activation readiness", "leaves the intervention inactive", "no artificial code change, commit or PR is required"):
            self.assertIn(phrase, plan)
        self.assertIn("foreseeably activates the intervention", plan)
        self.assertIn("operational execution conditions before the triggering action", read("contexts/git/rules/pull-request.md"))
        self.assertIn("direct implementation as well as coordinated delivery", read("contexts/implementation/rules/implementation.md"))
        self.assertIn("standalone Design assessment", read("contexts/design/rules/design.md"))
        self.assertIn("not a backlog publication record", read("contracts/design-evidence.md"))

    def test_publication_preserves_separate_approval_and_effects(self):
        policy = read("contexts/requirements/rules/publication.md")
        self.assertIn("Verify both items and links", policy)
        self.assertIn("unknown or partial effects before retrying", policy)
        self.assertIn("grants no authority to perform its operation", policy)
        skill = read("contexts/requirements/skills/backlog-publication/SKILL.md")
        self.assertIn("PresentPreview --> ApprovalGate", skill)
        self.assertIn("ApprovalGate --> RevalidateBatch", skill)
        self.assertIn("BatchGate --> ApplyBatch: approved batch, aggregate boundary and required evidence current; PR identity and milestone verified when required; unchanged eligible operations only", skill)
        self.assertIn("do not execute the underlying operation", skill)

    def test_completion_reconciles_pending_lifecycle_work(self):
        rule = read("contexts/delivery/rules/delivery.md")
        self.assertIn("A future closure does not itself block an initial delivery", rule)
        self.assertIn("do not claim closure or full delivery while required conditions remain unverified", rule)
        self.assertIn("applicable observed operational conditions under the Design Plan Contract", read("contexts/delivery/skills/coordinate-delivery/references/transition-contract.md"))

    def test_new_behavioral_catalog_entries_are_rubrics_not_results(self):
        for catalog, prefix, count in (("requirements/cases.json", "OP-REQ-", 5), ("design/solution-cases.json", "OP-DES-", 1), ("delivery/cases.json", "OP-DEL-", 6)):
            records = json.loads(read(f"evals/{catalog}"))["cases"]
            ids = [case["id"] for case in records]
            self.assertEqual(len(ids), len(set(ids)))
            for number in range(1, count + 1):
                case = next(c for c in records if c["id"] == f"{prefix}{number:02d}")
                self.assertEqual({"presence", "absence"}, {check["mode"] for check in case["checks"]})
                self.assertNotIn("result", case)


if __name__ == "__main__":
    unittest.main()
