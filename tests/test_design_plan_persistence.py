"""Functional tests of the optional store, not of a live host."""
import copy
from pathlib import Path
import sqlite3
import tempfile
import unittest

from adapters.delivery.plans import PlanError, PlanStore, validate


def example():
    return {
        "schema_version": 1, "plan_id": "p", "plan_version": 1, "slice_ref": "s",
        "repositories": [{"repository_ref": "r", "baseline_sha": "a" * 40,
                          "initial_workspace_ref": "snapshot"}],
        "sections": {
            "change_definition": {"objective": "change", "in_scope": ["test"],
                "out_of_scope": ["docs"], "acceptance": ["regression covered"],
                "source_refs": ["supported test behavior"]},
            "solution_design": {"constraints": ["preserve behavior"],
                                "no_new_design_reason": "test-only change"},
            "execution_planning": {
                "strategy": "isolated regression test",
                "intentions": [{"id": "I-1", "objective": "change",
                    "observable_change": "regression coverage", "scope": ["test"],
                    "out_of_scope": ["docs"], "verification": ["unit tests"],
                    "reversal_boundary": "remove test", "depends_on": [],
                    "valid_intermediate_state": "green", "repository_ref": "r"}],
                "pull_requests": [], "no_pr_reason": "local only"},
            "quality_planning": {"verification": ["unit tests"],
                                 "definition_of_done": ["tests pass"]},
            "operational_safety": {"not_applicable": "test only"},
            "governance": {"authority": "developer", "change_control": "reapprove drift",
                           "provenance": ["accepted change"], "limitations": []}}}


class PlanStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name).resolve() / "plans.sqlite"
        self.store = PlanStore(self.path, [])
        self.addCleanup(self.store.close)
        self.plan = example()
        self.digest = self.store.propose(self.plan)
        self.event = {"plan_id": "p", "version": 1, "digest": self.digest,
                      "decision": "approved", "presentation_ref": "shown",
                      "approval_ref": "user", "authority": "developer"}
        self.verify = lambda e: e == self.event

    def test_explicit_verified_approval_and_recovery(self):
        with self.assertRaises(PlanError):
            self.store.require_approved("p", 1, self.verify)
        with self.assertRaises(PlanError):
            self.store.record_decision("p", 1, self.event, lambda _: False)
        self.store.record_decision("p", 1, self.event, self.verify)
        reopened = PlanStore(self.path, [])
        try:
            self.assertEqual((self.plan, self.digest),
                             reopened.require_approved("p", 1, self.verify))
            with self.assertRaises(PlanError):
                reopened.require_approved("p", 1, lambda _: False)
        finally:
            reopened.close()

    def test_revision_supersedes_without_overwriting(self):
        self.store.record_decision("p", 1, self.event, self.verify)
        revision = copy.deepcopy(self.plan)
        revision["plan_version"] = 2
        revision["sections"]["change_definition"]["objective"] = "new"
        self.store.propose(revision)
        with self.assertRaises(PlanError):
            self.store.require_approved("p", 1, self.verify)
        with self.assertRaises(PlanError):
            self.store.require_approved("p", 2, self.verify)
        self.assertEqual(self.plan, self.store.load("p", 1)[0])
        with self.assertRaises(PlanError):
            self.store.propose(revision)

    def test_cycle_and_no_pr_rationale(self):
        p = example()
        p["sections"]["execution_planning"]["intentions"][0]["depends_on"] = ["I-1"]
        with self.assertRaises(PlanError):
            validate(p)
        p = example()
        del p["sections"]["execution_planning"]["no_pr_reason"]
        with self.assertRaises(PlanError):
            validate(p)

    def test_tampering_and_revocation(self):
        self.store.record_decision("p", 1, self.event, self.verify)
        revoked = dict(self.event, decision="revoked", approval_ref="revocation")
        self.store.record_decision("p", 1, revoked, lambda e: e == revoked)
        with self.assertRaises(PlanError):
            self.store.require_approved("p", 1, self.verify)
        with self.assertRaises(PlanError):
            self.store.record_decision("p", 1, self.event, self.verify)
        self.store.db.execute("UPDATE plans SET digest='false'")
        with self.assertRaises(PlanError):
            self.store.load("p", 1)

    def test_observations_require_external_verification(self):
        e = {"plan_id": "p", "version": 1, "digest": self.digest, "evidence_ref": "trace"}
        with self.assertRaises(PlanError):
            self.store.record_observation("p", 1, "start", e, lambda _: False)
        self.store.record_observation("p", 1, "start", e, lambda x: x == e)
        self.assertEqual([("start", e)], self.store.events("p", 1))

    def test_incompatible_database_is_not_modified(self):
        other = self.path.with_name("other.sqlite")
        with sqlite3.connect(other) as db:
            db.execute("CREATE TABLE unrelated (value TEXT)")
        other.chmod(0o600)
        with self.assertRaises(PlanError):
            PlanStore(other, [])
        with sqlite3.connect(other) as db:
            self.assertEqual([("unrelated",)], db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'").fetchall())

    def test_sections_require_minimum_content_not_just_nonempty_objects(self):
        for section in self.plan["sections"]:
            with self.subTest(section=section):
                plan = copy.deepcopy(self.plan)
                plan["sections"][section] = {"placeholder": "nonempty"}
                with self.assertRaises(PlanError):
                    validate(plan)

    def test_proportional_design_and_source_limitations(self):
        plan = copy.deepcopy(self.plan)
        change = plan["sections"]["change_definition"]
        change["source_refs"] = []
        with self.assertRaises(PlanError):
            validate(plan)
        change["source_limitations"] = "explicit small correction, no external spec"
        validate(plan)
        design = plan["sections"]["solution_design"]
        del design["no_new_design_reason"]
        with self.assertRaises(PlanError):
            validate(plan)
        design["decision_refs"] = ["evaluated design decision"]
        validate(plan)

    def test_pr_structure_rejects_duplicate_heads_and_unapproved_stack(self):
        plan = copy.deepcopy(self.plan)
        execution = plan["sections"]["execution_planning"]
        del execution["no_pr_reason"]
        execution["intentions"].append(dict(execution["intentions"][0], id="I-2"))
        pr = {"id": "P-1", "repository_ref": "r", "objective": "change",
              "boundary": "test", "head_ref": "feature", "base_ref": "main",
              "intention_refs": ["I-1"], "depends_on": [], "verification": ["tests"],
              "safe_merge_state": "green"}
        second = dict(pr, id="P-2", intention_refs=["I-2"])
        execution["pull_requests"] = [pr, second]
        with self.assertRaisesRegex(PlanError, "duplicate planned PR head"):
            validate(plan)
        second.update(head_ref="second", base_ref="feature")
        with self.assertRaisesRegex(PlanError, "undeclared stacked PR base dependency"):
            validate(plan)
        second["depends_on"] = ["P-1"]
        second["conditional_base_refs"] = ["main"]
        with self.assertRaisesRegex(PlanError, "needs approved conditions"):
            validate(plan)
        second["conditional_base_conditions"] = {"main": "P-1 merged and range verified"}
        validate(plan)
