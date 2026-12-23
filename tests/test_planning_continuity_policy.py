"""Structural regressions for planning continuity; not observed host behavior."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REQ = "contexts/requirements/"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def section(path, heading):
    return read(path).split("## " + heading + "\n", 1)[1].split("\n## ", 1)[0]


class PlanningContinuityPolicyTests(unittest.TestCase):
    def test_projection_retains_semantic_and_authorization_authorities(self):
        projection = section("contracts/work-item.md", "Planning continuity")
        for phrase in (
            "consumer-scoped", "Original and Current Change Boundary", "source locations and revisions",
            "item and requirement identities", "association coverage findings", "authorization references",
            "not a new authority", "authorized location", "formal revision is unavailable",
            "does not by itself establish authority or freshness", "not a transferable permission",
            "dependent items stale or unresolved", "dependency basis is established",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, projection)
        architecture = section("ARCHITECTURE.md", "Minimal Living Documentation")
        self.assertIn("a Markdown link does not load", architecture)
        self.assertIn("not a host cache", architecture)

    def test_producers_and_consumers_reconcile_at_decision_points(self):
        planning = read(REQ + "skills/backlog-planning/SKILL.md")
        for phrase in (
            "At InspectSources", "Planning continuity", "Work Items and Knowledge Recovery",
            "at Trace and EvaluateReadiness", "bidirectional reconciliation", "before Ready",
        ):
            self.assertIn(phrase, planning)
        composite = read(REQ + "commands/plan-change.md")
        self.assertIn("intended planning target reached", composite)
        self.assertIn("For resumed planning, route only after reconciling", composite)
        publication = read(REQ + "skills/backlog-publication/SKILL.md")
        for phrase in (
            "At InspectPlan", "Planning continuity", "at RevalidateBatch",
            "PresentPreview --> ApprovalGate", "ApprovalGate --> RevalidateBatch",
            "BatchGate --> ApplyBatch", "ApplyBatch --> VerifyEffects",
        ):
            self.assertIn(phrase, publication)
        for command in ("plan-change", "create-backlog", "backlog-refinement", "publish-backlog"):
            with self.subTest(command=command):
                source = read(REQ + "commands/" + command + ".md")
                self.assertIn("planning projection", source)
                self.assertIn("contracts/work-item.md", source)

    def test_reconciled_current_target_can_finish_without_backlog_work(self):
        composite = read(REQ + "commands/plan-change.md")
        self.assertIn("Entry -->|reconciled planning target already reached| Done", composite)
        self.assertIn("Entry -->|requirements sufficient; backlog work still needed| Plan", composite)
        self.assertIn("reuse the reconciled projection if sufficient", composite)
        self.assertIn("verified existing or newly produced outputs", composite)

    def test_publication_reenters_aggregate_gate_on_boundary_drift(self):
        skill = read(REQ + "skills/backlog-publication/SKILL.md")
        graph = skill.split("stateDiagram-v2", 1)[1].split("```", 1)[0]
        for edge in (
            "BatchGate --> ReconcileBoundary: material boundary changed or confirmation stale",
            "BatchGate --> PreparePreview: semantic batch changed only; boundary confirmation current",
            "BatchGate --> PreviewOnly: required evidence or authority unavailable",
            "ReconcileEffects --> ReconcileBoundary: material boundary changed or confirmation stale",
            "ReconcileEffects --> PreparePreview: new or changed batch only; boundary confirmation current",
        ):
            self.assertIn(edge, graph)
        self.assertNotIn("BatchGate --> PreparePreview: boundary or semantic batch changed", graph)

    def test_direct_reuse_still_evaluates_scope_and_aggregate_closure(self):
        skill = read(REQ + "skills/backlog-planning/SKILL.md")
        graph = skill.split("stateDiagram-v2", 1)[1].split("```", 1)[0]
        self.assertIn("InspectSources --> SourceGate", graph)
        self.assertIn("SourceGate --> EvaluateReadiness: reconciled result sufficient", graph)
        self.assertIn("SourceGate --> ClassifyWork: material planning gap", graph)
        self.assertNotIn("InspectSources --> ClassifyWork", graph)
        self.assertIn("EvaluateReadiness --> Readiness", graph)
        self.assertIn("At EvaluateReadiness apply Planning Closure", skill)
        self.assertIn("across relevant items or batches", skill)
        self.assertIn("do not infer aggregate readiness", skill)


if __name__ == "__main__":
    unittest.main()
