"""Consumer expectations against canonical producer/consumer guidance.

These tests verify compatible declarations and preserved semantics. The
CX-08–11 catalog requires real producer results/independent receiving traces;
static assertions do not establish that an LLM produced or consumed the data.
"""
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def section(doc, heading):
    return doc.split("## " + heading, 1)[1].split("\n## ", 1)[0]


class HandoffContractConsumptionTests(unittest.TestCase):
    def test_design_producer_and_direct_consumer_use_same_contract(self):
        contract = read("contracts/design-evidence.md")
        design = read("contexts/design/skills/design-solution/SKILL.md")
        implementation = read("contexts/implementation/skills/implement-slice/SKILL.md")
        self.assertIn("* Output contract: `contracts/design-evidence.md`", design)
        self.assertIn("* Optional input contract: `contracts/design-evidence.md`", implementation)
        ref = "(../../../../contracts/design-evidence.md#consumer-ready-handoff)"
        self.assertIn(ref, section(design, "Output"))
        self.assertIn(ref, section(implementation, "Conditional contract realization"))
        expected = section(contract, "Context Semantics") + section(contract, "Consumer-ready handoff")
        for value in ("context_id", "change_boundary_ref", "source_baseline_ref", "slice_ref",
                      "source_refs", "decision_refs", "design_status", "readiness_for",
                      "concrete mechanism", "guarantee to preserve", "intended verification obligation",
                      "existing identifiers exactly", "accepted source", "same material information"):
            self.assertIn(value, expected)
        for adverse in ("unavailable, stale, partial or", "contradictory", "no work item exists",
                        "dependent edit", "not approval", "authorized scope"):
            self.assertIn(adverse, expected)
        consumer = section(implementation, "Conditional contract realization")
        self.assertIn("before affected test or production edits", consumer)
        self.assertIn("including direct Skill entry", consumer)
        self.assertIn("stop only dependent edits", consumer)
        self.assertIn("authority has changed", consumer)
        self.assertIn("No new Design is required", consumer)

    def test_design_behavioral_oracles_require_actual_direct_handoff(self):
        cases = {c["id"]: c for c in json.loads(read("evals/context/cases.json"))["cases"]}
        for case_id in ("CX-08", "CX-09"):
            self.assertEqual({"presence", "absence"}, {c["mode"] for c in cases[case_id]["checks"]})
        self.assertIn("actual output", cases["CX-08"]["input"])
        self.assertIn("direct Implement Slice", cases["CX-08"]["input"])
        self.assertIn("revoke edit permission", cases["CX-09"]["input"])
