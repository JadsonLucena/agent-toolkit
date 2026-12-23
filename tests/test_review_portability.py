"""Portable Review acceptance tests (host-agent and subprocess adapters)."""
from __future__ import annotations
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters" / "review"))
import run_review  # noqa: E402
from review_execution_fixture import NATIVE_FLAGS, native_record
from prepare_context import prepare_context  # noqa: E402
from team_orchestration import (
    freeze, TeamPlanningError, _validate_finding, _validate_verified_finding,
)  # noqa: E402


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, stderr=subprocess.DEVNULL).decode().strip()


class PortableReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.name", "test")
        git(self.repo, "config", "user.email", "test@example.invalid")
        (self.repo / "service.py").write_text("value=1\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "base")
        git(self.repo, "branch", "-m", "main")
        self.base = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "checkout", "-q", "-b", "feature")
        (self.repo / "service.py").write_text("value=2\n")
        (self.repo / "test_service.py").write_text("assert 2 == 2\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "change")
        self.head = git(self.repo, "rev-parse", "HEAD")
        self.context_path = self.root / "context.json"
        self.evidence_path = self.root / "evidence.json"
        self.prepared_digest = None

    def call(self, *args):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            if "--prepare-only" in args:
                args = (*NATIVE_FLAGS, *args)
            code = run_review.main(["--repo", str(self.repo), *args])
        return code, json.loads(stdout.getvalue())

    def prepare(self, *args):
        code, output = self.call(
            "--no-ocr", "--from", self.base, "--to", self.head,
            *args, "--prepare-only", "--out", str(self.context_path),
        )
        self.assertEqual(0, code, output)
        self.prepared_digest = output["context_sha256"]
        return json.loads(self.context_path.read_text())

    @staticmethod
    def valid_evidence(context):
        return {
            **native_record(context["team_plan"]),
            "review_status": "PASS", "target": context["target"],
            "changed_files": context["changed_files"],
            "reviewed_files": context["changed_files"],
            "unreviewed_files": [], "coverage_status": "complete",
            "blocking_findings": [], "unresolved_questions": [],
        }

    def validate(self, evidence, context_path=None):
        self.evidence_path.write_text(json.dumps(evidence))
        return self.call(
            "--validate-evidence", str(self.evidence_path),
            "--context", str(context_path or self.context_path),
            "--expected-context-sha256", self.prepared_digest,
        )

    def test_removed_team_plan_cannot_downgrade_r3(self):
        context = self.prepare("--risk-profile", "R3", "--concern", "security")
        evidence = self.valid_evidence(context)
        evidence.update(review_id=context["team_plan"]["review_id"], risk_profile="R3")
        del context["team_plan"]
        self.context_path.write_text(json.dumps(context))
        code, result = self.validate(evidence)
        self.assertEqual(2, code, result)
        self.assertIn("digest mismatch", result["reason"])

    def test_downgrade_risk_or_change_team_roles_is_rejected(self):
        context = self.prepare("--risk-profile", "R3", "--concern", "security")
        proof = self.valid_evidence(context)
        proof.update(review_id=context["team_plan"]["review_id"], risk_profile="R3")
        for name, mutate in (
            ("risk", lambda p: p["team_plan"].update(risk_profile="R1")),
            ("roles", lambda p: p["team_plan"].update(selected_roles=["security-reviewer"])),
        ):
            with self.subTest(name=name):
                altered = json.loads(json.dumps(context))
                mutate(altered)
                self.context_path.write_text(json.dumps(altered))
                code, result = self.validate(proof)
                self.assertEqual(2, code, result)
                self.assertIn("digest mismatch", result["reason"])

    def test_reused_context_commitment_is_rejected(self):
        context = self.prepare()
        self.context_path.write_text(json.dumps({**context, "review_profile": "gate"}))
        code, result = self.validate(self.valid_evidence(context))
        self.assertEqual(2, code, result)
        self.assertIn("digest mismatch", result["reason"])

    def test_context_cannot_supply_its_own_trust_digest(self):
        context = self.prepare()
        context["claimed_context_sha256"] = self.prepared_digest
        self.context_path.write_text(json.dumps(context))
        code, result = self.validate(self.valid_evidence(context))
        self.assertEqual(2, code, result)
        self.assertIn("digest mismatch", result["reason"])

    def test_two_phase_preparation_and_validation(self):
        context = self.prepare()
        code, result = self.validate(self.valid_evidence(context))
        self.assertEqual(0, code, result)
        self.assertEqual("PASS", result["review_status"])

    def test_pass_without_frozen_plan_fails_even_with_matching_receipt(self):
        context = self.prepare()
        proof = self.valid_evidence(context)
        del context["team_plan"]
        from evidence_validation import context_sha256
        self.prepared_digest = context_sha256(context)
        self.context_path.write_text(json.dumps(context))
        code, result = self.validate(proof)
        self.assertEqual(2, code, result)
        self.assertIn("frozen risk and team plan", result["reason"])

    def test_default_review_profile_is_advisory_without_attested_independence(self):
        context = self.prepare()
        self.assertEqual("advisory", context["review_profile"])
        evidence = self.valid_evidence(context)
        code, result = self.validate(evidence)
        self.assertEqual(0, code, result)
        self.assertEqual("advisory", result["review_evidence"]["review_profile"])
        self.assertEqual("PASS (advisory)", result["review_label"])
        self.assertFalse(result["pre_pr_review_independence_verified"])

    def test_explicit_gate_profile_requires_independent_reviewer(self):
        context = self.prepare("--review-profile", "gate")
        evidence = self.valid_evidence(context)
        evidence["review_profile"] = "gate"
        code, blocked = self.validate(evidence)
        self.assertEqual(2, code, blocked)
        self.assertIn("independence", blocked["reason"])
        evidence["reviewer_independent"] = True
        code, passed = self.validate(evidence)
        self.assertEqual(0, code, passed)
        self.assertEqual("gate", passed["review_evidence"]["review_profile"])

    def test_profile_mismatch_is_not_upgradeable(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        evidence["review_profile"] = "gate"
        code, blocked = self.validate(evidence)
        self.assertEqual(2, code, blocked)
        self.assertIn("profile", blocked["reason"])

    def test_optional_likelihood_and_origin_metadata_are_compatible(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        finding = {
            "id": "f1", "likelihood": "medium", "origin": "amplified-pre-existing",
            "amplification_reason": "New externally reachable endpoint",
            "disposition": "decision-needed",
        }
        evidence["findings"] = [finding]
        evidence["external_evidence"] = [{
            "repository": "some/other-service", "sha": self.head,
            "files": ["service.py"], "claim_supported": "idempotency"
        }]
        code, result = self.validate(evidence)
        self.assertEqual(0, code, result)
        self.assertEqual("medium", result["review_evidence"]["findings"][0]["likelihood"])
        evidence["findings"][0]["likelihood"] = "certain"
        code, result = self.validate(evidence)
        self.assertEqual(2, code, result)
        self.assertIn("likelihood", result["reason"])

    def test_amplified_existing_risk_cannot_auto_defer(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        evidence["findings"] = [{
            "id": "f1", "origin": "amplified-pre-existing",
            "amplification_reason": "New high-value operation", "disposition": "defer",
        }]
        code, result = self.validate(evidence)
        self.assertEqual(2, code, result)
        self.assertIn("amplified", result["reason"])

    def test_malformed_blocker_container_is_fails_closed_not_uncaught(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        evidence["blocking_findings"] = {"not": "an array"}
        code, result = self.validate(evidence)
        self.assertEqual(2, code)
        self.assertEqual("INCOMPLETE", result["review_status"])
        self.assertIn("blockers", result["reason"])

    def test_gate_never_promotes_legacy_advisory_evidence(self):
        context = self.prepare("--review-profile", "gate")
        evidence = self.valid_evidence(context)
        evidence.pop("review_profile")
        evidence["reviewer_independent"] = True
        code, result = self.validate(evidence)
        self.assertEqual(2, code)
        self.assertIn("review_profile", result["reason"])

    def test_native_rejects_missing_finding_inventories(self):
        context = self.prepare()
        for verdict in ("PASS", "INCOMPLETE", "FAIL"):
            finding = {"id": "F1", "verification_status": "confirmed",
                       "lead_confirmed": True, "blocks_review": True}
            valid = self.valid_evidence(context)
            items = [finding] if verdict == "FAIL" else []
            valid.update(review_status=verdict, findings=items, blocking_findings=items)
            for field in ("findings", "blocking_findings"):
                invalid = dict(valid)
                del invalid[field]
                with self.subTest(verdict=verdict, missing=field):
                    code, result = self.validate(invalid)
                    self.assertEqual(2, code, result)

    def test_fail_requires_lead_confirmation_of_blocker(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        evidence.update(review_status="FAIL", blocking_findings=[
            {"id": "f1", "verification_status": "confirmed", "lead_confirmed": False, "blocks_review": True}
        ])
        code, result = self.validate(evidence)
        self.assertEqual(2, code, result)
        self.assertIn("lead_confirmed", result["reason"])
        evidence["blocking_findings"][0]["lead_confirmed"] = True
        evidence["findings"] = list(evidence["blocking_findings"])
        code, result = self.validate(evidence)
        self.assertEqual(1, code, result)
        self.assertEqual("FAIL", result["review_status"])

    def test_nonmaterial_question_does_not_turn_clean_pass_incomplete(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        evidence["unresolved_questions"] = [
            {"question": "Preferred spelling in internal docs?", "material": False}
        ]
        code, result = self.validate(evidence)
        self.assertEqual(0, code, result)
        evidence["unresolved_questions"].append("Unknown critical authorization behavior")
        code, result = self.validate(evidence)
        self.assertEqual(2, code, result)
        self.assertIn("complete", result["reason"])

    def test_external_context_evidence_requires_a_pinned_revision(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        evidence["external_evidence"] = [{
            "repository": "other", "sha": "HEAD",
            "files": ["service.py"], "claim_supported": "fallback"
        }]
        code, result = self.validate(evidence)
        self.assertEqual(2, code, result)
        self.assertIn("external_evidence", result["reason"])

    def test_two_phase_wrong_head_is_blocked(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        evidence["target"] = {**context["target"], "head_sha": "0" * 40}
        code, result = self.validate(evidence)
        self.assertEqual(2, code, result)
        self.assertIn("different", result["reason"])

    def test_two_phase_partial_coverage_is_blocked(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        evidence["reviewed_files"] = ["service.py"]
        code, result = self.validate(evidence)
        self.assertEqual(2, code, result)
        self.assertIn("coverage", result["reason"].lower())

    def test_two_phase_stale_workspace_is_blocked(self):
        (self.repo / "service.py").write_text("value = 3\n")
        code, receipt = self.call("--no-ocr", "--prepare-only", "--out", str(self.context_path))
        self.assertEqual(0, code)
        self.prepared_digest = receipt["context_sha256"]
        context = json.loads(self.context_path.read_text())
        (self.repo / "untracked.txt").write_text("new\n")
        code, result = self.validate(self.valid_evidence(context))
        self.assertEqual(2, code, result)
        self.assertIn("changed", result["reason"])

    def test_preparation_must_store_context_outside_repository(self):
        (self.repo / "service.py").write_text("value = 3\n")
        code, result = self.call(
            "--no-ocr", "--prepare-only", "--out", str(self.repo / "context.json"),
        )
        self.assertEqual(2, code, result)
        self.assertIn("outside", result["reason"])

    def test_base_branch_warns_when_cached_remote_ref_differs(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.head)
        context = prepare_context(self.repo, base_branch="main", allow_ocr=False)
        self.assertEqual(self.base, context["target"]["base_branch_resolved_sha"])
        self.assertTrue(context["warnings"])
        remote = prepare_context(self.repo, base_branch="origin/main", allow_ocr=False)
        self.assertEqual(self.head, remote["target"]["base_branch_resolved_sha"])
        self.assertEqual([], remote["changed_files"])

    def test_small_r3_can_use_one_distinct_concern_with_verifier(self):
        context = prepare_context(self.repo, base=self.base, head=self.head, allow_ocr=False)
        plan = freeze(
            context, self.repo, risk_profile="R3", concerns=["spec"],
            task_available=True, isolated_tasks=True,
        )
        self.assertEqual(["specification-reviewer"], plan["selected_roles"])
        self.assertTrue(plan["n_justification"]["below_ideal_range"])
        self.assertTrue(plan["verifier_required"])

    def test_invalid_concern_names_list_allowed_values(self):
        context = prepare_context(self.repo, base=self.base, head=self.head, allow_ocr=False)
        with self.assertRaisesRegex(TeamPlanningError, "contract.*correctness.*security"):
            freeze(
                context, self.repo, risk_profile="R3", concerns=["bogus"],
                task_available=True, isolated_tasks=True,
            )

    def test_verified_blocker_precedes_material_uncertainty(self):
        context = self.prepare()
        evidence = self.valid_evidence(context)
        finding = {"id": "F1", "verification_status": "confirmed", "lead_confirmed": True, "blocks_review": True}
        evidence.update(
            review_status="FAIL",
            findings=[finding],
            blocking_findings=[finding],
            unresolved_questions=["Unverified external state"],
        )
        code, result = self.validate(evidence)
        self.assertEqual(1, code, result)
        self.assertEqual("FAIL", result["review_status"])

    def test_ocr_exclusions_still_require_native_review(self):
        fake = {
            "status": "available", "target": {},
            "git_changed_files": [], "native_review_required_files": [],
            "ocr_reviewable_files": [{"path": "service.py"}],
            "ocr_excluded_files": [{"path": "test_service.py", "exclude_reason": "default_path"}],
            "ocr_rule_groups": [{"source": "system", "rule": "React defaults"}],
            "ocr_unaccounted_files": [], "diagnostics": [],
        }
        with patch("prepare_context.ocr_adapter", return_value=fake):
            context = prepare_context(self.repo, base=self.base, head=self.head)
        self.assertEqual(["service.py", "test_service.py"], context["review_required_files"])
        self.assertEqual(
            "test_service.py", context["helper_excluded_requires_native_review"][0]["path"],
        )
        self.assertFalse(context["optional_helpers"]["ocr"]["rule_groups"][0]["binding"])

    def test_specialist_finding_must_be_self_contained(self):
        finding = {
            "finding_id": "F1", "location": "service.py:1",
            "claim": "See previous message", "trigger": "charge",
            "evidence": "service.py:1", "consequence": "duplicate",
            "severity": "high", "confidence": "high",
        }
        with self.assertRaisesRegex(TeamPlanningError, "self-contained"):
            _validate_finding(finding, {"service.py"})

    def test_verifier_must_independently_cite_source(self):
        with self.assertRaisesRegex(TeamPlanningError, "self-contained"):
            _validate_verified_finding({
                "finding_id": "F1", "verification_status": "confirmed",
                "location": "service.py:1",
                "source_evidence": "See previous message",
            }, {"F1"})

    def test_human_output_language_propagates(self):
        context = prepare_context(
            self.repo, base=self.base, head=self.head,
            allow_ocr=False, output_language="pt-BR",
        )
        self.assertEqual("pt-BR", context["output_language"])
        plan = freeze(
            context, self.repo, risk_profile="R3", concerns=["security"],
            task_available=True, isolated_tasks=True,
        )
        self.assertEqual("pt-BR", plan["output_language"])


if __name__ == "__main__":
    unittest.main()
