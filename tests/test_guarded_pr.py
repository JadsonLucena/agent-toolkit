"""Integration tests for signed, trusted GitHub PR preflight and remote verification."""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters" / "github"))
import guarded_pr as gate  # noqa: E402
from review_execution_fixture import native_record
from execution_evidence import CONCERN_ROLES


def git(cwd: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, stderr=subprocess.DEVNULL).decode().strip()


@unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is required for SSHSIG integration tests")
class GuardedPRTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.remote = self.root / "remote.git"
        git(self.root, "init", "-q", "--bare", str(self.remote))
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.name", "Test User")
        git(self.repo, "config", "user.email", "test@example.invalid")
        (self.repo / "app.py").write_text("value = 1\n")
        git(self.repo, "add", "app.py")
        git(self.repo, "commit", "-q", "-m", "base")
        git(self.repo, "branch", "-m", "main")
        git(self.repo, "remote", "add", "origin", str(self.remote))
        git(self.repo, "push", "-q", "origin", "main")
        self.base = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "checkout", "-q", "-b", "feature")
        (self.repo / "app.py").write_text("value = 2\n")
        (self.repo / "test_app.py").write_text("assert 2 == 2\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "change")
        git(self.repo, "push", "-q", "origin", "feature")
        self.head = git(self.repo, "rev-parse", "HEAD")
        self.review_paths = ["app.py", "test_app.py"]
        self.reviewer = "reviewer@example.invalid"
        self.evidence = self.root / "review.json"
        self.signature = self.root / "review.json.sig"
        self.check_policy = self.root / "trusted-policy.json"
        self.allowed_signers = self.root / "trusted-signers"
        self.key = self.root / "reviewer-ed25519"
        self.body = self.root / "pr.md"
        self.body.write_text("# PR\n")
        subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(self.key)],
            check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.allowed_signers.write_text(self.reviewer + " " + (self.root / "reviewer-ed25519.pub").read_text())
        self.write_policy()
        self.write_evidence()

    def write_policy(self, *, fail: str | None = None, **changes):
        def cmd(name: str):
            script = "import sys;sys.exit(1)" if fail == name else "print('ok')"
            return [sys.executable, "-c", script]
        value = {
            "schema_version": 1, "github_repository": "org/repo",
            "remote_url": str(self.remote), "allowed_signers_file": str(self.allowed_signers),
            "reviewers": [self.reviewer],
            "checks": {"lint": cmd("lint"), "tests": cmd("tests")},
        }
        value.update(changes)
        self.check_policy.write_text(json.dumps(value))
        return value

    def write_evidence(self, *, sign=True, omit=(), **changes):
        value = {
            "repository": "org/repo", "review_profile": "gate", "review_status": "PASS",
            "coverage_status": "complete", "reviewer": self.reviewer,
            "reviewer_independent": True,
            "target": {"base_sha": self.base, "head_sha": self.head},
            "changed_files": self.review_paths, "reviewed_files": self.review_paths,
            "unreviewed_files": [], "blocking_findings": [], "unresolved_questions": [],
        }
        value.update(native_record({
            "review_id": "signed-fixture", "risk_profile": "R1",
            "risk_rationale": "Fixture: local value change",
            "capabilities": {"task_available": False, "isolated_tasks": False, "direct_peer_supported": False},
            "capability_evidence": "Fixture native runtime", "review_profile": "gate",
            "n_justification": {"distinct_concerns": [], "selected": 0, "minimum": 0, "maximum": 1},
            "omitted_roles": {role: "No distinct concern" for role in CONCERN_ROLES.values()},
            "changed_files": self.review_paths,
            "round_risk_profile": "R1", "round_concerns": [],
            "round_risk_rationale": "Fixture: local value change",
            "cumulative_concerns": [],
        }))
        value.update(changes)
        for field in omit:
            del value[field]
        self.evidence.write_text(json.dumps(value, sort_keys=True))
        if sign:
            self.signature.unlink(missing_ok=True)
            subprocess.run(
                ["ssh-keygen", "-Y", "sign", "-f", str(self.key), "-n",
                 gate.SIGNATURE_NAMESPACE, str(self.evidence)],
                check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
        return value

    def preflight(self):
        return gate.guard(self.repo, "main", "feature", self.evidence, self.signature, self.check_policy)

    def test_repository_check_manifest_matches_ci_commands(self):
        import shlex

        checks = gate.read_checks(gate.load_json(ROOT / ".github" / "toolkit-pr-checks.json"))
        workflow = (ROOT / ".github" / "workflows" / "toolkit-validation.yml").read_text()
        # This workflow intentionally uses one plain shell command per run step.
        # Fail closed if the workflow evolves; this is not a general YAML parser.
        expected = []
        named_steps = 0
        for line in workflow.splitlines():
            stripped = line.strip()
            if stripped.startswith("- name:"):
                named_steps += 1
            if stripped.startswith("- run:"):
                stripped = stripped[2:]
            if not stripped.startswith("run:"):
                continue
            command = stripped.removeprefix("run:").strip()
            self.assertTrue(command and command[0] not in "|>\"'" and not command.endswith("\\"),
                            "unsupported CI run syntax: reconcile full check manifest")
            expected.append(tuple(shlex.split(command)))
        self.assertEqual(named_steps, len(expected), "unsupported CI step grammar: reconcile manifest")
        self.assertTrue({"lint", "tests"} <= set(checks))
        self.assertEqual(expected, [tuple(argv) for argv in checks.values()])

    def test_signed_review_with_trusted_checks_passes(self):
        result = self.preflight()
        self.assertEqual(self.head, result["head_sha"])
        self.assertEqual(self.reviewer, result["reviewer"])
        self.assertTrue(result["signed_review_verified"])
        self.assertEqual({"lint", "tests"}, set(result["checks_passed"]))
        self.assertEqual(self.review_paths, result["changed_files"])

    def test_signed_pass_requires_explicit_finding_inventories(self):
        for field in ("findings", "blocking_findings"):
            with self.subTest(field=field):
                self.write_evidence(omit=(field,))
                with self.assertRaisesRegex(gate.GateError, field):
                    self.preflight()

    def test_signed_pass_with_confirmed_blocker_or_omitted_candidate_is_blocked(self):
        candidate = {"finding_id": "C1", "severity": "high", "blocking": True}
        blocker = {"id": "F1", "raw_source_ids": ["C1"],
                   "verification_status": "confirmed", "lead_confirmed": True,
                   "blocks_review": True, "disposition": "fix"}
        for findings in ([blocker], []):
            with self.subTest(findings=findings):
                self.write_evidence(raw_findings=[candidate],
                                    finding_dispositions={"C1": "confirmed"},
                                    findings=findings)
                with self.assertRaises(gate.GateError):
                    self.preflight()

    def test_signed_pass_without_execution_metadata_is_blocked(self):
        self.write_evidence(risk_profile=None)
        with self.assertRaisesRegex(gate.GateError, "risk_profile"):
            self.preflight()

    def test_signed_pass_with_native_bypass_is_blocked(self):
        self.write_evidence(
            risk_profile="R3",
            round_risk_profile="R3",
            round_concerns=["security"],
            round_risk_rationale="Fixture: isolated R3 review",
            cumulative_concerns=["security"],
            capabilities={"task_available": True, "isolated_tasks": True, "direct_peer_supported": False},
            n_justification={"distinct_concerns": ["security"], "selected": 0,
                             "minimum": 3, "maximum": 5},
            investigations=[{
                "concern": "security", "scenario": "Fixture change and regression",
                "source_refs": [{"path": "app.py", "location": "line 1"}],
                "expected_behavior": "Fixture value remains in accepted range",
                "observed_behavior": "Fixture source changes value from 1 to 2",
                "counterevidence": "Fixture compares changed assertion with source",
                "assessment": "supported", "limitations": [],
            }],
        )
        with self.assertRaisesRegex(gate.GateError, "specialist allocation"):
            self.preflight()

    def test_signed_pass_without_material_investigation_is_blocked(self):
        self.write_evidence(investigations=[])
        with self.assertRaisesRegex(gate.GateError, "material investigations"):
            self.preflight()

    def test_signed_advisory_pass_never_satisfies_pre_pr_gate(self):
        self.write_evidence(review_profile="advisory")
        with self.assertRaisesRegex(gate.GateError, "gate"):
            self.preflight()

    def test_signed_continuity_without_protected_chain_is_rejected(self):
        self.write_evidence(continuity={
            "prior_evidence_refs": ["untrusted-record"],
            "reused_files": self.review_paths,
        })
        with self.assertRaisesRegex(gate.GateError, "full current review required"):
            self.preflight()

    def test_signed_prior_pass_supports_cumulative_gate_and_rejects_tampering(self):
        source = "a" * 64
        prior = self.write_evidence(source_basis_sha256=source,
            reuse_basis={"app.py": {"dependencies": ["app.py"], "rationale": "source inspected"}})
        previous_head = self.head
        prior_path, signature = self.root / "prior.json", self.root / "prior.json.sig"
        shutil.copyfile(self.evidence, prior_path)
        shutil.copyfile(self.signature, signature)
        ref = gate.digest(prior)
        self.write_policy(source_basis_sha256=source,
            continuity_records={ref: {"evidence": str(prior_path), "signature": str(signature)}})
        (self.repo / "test_app.py").write_text("assert 2 == 2  # corrected test\n")
        git(self.repo, "add", "test_app.py")
        git(self.repo, "commit", "-qm", "next round")
        git(self.repo, "push", "-q", "origin", "feature")
        self.head = git(self.repo, "rev-parse", "HEAD")
        investigations = [{**item, "source_refs": [{"path": "test_app.py", "location": "line 1"}]}
                          for item in prior["investigations"]]
        self.write_evidence(review_id="signed-fixture-next", source_basis_sha256=source,
            reviewed_files=["test_app.py"], investigations=investigations,
            reuse_basis={"app.py": {"dependencies": ["app.py", "test_app.py"],
                                    "rationale": "source and new test inspected"}},
            continuity={"prior_evidence_refs": [ref],
                        "investigation_target": {"from_sha": previous_head, "to_sha": self.head,
                                                 "delta_files": ["test_app.py"]},
                        "reused_files": ["app.py"], "reused_obligations": {"app.py": {
                            "rationale": "affected test and unchanged application contract reconciled",
                            "source_refs": ["test_app.py"]}},
                        "invalidated_evidence": {}, "finding_reconciliation": {}})
        outcome = self.preflight()
        self.assertEqual(self.head, outcome["head_sha"])
        self.assertTrue(outcome["signed_review_verified"])
        original_signature = signature.read_bytes()
        signature.write_bytes(b"invalid signature")
        with self.assertRaisesRegex(gate.GateError, "signature"):
            self.preflight()
        signature.write_bytes(original_signature)
        prior_path.write_text(json.dumps({**prior, "review_id": "tampered"}))
        with self.assertRaisesRegex(gate.GateError, "receipt mismatch"):
            self.preflight()
        prior_path.write_bytes(self.evidence.read_bytes())  # different signed record must not replace the prior
        with self.assertRaises(gate.GateError):
            self.preflight()

    def test_legacy_missing_profile_never_satisfies_pre_pr_gate(self):
        self.write_evidence(review_profile=None)
        with self.assertRaisesRegex(gate.GateError, "gate"):
            self.preflight()

    def test_nonmaterial_questions_with_explicit_material_false_are_not_gate_blockers(self):
        self.write_evidence(unresolved_questions=[{
            "question": "Noncritical naming preference", "material": False,
        }])
        outcome = self.preflight()
        self.assertEqual(self.head, outcome["head_sha"])

    def test_forged_pass_without_signature_is_blocked(self):
        self.write_evidence(review_status="FAIL", sign=True)
        self.write_evidence(review_status="PASS", sign=False)
        with self.assertRaisesRegex(gate.GateError, "signature"):
            self.preflight()

    def test_signature_of_different_ssh_key_is_blocked(self):
        other = self.root / "attacker"
        subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(other)],
            check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.signature.unlink(missing_ok=True)
        subprocess.run(
            ["ssh-keygen", "-Y", "sign", "-f", str(other), "-n",
             gate.SIGNATURE_NAMESPACE, str(self.evidence)],
            check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        with self.assertRaisesRegex(gate.GateError, "signature"):
            self.preflight()

    def test_incomplete_review_is_blocked(self):
        self.write_evidence(review_status="INCOMPLETE")
        with self.assertRaisesRegex(gate.GateError, "not PASS"):
            self.preflight()

    def test_self_attestation_flag_false_is_blocked(self):
        self.write_evidence(reviewer_independent=False)
        with self.assertRaisesRegex(gate.GateError, "independent-review"):
            self.preflight()

    def test_reviewer_cannot_match_commit_author(self):
        self.allowed_signers.write_text(
            self.allowed_signers.read_text() + "test@example.invalid " +
            (self.root / "reviewer-ed25519.pub").read_text()
        )
        self.write_policy(reviewers=[self.reviewer, "test@example.invalid"])
        self.write_evidence(reviewer="test@example.invalid")
        with self.assertRaisesRegex(gate.GateError, "also a change author"):
            self.preflight()

    def test_stale_sha_is_blocked(self):
        self.write_evidence(target={"base_sha": self.base, "head_sha": self.base})
        with self.assertRaisesRegex(gate.GateError, "another head/base"):
            self.preflight()

    def test_partial_coverage_is_blocked(self):
        self.write_evidence(reviewed_files=["app.py"])
        with self.assertRaisesRegex(gate.GateError, "coverage does not match"):
            self.preflight()

    def test_unreported_change_is_blocked(self):
        self.write_evidence(changed_files=["app.py"])
        with self.assertRaisesRegex(gate.GateError, "coverage does not match"):
            self.preflight()

    def test_material_unresolved_issue_is_blocked(self):
        self.write_evidence(unresolved_questions=["unresolved financial integrity"])
        with self.assertRaisesRegex(gate.GateError, "unresolved"):
            self.preflight()

    def test_missing_trusted_required_check_is_blocked(self):
        self.write_policy(checks={"lint": [sys.executable, "-c", "pass"]})
        with self.assertRaisesRegex(gate.GateError, "lint and tests"):
            self.preflight()

    def test_changed_repository_manifest_cannot_weaken_checks(self):
        (self.repo / ".github").mkdir()
        (self.repo / ".github" / "toolkit-pr-checks.json").write_text(
            json.dumps({"checks": {"lint": ["true"], "tests": ["true"]}})
        )
        with self.assertRaisesRegex(gate.GateError, "differs from protected"):
            self.preflight()

    def test_trust_policy_cannot_be_provided_inside_repo(self):
        local = self.repo / "untrusted.json"
        local.write_text(self.check_policy.read_text())
        with self.assertRaisesRegex(gate.GateError, "outside the target"):
            gate.guard(self.repo, "main", "feature", self.evidence, self.signature, local)

    def test_trusted_checks_do_not_inherit_host_credentials(self):
        script = (
            "import os; "
            "assert 'GH_TOKEN' not in os.environ; "
            "assert 'AWS_SECRET_ACCESS_KEY' not in os.environ; "
            "assert 'GITHUB_TOKEN' not in os.environ; "
            "assert 'PATH' in os.environ; "
            "assert os.path.isdir(os.environ['HOME']); "
            "assert os.environ['HOME'] != os.environ.get('ORIGINAL_HOME')"
        )
        self.write_policy(checks={
            "lint": [sys.executable, "-c", script],
            "tests": [sys.executable, "-c", script],
        })
        with patch.dict(os.environ, {
            "GH_TOKEN": "private-test-value",
            "GITHUB_TOKEN": "another-private-test-value",
            "AWS_SECRET_ACCESS_KEY": "test-secret",
            "ORIGINAL_HOME": os.environ.get("HOME", ""),
        }):
            outcome = self.preflight()
        self.assertEqual({"lint", "tests"}, set(outcome["checks_passed"]))

    def test_failed_lint_blocks(self):
        self.write_policy(fail="lint")
        with self.assertRaisesRegex(gate.GateError, "failed"):
            self.preflight()

    def test_failed_tests_block(self):
        self.write_policy(fail="tests")
        with self.assertRaisesRegex(gate.GateError, "failed"):
            self.preflight()

    def test_applicable_protected_build_and_type_checks_execute(self):
        checks = {name: [sys.executable, "-c", "pass"]
                  for name in ("lint", "tests", "build", "typecheck")}
        self.write_policy(checks=checks)
        result = self.preflight()
        self.assertEqual(set(checks), set(result["checks_passed"]))

    def test_failed_applicable_protected_build_blocks(self):
        checks = {name: [sys.executable, "-c", "pass"]
                  for name in ("lint", "tests")}
        checks["build"] = [sys.executable, "-c", "raise SystemExit(1)"]
        self.write_policy(checks=checks)
        with self.assertRaisesRegex(gate.GateError, "failed"):
            self.preflight()

    def test_dirty_worktree_blocks(self):
        (self.repo / "untracked.txt").write_text("new")
        with self.assertRaisesRegex(gate.GateError, "dirty"):
            self.preflight()

    def test_remote_base_mismatch_blocks(self):
        git(self.remote, "update-ref", "refs/heads/main", self.head)
        with self.assertRaisesRegex(gate.GateError, "remote base"):
            self.preflight()

    def test_unpublished_head_blocks(self):
        (self.repo / "app.py").write_text("value = 3\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "unpublished")
        with self.assertRaisesRegex(gate.GateError, "remote head"):
            self.preflight()

    def test_remote_ref_suffix_collision_is_rejected(self):
        git(self.remote, "update-ref", "refs/heads/x/feature", self.head)
        git(self.remote, "update-ref", "refs/heads/feature", self.base)
        with self.assertRaisesRegex(gate.GateError, "remote head"):
            self.preflight()

    def test_remote_head_uses_portable_ls_remote_args(self):
        original = gate.git
        calls = []

        def observed(repo, *args):
            if "ls-remote" in args:
                calls.append(args)
                self.assertNotIn("--branches", args)
                self.assertNotIn("--heads", args)
            return original(repo, *args)

        with patch.object(gate, "git", side_effect=observed):
            gate.remote_head(self.repo, "origin", "feature", self.head, "head")
        self.assertTrue(calls)
        self.assertEqual(
            ("ls-remote", "origin", "refs/heads/feature"), calls[0],
        )

    def test_expired_signer_at_end_of_checks_blocks_even_with_unchanged_bytes(self):
        original = gate.verify_signature
        verified = []

        def simulated_expiry(evidence, signature, reviewer, signers, repo):
            verified.append((evidence, signature))
            if len(verified) == 2:
                raise gate.GateError("review evidence signature is invalid or signer is unauthorized")
            return original(evidence, signature, reviewer, signers, repo)

        with patch.object(gate, "verify_signature", side_effect=simulated_expiry):
            with self.assertRaisesRegex(gate.GateError, "signature"):
                self.preflight()
        self.assertEqual(2, len(verified))
        self.assertEqual(verified[0], verified[1])

    def planned_publication(self, plan, mock_invoke):
        from adapters.github import planned_pr
        event = {"base_ref": "main", "head_ref": "feature", "repository_ref": "fixture"}
        with patch.object(planned_pr, "guarded_pr", gate), patch.object(
                gate, "invoke", side_effect=mock_invoke):
            return planned_pr.publish_planned_pr(
                plan, event, repository_binding=lambda *_: "org/repo",
                observe_pr=lambda event, outcome: {**event, "remote_pr_ref": outcome["created_pr_url"]},
                repo=self.repo, base_ref="main", head_ref="feature", evidence_path=self.evidence,
                signature_path=self.signature, trust_policy_path=self.check_policy,
                title="Add feature", body_file=self.body)

    def test_final_plan_authorization_cannot_outlive_signer_validity(self):
        original = gate.verify_signature
        checked = []
        expired = False
        plan = Mock()

        def authorize(*args):
            nonlocal expired
            if plan.authorize_pr.call_count == 2:
                expired = True
            return {"repository": "fixture", "base_sha": self.base, "head_sha": self.head}

        def verify(evidence, signature, reviewer, signers, repo):
            checked.append((evidence, signature))
            if expired:
                raise gate.GateError("review evidence signature is invalid or signer is unauthorized")
            return original(evidence, signature, reviewer, signers, repo)

        plan.authorize_pr.side_effect = authorize
        seen, mock_invoke = self.gh_mock()
        with patch.object(gate, "verify_signature", side_effect=verify):
            outcome = self.planned_publication(plan, mock_invoke)
        self.assertEqual("blocked", outcome["status"])
        self.assertIn("signer is unauthorized", outcome["reason"])
        self.assertEqual(2, plan.authorize_pr.call_count)
        self.assertEqual(4, len(checked))
        self.assertTrue(all(pair == checked[0] for pair in checked))
        self.assertEqual([], seen)
        plan.confirm_pr.assert_not_called()

    def test_final_plan_authorization_cannot_replace_frozen_trust_inputs(self):
        for path in (self.evidence, self.signature, self.check_policy, self.allowed_signers):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                plan = Mock()

                def authorize(*args):
                    if plan.authorize_pr.call_count == 2:
                        path.write_bytes(original + b" ")
                    return {"repository": "fixture", "base_sha": self.base, "head_sha": self.head}

                plan.authorize_pr.side_effect = authorize
                seen, mock_invoke = self.gh_mock()
                try:
                    outcome = self.planned_publication(plan, mock_invoke)
                    self.assertEqual("blocked", outcome["status"])
                    self.assertIn("changed during verification", outcome["reason"])
                    self.assertEqual([], seen)
                    plan.confirm_pr.assert_not_called()
                finally:
                    path.write_bytes(original)

    def test_final_authorization_and_signed_review_allow_publication_when_current(self):
        plan = Mock()
        plan.authorize_pr.return_value = {
            "repository": "fixture", "base_sha": self.base, "head_sha": self.head}
        seen, mock_invoke = self.gh_mock()
        with patch.object(gate, "run_checks", wraps=gate.run_checks) as checks:
            outcome = self.planned_publication(plan, mock_invoke)
        self.assertEqual("passed", outcome["status"])
        self.assertTrue(outcome["plan_confirmed"])
        self.assertEqual(["create", "verify"], seen)
        self.assertEqual(2, plan.authorize_pr.call_count)
        checks.assert_called_once()
        plan.confirm_pr.assert_called_once()

    def test_nested_remote_branch_matches_only_exact_ref(self):
        git(self.remote, "update-ref", "refs/heads/x/feature", self.head)
        gate.remote_head(self.repo, "origin", "x/feature", self.head, "head")

    def test_fifo_evidence_is_rejected_without_waiting_for_writer(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO unavailable")
        fifo = self.root / "review.fifo"
        os.mkfifo(fifo)
        with self.assertRaisesRegex(gate.GateError, "regular file"):
            gate.guard(self.repo, "main", "feature", fifo, self.signature, self.check_policy)

    def test_symlinked_review_evidence_is_rejected(self):
        alias = self.root / "review-alias.json"
        alias.symlink_to(self.evidence)
        with self.assertRaisesRegex(gate.GateError, "file unavailable"):
            gate.guard(self.repo, "main", "feature", alias, self.signature, self.check_policy)

    def test_byte_changes_during_checks_invalidate_signed_evidence(self):
        def mutate(_state, _timeout):
            # Same semantic JSON, different signed bytes.
            self.evidence.write_bytes(self.evidence.read_bytes() + b" ")
            return ["lint", "tests"]

        with patch.object(gate, "run_checks", side_effect=mutate):
            with self.assertRaisesRegex(gate.GateError, "changed during verification"):
                self.preflight()

    def test_signature_swap_during_checks_blocks(self):
        def mutate(_state, _timeout):
            self.signature.write_bytes(self.signature.read_bytes() + b" ")
            return ["lint", "tests"]

        with patch.object(gate, "run_checks", side_effect=mutate):
            with self.assertRaisesRegex(gate.GateError, "changed during verification"):
                self.preflight()

    def gh_mock(self, *, wrong_head=False, wrong_draft=False, commands=None):
        seen = []
        original = gate.invoke

        def intercepted(argv, cwd, timeout=300, *, env=None):
            if argv[:3] == ["gh", "pr", "create"]:
                seen.append("create")
                if commands is not None:
                    commands.append(argv)
                return "https://github.com/org/repo/pull/99"
            if argv[:2] == ["gh", "api"]:
                seen.append("verify")
                return json.dumps({
                    "number": 99, "html_url": "https://github.com/org/repo/pull/99",
                    "state": "open", "draft": wrong_draft, "title": "Add feature",
                    "base": {"sha": self.base, "ref": "main",
                             "repo": {"full_name": "org/repo"}},
                    "head": {"sha": self.base if wrong_head else self.head,
                             "ref": "feature", "repo": {"full_name": "org/repo"}},
                })
            return original(argv, cwd, timeout, env=env)
        return seen, intercepted

    def cli(self, *extra):
        return [
            "--repo", str(self.repo), "--base", "main", "--head", "feature",
            "--evidence", str(self.evidence), "--signature", str(self.signature),
            "--trust-policy", str(self.check_policy), *extra,
        ]

    def test_remote_creation_requires_verification(self):
        commands = []
        seen, mock = self.gh_mock(commands=commands)
        with patch.object(gate, "invoke", side_effect=mock):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = gate.main(self.cli("--create", "--title", "Add feature",
                                        "--body-file", str(self.body)))
        self.assertEqual(0, rc)
        self.assertEqual(["create", "verify"], seen)
        self.assertEqual("org/repo", commands[0][commands[0].index("--repo") + 1])
        result = json.loads(out.getvalue())
        self.assertEqual("passed", result["status"])
        self.assertTrue(result["remote_verified"])
        self.assertEqual(99, result["pr_number"])

    def test_wrong_remote_pr_sha_is_created_unverified(self):
        seen, mock = self.gh_mock(wrong_head=True)
        with patch.object(gate, "invoke", side_effect=mock):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = gate.main(self.cli("--create", "--title", "Add feature",
                                        "--body-file", str(self.body)))
        self.assertEqual(3, rc)
        self.assertEqual(["create", "verify"], seen)
        self.assertEqual("created_unverified", json.loads(out.getvalue())["status"])

    def test_wrong_remote_draft_is_created_unverified(self):
        seen, mock = self.gh_mock(wrong_draft=True)
        with patch.object(gate, "invoke", side_effect=mock):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = gate.main(self.cli("--create", "--title", "Add feature",
                                        "--body-file", str(self.body)))
        self.assertEqual(3, rc)
        self.assertEqual("created_unverified", json.loads(out.getvalue())["status"])

    def test_blocked_preflight_never_calls_github(self):
        self.write_policy(fail="tests")
        seen, mock = self.gh_mock()
        with patch.object(gate, "invoke", side_effect=mock):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = gate.main(self.cli("--create", "--title", "Add feature",
                                        "--body-file", str(self.body)))
        self.assertEqual(2, rc)
        self.assertEqual([], seen)
        self.assertEqual("blocked", json.loads(out.getvalue())["status"])

    def run_cli(self, argv, mock):
        out = io.StringIO()
        with patch.object(gate, "invoke", side_effect=mock):
            with contextlib.redirect_stdout(out):
                rc = gate.main(argv)
        return rc, out.getvalue()

    def draft_cli(self, *extra):
        return [
            "--repo", str(self.repo), "--base", "main", "--head", "feature",
            "--trust-policy", str(self.check_policy), "--draft", *extra,
        ]

    def test_draft_without_review_is_blocked_before_remote_creation(self):
        seen, mock = self.gh_mock(wrong_draft=True)
        rc, raw = self.run_cli(self.draft_cli(
            "--create", "--title", "Add feature", "--body-file", str(self.body),
        ), mock)
        self.assertEqual(2, rc)
        self.assertEqual([], seen)
        self.assertIn("all PRs including Draft require", json.loads(raw)["reason"])

    def test_draft_cannot_use_unsigned_review_evidence(self):
        seen, mock = self.gh_mock(wrong_draft=True)
        rc, raw = self.run_cli(self.draft_cli(
            "--evidence", str(self.evidence),
            "--create", "--title", "Add feature", "--body-file", str(self.body),
        ), mock)
        self.assertEqual(2, rc)
        self.assertEqual([], seen)
        self.assertIn("--signature", json.loads(raw)["reason"])

    def test_draft_cannot_use_signature_without_evidence(self):
        seen, mock = self.gh_mock(wrong_draft=True)
        rc, raw = self.run_cli(self.draft_cli(
            "--signature", str(self.signature),
            "--create", "--title", "Add feature", "--body-file", str(self.body),
        ), mock)
        self.assertEqual(2, rc)
        self.assertEqual([], seen)
        self.assertIn("--evidence", json.loads(raw)["reason"])

    def test_draft_with_failed_review_is_blocked(self):
        self.write_evidence(review_status="FAIL")
        seen, mock = self.gh_mock(wrong_draft=True)
        rc, raw = self.run_cli(self.cli(
            "--draft", "--create", "--title", "Add feature", "--body-file", str(self.body),
        ), mock)
        self.assertEqual(2, rc)
        self.assertEqual([], seen)
        self.assertIn("not PASS", json.loads(raw)["reason"])

    def test_draft_with_stale_review_is_blocked(self):
        self.write_evidence(target={"base_sha": self.base, "head_sha": self.base})
        seen, mock = self.gh_mock(wrong_draft=True)
        rc, raw = self.run_cli(self.cli(
            "--draft", "--create", "--title", "Add feature", "--body-file", str(self.body),
        ), mock)
        self.assertEqual(2, rc)
        self.assertEqual([], seen)
        self.assertIn("another head/base", json.loads(raw)["reason"])

    def test_failed_checks_block_signed_draft(self):
        self.write_policy(fail="tests")
        seen, mock = self.gh_mock(wrong_draft=True)
        rc, raw = self.run_cli(self.cli(
            "--draft", "--create", "--title", "Add feature", "--body-file", str(self.body),
        ), mock)
        self.assertEqual(2, rc)
        self.assertEqual([], seen)
        self.assertEqual("blocked", json.loads(raw)["status"])

    def test_ready_creation_without_signature_never_calls_github(self):
        seen, mock = self.gh_mock()
        rc, raw = self.run_cli([
            "--repo", str(self.repo), "--base", "main", "--head", "feature",
            "--trust-policy", str(self.check_policy),
            "--create", "--title", "Add feature", "--body-file", str(self.body),
        ], mock)
        self.assertEqual(2, rc)
        self.assertEqual([], seen)
        self.assertIn("--signature", json.loads(raw)["reason"])

    def test_signed_draft_still_verifies_gate_evidence(self):
        seen, mock = self.gh_mock(wrong_draft=True)
        rc, raw = self.run_cli(self.cli(
            "--draft", "--create", "--title", "Add feature", "--body-file", str(self.body),
        ), mock)
        result = json.loads(raw)
        self.assertEqual(0, rc)
        self.assertEqual(["create", "verify"], seen)
        self.assertTrue(result["signed_review_verified"])

    def test_select_check_argv_narrows_to_single_test_case_and_falls_back_fail_closed(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        tests_dir = self.repo / "tests"
        tests_dir.mkdir()
        test_file = tests_dir / "test_sample.py"
        test_file.write_text(
            "import unittest\n\n"
            "HELPER = 1\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, HELPER)\n\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(2, 2)\n",
            encoding="utf-8",
        )
        git(self.repo, "add", "tests/test_sample.py")
        git(self.repo, "commit", "-q", "-m", "add sample tests")
        base_sha = git(self.repo, "rev-parse", "HEAD")

        # Only test_beta changes -> narrow to the individual test case.
        test_file.write_text(
            test_file.read_text(encoding="utf-8").replace("self.assertEqual(2, 2)", "self.assertEqual(2, 1 + 1)"),
            encoding="utf-8",
        )
        git(self.repo, "add", "tests/test_sample.py")
        git(self.repo, "commit", "-q", "-m", "edit single test case")
        case_head = git(self.repo, "rev-parse", "HEAD")
        self.assertEqual(
            [*full_argv, "-k", "*test_sample.SampleTests.test_beta"],
            gate.select_check_argv("tests", full_argv, {"base": base_sha, "head": case_head}, self.repo),
        )

        # Shared helper outside test_* changes -> broaden only to the module.
        test_file.write_text(
            test_file.read_text(encoding="utf-8").replace("HELPER = 1", "HELPER = 1  # touched"),
            encoding="utf-8",
        )
        git(self.repo, "add", "tests/test_sample.py")
        git(self.repo, "commit", "-q", "-m", "edit module helper")
        mod_head = git(self.repo, "rev-parse", "HEAD")
        self.assertEqual(
            [*full_argv, "-k", "*test_sample.*"],
            gate.select_check_argv("tests", full_argv, {"base": case_head, "head": mod_head}, self.repo),
        )

        # Non-test file changes -> fail closed to the protected full-pipeline argv.
        (self.repo / "app.py").write_text("value = 3\n", encoding="utf-8")
        git(self.repo, "add", "app.py")
        git(self.repo, "commit", "-q", "-m", "edit production file")
        prod_head = git(self.repo, "rev-parse", "HEAD")
        self.assertEqual(
            full_argv,
            gate.select_check_argv("tests", full_argv, {"base": mod_head, "head": prod_head}, self.repo),
        )

    def commit_test_module(self, name, content):
        path = self.repo / "tests" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(content, encoding="utf-8")
        git(self.repo, "add", f"tests/{name}")
        git(self.repo, "commit", "-q", "-m", f"update {name}")
        return git(self.repo, "rev-parse", "HEAD")

    def test_selected_command_runs_only_the_changed_case_with_sibling_helper_imports(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("sample_fixture.py", "VALUE = 1\n")
        content = (
            "import unittest\n"
            "from sample_fixture import VALUE\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, VALUE)\n\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(VALUE, 1)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module("test_sample.py", content.replace("(VALUE, 1)", "(VALUE + 1, 2)"))

        argv = gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo)
        result = subprocess.run(argv, cwd=self.repo, capture_output=True, text=True)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("Ran 1 test", result.stderr)
        self.assertIn("test_beta", result.stderr)

    def assert_selection_fails_like_the_suite(self, full_argv, base, head):
        argv = gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo)
        for command in (full_argv, argv):
            result = subprocess.run(command, cwd=self.repo, capture_output=True, text=True)
            self.assertNotEqual(0, result.returncode, f"{command}\n{result.stderr}")
            self.assertIn("test_beta", result.stderr)
        return argv

    def test_removed_shared_setup_selects_every_case_that_relied_on_it(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "\n\nimport unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, self.value)\n\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, 1)\n"
        )
        setup = "    def setUp(self):\n        self.value = 1\n"
        base = self.commit_test_module("test_sample.py", content + setup)
        head = self.commit_test_module("test_sample.py", content)
        self.assert_selection_fails_like_the_suite(full_argv, base, head)

    def test_case_header_inserted_in_shared_setup_selects_the_cases_it_breaks(self):
        for inserted in ("test_alpha", "test_gamma"):
            with self.subTest(inserted=inserted):
                self.check_case_header_inserted_in_setup(inserted)

    def check_case_header_inserted_in_setup(self, inserted):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def setUp(self):\n"
            "        self.ready = True\n"
            "        self.value = 1\n\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, self.value)\n\n"
            "    def test_gamma(self):\n"
            "        self.assertTrue(self.ready)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module("test_sample.py", content.replace(
            "        self.value = 1\n", f"    def {inserted}(self):\n        self.value = 1\n"))
        self.assert_selection_fails_like_the_suite(full_argv, base, head)

    def test_changed_helper_imported_from_a_nested_package_keeps_the_protected_suite(self):
        self.check_nested_consumer("test_consumer.py")

    def test_nested_consumer_sharing_the_changed_file_name_keeps_the_protected_suite(self):
        self.check_nested_consumer("test_sample.py")

    def check_nested_consumer(self, consumer):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "def example():\n"
            "    return 1\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, example())\n"
        )
        (self.repo / "tests" / "nested").mkdir(parents=True)
        self.commit_test_module("nested/__init__.py", "")
        self.commit_test_module(f"nested/{consumer}", (
            "import unittest\n"
            "from test_sample import example\n\n"
            "class ConsumerTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, example())\n"))
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py", content.replace("return 1", "return 2").replace("(1, example", "(2, example"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_line_removed_inside_a_case_selects_only_that_case(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "\n\nimport unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "    def test_beta(self):\n"
            "        value = 1\n"
            "        value = 2\n"
            "        self.assertEqual(2, value)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module("test_sample.py", content.replace("        value = 2\n", ""))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual([*full_argv, "-k", "*test_sample.SampleTests.test_beta"], argv)

    def test_removed_case_selects_the_whole_module(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, 1)\n"
        )
        removed = "    def test_gamma(self):\n        self.assertEqual(1, 1)\n"
        base = self.commit_test_module("test_sample.py", content + removed)
        head = self.commit_test_module("test_sample.py", content)
        argv = gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo)
        self.assertEqual("-k", argv[-2])
        self.assertTrue(argv[-1].endswith("test_sample.*"), argv)

    def test_selection_that_could_match_no_test_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = "class NotATestCase:\n    def test_alpha(self):\n        return 1\n"
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module("test_sample.py", content.replace("return 1", "return 2"))
        self.assertEqual(
            full_argv, gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo))

    def test_changed_case_inherited_in_the_module_selects_the_whole_module(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class BaseTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "class DerivedTests(BaseTests):\n"
            "    pass\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module("test_sample.py", content.replace("(1, 1)", "(2, 2)"))
        self.assertEqual(
            [*full_argv, "-k", "*test_sample.*"],
            gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo))

    def test_module_selection_matches_under_an_explicit_top_level_directory(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"]
        self.commit_test_module("__init__.py", "")
        content = (
            "import unittest\n\n"
            "HELPER = 1\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, HELPER)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module("test_sample.py", content.replace("HELPER = 1", "HELPER = 2"))
        self.assert_selection_fails_like_the_suite(full_argv, base, head)

    def test_changed_helper_imported_by_another_test_module_falls_back_to_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        base = self.commit_test_module("test_a.py", (
            "import unittest\n\n"
            "def example():\n"
            "    return 1\n\n"
            "class ATests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, example())\n"))
        self.commit_test_module("test_b.py", (
            "import unittest\n"
            "from test_a import example\n\n"
            "class BTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, example())\n"))
        base = git(self.repo, "rev-parse", "HEAD")
        head = self.commit_test_module("test_a.py", (
            "import unittest\n\n"
            "def example():\n"
            "    return 2\n\n"
            "class ATests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, example())\n"))
        self.assertEqual(
            full_argv, gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo))

    def test_changed_module_imported_through_helper_falls_back_to_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("test_a.py", (
            "import unittest\n\n"
            "def example():\n"
            "    return 1\n\n"
            "class ATests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, example())\n"))
        self.commit_test_module("helper.py", (
            "from test_a import example\n\n"
            "def via_helper():\n"
            "    return example()\n"))
        self.commit_test_module("test_b.py", (
            "import unittest\n"
            "from helper import via_helper\n\n"
            "class BTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, via_helper())\n"))
        base = git(self.repo, "rev-parse", "HEAD")
        head = self.commit_test_module("test_a.py", (
            "import unittest\n\n"
            "def example():\n"
            "    return 2\n\n"
            "class ATests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, example())\n"))
        self.assertEqual(
            full_argv, gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo))

    def test_renamed_helper_path_falls_back_to_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("sample_fixture.py", "VALUE = 1\n")
        self.commit_test_module("test_sample.py", (
            "import unittest\n"
            "from sample_fixture import VALUE\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, VALUE)\n"))
        base = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "mv", "tests/sample_fixture.py", "tests/test_fixture.py")
        sample = self.repo / "tests" / "test_sample.py"
        sample.write_text(sample.read_text(encoding="utf-8").replace("sample_fixture", "test_fixture"),
                          encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "rename helper module")
        head = git(self.repo, "rev-parse", "HEAD")
        self.assertEqual(
            full_argv, gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo))

    def test_class_decorator_generating_case_names_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "def expand(cls):\n"
            "    fn = cls.test_beta\n"
            "    delattr(cls, 'test_beta')\n"
            "    setattr(cls, 'test_beta_1', fn)\n"
            "    return cls\n\n"
            "@expand\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("self.assertEqual(1, 1)", "self.assertEqual(1, 2)")
            .replace("self.assertEqual(2, 2)", "self.assertEqual(2, 1 + 1)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_cross_module_class_decorator_alongside_plain_class_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("wrap_fixture.py", (
            "def wrap(cls):\n"
            "    class Wrapped(cls):\n"
            "        pass\n"
            "    return Wrapped\n"))
        content = (
            "import unittest\n"
            "from wrap_fixture import wrap\n\n"
            "@wrap\n"
            "class WrappedTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "class PlainTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py", content.replace("self.assertEqual(1, 1)", "self.assertEqual(1, 2)"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_metaclass_generating_case_names_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class ExpandMeta(type):\n"
            "    def __new__(mcls, name, bases, namespace):\n"
            "        namespace['test_beta_1'] = namespace.pop('test_beta')\n"
            "        return super().__new__(mcls, name, bases, namespace)\n\n"
            "class SampleTests(unittest.TestCase, metaclass=ExpandMeta):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("self.assertEqual(1, 1)", "self.assertEqual(1, 2)")
            .replace("self.assertEqual(2, 2)", "self.assertEqual(2, 1 + 1)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_method_decorator_generating_case_names_broadens_to_the_module(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import sys\n"
            "import unittest\n\n"
            "def expand(fn):\n"
            "    sys._getframe(1).f_locals[fn.__name__ + '_1'] = fn\n"
            "    return None\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    @expand\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("self.assertEqual(1, 1)", "self.assertEqual(1, 2)")
            .replace("self.assertEqual(2, 2)", "self.assertEqual(2, 1 + 1)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual([*full_argv, "-k", "*test_sample.*"], argv)

    def test_module_with_only_decorated_test_methods_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import sys\n"
            "import unittest\n\n"
            "def expand(fn):\n"
            "    sys._getframe(1).f_locals[fn.__name__ + '_1'] = fn\n"
            "    return None\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    @expand\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py", content.replace("self.assertEqual(1, 1)", "self.assertEqual(1, 2)"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_load_tests_hook_generating_subclasses_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        test_a = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "def load_tests(loader, tests, pattern):\n"
            "    class GeneratedTests(SampleTests):\n"
            "        pass\n"
            "    return loader.loadTestsFromTestCase(GeneratedTests)\n"
        )
        test_b = (
            "import unittest\n\n"
            "class OtherTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        self.commit_test_module("test_a.py", test_a)
        base = self.commit_test_module("test_b.py", test_b)
        self.commit_test_module("test_a.py", test_a.replace("(1, 1)", "(1, 2)"))
        head = self.commit_test_module("test_b.py", test_b.replace("(2, 2)", "(2, 1 + 1)"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_package_load_tests_hook_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"]
        self.commit_test_module("__init__.py", (
            "import unittest\n\n"
            "def load_tests(loader, tests, pattern):\n"
            "    from tests.test_a import SampleTests\n"
            "    class GeneratedTests(SampleTests):\n"
            "        pass\n"
            "    return loader.loadTestsFromTestCase(GeneratedTests)\n"
        ))
        test_a = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n"
        )
        test_b = (
            "import unittest\n\n"
            "class OtherTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        self.commit_test_module("test_a.py", test_a)
        base = self.commit_test_module("test_b.py", test_b)
        self.commit_test_module("test_a.py", test_a.replace("(1, 1)", "(1, 2)"))
        head = self.commit_test_module("test_b.py", test_b.replace("(2, 2)", "(2, 1 + 1)"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_imported_load_tests_hook_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("loader_fixture.py", (
            "def make_loader(loader, tests, pattern):\n"
            "    import test_a\n"
            "    class GeneratedTests(test_a.SampleTests):\n"
            "        pass\n"
            "    return loader.loadTestsFromTestCase(GeneratedTests)\n"
        ))
        test_a = (
            "import unittest\n"
            "from loader_fixture import make_loader as load_tests\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n"
        )
        base = self.commit_test_module("test_a.py", test_a)
        head = self.commit_test_module("test_a.py", test_a.replace("(1, 1)", "(1, 2)"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_mixin_with_init_subclass_renaming_cases_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class ExpandingMixin:\n"
            "    def __init_subclass__(cls, **kwargs):\n"
            "        super().__init_subclass__(**kwargs)\n"
            "        cls.test_beta_1 = cls.test_beta\n"
            "        delattr(cls, 'test_beta')\n\n"
            "class SampleTests(ExpandingMixin, unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("(1, 1)", "(1, 2)").replace("(2, 2)", "(2, 1 + 1)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_custom_testcase_base_renaming_cases_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("base_fixture.py", (
            "import unittest\n\n"
            "class ExpandingTestCase(unittest.TestCase):\n"
            "    def __init_subclass__(cls, **kwargs):\n"
            "        super().__init_subclass__(**kwargs)\n"
            "        if hasattr(cls, 'test_beta'):\n"
            "            cls.test_beta_1 = cls.test_beta\n"
            "            delattr(cls, 'test_beta')\n"
        ))
        content = (
            "from base_fixture import ExpandingTestCase\n\n"
            "class SampleTests(ExpandingTestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("(1, 1)", "(1, 2)").replace("(2, 2)", "(2, 1 + 1)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_custom_test_id_method_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def id(self):\n"
            "        return 'custom.' + self._testMethodName\n\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "class PlainTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("(1, 1)", "(1, 2)").replace("(2, 2)", "(2, 1 + 1)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_aliased_test_base_class_selects_the_whole_module(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class BaseTests(unittest.TestCase):\n"
            "    expected = 1\n\n"
            "    def test_beta(self):\n"
            "        self.assertIn(self.expected, (1, 2))\n\n"
            "Alias = BaseTests\n\n"
            "class DerivedTests(Alias):\n"
            "    expected = 2\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("self.assertIn(self.expected, (1, 2))", "self.assertEqual(1, self.expected)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual([*full_argv, "-k", "*test_sample.*"], argv)

    def test_wrapped_or_reassigned_test_class_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("wrap_fixture.py", (
            "def wrap(cls):\n"
            "    class Wrapped(cls):\n"
            "        pass\n"
            "    return Wrapped\n"))
        content = (
            "import unittest\n"
            "from wrap_fixture import wrap\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "SampleTests = wrap(SampleTests)\n\n"
            "class PlainTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("(1, 1)", "(1, 2)").replace("(2, 2)", "(2, 1 + 1)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_dynamic_type_subclass_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class BaseTests(unittest.TestCase):\n"
            "    expected = 1\n\n"
            "    def test_beta(self):\n"
            "        self.assertIn(self.expected, (1, 2))\n\n"
            "DerivedTests = type('DerivedTests', (BaseTests,), {'expected': 2})\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("self.assertIn(self.expected, (1, 2))", "self.assertEqual(1, self.expected)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_external_custom_id_base_alongside_plain_class_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("custom_id_fixture.py", (
            "import unittest\n\n"
            "class CustomIdTestCase(unittest.TestCase):\n"
            "    def id(self):\n"
            "        return 'custom.' + self._testMethodName\n"))
        content = (
            "import unittest\n"
            "from custom_id_fixture import CustomIdTestCase\n\n"
            "class CustomTests(CustomIdTestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "class PlainTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("(1, 1)", "(1, 2)").replace("(2, 2)", "(2, 1 + 1)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_in_class_consumer_calling_changed_test_selects_the_whole_module(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    flag = False\n\n"
            "    def test_alpha(self):\n"
            "        self.assertIn(self.flag, (False, True))\n\n"
            "    def test_beta(self):\n"
            "        self.flag = True\n"
            "        self.test_alpha()\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("self.assertIn(self.flag, (False, True))", "self.assertFalse(self.flag)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual([*full_argv, "-k", "*test_sample.*"], argv)

    def test_module_helper_calling_changed_test_selects_the_whole_module(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "def invoke(case):\n"
            "    case.test_alpha()\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    flag = False\n\n"
            "    def test_alpha(self):\n"
            "        self.assertIn(self.flag, (False, True))\n\n"
            "    def test_beta(self):\n"
            "        self.flag = True\n"
            "        invoke(self)\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("self.assertIn(self.flag, (False, True))", "self.assertFalse(self.flag)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual([*full_argv, "-k", "*test_sample.*"], argv)

    def test_in_class_test_alias_selects_the_whole_module(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertIn(self._testMethodName, ('test_alpha', 'test_beta'))\n\n"
            "    test_beta = test_alpha\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace(
                "self.assertIn(self._testMethodName, ('test_alpha', 'test_beta'))",
                "self.assertEqual('test_alpha', self._testMethodName)",
            ),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual([*full_argv, "-k", "*test_sample.*"], argv)

    def test_in_class_getattr_dispatch_selects_the_whole_module(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        content = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    flag = False\n\n"
            "    def test_alpha(self):\n"
            "        self.assertIn(self.flag, (False, True))\n\n"
            "    def test_beta(self):\n"
            "        self.flag = True\n"
            "        getattr(self, 'test_' + 'alpha')()\n"
        )
        base = self.commit_test_module("test_sample.py", content)
        head = self.commit_test_module(
            "test_sample.py",
            content.replace("self.assertIn(self.flag, (False, True))", "self.assertFalse(self.flag)"),
        )
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual([*full_argv, "-k", "*test_sample.*"], argv)

    def test_dynamic_import_module_consumer_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        test_a = (
            "import unittest\n\n"
            "def helper():\n"
            "    return 1\n\n"
            "class ATests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, helper())\n"
        )
        self.commit_test_module("test_a.py", test_a)
        base = self.commit_test_module("test_b.py", (
            "import importlib\n"
            "import unittest\n\n"
            "class BTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(1, importlib.import_module('test_a').helper())\n"
        ))
        head = self.commit_test_module(
            "test_a.py", test_a.replace("return 1", "return 2").replace("(1, helper", "(2, helper"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_unbounded_dynamic_import_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        test_a = (
            "import unittest\n\n"
            "def helper():\n"
            "    return 1\n\n"
            "class ATests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, helper())\n"
        )
        self.commit_test_module("test_a.py", test_a)
        base = self.commit_test_module("test_b.py", (
            "from importlib import import_module as load_mod\n"
            "import unittest\n\n"
            "class BTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        suffix = 'a'\n"
            "        self.assertEqual(1, load_mod('test_' + suffix).helper())\n"
        ))
        head = self.commit_test_module(
            "test_a.py", test_a.replace("return 1", "return 2").replace("(1, helper", "(2, helper"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_spec_from_file_location_consumer_keeps_the_protected_suite(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        test_a = (
            "import unittest\n\n"
            "def helper():\n"
            "    return 1\n\n"
            "class ATests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, helper())\n"
        )
        self.commit_test_module("test_a.py", test_a)
        base = self.commit_test_module("test_b.py", (
            "import importlib.util\n"
            "import unittest\n"
            "from pathlib import Path\n\n"
            "class BTests(unittest.TestCase):\n"
            "    def test_beta(self):\n"
            "        target = Path(__file__).with_name('test_a.py')\n"
            "        spec = importlib.util.spec_from_file_location('loaded_mod', target)\n"
            "        mod = importlib.util.module_from_spec(spec)\n"
            "        spec.loader.exec_module(mod)\n"
            "        self.assertEqual(1, mod.helper())\n"
        ))
        head = self.commit_test_module(
            "test_a.py", test_a.replace("return 1", "return 2").replace("(1, helper", "(2, helper"))
        argv = self.assert_selection_fails_like_the_suite(full_argv, base, head)
        self.assertEqual(full_argv, argv)

    def test_unrelated_static_spec_from_file_location_still_narrows(self):
        full_argv = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        self.commit_test_module("helper_script.py", "VALUE = 1\n")
        self.commit_test_module("test_other.py", (
            "import importlib.util\n"
            "import unittest\n"
            "from pathlib import Path\n\n"
            "class OtherTests(unittest.TestCase):\n"
            "    def test_other(self):\n"
            "        target = Path(__file__).with_name('helper_script.py')\n"
            "        spec = importlib.util.spec_from_file_location('helper_script', target)\n"
            "        mod = importlib.util.module_from_spec(spec)\n"
            "        spec.loader.exec_module(mod)\n"
            "        self.assertEqual(1, mod.VALUE)\n"
        ))
        sample = (
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_alpha(self):\n"
            "        self.assertEqual(1, 1)\n\n"
            "    def test_beta(self):\n"
            "        self.assertEqual(2, 2)\n"
        )
        base = self.commit_test_module("test_sample.py", sample)
        head = self.commit_test_module("test_sample.py", sample.replace("(2, 2)", "(2, 1 + 1)"))
        self.assertEqual(
            [*full_argv, "-k", "*test_sample.SampleTests.test_beta"],
            gate.select_check_argv("tests", full_argv, {"base": base, "head": head}, self.repo),
        )


if __name__ == "__main__":
    unittest.main()
