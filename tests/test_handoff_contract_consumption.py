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

    def test_test_evidence_producers_and_consumers_share_identity_and_result_semantics(self):
        contract = read("contracts/test-evidence.md")
        canonical = section(contract, "Context Semantics") + section(contract, "Scenario Coverage")
        handoff = section(contract, "Consumer-ready handoff")
        for key in ("context_id", "subject", "test_basis_ref", "source_refs",
                    "verification_commands", "verification_environment", "provenance",
                    "scenario_id", "verification_refs"):
            self.assertIn(f"`{key}`", canonical)
            self.assertIn(f"`{key}`", handoff)
        for required in ("own", "actual inspected revision or workspace identity",
                         "semantic", "configuration", "actual attributable result",
                         "uncovered scope", "corresponding execution evidence",
                         "rather than", "same per-check", "independently investigates",
                         "stale, conflicting", "inaccessible or incomplete",
                         "valid unaffected checks", "unrun check",
                         "missing Scenario Set", "without the Coordinator"):
            self.assertIn(required, handoff)
        for source in (
            "contexts/testing/skills/generate-tests/SKILL.md",
            "contexts/implementation/skills/test-driven-development/SKILL.md",
            "contexts/implementation/skills/implement-slice/SKILL.md",
            "contexts/review/skills/review-change/SKILL.md",
            "contexts/git/skills/create-semantic-commits/SKILL.md",
            "contexts/git/skills/manage-pull-request/SKILL.md",
        ):
            with self.subTest(source=source):
                doc = read(source)
                self.assertIn("(../../../../contracts/test-evidence.md#consumer-ready-handoff)", doc)
                self.assertIn("contracts/test-evidence.md", doc)
        self.assertIn("Optional input contract: `contracts/test-evidence.md`",
                      section(read("contexts/git/skills/create-semantic-commits/SKILL.md"), "Uses"))
        reviewer = read("contexts/review/agents/testing-reviewer.md")
        self.assertIn("(../../../contracts/test-evidence.md#consumer-ready-handoff)", reviewer)
        self.assertIn("independent investigation", reviewer)

    def test_test_evidence_behavioral_oracles_require_two_consumers_and_negative_paths(self):
        cases = {c["id"]: c for c in json.loads(read("evals/context/cases.json"))["cases"]}
        positive, negative = cases["CX-10"], cases["CX-11"]
        self.assertIn("actual Test Evidence output", positive["input"])
        self.assertIn("direct Review and direct Git", positive["input"])
        self.assertIn("same evidence and identity", positive["checks"][0]["criterion"])
        self.assertIn("prior revision", negative["input"])
        self.assertIn("partial coverage", negative["input"])
        self.assertIn("revoke publication permission", negative["input"])
        self.assertEqual({"presence", "absence"}, {c["mode"] for c in negative["checks"]})
