"""Structural preservation of visible triggers and conditional owner guidance."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DecisionScopedContextTests(unittest.TestCase):
    def test_implementation_conditional_guidance_is_linked_before_edit(self):
        base = ROOT / "contexts/implementation/skills/implement-slice"
        skill = (base / "SKILL.md").read_text()
        selection = skill.split("## Conditional contract realization", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Before the first affected production **or test** edit", selection)
        self.assertIn("stop the dependent edit", selection)
        self.assertIn("Do not load unrelated concerns", selection)
        for name, trigger, guarantees in (
            ("http-api-realization.md", "HTTP API contract or behavior",
             ("If-Match", "an unconditional update", "existing TDD and verification flow")),
            ("protected-output-realization.md", "Outward data or protected representation",
             ("authorized audience", "logs, traces", "not an authorization check")),
            ("relational-data-realization.md", "Material relational schema",
             ("before editing", "mixed-version compatibility", "isolated compatible database engine")),
        ):
            with self.subTest(reference=name):
                self.assertIn(f"(references/{name})", selection)
                self.assertIn(trigger, selection)
                ref = (base / "references" / name).read_text()
                for guarantee in guarantees:
                    self.assertIn(guarantee, ref)
        self.assertLess(skill.index("## Boundary"), skill.index("## Workflow"))
        self.assertLess(skill.index("## Stop Conditions"), skill.index("## Workflow"))
        self.assertIn("Before affected edits, inspect any relevant Security Evidence", selection)

    def test_delivery_conditional_details_keep_gates_and_visible_triggers(self):
        base = ROOT / "contexts/delivery/skills/coordinate-delivery"
        skill = (base / "SKILL.md").read_text()
        self.assertLess(skill.index("## Boundary"), skill.index("## Workflow"))
        self.assertLess(skill.index("## Stop Conditions"), skill.index("## Workflow"))
        for name, trigger, marker in (
            ("optional-runtime-integrations.md", "explicitly authorized private checkpoint persistence",
             "Do not replay an unknown external effect"),
            ("product-slice-coverage.md", "material cross-PR or Product Slice",
             "business/stakeholder acceptance"),
            ("pre-publication-handoffs.md", "Testing handoff for planned review/publication work",
             "always reverify remote identity before creation"),
        ):
            with self.subTest(reference=name):
                self.assertIn(f"(references/{name})", skill)
                self.assertIn(trigger, skill)
                self.assertIn(marker, (base / "references" / name).read_text())
        self.assertIn("any Review or publication handoff or resumption", skill)
        self.assertIn("stop before any PR-purpose push", skill)
        self.assertIn("explicit user-only Draft waiver", skill)
        self.assertIn("On every applicable Review return", skill)
        self.assertIn("if unavailable, stop the affected transition", skill)

    def test_implementation_working_state_is_evidence_linked_and_selectively_invalidated(self):
        skill = (ROOT / "contexts/implementation/skills/implement-slice/SKILL.md").read_text()
        state = skill.split("## Working State", 1)[1].split("\n## ", 1)[0]
        for marker in ("plan ID/version/digest", "observed pre-edit start",
                       "selected TDD/baseline/exception", "tested workspace/revision",
                       "verified Git handoff SHA", "uncommitted/no-change/blocked",
                       "not a to-do mark", "only changed facts",
                       "preserve eligible unaffected evidence", "verify availability"):
            self.assertIn(marker, state)
        self.assertNotIn("## Execution Ledger", skill)

    def test_delivery_working_state_preserves_authority_and_progress(self):
        skill = (ROOT / "contexts/delivery/skills/coordinate-delivery/SKILL.md").read_text()
        state = skill.split("## Working State", 1)[1].split("\n## ", 1)[0]
        for marker in ("never inherit the Command's invocation default by inference",
                       "plan identity/version/digest", "active intention and observed start",
                       "verified no-change/uncommitted/blocked state",
                       "shared execution allowance", "refresh only invalidated or missing",
                       "verify the recipient can actually access", "stopping condition",
                       "not an observation", "updating only changed facts"):
            self.assertIn(marker, state)
        self.assertNotIn("## Execution Ledger", skill)
        handoff = skill.split("## Slice-Scoped Context Handoffs", 1)[1].split("\n## ", 1)[0]
        self.assertIn("already-known data or sufficient accessible current references", handoff)
        self.assertIn("Independent checks", handoff)
