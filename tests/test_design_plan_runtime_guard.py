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

    def two_pr_plan(self, *, stacked=False, same_pr=False):
        plan = copy.deepcopy(self.plan)
        plan["plan_version"] = 2
        execution = plan["sections"]["execution_planning"]
        intention = dict(execution["intentions"][0], id="I-2",
                         objective="second change", scope=["second.txt"],
                         depends_on=["I-1"] if stacked or same_pr else [])
        execution["intentions"].append(intention)
        first = execution["pull_requests"][0]
        if same_pr:
            first["intention_refs"].append("I-2")
        else:
            execution["pull_requests"].append(dict(
                first, id="PR-2", head_ref="second", boundary="second.txt",
                base_ref="feature" if stacked else "main",
                intention_refs=["I-2"], depends_on=["PR-1"] if stacked else []))
        self.digest = self.store.propose(plan)
        self.approval = dict(self.approval, version=2, digest=self.digest,
                             approval_ref="human-v2")
        self.store.record_decision("p", 2, self.approval, lambda e: e == self.approval)

    def execute_intention(self, intention, filename, workspace="snapshot"):
        start_ref = "start-" + intention
        permit_ref = "permit-" + intention
        start = self.event(version=2, intention_ref=intention,
                           evidence_ref=start_ref, workspace_ref=workspace)
        self.trusted.append(("start", start))
        self.gate.start(self.repo, start)
        self.gate.authorize_edit(self.repo, dict(start, start_ref=start_ref))
        (self.repo / filename).write_text("change " + intention + "\n")
        self.git("add", filename)
        permit = self.event(version=2, intention_ref=intention,
                            evidence_ref=permit_ref, start_ref=start_ref,
                            intention_refs=[intention],
                            staged_digest=patch_digest(self.repo, "--cached", "HEAD"),
                            verification_refs=["checks"])
        self.trusted.append(("verification", permit))
        self.gate.authorize_commit(self.repo, permit)
        self.git("commit", "-m", "test: " + intention)
        result = self.event(version=2, intention_ref=intention,
                            evidence_ref="commit-" + intention, permit_ref=permit_ref,
                            commit_sha=head(self.repo))
        self.trusted.append(("commit", result))
        self.gate.confirm_commit(self.repo, result)
        return head(self.repo)

    def test_independent_prs_start_from_baseline_not_previous_pr(self):
        self.two_pr_plan()
        first = self.execute_intention("I-1", "test.txt")
        self.git("checkout", "-b", "second", "main")
        second = self.execute_intention("I-2", "second.txt")
        self.assertNotEqual(first, second)
        pr = self.event(version=2, pr_ref="PR-2", head_ref="second",
                        base_ref="main", base_sha=self.base)
        self.assertEqual(["I-2"], self.gate.authorize_pr(self.repo, pr)["intention_refs"])
        self.git("checkout", "feature")
        first_pr = self.event(version=2, pr_ref="PR-1", head_ref="feature",
                              base_ref="main", base_sha=self.base)
        self.assertEqual(["I-1"], self.gate.authorize_pr(self.repo, first_pr)["intention_refs"])

    def test_independent_pr_rejects_other_pr_tip_as_starting_head(self):
        self.two_pr_plan()
        self.execute_intention("I-1", "test.txt")
        self.git("checkout", "-b", "second")
        start = self.event(version=2, intention_ref="I-2",
                           evidence_ref="start-2", workspace_ref="snapshot")
        self.trusted.append(("start", start))
        with self.assertRaisesRegex(PlanError, "HEAD requires baseline reconciliation"):
            self.gate.start(self.repo, start)

    def test_stacked_pr_starts_from_verified_predecessor_tip(self):
        self.two_pr_plan(stacked=True)
        first = self.execute_intention("I-1", "test.txt")
        self.git("checkout", "-b", "second")
        self.execute_intention("I-2", "second.txt", workspace="stacked-snapshot")
        pr = self.event(version=2, pr_ref="PR-2", head_ref="second",
                        base_ref="feature", base_sha=first)
        self.assertEqual(["I-2"], self.gate.authorize_pr(self.repo, pr)["intention_refs"])

    def test_same_pr_intentions_continue_from_own_tip(self):
        self.two_pr_plan(same_pr=True)
        self.execute_intention("I-1", "test.txt")
        self.execute_intention("I-2", "second.txt", workspace="next-snapshot")
        pr = self.event(version=2, pr_ref="PR-1", head_ref="feature",
                        base_ref="main", base_sha=self.base)
        self.assertEqual(["I-1", "I-2"], self.gate.authorize_pr(self.repo, pr)["intention_refs"])

    def revision_with_carry(self, *, changed=False, source_ref="commit"):
        self.approve()
        self.start()
        permit = self.stage()
        self.gate.authorize_commit(self.repo, permit)
        self.git("commit", "-m", "test: regression")
        first = self.event(evidence_ref="commit", permit_ref="permit", commit_sha=head(self.repo))
        self.trusted.append(("commit", first))
        self.gate.confirm_commit(self.repo, first)
        plan = copy.deepcopy(self.plan)
        plan["plan_version"] = 2
        execution = plan["sections"]["execution_planning"]
        entry = {"intention_ref": "I-1", "source_version": 1, "source_digest": self.digest,
                 "source_evidence_ref": source_ref, "commit_sha": first["commit_sha"]}
        execution["carried_intentions"] = [entry]
        second = dict(execution["intentions"][0], id="I-2", objective="follow-up",
                      scope=["second.txt"], depends_on=["I-1"])
        execution["intentions"].append(second)
        execution["pull_requests"][0]["intention_refs"].append("I-2")
        if changed:
            execution["intentions"][0]["objective"] = "different obligation"
        self.digest = self.store.propose(plan)
        self.approval = dict(self.approval, version=2, digest=self.digest, approval_ref="human-v2")
        self.approve_revision()
        carry = self.event(version=2, **entry, evidence_ref="reconciliation")
        self.trusted.append(("carry-forward", carry))
        return carry

    def approve_revision(self):
        self.store.record_decision("p", 2, self.approval, lambda e: e == self.approval)

    def test_carry_forward_preserves_original_commit_and_resumes(self):
        carry = self.revision_with_carry()
        start = self.event(version=2, intention_ref="I-2",
                           evidence_ref="start-2", workspace_ref="next")
        with self.assertRaisesRegex(PlanError, "reconcile carried intentions"):
            self.gate.start(self.repo, start)
        self.gate.reconcile_completed(self.repo, carry)
        with self.assertRaisesRegex(PlanError, "order or replay"):
            self.gate.reconcile_completed(self.repo, carry)
        self.execute_intention("I-2", "second.txt", workspace="next")
        pr = self.event(version=2, pr_ref="PR-1", head_ref="feature",
                        base_ref="main", base_sha=self.base)
        self.assertEqual(["I-1", "I-2"], self.gate.authorize_pr(self.repo, pr)["intention_refs"])
        self.assertTrue(any(k == "commit" for k, _ in self.store.events("p", 1)))
        self.assertEqual(1, len([e for k, e in self.store.events("p", 2) if k == "carry-forward"]))

    def test_carry_forward_rejects_changed_intention(self):
        carry = self.revision_with_carry(changed=True)
        with self.assertRaisesRegex(PlanError, "changed intention"):
            self.gate.reconcile_completed(self.repo, carry)

    def test_carry_forward_rejects_missing_original_evidence(self):
        carry = self.revision_with_carry(source_ref="invented")
        with self.assertRaisesRegex(PlanError, "original commit evidence"):
            self.gate.reconcile_completed(self.repo, carry)

    def test_carry_forward_rejects_substituted_commit(self):
        carry = self.revision_with_carry()
        with self.assertRaisesRegex(PlanError, "not explicitly approved"):
            self.gate.reconcile_completed(self.repo, dict(carry, commit_sha=self.base))

    def test_pr_rejects_same_range_but_unapproved_base_identity(self):
        self.approve()
        self.start()
        permit = self.stage()
        self.gate.authorize_commit(self.repo, permit)
        self.git("commit", "-m", "test: change")
        result = self.event(evidence_ref="commit", permit_ref="permit", commit_sha=head(self.repo))
        self.trusted.append(("commit", result))
        self.gate.confirm_commit(self.repo, result)
        self.git("checkout", "main")
        (self.repo / "other.txt").write_text("unrelated base advancement")
        self.git("add", "other.txt")
        self.git("commit", "-m", "unrelated base advance")
        moved = head(self.repo)
        self.git("checkout", "feature")
        pr = self.event(pr_ref="PR-1", head_ref="feature", base_ref="main", base_sha=moved)
        with self.assertRaisesRegex(PlanError, "base requires reconciliation"):
            self.gate.authorize_pr(self.repo, pr)
        with self.assertRaisesRegex(PlanError, "base requires reconciliation"):
            self.gate.authorize_pr(self.repo, dict(pr, base_sha=self.base))

    def test_pr_dependency_blocks_start_even_without_intention_dependency(self):
        plan = copy.deepcopy(self.plan)
        plan["plan_version"] = 2
        execution = plan["sections"]["execution_planning"]
        execution["intentions"].append(dict(execution["intentions"][0],
                                            id="I-2", scope=["second.txt"]))
        execution["pull_requests"].append(dict(execution["pull_requests"][0],
            id="PR-2", head_ref="second", intention_refs=["I-2"], depends_on=["PR-1"]))
        self.digest = self.store.propose(plan)
        self.approval = dict(self.approval, version=2, digest=self.digest, approval_ref="human-v2")
        self.approve_revision()
        self.git("checkout", "-b", "second", "main")
        start = self.event(version=2, intention_ref="I-2", evidence_ref="start-2",
                           workspace_ref="snapshot")
        self.trusted.append(("start", start))
        with self.assertRaisesRegex(PlanError, "PR dependency intentions incomplete"):
            self.gate.start(self.repo, start)

    def test_carry_forward_rejects_unverified_original_preedit_evidence(self):
        carry = self.revision_with_carry()
        self.trusted = [(k, e) for k, e in self.trusted
                        if not (k == "verification" and e.get("version") == 1)]
        with self.assertRaisesRegex(PlanError, "unverified original start or permit"):
            self.gate.reconcile_completed(self.repo, carry)

    def test_active_intention_cannot_switch_to_an_unplanned_branch_at_same_sha(self):
        self.approve()
        self.start()
        self.git("checkout", "-b", "unplanned")
        with self.assertRaisesRegex(PlanError, "wrong planned PR checkout"):
            self.gate.authorize_edit(self.repo, self.event(start_ref="start"))
