"""Execute the Review prepare/validate contract in separate OS processes.

These tests exercise the reference adapter's binding, not host authorization
or authentication of a receipt held by a compromised orchestrator.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "adapters" / "review" / "run_review.py"
from review_execution_fixture import NATIVE_FLAGS, native_record


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=repo, stderr=subprocess.DEVNULL
    ).decode("utf-8").strip()


class CrossProcessReviewBindingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.repo = self.home / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.name", "Fixture")
        git(self.repo, "config", "user.email", "fixture@example.invalid")
        (self.repo / "service.py").write_text("value = 1\n", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "checkout", "-qb", "change")
        (self.repo / "service.py").write_text("value = 2\n", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "change")
        self.head = git(self.repo, "rev-parse", "HEAD")
        self.context_file = self.home / "context.json"
        self.evidence_file = self.home / "evidence.json"

    def call(self, *arguments: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(RUNNER), "--repo", str(self.repo), *arguments],
            cwd=self.repo, capture_output=True, text=True, timeout=30,
            check=False,
        )

    def prepare(self):
        process = self.call(
            "--no-ocr", "--from", self.base, "--to", self.head,
            *NATIVE_FLAGS, "--risk-profile", "R3", "--concern", "security",
            "--prepare-only", "--out", str(self.context_file),
        )
        self.assertEqual(0, process.returncode, process.stderr + process.stdout)
        receipt = json.loads(process.stdout)
        context = json.loads(self.context_file.read_text(encoding="utf-8"))
        self.assertEqual(64, len(receipt["context_sha256"]))
        self.assertNotIn("context_sha256", context)
        return context, receipt["context_sha256"]

    def evidence(self, context):
        proof = {
            **native_record(context["team_plan"]),
            "review_status": "PASS", "review_profile": "advisory",
            "target": context["target"],
            "changed_files": context["changed_files"],
            "reviewed_files": context["changed_files"],
            "unreviewed_files": [], "coverage_status": "complete",
            "blocking_findings": [], "unresolved_questions": [],
            "review_id": context["team_plan"]["review_id"],
            "risk_profile": "R3", "execution_mode": "native-solo",
        }
        self.evidence_file.write_text(json.dumps(proof), encoding="utf-8")

    def validate(self, receipt: str | None):
        args = [
            "--validate-evidence", str(self.evidence_file),
            "--context", str(self.context_file),
        ]
        if receipt is not None:
            args += ["--expected-context-sha256", receipt]
        return self.call(*args)

    def test_valid_receipt_accepts_native_r3_review(self):
        context, trusted_receipt = self.prepare()
        self.evidence(context)
        result = self.validate(trusted_receipt)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        outcome = json.loads(result.stdout)
        self.assertEqual("PASS", outcome["review_status"])
        self.assertEqual(trusted_receipt, outcome["review_evidence"]["context_sha256"])

    def test_reference_runner_rejects_unverified_continuity_even_with_full_path_claim(self):
        context, receipt = self.prepare()
        self.assertFalse(context["continuity_supported"])
        self.evidence(context)
        evidence = json.loads(self.evidence_file.read_text())
        evidence["continuity"] = {
            "prior_evidence_refs": ["untrusted-record"],
            "reused_files": context["changed_files"],
        }
        self.evidence_file.write_text(json.dumps(evidence), encoding="utf-8")
        result = self.validate(receipt)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("full current review required", result.stdout + result.stderr)

    def test_frozen_context_cannot_accept_unverified_later_round(self):
        context, receipt = self.prepare()
        self.evidence(context)
        evidence = json.loads(self.evidence_file.read_text())
        evidence["review_round"] = 2
        evidence["continuity_verified"] = True
        self.evidence_file.write_text(json.dumps(evidence))
        result = self.validate(receipt)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("verified continuity", result.stdout + result.stderr)

    def test_trusted_prior_receipt_enables_cumulative_review_across_processes(self):
        source = "a" * 64
        def prepare(head, *extra):
            result = self.call("--no-ocr", "--no-security-audit", "--from", self.base, "--to", head,
                *NATIVE_FLAGS, "--risk-profile", "R3", "--concern", "security", "--prepare-only",
                "--out", str(self.context_file), "--source-basis-sha256", source, *extra)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            return json.loads(self.context_file.read_text()), json.loads(result.stdout)["context_sha256"]
        context, receipt = prepare(self.head)
        self.evidence(context)
        prior = json.loads(self.evidence_file.read_text())
        prior["reuse_basis"] = {"service.py": {"dependencies": ["service.py"], "rationale": "source inspected"}}
        self.evidence_file.write_text(json.dumps(prior))
        first = self.validate(receipt)
        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        first = json.loads(first.stdout)
        prior_file = self.home / "prior.json"
        prior_file.write_text(json.dumps(first["review_evidence"]))
        (self.repo / "extra.py").write_text("extra = 1\n")
        git(self.repo, "add", "extra.py")
        git(self.repo, "commit", "-qm", "next round")
        head = git(self.repo, "rev-parse", "HEAD")
        args = ("--prior-evidence", str(prior_file), "--expected-prior-sha256", first["review_evidence_sha256"])
        context, receipt = prepare(head, *args, "--review-round", "2")
        self.assertTrue(context["continuity_supported"])
        self.assertEqual(["extra.py"], context["review_required_files"])
        self.evidence(context)
        current = json.loads(self.evidence_file.read_text())
        frozen = context["continuity_plan"]
        current["reviewed_files"] = ["extra.py"]
        current["reuse_basis"] = {"service.py": {"dependencies": ["service.py", "extra.py"],
                                                 "rationale": "source and new interaction inspected"}}
        current["continuity"] = {"prior_evidence_refs": [first["review_evidence_sha256"]],
            "investigation_target": frozen["investigation_target"], "reused_files": ["service.py"],
            "reused_obligations": {"service.py": {"rationale": "new source interaction checked",
                                                   "source_refs": ["extra.py"]}},
            "invalidated_evidence": {}, "finding_reconciliation": {}}
        self.evidence_file.write_text(json.dumps(current))
        result = self.validate(receipt)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("PASS", json.loads(result.stdout)["review_status"])
        prior_file.write_text(json.dumps({**first["review_evidence"], "review_id": "tampered"}))
        fallback, _ = prepare(head, *args)
        self.assertFalse(fallback["continuity_supported"])
        self.assertEqual(["extra.py", "service.py"], fallback["review_required_files"])

    def test_contradictory_pass_and_omitted_candidate_are_rejected(self):
        context, receipt = self.prepare()
        self.evidence(context)
        evidence = json.loads(self.evidence_file.read_text())
        candidate = {"finding_id": "C1", "severity": "high", "blocking": True}
        import hashlib
        digest = hashlib.sha256(json.dumps(candidate, sort_keys=True,
                                separators=(",", ":")).encode()).hexdigest()
        evidence["raw_findings"] = [candidate]
        evidence["finding_dispositions"] = {"C1": "confirmed"}
        evidence["independent_verification"]["candidate_verifications"] = [{
            "finding_id": "C1", "candidate_digest": digest,
            "verification_status": "confirmed", "location": "service.py:1",
            "source_evidence": "Fixture inspected source"}]
        blocker = {"id": "F1", "raw_source_ids": ["C1"],
                   "blocks_review": True, "lead_confirmed": True,
                   "verification_status": "confirmed"}
        for findings in ([blocker], []):
            with self.subTest(findings=findings):
                evidence["findings"] = findings
                self.evidence_file.write_text(json.dumps(evidence))
                outcome = self.validate(receipt)
                self.assertEqual(2, outcome.returncode, outcome.stdout + outcome.stderr)
        evidence["findings"] = [{**blocker, "blocks_review": False}]
        self.evidence_file.write_text(json.dumps(evidence))
        outcome = self.validate(receipt)
        self.assertEqual(0, outcome.returncode, outcome.stdout + outcome.stderr)

    def test_no_trusted_receipt_refuses_validation(self):
        context, _ = self.prepare()
        self.evidence(context)
        outcome = self.validate(None)
        self.assertEqual(2, outcome.returncode)
        self.assertIn("--expected-context-sha256", outcome.stderr)

    def test_erased_team_plan_cannot_downgrade_risk(self):
        context, trusted_receipt = self.prepare()
        self.evidence(context)
        context.pop("team_plan")
        self.context_file.write_text(json.dumps(context), encoding="utf-8")
        outcome = self.validate(trusted_receipt)
        self.assertEqual(2, outcome.returncode)
        self.assertIn("digest mismatch", json.loads(outcome.stdout)["reason"])

    def test_same_git_diff_but_new_execution_invalidates_old_receipt(self):
        context, old_receipt = self.prepare()
        second_context, new_receipt = self.prepare()
        self.assertEqual(context["changed_files"], second_context["changed_files"])
        self.assertNotEqual(old_receipt, new_receipt)
        self.evidence(second_context)
        outcome = self.validate(old_receipt)
        self.assertEqual(2, outcome.returncode)
        self.assertIn("digest mismatch", json.loads(outcome.stdout)["reason"])

    def test_malformed_receipt_fails_closed(self):
        context, _ = self.prepare()
        self.evidence(context)
        outcome = self.validate("not-a-valid-sha256")
        self.assertEqual(2, outcome.returncode)
        self.assertIn("trusted expected context digest", json.loads(outcome.stdout)["reason"])

    def test_cli_later_round_without_continuity_cannot_undersize_first_review(self):
        process = self.call(
            "--no-ocr", "--from", self.base, "--to", self.head,
            *NATIVE_FLAGS, "--risk-profile", "R3",
            "--concern", "correctness", "--concern", "security",
            "--review-round", "2", "--round-risk-profile", "R1",
            "--round-risk-rationale", "Declared later round without prior review",
            "--round-concern", "correctness",
            "--prepare-only", "--out", str(self.context_file),
        )
        self.assertNotEqual(0, process.returncode)
        self.assertIn("continuity", process.stdout + process.stderr)


if __name__ == "__main__":
    unittest.main()
