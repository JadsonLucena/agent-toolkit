"""Behavioral regression tests using real Git revisions, not fabricated inventories."""
from __future__ import annotations

import asyncio
import copy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters" / "review"))
from continuity import ContinuityError, basis, digest, plan, prior_items, reconcile
from git_scope import git_inventory
import team_orchestration as team

SOURCE = "a" * 64


class ReviewContinuityTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, stderr=subprocess.DEVNULL).decode().strip()

    def commit(self, changes):
        for name, content in changes.items():
            path = self.repo / name
            if content is None:
                path.unlink()
            else:
                path.write_text(content + "\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture change")
        return self.git("rev-parse", "HEAD")

    def inv(self, head, base=None):
        return git_inventory(repo=self.repo, timeout=10, from_ref=base or self.base,
                             to_ref=head, commit_ref=None)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.base = self.commit({"a.py": "a=0", "b.py": "b=0", "shared.py": "s=0"})
        self.h1 = self.commit({"a.py": "a=1", "b.py": "b=1"})
        self.h2 = self.commit({"b.py": "b=2"})
        self.h3 = self.commit({"c.py": "c=3"})
        self.prior = self.record(self.h1, "r1")
        self.prior["reuse_basis"] = {
            "a.py": {"dependencies": ["a.py", "shared.py"], "rationale": "local source and shared contract inspected"},
            "b.py": {"dependencies": ["b.py"], "rationale": "local source inspected"},
        }

    def record(self, head, rid):
        inv = self.inv(head)
        paths = inv["changed_files"]
        return {"repository": "org/repo", "review_id": rid, "review_profile": "advisory",
                "source_basis_sha256": SOURCE, "review_status": "PASS", "risk_profile": "R1",
                "target": inv["target"], "changed_files": paths, "reviewed_files": paths,
                "unreviewed_files": [], "coverage_status": "complete", "blocking_findings": [],
                "unresolved_questions": [], "findings": [], "n_justification": {"distinct_concerns": ["correctness"]},
                "cumulative_concerns": ["correctness"],
                "investigations": [{"source_refs": [{"path": p}], "assessment": "supported",
                    "expected_behavior": "fixture contract", "observed_behavior": "fixture actual source",
                    "counterevidence": "fixture counterexample considered"} for p in paths]}

    def prepare(self, prior=None, head=None, **kwargs):
        prior = self.prior if prior is None else prior
        inv = self.inv(head or self.h3)
        args = dict(target=inv["target"], actual=set(inv["changed_files"]), repository="org/repo",
                    profile="advisory", source_sha256=SOURCE, prior=prior, prior_sha256=digest(prior))
        args.update(kwargs)
        return plan(self.repo, **args)

    def current(self, prior=None, head=None):
        prior = self.prior if prior is None else prior
        head = head or self.h3
        frozen = self.prepare(prior, head)
        rec = self.record(head, "r2")
        rec["reviewed_files"] = frozen["required_files"]
        rec["investigations"] = [i for i in rec["investigations"] if i["source_refs"][0]["path"] in rec["reviewed_files"]]
        rec["reuse_basis"] = {p: copy.deepcopy(prior["reuse_basis"][p]) for p in frozen["eligible_reuse"]}
        rec["continuity"] = {
            "prior_evidence_refs": [frozen["prior_evidence_ref"]],
            "investigation_target": frozen["investigation_target"], "reused_files": frozen["eligible_reuse"],
            "reused_obligations": {p: {"rationale": "checked delta interactions with earlier contract",
                                        "source_refs": [rec["reviewed_files"][0]]} for p in frozen["eligible_reuse"]},
            "invalidated_evidence": {p: "reinspect changed or unsupported source" for p in prior.get("reuse_basis", {})
                                      if p not in frozen["eligible_reuse"]},
            "finding_reconciliation": {},
        }
        for path, claim in rec["continuity"]["reused_obligations"].items():
            deps = rec["reuse_basis"][path]["dependencies"]
            rec["reuse_basis"][path]["dependencies"] = sorted(set(deps) | set(claim["source_refs"]))
        return rec, frozen

    def check(self, record, frozen, prior=None):
        return reconcile(self.repo, record, set(record["changed_files"]),
                         self.prior if prior is None else prior, frozen, SOURCE)

    def test_positive_reuses_unaffected_path_across_two_unreviewed_commits(self):
        current, frozen = self.current()
        self.assertEqual(["a.py"], frozen["eligible_reuse"])
        self.assertEqual(["b.py", "c.py"], frozen["required_files"])
        self.assertEqual(["b.py", "c.py"], frozen["investigation_target"]["delta_files"])
        self.assertEqual({"a.py", "b.py", "c.py"}, self.check(current, frozen))

    def test_prior_and_current_require_canonical_finding_inventories(self):
        for field in ("findings", "blocking_findings"):
            with self.subTest(field=field):
                prior = copy.deepcopy(self.prior)
                del prior[field]
                with self.assertRaises(ContinuityError):
                    self.prepare(prior)
                current, frozen = self.current()
                del current[field]
                with self.assertRaises(ContinuityError):
                    self.check(current, frozen)

    def test_third_round_uses_validated_cumulative_record(self):
        current, frozen = self.current()
        self.check(current, frozen)
        h4 = self.commit({"d.py": "d=4"})
        rec, fourth = self.current(current, h4)
        rec["review_id"] = "r3"
        self.assertEqual(["a.py"], fourth["eligible_reuse"])
        self.assertEqual(set(rec["changed_files"]), self.check(rec, fourth, current))

    def test_dependency_change_invalidates_unchanged_file(self):
        h4 = self.commit({"shared.py": "s=4"})
        self.assertNotIn("a.py", self.prepare(head=h4)["eligible_reuse"])

    def test_untrusted_digest_is_rejected(self):
        with self.assertRaisesRegex(ContinuityError, "receipt mismatch"):
            self.prepare(prior_sha256="b" * 64)

    def test_changed_authoritative_basis_is_rejected(self):
        with self.assertRaisesRegex(ContinuityError, "basis changed"):
            self.prepare(source_sha256="b" * 64)

    def test_rebase_or_changed_base_requires_full_review(self):
        other = self.inv(self.h3, self.h1)
        with self.assertRaisesRegex(ContinuityError, "base/comparison changed"):
            self.prepare(target=other["target"], actual=set(other["changed_files"]))

    def test_gate_never_promotes_advisory(self):
        with self.assertRaisesRegex(ContinuityError, "profile"):
            self.prepare(profile="gate")

    def test_missing_dependency_basis_never_credits_path(self):
        self.prior["reuse_basis"].pop("a.py")
        self.assertEqual([], self.prepare()["eligible_reuse"])

    def test_prior_basis_requires_real_supported_investigation(self):
        self.prior["investigations"][0]["assessment"] = "unverified"
        with self.assertRaisesRegex(ContinuityError, "supported material source investigation"):
            self.prepare()

    def test_claim_cannot_reuse_changed_path(self):
        rec, frozen = self.current()
        rec["reviewed_files"] = ["c.py"]
        rec["continuity"]["reused_files"] = ["a.py", "b.py"]
        with self.assertRaisesRegex(ContinuityError, "changed, affected or unsupported"):
            self.check(rec, frozen)

    def test_current_scope_cannot_hide_omitted_coverage(self):
        rec, frozen = self.current()
        rec["reviewed_files"] = ["b.py"]
        with self.assertRaisesRegex(ContinuityError, "complete coverage"):
            self.check(rec, frozen)

    def test_reused_basis_cannot_silently_narrow_dependencies(self):
        rec, frozen = self.current()
        rec["reuse_basis"]["a.py"]["dependencies"] = ["a.py"]
        with self.assertRaisesRegex(ContinuityError, "narrows"):
            self.check(rec, frozen)

    def test_current_risk_cannot_be_reduced(self):
        self.prior["risk_profile"] = "R3"
        rec, frozen = self.current()
        with self.assertRaisesRegex(ContinuityError, "cumulative risk"):
            self.check(rec, frozen)

    def test_round_risk_may_be_lower_than_cumulative_risk(self):
        rec, frozen = self.current()
        rec["risk_profile"] = "R3"
        rec["round_risk_profile"] = "R1"
        rec["round_concerns"] = ["correctness"]
        rec["round_risk_rationale"] = "delta is a local reversible correction"
        self.prior["risk_profile"] = "R3"
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_round_risk_cannot_exceed_cumulative_risk(self):
        rec, frozen = self.current()
        rec["risk_profile"] = "R1"
        rec["round_risk_profile"] = "R3"
        rec["round_risk_rationale"] = "claimed higher round risk"
        with self.assertRaisesRegex(ContinuityError, "round risk"):
            self.check(rec, frozen)

    def test_reuse_requires_cumulative_concerns_not_round_distinct_concerns(self):
        rec, frozen = self.current()
        self.prior["cumulative_concerns"] = ["correctness", "security"]
        self.prior["n_justification"] = {"distinct_concerns": ["correctness", "security"]}
        rec.pop("cumulative_concerns", None)
        rec["n_justification"] = {"distinct_concerns": ["correctness"]}
        rec["round_risk_profile"] = "R1"
        rec["round_concerns"] = ["correctness"]
        rec["round_risk_rationale"] = "delta is a local reversible correction"
        with self.assertRaisesRegex(ContinuityError, "cumulative"):
            self.check(rec, frozen)

    def test_later_round_full_current_inspection_cannot_erase_prior_concerns(self):
        self.prior["cumulative_concerns"] = ["correctness", "security"]
        rec, frozen = self.current()
        rec.update(review_round=2, reviewed_files=rec["changed_files"], reuse_basis={})
        rec["continuity"].update(reused_files=[], reused_obligations={})
        rec.update(round_risk_profile="R0", round_risk_rationale="Small correction", round_concerns=[])
        with self.assertRaisesRegex(ContinuityError, "prior risk concerns"):
            self.check(rec, frozen)
        rec["cumulative_concerns"] = ["correctness", "security"]
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def failing_prior(self):
        self.prior["review_status"] = "FAIL"
        blocker = {"id": "F1", "location": "b.py:1", "blocks_review": True, "lead_confirmed": True}
        self.prior["blocking_findings"] = [blocker]
        self.prior["findings"] = [blocker]
        self.prior["reuse_basis"].pop("b.py")
        return blocker

    def test_open_prior_blocker_cannot_disappear(self):
        self.failing_prior()
        rec, frozen = self.current()
        with self.assertRaisesRegex(ContinuityError, "omitted"):
            self.check(rec, frozen)
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {"disposition": "open", "rationale": "still open"}}
        with self.assertRaisesRegex(ContinuityError, "disappeared"):
            self.check(rec, frozen)

    def test_open_prior_blocker_preserves_fail_and_valid_reuse(self):
        blocker = self.failing_prior()
        rec, frozen = self.current()
        rec.update(review_status="FAIL", blocking_findings=[blocker], findings=[blocker])
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {"disposition": "open", "rationale": "source still violates rule"}}
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_corrected_prior_blocker_requires_current_source_inspection(self):
        self.failing_prior()
        rec, frozen = self.current()
        disposition = {"disposition": "verified-resolved", "rationale": "fixed in b.py", "source_refs": ["b.py"]}
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": disposition}
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))
        disposition["source_refs"] = ["a.py"]  # reused, not actually inspected now
        with self.assertRaisesRegex(ContinuityError, "current source evidence"):
            self.check(rec, frozen)

    def later_round_with_blocker(self, **fields):
        blocker = {"id": "F2", "file": "a.py", "line": 1, "severity": "high",
                   "blocks_review": True, "lead_confirmed": True, **fields}
        rec, frozen = self.current()
        rec.update(review_status="FAIL", findings=[blocker], blocking_findings=[blocker])
        return rec, frozen

    def test_new_blocker_in_later_round_requires_declared_eligibility(self):
        rec, frozen = self.later_round_with_blocker()
        with self.assertRaisesRegex(ContinuityError, "round_eligibility"):
            self.check(rec, frozen)

    def test_new_blocker_eligibility_requires_known_basis_and_rationale(self):
        for eligibility in ("delta", {"basis": "late", "rationale": "found later"},
                            {"basis": ["delta"], "rationale": "found later"},
                            {"basis": "delta", "source_refs": ["b.py"]}):
            with self.subTest(eligibility=eligibility):
                rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
                with self.assertRaisesRegex(ContinuityError, "round_eligibility"):
                    self.check(rec, frozen)

    def test_delta_blocker_must_reference_a_delta_file(self):
        eligibility = {"basis": "delta", "rationale": "b.py now breaks its consumer", "source_refs": ["b.py"]}
        rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))
        eligibility["source_refs"] = ["a.py"]
        with self.assertRaisesRegex(ContinuityError, "delta"):
            self.check(rec, frozen)

    def test_coverage_gap_blocker_must_be_anchored_outside_prior_inspection(self):
        eligibility = {"basis": "coverage-gap", "rationale": "Round 1 never inspected this path"}
        rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
        with self.assertRaisesRegex(ContinuityError, "already inspected"):
            self.check(rec, frozen)

        self.prior.update(review_status="INCOMPLETE", coverage_status="partial",
                          reviewed_files=["b.py"], unreviewed_files=["a.py"])
        self.prior["investigations"] = self.prior["investigations"][1:]
        self.prior["reuse_basis"].pop("a.py")
        rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_late_critical_blocker_requires_severity_and_critical_consequence(self):
        eligibility = {"basis": "late-critical", "rationale": "missed in Round 1",
                       "critical_consequence": "exploitable-security"}
        rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))
        for fields, consequence in (({"severity": "medium"}, "exploitable-security"),
                                    ({"severity": "high"}, "maintainability"),
                                    ({"severity": "high"}, None)):
            with self.subTest(fields=fields, consequence=consequence):
                rec, frozen = self.later_round_with_blocker(
                    round_eligibility={**eligibility, "critical_consequence": consequence}, **fields)
                with self.assertRaisesRegex(ContinuityError, "late-critical"):
                    self.check(rec, frozen)

    def test_prior_nonblocking_finding_cannot_be_promoted_without_eligibility(self):
        self.prior["findings"] = [{"id": "F2", "file": "a.py", "blocks_review": False}]
        rec, frozen = self.later_round_with_blocker()
        rec["continuity"]["finding_reconciliation"] = {
            "finding:F2": {"disposition": "open", "rationale": "same finding, now blocking"}}
        with self.assertRaisesRegex(ContinuityError, "round_eligibility"):
            self.check(rec, frozen)

    def test_successor_of_prior_blocker_needs_no_new_eligibility(self):
        self.failing_prior()
        rec, frozen = self.later_round_with_blocker()
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {
            "disposition": "superseded", "rationale": "same root cause, restated",
            "source_refs": ["b.py"], "successor_id": "finding:F2"}}
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def finalize(self, record, frozen):
        """Issue the Lead verdict for a native later round through the direct entry point."""
        context = {
            **self.inv(self.h3), "mode": "range", "repository": str(self.repo.resolve()),
            "scope": {"base_ref": self.base, "head_ref": self.h3, "commit_ref": None, "base_branch": None},
            "evidence_repository": "org/repo", "review_profile": "advisory", "source_basis_sha256": SOURCE,
            "continuity_plan": frozen, "prior_evidence": self.prior,
        }
        frozen_team = team.freeze(
            context, self.repo, risk_profile="R1", concerns=["correctness"],
            task_available=False, isolated_tasks=False, risk_rationale="Fixture risk",
            capability_evidence="Fixture host without tasks", round_risk_profile="R1",
            round_concerns=["correctness"], round_risk_rationale="Fixture round risk",
            review_round=2, review_id="r2")
        return team.finalize(
            asyncio.run(team.execute(frozen_team, None)), context, self.repo, plan=frozen_team,
            lead_reviewed_files=record["reviewed_files"], lead_independent=True,
            normalized_findings=record["findings"], verified_blockers=record["blocking_findings"],
            unresolved_material=record["unresolved_questions"], investigations=record["investigations"],
            review_rationale="Fixture later round", continuity=record["continuity"],
            reuse_basis=record["reuse_basis"])

    def test_finalize_rejects_an_ineligible_later_round_blocker(self):
        late_critical = {"basis": "late-critical", "rationale": "missed in Round 1"}
        for eligibility, message in (
                (None, "round_eligibility"),
                ({"basis": "coverage-gap", "rationale": "Round 1 never inspected this path"}, "already inspected"),
                ({**late_critical, "critical_consequence": ["exploitable-security"]}, "late-critical")):
            with self.subTest(eligibility=eligibility):
                rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
                with self.assertRaisesRegex(team.TeamPlanningError, message):
                    self.finalize(rec, frozen)

    def test_finalize_rejects_unsupported_supersession_of_prior_blocker(self):
        original = self.failing_prior()
        valid = {"disposition": "superseded", "rationale": "same root cause, restated",
                 "source_refs": ["b.py"], "successor_id": "finding:F2"}
        for fields, omit, message in (
                ({}, ("rationale",), "lacks rationale"),
                ({"rationale": " "}, (), "lacks rationale"),
                ({}, ("source_refs",), "source_refs"),
                ({"source_refs": "b.py"}, (), "source_refs"),
                ({"source_refs": ["a.py"]}, (), "current source evidence"),
                ({"source_refs": ["c.py"]}, (), "original source anchor"),
                ({"successor_id": "finding:F1"}, (), "attributable"),
                ({"successor_id": "finding:unknown"}, (), "attributable")):
            with self.subTest(fields=fields, omit=omit):
                rec, frozen = self.later_round_with_blocker(severity="medium")
                disposition = {**valid, **fields}
                for field in omit:
                    del disposition[field]
                rec["continuity"]["finding_reconciliation"] = {"finding:F1": disposition}
                with self.assertRaisesRegex(ContinuityError, message):
                    self.check(rec, frozen)
                with self.assertRaisesRegex(team.TeamPlanningError, "round_eligibility"):
                    self.finalize(rec, frozen)

        rec, frozen = self.later_round_with_blocker(severity="medium")
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": valid}
        rec["findings"].append(original)
        rec["blocking_findings"].append(original)
        with self.assertRaisesRegex(ContinuityError, "contradicts current material finding"):
            self.check(rec, frozen)
        with self.assertRaisesRegex(team.TeamPlanningError, "round_eligibility"):
            self.finalize(rec, frozen)

    def test_finalize_valid_supersession_keeps_fail_despite_unrelated_reconciliation_error(self):
        self.failing_prior()
        rec, frozen = self.later_round_with_blocker(severity="medium")
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {
            "disposition": "superseded", "rationale": "same root cause, restated",
            "source_refs": ["b.py"], "successor_id": "finding:F2"}}
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])
        rec["continuity"]["reused_obligations"] = {}
        with self.assertRaisesRegex(ContinuityError, "reuse lacks explicit current applicability"):
            self.check(rec, frozen)
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])

    def test_finalize_invalid_supersession_does_not_hide_independently_eligible_blocker(self):
        self.failing_prior()
        rec, frozen = self.later_round_with_blocker(round_eligibility={
            "basis": "delta", "rationale": "new impact of b.py", "source_refs": ["b.py"]})
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {
            "disposition": "superseded", "successor_id": "finding:F2"}}
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])

    def test_finalize_supersession_of_prior_material_question_requires_current_evidence(self):
        self.prior.update(review_status="INCOMPLETE", unresolved_questions=[
            {"id": "Q1", "question": "Could b.py break a.py?", "material": True}])
        rec, frozen = self.later_round_with_blocker(severity="medium")
        disposition = {"disposition": "superseded", "rationale": "question confirmed as finding",
                       "source_refs": ["b.py"], "successor_id": "finding:F2"}
        rec["continuity"]["finding_reconciliation"] = {"question:Q1": disposition}
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])
        disposition["source_refs"] = ["a.py"]
        with self.assertRaisesRegex(team.TeamPlanningError, "round_eligibility"):
            self.finalize(rec, frozen)

    def test_finalize_supersession_needs_current_local_inspection_not_historical_refs(self):
        self.failing_prior()
        for qualifiers in ({"revision": self.h1}, {"repository": "other/repo"},
                           {"source_kind": "external-context"}):
            with self.subTest(qualifiers=qualifiers):
                rec, frozen = self.later_round_with_blocker(severity="medium")
                rec["reviewed_files"] = [path for path in rec["reviewed_files"] if path != "b.py"]
                rec["investigations"] = [{"source_refs": [{"path": "b.py", **qualifiers}]}]
                rec["continuity"]["finding_reconciliation"] = {"finding:F1": {
                    "disposition": "superseded", "rationale": "same root cause, restated",
                    "source_refs": ["b.py"], "successor_id": "finding:F2"}}
                with self.assertRaisesRegex(team.TeamPlanningError, "round_eligibility"):
                    self.finalize(rec, frozen)
                rec["investigations"] = [{"source_refs": [{"path": "b.py", "revision": self.h3}]}]
                self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])

    def test_finalize_valid_supersession_ignores_unrelated_malformed_investigations_for_eligibility(self):
        self.failing_prior()
        rec, frozen = self.later_round_with_blocker(severity="medium")
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {
            "disposition": "superseded", "rationale": "same root cause, restated",
            "source_refs": ["b.py"], "successor_id": "finding:F2"}}
        rec["investigations"].append({"source_refs": "invalid"})
        with self.assertRaisesRegex(ContinuityError, "invalid investigation source refs"):
            self.check(rec, frozen)
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])

    def test_finalize_material_question_cannot_remain_open_and_grant_successor_eligibility(self):
        question = {"id": "Q1", "question": "Could b.py break a.py?", "material": True}
        self.prior.update(review_status="INCOMPLETE", unresolved_questions=[question])
        rec, frozen = self.later_round_with_blocker(severity="medium")
        rec["continuity"]["finding_reconciliation"] = {"question:Q1": {
            "disposition": "superseded", "rationale": "question confirmed as finding",
            "source_refs": ["b.py"], "successor_id": "finding:F2"}}
        rec["unresolved_questions"] = [question]
        with self.assertRaisesRegex(ContinuityError, "contradicts current material finding"):
            self.check(rec, frozen)
        with self.assertRaisesRegex(team.TeamPlanningError, "round_eligibility"):
            self.finalize(rec, frozen)

    def test_finalize_checks_coverage_gap_when_the_prior_round_has_no_investigations(self):
        eligibility = {"basis": "coverage-gap", "rationale": "Round 1 never inspected this path"}
        self.prior.update(review_status="INCOMPLETE", investigations=None)
        self.prior.pop("reuse_basis")
        rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
        with self.assertRaisesRegex(team.TeamPlanningError, "already inspected"):
            self.finalize(rec, frozen)

    def test_finalize_rejects_an_ineligible_blocker_despite_another_continuity_error(self):
        rec, frozen = self.later_round_with_blocker()
        rec["continuity"]["invalidated_evidence"] = {}
        with self.assertRaisesRegex(team.TeamPlanningError, "round_eligibility"):
            self.finalize(rec, frozen)

    def test_finalize_keeps_fail_for_an_eligible_blocker_with_other_uncertainty(self):
        eligibility = {"basis": "delta", "rationale": "b.py now breaks its consumer", "source_refs": ["b.py"]}
        rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])
        rec["continuity"]["invalidated_evidence"] = {}
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])

    def test_finalize_keeps_fail_for_a_still_open_prior_blocker(self):
        blocker = self.failing_prior()
        rec, frozen = self.current()
        rec.update(review_status="FAIL", blocking_findings=[blocker], findings=[blocker])
        rec["continuity"]["finding_reconciliation"] = {
            "finding:F1": {"disposition": "open", "rationale": "source still violates rule"}}
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])
        rec["continuity"]["finding_reconciliation"] = {}
        self.assertEqual("FAIL", self.finalize(rec, frozen)["review_status"])

    def test_late_nonblocking_finding_allows_pass(self):
        rec, frozen = self.current()
        rec["findings"] = [{"id": "F2", "file": "a.py", "severity": "medium", "blocks_review": False,
                            "disposition": "defer", "blocking_justification": "late, present in Round 1"}]
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_coverage_gap_location_with_line_and_column_uses_path_anchor(self):
        eligibility = {"basis": "coverage-gap", "rationale": "Round 1 never inspected this path"}
        rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
        blocker = rec["findings"][0]
        blocker.pop("file")
        blocker["location"] = "a.py:10:5"
        with self.assertRaisesRegex(ContinuityError, "already inspected"):
            self.check(rec, frozen)

    def test_coverage_gap_line_range_location_uses_path_anchor(self):
        eligibility = {"basis": "coverage-gap", "rationale": "Round 1 never inspected this path"}
        rec, frozen = self.later_round_with_blocker(round_eligibility=eligibility)
        blocker = rec["findings"][0]
        blocker.pop("file")
        blocker["location"] = "a.py:1-3"
        with self.assertRaisesRegex(ContinuityError, "already inspected"):
            self.check(rec, frozen)

    def test_line_range_location_resolves_prior_blocker_at_its_file(self):
        blocker = self.failing_prior()
        blocker["location"] = "b.py:1-3"
        rec, frozen = self.current()
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {
            "disposition": "verified-resolved", "rationale": "fixed in b.py", "source_refs": ["b.py"]}}
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_canonical_finding_file_and_line_allow_resolution_only_at_original_source(self):
        blocker = self.failing_prior()
        blocker.pop("location")
        blocker.update(file="b.py", line=1)
        rec, frozen = self.current()
        disposition = {"disposition": "verified-resolved", "rationale": "fixed at original source",
                       "source_refs": ["c.py"]}
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": disposition}
        with self.assertRaisesRegex(ContinuityError, "original source anchor"):
            self.check(rec, frozen)
        disposition["source_refs"] = ["b.py"]
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_reverted_file_is_still_in_current_investigation(self):
        h4 = self.commit({"b.py": "b=0"})
        rec, frozen = self.current(head=h4)
        self.assertIn("b.py", frozen["investigation_target"]["delta_files"])
        self.assertNotIn("b.py", rec["changed_files"])
        with self.assertRaisesRegex(ContinuityError, "delta outside final diff"):
            self.check(rec, frozen)
        rec["investigations"].append({"source_refs": [{"path": "b.py"}]})
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_historical_or_external_delta_reference_does_not_count_as_current(self):
        h4 = self.commit({"b.py": "b=0"})
        rec, frozen = self.current(head=h4)
        for qualifier in ({"revision": self.h1}, {"sha": self.h1},
                          {"repository": "another/repo"}, {"source_kind": "external-context"}):
            with self.subTest(qualifier=qualifier):
                rec["investigations"].append({"source_refs": [{"path": "b.py", **qualifier}]})
                with self.assertRaisesRegex(ContinuityError, "delta outside final diff"):
                    self.check(rec, frozen)
                rec["investigations"].pop()
        rec["investigations"].append({"source_refs": [{"path": "b.py", "revision": h4}]})
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_historical_resolution_reference_cannot_close_prior_finding(self):
        self.failing_prior()
        h4 = self.commit({"b.py": "b=0"})
        rec, frozen = self.current(head=h4)
        rec["investigations"].append({"source_refs": [{"path": "b.py", "revision": self.h1}]})
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {
            "disposition": "verified-resolved", "rationale": "claimed fix", "source_refs": ["b.py"]}}
        # FAIL/INCOMPLETE must also reject historical resolution, not only PASS.
        rec.update(review_status="INCOMPLETE")
        with self.assertRaisesRegex(ContinuityError, "current source evidence"):
            self.check(rec, frozen)

    def test_new_applicability_dependency_must_be_retained_and_invalidates_next_round(self):
        rec, frozen = self.current()
        deps = rec["reuse_basis"]["a.py"]["dependencies"]
        self.assertIn("b.py", deps)
        deps.remove("b.py")
        with self.assertRaisesRegex(ContinuityError, "newly inspected applicability dependencies"):
            self.check(rec, frozen)
        deps.append("b.py")
        self.check(rec, frozen)
        h4 = self.commit({"b.py": "b=4"})
        self.assertNotIn("a.py", self.prepare(rec, h4)["eligible_reuse"])

    def test_related_investigation_cannot_omit_new_dependency_for_reused_path(self):
        rec, frozen = self.current()
        observation = copy.deepcopy(rec["investigations"][0])
        observation["source_refs"] = [{"path": "a.py"}, {"path": "c.py"}]
        rec["investigations"].append(observation)
        with self.assertRaisesRegex(ContinuityError, "omits inspected dependencies"):
            self.check(rec, frozen)
        rec["reuse_basis"]["a.py"]["dependencies"].append("c.py")
        self.assertEqual(set(rec["changed_files"]), self.check(rec, frozen))

    def test_historical_source_does_not_establish_new_reuse_basis(self):
        self.prior["investigations"][0]["source_refs"][0]["revision"] = self.base
        with self.assertRaisesRegex(ContinuityError, "supported material source investigation"):
            self.prepare()

    def test_claim_requires_current_applicability_evidence(self):
        rec, frozen = self.current()
        rec["continuity"]["reused_obligations"]["a.py"]["source_refs"] = []
        with self.assertRaisesRegex(ContinuityError, "applicability evidence"):
            self.check(rec, frozen)

    def test_prior_unreconciled_raw_candidate_requires_full_review(self):
        self.prior["review_status"] = "INCOMPLETE"
        self.prior["raw_findings"] = [{"finding_id": "unresolved-candidate"}]
        with self.assertRaisesRegex(ContinuityError, "candidate is not reconciled"):
            self.prepare()

    def test_resolved_material_finding_must_revisit_original_source(self):
        self.failing_prior()
        rec, frozen = self.current()
        rec["continuity"]["finding_reconciliation"] = {"finding:F1": {
            "disposition": "verified-resolved", "rationale": "unrelated current source",
            "source_refs": ["c.py"]}}
        with self.assertRaisesRegex(ContinuityError, "original source anchor"):
            self.check(rec, frozen)

    def test_cumulative_record_retains_dependency_basis_for_next_round(self):
        rec, frozen = self.current()
        rec["reuse_basis"] = {}
        with self.assertRaisesRegex(ContinuityError, "retain its dependency basis"):
            self.check(rec, frozen)
