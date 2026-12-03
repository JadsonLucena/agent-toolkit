"""Real Git fixture tests for the host-facing plan guard; not host interception."""
import copy
from pathlib import Path
import subprocess
import tempfile
import unittest

from adapters.delivery.plans import PlanError, PlanStore
from adapters.delivery.plan_guard import PlanGate, head, patch_digest
from test_design_plan_persistence import example


class PlanGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name).resolve()
        self.repo = root / "repo"
        self.repo.mkdir()
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        (self.repo / "test.txt").write_text("baseline\n")
        self.git("add", ".")
        self.git("commit", "-m", "initial")
        self.base = head(self.repo)
        self.git("checkout", "-b", "feature")
        self.store = PlanStore(root / "plans.sqlite", [self.repo])
        self.addCleanup(self.store.close)
        plan = example()
        plan["repositories"][0]["baseline_sha"] = self.base
        execution = plan["sections"]["execution_planning"]
        del execution["no_pr_reason"]
        execution["pull_requests"] = [{"id": "PR-1", "repository_ref": "r",
            "objective": "regression", "boundary": "test.txt", "head_ref": "feature",
            "base_ref": "main", "intention_refs": ["I-1"], "depends_on": [],
            "verification": ["test"], "safe_merge_state": "green"}]
        self.digest = self.store.propose(plan)
        self.plan = plan
        self.approval = {"plan_id": "p", "version": 1, "digest": self.digest,
                         "decision": "approved", "presentation_ref": "presented",
                         "approval_ref": "human", "authority": "developer"}
        # Simulate host-authenticated observations in disposable fixtures only.
        self.trusted = []
        self.gate = PlanGate(self.store, lambda e: e == self.approval,
                             lambda k, e: (k, e) in self.trusted,
                             lambda k, p, i, e: e.get("authorized") is True)

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def event(self, **values):
        return dict({"plan_id": "p", "version": 1, "digest": self.digest,
                     "repository_ref": "r", "head_sha": head(self.repo),
                     "intention_ref": "I-1", "authorized": True}, **values)

    def approve(self):
        self.store.record_decision("p", 1, self.approval, lambda e: e == self.approval)

    def start(self):
        start = self.event(evidence_ref="start", workspace_ref="snapshot")
        self.trusted.append(("start", start))
        self.gate.start(self.repo, start)

    def stage(self):
        (self.repo / "test.txt").write_text("new coverage\n")
        self.git("add", "test.txt")
        permit = self.event(evidence_ref="permit", start_ref="start",
                            intention_refs=["I-1"],
                            staged_digest=patch_digest(self.repo, "--cached", "HEAD"),
                            verification_refs=["test evidence"])
        self.trusted.append(("verification", permit))
        return permit

    def test_missing_approval_start_and_wrong_scope(self):
        with self.assertRaises(PlanError):
            self.start()
        self.approve()
        with self.assertRaises(PlanError):
            self.gate.authorize_edit(self.repo, self.event(start_ref="start"))
        self.start()
        self.gate.authorize_edit(self.repo, self.event(start_ref="start"))
        with self.assertRaises(PlanError):
            self.gate.authorize_edit(self.repo, self.event(start_ref="other"))
        permit = self.stage()
        with self.assertRaises(PlanError):
            self.gate.authorize_commit(self.repo, dict(permit, intention_refs=["I-1", "I-2"]))
        with self.assertRaises(PlanError):
            self.gate.authorize_commit(self.repo, dict(permit, staged_digest="wrong"))

    def test_actual_commit_binding_and_pr_base(self):
        self.approve()
        self.start()
        permit = self.stage()
        self.gate.authorize_commit(self.repo, permit)
        self.git("commit", "-m", "test: extend coverage")
        result = self.event(evidence_ref="commit", permit_ref="permit",
                            commit_sha=head(self.repo))
        self.trusted.append(("commit", result))
        self.gate.confirm_commit(self.repo, result)
        self.gate.confirm_commit(self.repo, result)
        pr = self.event(pr_ref="PR-1", head_ref="feature", base_ref="main",
                        base_sha=self.base)
        self.assertEqual(["I-1"], self.gate.authorize_pr(self.repo, pr)["intention_refs"])
        with self.assertRaises(PlanError):
            self.gate.authorize_pr(self.repo, dict(pr, base_ref="other"))

    def test_staged_change_after_permit_blocks_confirmation(self):
        self.approve()
        self.start()
        permit = self.stage()
        self.gate.authorize_commit(self.repo, permit)
        (self.repo / "docs.txt").write_text("unplanned docs\n")
        self.git("add", "docs.txt")
        self.git("commit", "-m", "mixed")
        result = self.event(evidence_ref="commit", permit_ref="permit",
                            commit_sha=head(self.repo))
        self.trusted.append(("commit", result))
        with self.assertRaises(PlanError):
            self.gate.confirm_commit(self.repo, result)

    def test_gitlink_diff_ignores_local_submodule_diff_configuration(self):
        self.approve()
        self.start()
        # Real gitlink, without network or a checked-out submodule.
        self.git("config", "diff.ignoreSubmodules", "all")
        self.git("config", "diff.submodule", "log")
        self.git("update-index", "--add", "--cacheinfo",
                 "160000," + self.base + ",dependency")
        permit = self.event(evidence_ref="permit", start_ref="start",
                            intention_refs=["I-1"],
                            staged_digest=patch_digest(self.repo, "--cached", "HEAD"),
                            verification_refs=["gitlink coverage"])
        self.trusted.append(("verification", permit))
        self.gate.authorize_commit(self.repo, permit)
        self.git("commit", "-m", "chore: add dependency pointer")
        result = self.event(evidence_ref="commit", permit_ref="permit",
                            commit_sha=head(self.repo))
        self.trusted.append(("commit", result))
        self.gate.confirm_commit(self.repo, result)
        # A pointer update must be visible too, not just a new gitlink.
        self.git("update-index", "--cacheinfo",
                 "160000," + head(self.repo) + ",dependency")
        staged = patch_digest(self.repo, "--cached", "HEAD")
        self.git("config", "diff.ignoreSubmodules", "none")
        self.git("config", "diff.submodule", "short")
        self.assertEqual(staged, patch_digest(self.repo, "--cached", "HEAD"))
