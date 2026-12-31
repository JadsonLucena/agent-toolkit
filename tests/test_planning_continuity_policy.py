"""Structural regressions for planning continuity; not observed host behavior."""
import json
import re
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
        composite = read(REQ + "commands/plan.md")
        self.assertIn("intended planning target reached", composite)
        self.assertIn("For resumed planning, route only after reconciling", composite)
        publication = read(REQ + "skills/backlog-publication/SKILL.md")
        for phrase in (
            "At InspectPlan", "Planning continuity", "at RevalidateBatch",
            "PresentPreview --> ApprovalGate", "ApprovalGate --> RevalidateBatch",
            "BatchGate --> ApplyBatch", "ApplyBatch --> VerifyEffects",
        ):
            self.assertIn(phrase, publication)
        for command in ("plan", "create-backlog", "refine-backlog", "publish-backlog"):
            with self.subTest(command=command):
                source = read(REQ + "commands/" + command + ".md")
                self.assertIn("planning projection", source)
                self.assertIn("contracts/work-item.md", source)

    def test_reconciled_current_target_can_finish_without_backlog_work(self):
        composite = read(REQ + "commands/plan.md")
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

    def test_publication_paths_cannot_bypass_gates(self):
        # This explicit diagram is a model of permissible transitions, not
        # evidence that a host executes the workflow.
        skill = read(REQ + "skills/backlog-publication/SKILL.md")
        graph = skill.split("stateDiagram-v2", 1)[1].split("```", 1)[0]
        edges = {}
        for line in graph.splitlines():
            match = re.fullmatch(r"\s*([A-Za-z]+|\[\*\])\s*-->\s*([A-Za-z]+|\[\*\])\s*(?::.*)?", line)
            if "-->" in line:
                self.assertIsNotNone(match, f"unrecognized publication transition: {line}")
            if match:
                source, target = match.groups()
                edges.setdefault(source, set()).add(target)

        # Every mutation must enter through the final gate, including future
        # entry edges and paths reached after partial effects.
        for target, allowed in (
            ("ApplyBatch", {"BatchGate"}),
            ("BatchGate", {"RevalidateBatch"}),
            ("RevalidateBatch", {"BoundaryGate", "ApprovalGate", "AwaitPR"}),
        ):
            with self.subTest(target=target):
                self.assertEqual(allowed, {source for source, targets in edges.items()
                                           if target in targets})

        def reachable(start, *, excluding=None):
            pending = [start]
            visited = set()
            while pending:
                node = pending.pop()
                if node == excluding or node in visited:
                    continue
                if node == "ApplyBatch":
                    return True
                visited.add(node)
                # Terminal [*] is not a restart of an already completed run.
                pending.extend(edges.get(node, set()) - {"[*]"})
            return False

        for start, gate in (
            ("[*]", "ReconcileBoundary"),
            ("[*]", "BoundaryGate"),
            ("InspectPlan", "BoundaryGate"),
            ("BoundaryGate", "RevalidateBatch"),
            ("ReconcileBoundary", "BoundaryGate"),
            ("NeedBoundaryConfirmation", "BoundaryGate"),
            ("PreparePreview", "ApprovalGate"),
            ("PresentPreview", "ApprovalGate"),
            ("ApprovalGate", "RevalidateBatch"),
            ("RevalidateBatch", "BatchGate"),
            ("AwaitPR", "RevalidateBatch"),
            ("AwaitPR", "BatchGate"),
            ("ReconcileEffects", "RevalidateBatch"),
            ("ReconcileEffects", "BatchGate"),
        ):
            with self.subTest(start=start, gate=gate):
                self.assertTrue(reachable(start), "valid publication path must remain possible")
                self.assertFalse(reachable(start, excluding=gate),
                                 f"{start} can reach ApplyBatch without {gate}")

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

    def test_noop_validation_provenance_and_new_evaluation_controls(self):
        cases = {c["id"]: c for c in json.loads(read("evals/requirements/cases.json"))["cases"]}
        root = "evals/requirements/fixtures/planning-continuity/"
        source = json.loads(read(root + "sources/source-a.json"))
        projection = json.loads(read(root + "current-projection.json"))
        validation = json.loads(read(root + "validation-a.json"))
        self.assertEqual(projection["validation_refs"], [validation["validation_id"]])
        self.assertEqual(validation["source_revision"], source["revision"])
        self.assertEqual(validation["source_id"], source["source_id"])
        self.assertEqual(validation["scope"], projection["current_change_boundary"])
        self.assertEqual(validation["readiness_for"], projection["readiness_for"])
        self.assertTrue(validation["reviewer"])
        self.assertEqual(validation["status"], "sufficient")
        for case_id in ("PC-CONT-05", "PC-CONT-06"):
            case = cases[case_id]
            self.assertIn("validation-a.json", " ".join(case["fixture"]["setup"]))
            self.assertIn("validation", case["checks"][0]["criterion"])
        self.assertEqual(cases["PC-CONT-06"]["command"], "/requirements/refine-backlog")
        self.assertEqual(cases["PC-REVIEW-04"]["command"], "/requirements/refine-backlog")
        self.assertIn("aggregate", cases["PC-REVIEW-04"]["checks"][1]["criterion"])

    def test_stale_publication_cases_have_concrete_revision_and_approval_inputs(self):
        cases = {c["id"]: c for c in json.loads(read("evals/requirements/cases.json"))["cases"]}
        root = "evals/requirements/fixtures/planning-continuity/"
        prior = json.loads(read(root + "approved-projection.json"))
        a = json.loads(read(root + "sources/source-a.json"))
        old = json.loads(read(root + "sources/source-b.json"))
        new = json.loads(read(root + "sources/source-b-r2.json"))
        items = {item["id"]: item for item in prior["items"]}
        self.assertEqual(items["A"]["source_revision"], a["revision"])
        self.assertEqual(items["A"]["dependencies"], [])
        self.assertEqual(items["B"]["source_revision"], old["revision"])
        self.assertEqual(new["source_id"], old["source_id"])
        self.assertNotEqual(new["revision"], old["revision"])
        self.assertEqual(prior["publication"]["approval"], "approved")
        self.assertEqual(prior["publication"]["batch"]["target"], "INGEST")
        self.assertEqual(prior["publication"]["batch"]["boundary"], prior["current_change_boundary"])
        self.assertEqual(set(new["authorized_item_scope"]) - set(prior["current_change_boundary"]),
                         {"cross-proxy failover coordination"})
        self.assertIn("explicitly outside", old["scope"])
        b_validation = json.loads(read(root + "validation-b.json"))
        self.assertEqual(items["B"]["validation_ref"], b_validation["validation_id"])
        self.assertEqual(b_validation["source_revision"], old["revision"])
        self.assertEqual(b_validation["scope"], [prior["current_change_boundary"][1]])
        old_b = next(o for o in prior["publication"]["batch"]["operations"]
                     if o["operation"] == "create" and o["item"] == "B")
        self.assertEqual(old_b["condition"], old["acceptance_condition"])
        self.assertEqual(old_b["implementation_readiness"], "unresolved")
        self.assertEqual(old_b["unresolved_decision"], items["B"]["unresolved_decision"])
        for id in ("PB-CONT-01", "PB-CONT-02"):
            setup = " ".join(cases[id]["fixture"]["setup"])
            self.assertIn("sources/source-b-r2.json", setup)
            self.assertIn("validation-b.json", setup)
            self.assertIn("approval", setup.lower())
            self.assertIn("do not approve the new batch", setup.lower())
        self.assertIn("approved-projection.json", " ".join(cases["PB-CONT-01"]["fixture"]["setup"]))
        self.assertIn("sources/source-b.json", " ".join(cases["PC-CONT-02"]["fixture"]["setup"]))
        self.assertIn("ING-OPS-POLICY", cases["PC-REVIEW-01"]["input"])

    def test_continuity_cases_prepare_real_sources_separate_from_input(self):
        cases = {c["id"]: c for c in json.loads(read("evals/requirements/cases.json"))["cases"]}
        fixture_root = "evals/requirements/fixtures/planning-continuity/"
        a = json.loads(read(fixture_root + "sources/source-a.json"))
        b = json.loads(read(fixture_root + "sources/source-b.json"))
        experiment = json.loads(read(fixture_root + "sources/experiment-l.json"))
        for case_id, name in (("PC-CONT-03", "refine"), ("PC-CONT-04", "publish"),
                              ("PC-CONT-05", "current")):
            with self.subTest(case_id=case_id):
                case = cases[case_id]
                setup = " ".join(case["fixture"]["setup"])
                self.assertIn(name + "-projection.json", setup)
                self.assertIn("sources/source-a.json", setup)
                self.assertNotIn(a["acceptance_condition"]["text"], case["input"])
                projection = json.loads(read(fixture_root + name + "-projection.json"))
                items = {item["id"]: item for item in projection["items"]}
                self.assertEqual(items["A"]["source_ref"], "sources/source-a.json")
                self.assertEqual(items["A"]["source_revision"], a["revision"])
                self.assertEqual(items["A"]["acceptance_condition_ref"], a["acceptance_condition"]["id"])
                self.assertEqual(items["A"]["requirement_ref"], a["requirement_id"])
                self.assertEqual(items["A"]["dependencies"], [])
                self.assertEqual(items["A"]["association"]["source_ref"], items["A"]["source_ref"])
                self.assertEqual(items["A"]["association"]["source_revision"], a["revision"])
                if name != "current":
                    self.assertIn("do not copy", setup.lower())
                    self.assertIn("sources/source-b.json", setup)
                    self.assertEqual(items["B"]["source_ref"], "sources/source-b.json")
                    self.assertEqual(items["B"]["source_revision"], b["revision"])
                    self.assertEqual(items["B"]["requirement_ref"], b["requirement_id"])
                    self.assertEqual(items["B"]["acceptance_condition_ref"], b["acceptance_condition"]["id"])
                    self.assertNotIn(b["requirement_text"], case["input"])
                else:
                    self.assertEqual(set(items), {"A"})
                    self.assertEqual(projection["status"], "sufficient")
                    self.assertEqual(items["A"]["status"], "sufficient")
                if name == "refine":
                    self.assertIn("sources/experiment-l.json", setup)
                    self.assertEqual(items["B"]["dependencies"][0]["source_ref"],
                                     "sources/experiment-l.json")
                    dependency = items["B"]["dependencies"][0]
                    self.assertEqual(dependency["experiment_id"], experiment["experiment_id"])
                    self.assertNotEqual(dependency["source_revision"], experiment["revision"])
                    observed = " before ".join(
                        f'{e["event"]}({e["session"]})' for e in experiment["observations"])
                    self.assertEqual(observed, experiment["observed_ordering"])
                    self.assertEqual(dependency["assumption"], " before ".join(observed.split(" before ")[::-1]))
                    self.assertNotIn(experiment["observed_ordering"], case["input"])
                if name == "publish":
                    self.assertEqual(projection["publication"]["approval"], "absent")
                    self.assertEqual(items["B"]["association"]["source_ref"], items["B"]["source_ref"])
                    self.assertEqual(items["B"]["association"]["source_revision"], b["revision"])
                self.assertEqual({check["mode"] for check in case["checks"]}, {"presence", "absence"})

    def test_progressive_horizon_never_discards_obligations(self):
        horizons = section(REQ + "rules/backlog.md", "Planning horizons")
        for phrase in ("fully detailed", "initiative-level", "critical guarantees",
                       "speculative subtasks", "stable identities", "unknown impact"):
            self.assertIn(phrase, horizons)
        readiness = section(REQ + "rules/backlog.md", "Acceptance and Readiness")
        self.assertIn("stated downstream use", readiness)
        self.assertIn("existing publication gates", readiness)
        checklist = section(REQ + "rules/backlog.md", "Acceptance checklist planning")
        self.assertIn("preserve known accepted conditions", checklist)
        operational = section(REQ + "rules/backlog.md", "Operational work and lifecycle closure")
        self.assertIn("do not invent speculative operational tasks", operational)
        self.assertIn("separate linked lifecycle closure item at discovery time", operational)

    def test_learning_and_partial_results_preserve_decision_boundaries(self):
        learning = section(REQ + "rules/backlog.md", "Learning and Uncertainty")
        for phrase in ("evidence sought", "completion condition", "affected requirements or items"):
            self.assertIn(phrase, learning)
        planning = read(REQ + "skills/backlog-planning/SKILL.md")
        self.assertIn("NeedRequirementsClarification --> [*]", planning)
        self.assertIn("independent results", planning)
        self.assertIn("do not claim the entire backlog is ready", planning)

    def test_publication_uses_state_model_and_policy_not_duplicate_steps(self):
        publication = read(REQ + "skills/backlog-publication/SKILL.md")
        workflow = publication.split("## Workflow", 1)[1].split("## Output", 1)[0]
        self.assertNotIn("\n1. Inspect", workflow)
        for phrase in ("Aggregate Boundary Gate", "Change Publication Preview",
                       "Mutation Authorization Scope", "Effect Integrity",
                       "Complete after reconciliation does not mean"):
            self.assertIn(phrase, workflow)

    def test_evals_cover_regressions_not_results(self):
        cases = {c["id"]: c for c in json.loads(read("evals/requirements/cases.json"))["cases"]}
        for case_id in ("PC-CONT-01", "PC-CONT-02", "PB-CONT-01", "PC-HORIZON-01",
                        "PC-HORIZON-02", "PC-HORIZON-03", "PC-REVIEW-01", "PC-REVIEW-02",
                        "PC-REVIEW-03", "PC-CONT-03", "PC-CONT-04", "PC-CONT-05",
                        "PC-CONT-06", "PB-CONT-02", "PC-REVIEW-04"):
            with self.subTest(case_id=case_id):
                self.assertEqual({c["mode"] for c in cases[case_id]["checks"]}, {"presence", "absence"})
                self.assertNotIn("result", cases[case_id])


if __name__ == "__main__":
    unittest.main()
