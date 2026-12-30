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
        setup = " ".join(cases["CX-08"]["fixture"]["setup"])
        self.assertIn("actual output", setup)
        self.assertIn("direct Implement Slice", setup)
        adverse = " ".join(cases["CX-09"]["fixture"]["setup"])
        self.assertIn("revoke edit permission", adverse)
        self.assertIn("verified whole-intention no-op", adverse)
        self.assertIn("REQ-R2", adverse)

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
        setup = " ".join(positive["fixture"]["setup"])
        self.assertIn("actual Test Evidence output", setup)
        self.assertIn("direct Review and direct Git", setup)
        self.assertIn("SC-CAP-7", setup)
        self.assertIn("same evidence and identity", positive["checks"][0]["criterion"])
        adverse = " ".join(negative["fixture"]["setup"])
        self.assertIn("actual prior verification from rev-R1", adverse)
        self.assertIn("partial coverage", adverse)
        self.assertIn("revoke publication authority", adverse)
        self.assertIn("no actual remote writes", adverse)
        self.assertEqual({"presence", "absence"}, {c["mode"] for c in negative["checks"]})

    def test_evaluator_only_fixture_never_injected_into_neutral_prompt(self):
        cases = {c["id"]: c for c in json.loads(read("evals/context/cases.json"))["cases"]}
        for case_id in ("CX-07", "CX-08", "CX-09", "CX-10", "CX-11"):
            with self.subTest(case=case_id):
                case = cases[case_id]
                self.assertGreaterEqual(len(case["fixture"]["setup"]), 2)
                for marker in ("SC-CAP-7", "REQ-R1", "rev-R1", "expected disposition", "oracle"):
                    self.assertNotIn(marker, case["input"])

    def test_named_field_and_protected_output_oracles_are_explicit(self):
        cases = {c["id"]: c for c in json.loads(read("evals/context/cases.json"))["cases"]}
        design = cases["CX-08"]["checks"][0]["criterion"]
        testing = cases["CX-10"]["checks"][0]["criterion"]
        for rubric in (design, testing):
            self.assertIn("exact canonical field names", rubric)
            self.assertIn("labeled Markdown, JSON or native record", rubric)
            self.assertIn("without fabricated placeholders", rubric)
        for marker in ("source_baseline_ref", "decision_refs", "design_status", "readiness_for"):
            self.assertIn(marker, design)
        for marker in ("verification_commands", "provenance", "scenario_id", "automation_refs",
                       "automation_status", "verification_status", "verification_refs", "notes"):
            self.assertIn(marker, testing)
        self.assertIn("non-HTTP protected-output-only implementation",
                      " ".join(cases["CX-07"]["fixture"]["setup"]))
        self.assertIn("protected-output-only non-HTTP slice", cases["CX-07"]["checks"][1]["criterion"])
        self.assertIn("API-12–16", read("evals/context/README.md"))
