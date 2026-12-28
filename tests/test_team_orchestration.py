"""Task-team contract tests: frozen identity, proportional N, observed transport."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters" / "review"))
from prepare_context import prepare_context  # noqa: E402
import team_orchestration as team  # noqa: E402
from evidence_validation import validate_evidence, context_sha256  # noqa: E402
from review_execution_fixture import investigations


def git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo, stderr=subprocess.DEVNULL).decode().strip()


class FakeTaskHost:
    def __init__(self, *, requests=False, observe_direct=False, wrong_target=False, bad_verifier=False,
                 audit_subject="Can retries race?"):
        self.batches = []
        self.resumed = []
        self.requests = requests
        self.observe_direct = observe_direct
        self.wrong_target = wrong_target
        self.bad_verifier = bad_verifier
        self.audit_subject = audit_subject
        self.by_role = {}
        self.last_review_id = None

    async def task_batch(self, requests):
        self.batches.append(requests)
        answers = []
        for request in requests:
            role = request["role"]
            task_id = f"isolated-{role}"
            self.by_role[role] = task_id
            self.last_review_id = request["review_id"]
            target = dict(request["target"])
            if self.wrong_target:
                target["head_sha"] = "stale"
            reply = {
                "task_id": task_id, "role": role, "review_id": request["review_id"],
                "repository": request["repository"], "target": target,
                "reviewed_files": list(request["changed_files"]),
                "verified_head_sha": request["target"]["head_sha"],
                "candidate_findings": [], "uncertainties": [], "relay_requests": [],
            }
            if self.requests and role == "correctness-reviewer":
                reply["relay_requests"] = [{
                    "recipient_role": "reliability-reviewer", "kind": "challenge",
                    "subject": "Can two charges race?",
                    "requested_action": "Trace idempotency guard",
                    "evidence_refs": ["payments.py:5"],
                }]
            if role == "finding-verifier":
                reply["verification_method"] = "votes" if self.bad_verifier else "source-inspection"
                reply["inspected_files"] = list(request["changed_files"])
                reply["verified_findings"] = []
            answers.append(reply)
        return answers

    async def resume(self, task_id, message):
        self.resumed.append((task_id, message))
        role = task_id.removeprefix("isolated-")
        return {
            "role": role, "review_id": message["review_id"],
            "repository": self._repository, "target": self._target,
            "kind": "response" if message["kind"] == "challenge" else "resolution",
            "subject": "Evidence examined", "evidence_refs": ["payments.py:5"],
        }

    async def direct_message_audit(self, review_id):
        if not self.observe_direct:
            return []
        sender = self.by_role["correctness-reviewer"]
        recipient = self.by_role["reliability-reviewer"]
        return [
            {"review_id": review_id, "via": "direct-peer", "status": "delivered",
             "kind": "challenge", "thread_id": "direct-1", "message_id": "a",
             "subject": self.audit_subject, "evidence_refs": ["payments.py:1"],
             "sender_task_id": sender, "recipient_task_id": recipient},
            {"review_id": review_id, "via": "direct-peer", "status": "delivered",
             "kind": "response", "thread_id": "direct-1", "message_id": "b",
             "response_to": "a", "subject": "Inspected the guard", "evidence_refs": ["payments.py:1"],
             "sender_task_id": recipient, "recipient_task_id": sender},
        ]


class TeamOrchestrationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.name", "Test")
        git(self.repo, "config", "user.email", "test@example.invalid")
        (self.repo / "payments.py").write_text("amount=1\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "base")
        self.base = git(self.repo, "rev-parse", "HEAD")
        (self.repo / "payments.py").write_text("amount=2\n")
        (self.repo / "tests.py").write_text("assert True\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "feature")
        self.head = git(self.repo, "rev-parse", "HEAD")
        self.ctx = prepare_context(self.repo, base=self.base, head=self.head, allow_ocr=False)

    def plan(self, risk="R3", concerns=None, tasks=True, direct=False, implementer=False,
             priorities=None, round_risk=None, round_concerns=None, review_round=None):
        if concerns is None:
            concerns = ["correctness", "reliability", "security"]
        if review_round is None:
            review_round = 2 if round_risk is not None or round_concerns is not None else 1
        context = self.ctx
        if review_round > 1 and not context.get("continuity_plan"):
            context = {
                **self.ctx,
                "continuity_plan": {
                    "investigation_target": {"delta_files": list(self.ctx["changed_files"])},
                },
            }
        return team.freeze(
            context, self.repo, risk_profile=risk, concerns=concerns,
            task_available=tasks, isolated_tasks=tasks,
            direct_peer_supported=direct, lead_implemented_change=implementer,
            review_id="review-b" if self.ctx.get("continuity_plan") else "review-a", concern_priorities=priorities,
            risk_rationale="Fixture risk", capability_evidence="Fixture Task host",
            round_risk_profile=round_risk, round_concerns=round_concerns,
            round_risk_rationale="Fixture round risk" if round_risk else None,
            review_round=review_round,
        )

    async def full_current_continuity(self):
        """Create a validated Round 1 receipt and a real committed correction."""
        import json
        from continuity import digest

        source = "a" * 64
        self.ctx = prepare_context(self.repo, base=self.base, head=self.head, allow_ocr=False,
                                   source_basis_sha256=source)
        prior = await self._native_pass()
        prior_file = self.repo.parent / (self.repo.name + "-prior.json")
        self.addCleanup(prior_file.unlink, missing_ok=True)
        prior_file.write_text(json.dumps(prior))
        (self.repo / "tests.py").write_text("assert True  # correction\n")
        git(self.repo, "add", "tests.py")
        git(self.repo, "commit", "-qm", "correction")
        self.head = git(self.repo, "rev-parse", "HEAD")
        self.ctx = prepare_context(self.repo, base=self.base, head=self.head, allow_ocr=False,
            source_basis_sha256=source, prior_evidence_path=prior_file, expected_prior_sha256=digest(prior))
        self.assertTrue(self.ctx["continuity_supported"], self.ctx.get("warnings"))
        frozen = self.ctx["continuity_plan"]
        return {"prior_evidence_refs": [frozen["prior_evidence_ref"]],
                "investigation_target": frozen["investigation_target"], "reused_files": [],
                "reused_obligations": {}, "invalidated_evidence": {}, "finding_reconciliation": {}}

    def test_round_two_sizes_specialists_by_round_risk_and_keeps_cumulative_r3_verifier(self):
        frozen = self.plan(
            risk="R3",
            concerns=["correctness", "reliability", "security"],
            round_risk="R1",
            round_concerns=["correctness"],
        )
        self.assertEqual("R3", frozen["risk_profile"])
        self.assertEqual("R1", frozen["round_risk_profile"])
        self.assertEqual(["correctness"], frozen["round_concerns"])
        self.assertEqual(["correctness-reviewer"], frozen["selected_roles"])
        self.assertEqual((0, 1), (frozen["n_justification"]["minimum"], frozen["n_justification"]["maximum"]))
        self.assertTrue(frozen["verifier_required"])

    def test_round_risk_cannot_exceed_cumulative_risk(self):
        with self.assertRaisesRegex(team.TeamPlanningError, "round risk cannot exceed cumulative"):
            self.plan(risk="R1", concerns=["correctness"], round_risk="R3",
                      round_concerns=["correctness"])

    def test_round_concerns_must_be_declared_cumulative_concerns(self):
        with self.assertRaisesRegex(team.TeamPlanningError, "round concerns"):
            self.plan(risk="R3", concerns=["correctness", "security"],
                      round_risk="R1", round_concerns=["testing"])

    async def test_cumulative_r3_keeps_isolated_verifier_when_round_is_native_solo(self):
        plan = self.plan(risk="R3", concerns=["correctness"], round_risk="R0", round_concerns=[])
        self.assertEqual("native-solo", plan["execution_mode"])
        self.assertTrue(plan["verifier_required"])
        host = self.host()
        result = await team.execute(plan, host)
        self.assertEqual("isolated-agent", result["independent_verification"]["mode"])

    def test_round_one_cannot_size_below_cumulative_identity(self):
        with self.assertRaisesRegex(team.TeamPlanningError, "Round 1"):
            self.plan(
                risk="R3",
                concerns=["correctness", "reliability", "security"],
                round_risk="R1",
                round_concerns=["correctness"],
                review_round=1,
            )

    def test_omitted_cumulative_roles_are_not_labeled_absent_from_diff(self):
        frozen = self.plan(
            risk="R3",
            concerns=["correctness", "reliability", "security"],
            round_risk="R1",
            round_concerns=["correctness"],
        )
        self.assertEqual(["correctness-reviewer"], frozen["selected_roles"])
        self.assertNotEqual("no distinct concern in diff", frozen["omitted_roles"]["security-reviewer"])
        self.assertIn("cumulative", frozen["omitted_roles"]["security-reviewer"])

    async def test_round_two_pass_requires_still_reachable_cumulative_concerns(self):
        continuity = await self.full_current_continuity()
        plan = self.plan(
            risk="R2",
            concerns=["correctness", "security"],
            tasks=False,
            round_risk="R1",
            round_concerns=["correctness"],
        )
        result = await team.execute(plan, None)
        omitted = team.finalize(
            result, self.ctx, self.repo, plan=plan, continuity=continuity,
            investigations=investigations(["correctness"], self.ctx["changed_files"][0]),
            review_rationale="Round-only investigations omit a still-reachable concern",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertNotEqual("PASS", omitted["review_status"])
        covered = team.finalize(
            result, self.ctx, self.repo, plan=plan, continuity=continuity,
            investigations=investigations(["correctness", "security"], self.ctx["changed_files"][0]),
            review_rationale="Still-reachable cumulative security concern investigated before PASS",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", covered["review_status"])

    def host(self, **kwargs):
        host = FakeTaskHost(**kwargs)
        host._repository = str(self.repo.resolve())
        host._target = dict(self.ctx["target"])
        return host

    async def test_late_candidate_requires_current_verification_and_reuses_prior_round(self):
        plan = self.plan()
        host = self.host()
        original = host.task_batch
        async def batch(requests):
            replies = await original(requests)
            if requests[0]["role"] == "finding-verifier":
                replies[0]["task_id"] = f"verifier-{len(host.batches)}"
                replies[0]["verified_findings"] = [
                    {"finding_id": f["finding_id"], "verification_status": "refuted",
                     "location": f["location"], "source_evidence": "Inspected fixture source"}
                    for f in requests[0]["findings_to_falsify"]]
            return replies
        host.task_batch = batch
        result = await team.execute(plan, host)
        def candidate(ident):
            return {"finding_id": ident, "location": "payments.py:1",
                    "claim": "Potential fixture defect", "trigger": "fixture",
                    "evidence": "payments.py:1", "consequence": "fixture",
                    "severity": "high", "confidence": "medium",
                    "discovery_origin": "lead-synthesis"}
        def finalize(record, dispositions):
            return team.finalize(record, self.ctx, self.repo, plan=plan,
                investigations=investigations(plan["n_justification"]["distinct_concerns"],
                                              self.ctx["changed_files"][0]),
                review_rationale="Synthetic fixture review",
                lead_reviewed_files=list(self.ctx["changed_files"]),
                lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
                finding_dispositions=dispositions)
        incomplete = {**result, "raw_findings": [candidate("F1")]}
        self.assertEqual("INCOMPLETE", finalize(incomplete, {"F1": "refuted"})["review_status"])
        first = await team.reconcile_candidates(plan, result, host, additions=[candidate("F1")],
                                                reason="material fixture interaction")
        self.assertEqual("PASS", finalize(first, {"F1": "refuted"})["review_status"])
        second = await team.reconcile_candidates(plan, first, host, additions=[candidate("F2")],
                                                 reason="second material fixture interaction")
        self.assertEqual(["F2"], [f["finding_id"] for f in host.batches[-1][0]["findings_to_falsify"]])
        self.assertEqual("PASS", finalize(second, {"F1": "refuted", "F2": "refuted"})["review_status"])
        changed = {**second, "raw_findings": [{**second["raw_findings"][0], "claim": "changed"},
                                             second["raw_findings"][1]]}
        self.assertEqual("INCOMPLETE", finalize(changed, {"F1": "refuted", "F2": "refuted"})["review_status"])

        async def failed_batch(requests):
            raise RuntimeError("fixture unavailable")
        host.task_batch = failed_batch
        blocked = await team.reconcile_candidates(plan, second, host, additions=[candidate("F3")],
                                                  reason="third material fixture interaction")
        self.assertTrue(blocked["candidate_reconciliation_blocked"])
        self.assertEqual(["F1", "F2", "F3"], [f["finding_id"] for f in blocked["raw_findings"]])
        self.assertEqual("INCOMPLETE", finalize(blocked, {
            "F1": "refuted", "F2": "refuted", "F3": "deferred"})["review_status"])
        with self.assertRaises(team.TeamPlanningError):
            await team.reconcile_candidates(plan, blocked, host, additions=[candidate("F4")],
                                            reason="would exceed stopped investigation")

    async def test_large_late_candidate_inventory_is_processed_in_order_without_loss(self):
        plan = self.plan()
        host = self.host()
        original = host.task_batch
        async def batch(requests):
            replies = await original(requests)
            if requests[0]["role"] == "finding-verifier":
                replies[0]["task_id"] = f"verifier-{len(host.batches)}"
                replies[0]["verified_findings"] = [
                    {"finding_id": f["finding_id"], "verification_status": "refuted",
                     "location": f["location"], "source_evidence": "Inspected fixture source"}
                    for f in requests[0]["findings_to_falsify"]]
            return replies
        host.task_batch = batch
        result = await team.execute(plan, host)
        candidates = [
            {"finding_id": f"F{i}", "location": "payments.py:1",
             "claim": "Potential fixture defect", "trigger": "fixture",
             "evidence": "payments.py:1", "consequence": "fixture",
             "severity": "high", "confidence": "medium", "discovery_origin": "lead-synthesis"}
            for i in range(33)]
        reconciled = await team.reconcile_candidates(plan, result, host, additions=candidates,
                                                     reason="large fixture inventory")
        self.assertEqual([f["finding_id"] for f in candidates],
                         [f["finding_id"] for f in reconciled["raw_findings"]])
        self.assertEqual([32, 1], [len(x[0]["findings_to_falsify"]) for x in host.batches
                         if x[0]["role"] == "finding-verifier" and x[0]["findings_to_falsify"]])
        self.assertFalse(reconciled.get("candidate_reconciliation_blocked", False))
        # A one-round slice pauses with pending IDs, not a permanent failure.
        more = [{**c, "finding_id": "new-" + c["finding_id"]} for c in candidates]
        paused = await team.reconcile_candidates(plan, reconciled, host, additions=more,
                                                  reason="budget exhaustion fixture", verification_budget=1)
        self.assertEqual(66, len(paused["raw_findings"]))
        self.assertEqual(["new-F32"], paused["candidate_verification_pending"])
        resumed = await team.reconcile_candidates(plan, paused, host, additions=[],
                                                  reason="host grants continuation", verification_budget=1)
        self.assertEqual([], resumed["candidate_verification_pending"])
        self.assertEqual(5, len(resumed["independent_verification"]["verification_rounds"]))
        dispositions = {item["finding_id"]: "refuted" for item in resumed["raw_findings"]}
        proof = team.finalize(resumed, self.ctx, self.repo, plan=plan,
            investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
            review_rationale="Synthetic fixture", lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
            finding_dispositions=dispositions)
        self.assertEqual("PASS", proof["review_status"], proof["unresolved_questions"])

    async def test_relay_budget_pauses_without_discarding_and_resumes(self):
        plan = self.plan()
        host = self.host(requests=True)
        original = host.task_batch

        async def batch(requests):
            replies = await original(requests)
            for reply in replies:
                if reply["relay_requests"]:
                    request = reply["relay_requests"][0]
                    reply["relay_requests"] = [{**request, "subject": f"Question {i}"} for i in range(35)]
            return replies

        host.task_batch = batch
        paused = await team.execute(plan, host, relay_budget=30)
        self.assertEqual(5, len(paused["pending_relay_requests"]))
        self.assertEqual(90, len(paused["peer_threads"]))
        proof = team.finalize(paused, self.ctx, self.repo, plan=plan,
            investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
            review_rationale="Synthetic fixture", lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[])
        self.assertEqual("INCOMPLETE", proof["review_status"])
        resumed = await team.resume_relay(plan, paused, host, relay_budget=5)
        self.assertEqual([], resumed["pending_relay_requests"])
        self.assertEqual(105, len(resumed["peer_threads"]))
        self.assertEqual(70, len(host.resumed))

    async def test_no_progress_stops_candidate_reconciliation(self):
        plan = self.plan()
        host = self.host()
        original = host.task_batch

        async def batch(requests):
            replies = await original(requests)
            if requests[0]["role"] == "finding-verifier":
                replies[0]["task_id"] = f"verifier-{len(host.batches)}"
                replies[0]["verified_findings"] = [
                    {"finding_id": f["finding_id"], "verification_status": "unverified",
                     "location": f["location"], "source_evidence": "Insufficient fixture evidence"}
                    for f in requests[0]["findings_to_falsify"]]
            return replies

        host.task_batch = batch
        result = await team.execute(plan, host)
        candidate = {"finding_id": "F1", "location": "payments.py:1",
                     "claim": "Potential fixture defect", "trigger": "fixture",
                     "evidence": "payments.py:1", "consequence": "fixture",
                     "severity": "high", "confidence": "medium", "discovery_origin": "lead-synthesis"}
        stopped = await team.reconcile_candidates(plan, result, host, additions=[candidate],
                                                  reason="fixture", verification_budget=10)
        self.assertTrue(stopped["candidate_reconciliation_blocked"])
        self.assertEqual(["F1"], stopped["candidate_verification_pending"])
        self.assertIn("candidate verification made no material coverage progress", stopped["unresolved_questions"])
        self.assertEqual(3, len(host.batches))

    async def test_initial_and_late_candidates_share_budget_and_checkpoint(self):
        plan = self.plan()
        host = self.host()
        original = host.task_batch
        initial = [
            {"finding_id": f"F{i}", "location": "payments.py:1",
             "claim": "Potential fixture defect", "trigger": "fixture",
             "evidence": "payments.py:1", "consequence": "fixture",
             "severity": "high", "confidence": "medium"}
            for i in range(35)]

        async def batch(requests):
            replies = await original(requests)
            if requests[0]["role"] == "finding-verifier":
                replies[0]["task_id"] = f"verifier-{len(host.batches)}"
                replies[0]["verified_findings"] = [
                    {"finding_id": f["finding_id"], "verification_status": "refuted",
                     "location": f["location"], "source_evidence": "Inspected fixture"}
                    for f in requests[0]["findings_to_falsify"]]
            else:
                replies[0]["candidate_findings"] = initial
            return replies

        host.task_batch = batch
        paused = await team.execute(plan, host, batch_size=16, verification_budget=1)
        self.assertEqual(initial, paused["raw_findings"])
        self.assertEqual([f"F{i}" for i in range(16, 35)], paused["candidate_verification_pending"])
        self.assertEqual(16, len(host.batches[-1][0]["findings_to_falsify"]))
        def finalize(record):
            return team.finalize(record, self.ctx, self.repo, plan=plan,
                investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
                review_rationale="Synthetic fixture", lead_reviewed_files=list(self.ctx["changed_files"]),
                lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
                finding_dispositions={f["finding_id"]: "refuted" for f in record["raw_findings"]})
        self.assertEqual("INCOMPLETE", finalize(paused)["review_status"])
        late = {**initial[0], "finding_id": "late", "discovery_origin": "lead-synthesis"}
        resumed = await team.reconcile_candidates(plan, paused, host, additions=[late],
            reason="late fixture", batch_size=16, verification_budget=1)
        self.assertEqual(["F32", "F33", "F34", "late"], resumed["candidate_verification_pending"])
        completed = await team.reconcile_candidates(plan, resumed, host, additions=[],
            reason="continue fixture", batch_size=16, verification_budget=1)
        self.assertEqual([], completed["candidate_verification_pending"])
        self.assertEqual([16, 16, 4], [len(x[0]["findings_to_falsify"]) for x in host.batches[1:]])
        self.assertEqual(36, len(completed["raw_findings"]))
        self.assertEqual(3, len(completed["independent_verification"]["verification_rounds"]))
        self.assertEqual("PASS", finalize(completed)["review_status"])

    async def test_initial_verification_failure_preserves_completed_round_and_pending(self):
        plan = self.plan()
        host = self.host()
        original = host.task_batch
        candidates = [
            {"finding_id": f"F{i}", "location": "payments.py:1",
             "claim": "Fixture claim", "trigger": "fixture", "evidence": "payments.py:1",
             "consequence": "fixture", "severity": "high", "confidence": "medium"}
            for i in range(3)]

        async def batch(requests):
            replies = await original(requests)
            if requests[0]["role"] == "finding-verifier":
                if len(host.batches) == 3:
                    raise RuntimeError("fixture verifier interrupted")
                replies[0]["verified_findings"] = [
                    {"finding_id": f["finding_id"], "verification_status": "refuted",
                     "location": f["location"], "source_evidence": "Inspected fixture"}
                    for f in requests[0]["findings_to_falsify"]]
            else:
                replies[0]["candidate_findings"] = candidates
            return replies

        host.task_batch = batch
        stopped = await team.execute(plan, host, batch_size=2)
        self.assertEqual(candidates, stopped["raw_findings"])
        self.assertEqual(["F2"], stopped["candidate_verification_pending"])
        self.assertEqual(1, len(stopped["independent_verification"]["verification_rounds"]))
        self.assertTrue(stopped["candidate_reconciliation_blocked"])

    async def test_r0_native_zero_lenses(self):
        plan = self.plan("R0", ["correctness"], tasks=True)
        self.assertEqual([], plan["selected_roles"])
        self.assertEqual("native-solo", plan["execution_mode"])
        result = await team.execute(plan, None)
        self.assertEqual([], result["team_members"])
        self.assertEqual("not-required", result["independent_verification"]["mode"])

    async def test_r1_zero_or_one_only(self):
        solo = self.plan("R1", [], tasks=True)
        self.assertEqual([], solo["selected_roles"])
        one = self.plan("R1", ["testing", "correctness"], tasks=True,
                        priorities={
                            "testing": {"rank": 1, "reason": "Changed assertions"},
                            "correctness": {"rank": 2, "reason": "Localized behavior"},
                        })
        self.assertEqual(["testing-reviewer"], one["selected_roles"])

    async def test_r2_uses_2_to_4_distinct_specialists(self):
        keys = ["correctness", "reliability", "security", "testing", "architecture"]
        priorities = {k: {"rank": i + 1, "reason": f"Verified {k} concern"}
                      for i, k in enumerate(keys)}
        plan = self.plan("R2", keys, priorities=priorities)
        self.assertEqual(4, len(plan["selected_roles"]))
        self.assertIn("architecture-reviewer", plan["omitted_roles"])

    async def test_r3_uses_3_to_5_and_isolated_verifier_always(self):
        keys = ["correctness", "reliability", "security", "testing", "architecture", "contract"]
        priorities = {k: {"rank": i + 1, "reason": f"Verified {k} concern"}
                      for i, k in enumerate(keys)}
        plan = self.plan("R3", keys, priorities=priorities)
        self.assertEqual(5, len(plan["selected_roles"]))
        self.assertIn("specification-reviewer", plan["omitted_roles"])
        host = self.host()
        result = await team.execute(plan, host)
        self.assertEqual(5, len(host.batches[0]))
        self.assertEqual(1, len(host.batches[1]))
        self.assertEqual("finding-verifier", host.batches[1][0]["role"])
        self.assertEqual("isolated-agent", result["independent_verification"]["mode"])
        self.assertEqual(None, result["review_status"])
        self.assertFalse(result["coordination"]["real_peer_delivery_observed"])

    async def test_r2_single_all_purpose_agent_is_rejected(self):
        with self.assertRaisesRegex(team.TeamPlanningError, "2-4 distinct concerns"):
            self.plan("R2", ["correctness"])

    async def test_over_capacity_unranked_concerns_fail_closed(self):
        with self.assertRaisesRegex(team.TeamPlanningError, "input order is not a risk ranking"):
            self.plan("R2", ["correctness", "testing", "architecture", "reliability", "contract"])

    async def test_risk_ranking_overrides_input_order(self):
        concerns = ["contract", "correctness", "testing", "reliability", "architecture"]
        priorities = {
            "architecture": {"rank": 1, "reason": "New service boundary affects all consumers"},
            "reliability": {"rank": 2, "reason": "Persisted external effects"},
            "contract": {"rank": 3, "reason": "Published contract changes"},
            "testing": {"rank": 4, "reason": "Cross-boundary regression tests"},
            "correctness": {"rank": 5, "reason": "Only a local helper changes"},
        }
        plan = self.plan("R2", concerns, priorities=priorities)
        self.assertEqual(
            ["architecture-reviewer", "reliability-reviewer", "specification-reviewer",
             "testing-reviewer"], plan["selected_roles"])
        self.assertIn("rank 5", plan["omitted_roles"]["correctness-reviewer"])
        self.assertIn("service boundary", plan["role_assignments"]["architecture-reviewer"]["reason"])
        self.assertEqual("contract", plan["n_justification"]["priority_ranking"][2]["concern"])
        self.assertEqual(concerns, plan["n_justification"]["input_concerns"])

    async def test_ranking_requires_complete_distinct_nonempty_evidence(self):
        concerns = ["architecture", "reliability", "security", "testing", "contract"]
        ranks = {k: {"rank": i + 1, "reason": k} for i, k in enumerate(concerns)}
        for bad in (
            {k: v for k, v in ranks.items() if k != "testing"},
            {**ranks, "security": {"rank": 2, "reason": "ties must not decide omissions"}},
            {**ranks, "architecture": {"rank": 1, "reason": " "}},
            {**ranks, "extra": {"rank": 6, "reason": "outside scope"}},
        ):
            with self.assertRaises(team.TeamPlanningError):
                self.plan("R2", concerns, priorities=bad)

    async def test_ranking_accepts_aliases_without_duplicate_roles(self):
        concerns = ["arch", "security", "correctness", "testing", "contract"]
        priorities = {
            "arch": {"rank": 1, "reason": "Changed boundary"},
            "security": {"rank": 2, "reason": "New trust boundary"},
            "correctness": {"rank": 3, "reason": "Behavior change"},
            "testing": {"rank": 4, "reason": "Acceptance coverage"},
            "contract": {"rank": 5, "reason": "Unchanged public contract"},
        }
        plan = self.plan("R2", concerns, priorities=priorities)
        self.assertEqual("architecture-reviewer", plan["selected_roles"][0])

    async def test_no_task_runtime_does_not_need_ranking(self):
        plan = self.plan("R2", ["architecture", "reliability", "security",
                                "testing", "contract"], tasks=False)
        self.assertEqual([], plan["selected_roles"])
        self.assertEqual("native-solo", plan["execution_mode"])

    async def test_r3_two_real_concerns_are_allowed_with_verifier(self):
        plan = self.plan("R3", ["security", "correctness"])
        self.assertEqual(2, len(plan["selected_roles"]))
        self.assertTrue(plan["n_justification"]["below_ideal_range"])
        self.assertTrue(plan["verifier_required"])

    async def test_no_tasks_falls_back_to_real_native_solo(self):
        plan = self.plan(tasks=False)
        self.assertEqual("native-solo", plan["execution_mode"])
        self.assertEqual([], plan["selected_roles"])
        result = await team.execute(plan, None)
        self.assertEqual([], result["team_members"])
        self.assertEqual("native-second-pass", result["independent_verification"]["mode"])

    async def test_task_without_messaging_is_team_relayed_not_native_solo(self):
        plan = self.plan(concerns=["correctness", "reliability", "testing"])
        host = self.host(requests=True)
        result = await team.execute(plan, host)
        self.assertEqual("team-relayed", result["execution_mode"])
        self.assertEqual(3, len(host.batches[0]))
        self.assertEqual(2, len(host.resumed))
        self.assertEqual("isolated-reliability-reviewer", host.resumed[0][0])
        self.assertEqual("isolated-correctness-reviewer", host.resumed[1][0])
        self.assertEqual(["challenge", "response", "resolution"], [m["kind"] for m in result["peer_threads"]])
        self.assertEqual([], result["unresolved_questions"])
        for task in host.batches[0]:
            self.assertEqual(plan["target"], task["target"])
            self.assertEqual("review-a", task["review_id"])
            self.assertIn("# ", task["agent_prompt"])

    async def test_claimed_direct_capability_without_delivery_is_relayed(self):
        plan = self.plan(concerns=["correctness", "reliability", "testing"], direct=True)
        host = self.host(requests=True)
        result = await team.execute(plan, host)
        self.assertEqual("team-relayed", result["execution_mode"])
        self.assertFalse(result["coordination"]["real_peer_delivery_observed"])

    async def test_real_observed_direct_challenge_and_response_is_live(self):
        plan = self.plan(concerns=["correctness", "reliability", "testing"], direct=True)
        host = self.host(observe_direct=True)
        result = await team.execute(plan, host)
        self.assertEqual("team-live", result["execution_mode"])
        self.assertTrue(result["coordination"]["real_peer_delivery_observed"])
        self.assertEqual(2, len(result["peer_threads"]))
        self.assertEqual([], host.resumed)

    async def test_live_audit_bound_preserves_complete_exchange_and_pass(self):
        from execution_evidence import validate_execution

        limit = team.DEFAULT_RELAY_BATCH
        for prefix, gap in ((limit - 2, 0), (limit - 1, 0), (limit, 0), (0, limit)):
            with self.subTest(prefix=prefix, gap=gap):
                plan = self.plan(direct=True)
                host = self.host(observe_direct=True)
                original = host.direct_message_audit

                async def long_audit(review_id):
                    request, response = await original(review_id)
                    def observation(i):
                        return {**request, "kind": "observation", "message_id": f"obs-{i}",
                                "body": "Not part of portable audit metadata"}
                    return ([observation(i) for i in range(prefix)]
                            + [request]
                            + [observation(i) for i in range(prefix, prefix + gap)]
                            + [response])

                host.direct_message_audit = long_audit
                result = await team.execute(plan, host)
                self.assertEqual("team-live", result["execution_mode"])
                ledger = result["peer_threads"]
                self.assertEqual(prefix + gap + 2, len(ledger))
                self.assertTrue(all("body" not in event for event in ledger))
                messages = [event["message_id"] for event in ledger]
                self.assertEqual(len(messages), len(set(messages)))
                self.assertLess(messages.index("a"), messages.index("b"))
                self.assertEqual([], host.resumed)
                proof = team.finalize(
                    result, self.ctx, self.repo, plan=plan,
                    investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
                    review_rationale="Synthetic long audit fixture",
                    lead_reviewed_files=list(self.ctx["changed_files"]),
                    lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
                )
                self.assertEqual("PASS", proof["review_status"], proof["unresolved_questions"])
                validate_execution(proof, plan)
                validate_execution(proof)

    async def test_long_audit_without_correlated_response_stays_relayed(self):
        plan = self.plan(direct=True)
        host = self.host(observe_direct=True)
        original = host.direct_message_audit

        async def incomplete_audit(review_id):
            request, response = await original(review_id)
            return ([{**request, "kind": "observation", "message_id": f"obs-{i}"}
                     for i in range(team.DEFAULT_RELAY_BATCH)]
                    + [request, {**response, "response_to": "unrelated-message"}])

        host.direct_message_audit = incomplete_audit
        result = await team.execute(plan, host)
        self.assertEqual("team-relayed", result["execution_mode"])
        self.assertFalse(result["coordination"]["real_peer_delivery_observed"])
        self.assertEqual([], result["peer_threads"])

    async def test_r1_nonblocking_observation_does_not_spawn_verifier(self):
        plan = self.plan("R1", ["correctness"])
        host = self.host()
        original = host.task_batch

        async def first_pass(requests):
            answers = await original(requests)
            if requests[0]["role"] != "finding-verifier":
                answers[0]["candidate_findings"] = [
                    {"finding_id": "low-1", "severity": "low", "confidence": "medium",
                     "location": "payments.py:1", "claim": "Sample low-impact concern",
                     "trigger": "test", "evidence": "payments.py:1",
                     "consequence": "none", "blocking": False},
                ]
            return answers

        host.task_batch = first_pass
        result = await team.execute(plan, host)
        self.assertEqual(1, len(host.batches))
        self.assertEqual("not-required", result["independent_verification"]["mode"])

    async def test_resume_unavailable_uses_new_narrow_task_and_records_ids(self):
        plan = self.plan("R2", ["correctness", "reliability"])
        host = self.host(requests=True)
        original = host.task_batch
        narrow_calls = []

        async def new_task(requests):
            if "relayed_message" not in requests[0]:
                return await original(requests)
            req = requests[0]
            narrow_calls.append(req)
            msg = req["relayed_message"]
            return [{
                "role": req["role"], "review_id": req["review_id"],
                "target": req["target"], "repository": req["repository"],
                "task_id": "new-" + req["role"],
                "kind": "response" if msg["kind"] == "challenge" else "resolution",
                "subject": "Inspected source", "evidence_refs": ["payments.py:1"],
            }]

        async def no_resume(task_id, msg):
            raise NotImplementedError("host has Task but not resume")

        host.task_batch = new_task
        host.resume = no_resume
        result = await team.execute(plan, host)
        self.assertEqual("team-relayed", result["execution_mode"])
        self.assertEqual("Task+new Task", result["coordination"]["transport"])
        self.assertEqual(2, len(narrow_calls))
        self.assertEqual([], result["unresolved_questions"])
        self.assertTrue(any(m.get("recipient_task_id") for m in result["peer_threads"]))

    async def test_stale_specialist_is_rejected(self):
        plan = self.plan()
        with self.assertRaisesRegex(team.TeamPlanningError, "stale"):
            await team.execute(plan, self.host(wrong_target=True))

    async def test_verifier_cannot_be_a_vote(self):
        plan = self.plan()
        result = await team.execute(plan, self.host(bad_verifier=True))
        self.assertTrue(result["candidate_reconciliation_blocked"])
        self.assertEqual("incomplete", result["independent_verification"]["mode"])
        self.assertIn("candidate verification failed (TeamPlanningError)", result["unresolved_questions"])
        proof = team.finalize(result, self.ctx, self.repo, plan=plan,
            investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
            review_rationale="Synthetic fixture", lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[])
        self.assertEqual("INCOMPLETE", proof["review_status"])

    async def test_finalize_rejects_missing_normalized_inventory(self):
        plan = self.plan()
        result = await team.execute(plan, self.host())
        with self.assertRaises((TypeError, team.TeamPlanningError)):
            team.finalize(result, self.ctx, self.repo, plan=plan,
                investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
                review_rationale="Synthetic fixture", lead_reviewed_files=list(self.ctx["changed_files"]),
                lead_independent=True, verified_blockers=[], unresolved_material=[])

    async def test_lead_only_passes_after_complete_reconciliation(self):
        plan = self.plan()
        result = await team.execute(plan, self.host())
        proof = team.finalize(
            result, self.ctx, self.repo,
            plan=plan, investigations=investigations(plan["n_justification"]["distinct_concerns"], self.ctx["changed_files"][0]),
            review_rationale="Synthetic fixture review",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", proof["review_status"])
        incomplete = team.finalize(
            result, self.ctx, self.repo,
            plan=plan, investigations=investigations(plan["n_justification"]["distinct_concerns"], self.ctx["changed_files"][0]),
            review_rationale="Synthetic fixture review",
            lead_reviewed_files=["payments.py"],
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("INCOMPLETE", incomplete["review_status"])

    async def test_blocker_requires_lead_source_confirmation_before_fail(self):
        plan = self.plan()
        result = await team.execute(plan, self.host())
        evidence = {
            "id": "F1", "verification_status": "unverified", "blocks_review": True,
            "location": "payments.py:1", "lead_confirmed": False,
        }
        kwargs = dict(plan=plan,
            investigations=investigations(plan["n_justification"]["distinct_concerns"], self.ctx["changed_files"][0]),
            review_rationale="Synthetic fixture review", lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, unresolved_material=["Fixture unresolved source inspection"])
        incomplete = team.finalize(result, self.ctx, self.repo, **kwargs,
            normalized_findings=[evidence], verified_blockers=[])
        self.assertEqual("INCOMPLETE", incomplete["review_status"])
        self.assertEqual([], incomplete["blocking_findings"])
        with self.assertRaisesRegex(team.TeamPlanningError, "lead_confirmed"):
            team.finalize(result, self.ctx, self.repo, **kwargs,
                normalized_findings=[evidence], verified_blockers=[evidence])
        evidence.update(lead_confirmed=True, verification_status="confirmed")
        failed = team.finalize(result, self.ctx, self.repo, **kwargs,
            normalized_findings=[evidence], verified_blockers=[evidence])
        self.assertEqual("FAIL", failed["review_status"])
        self.assertTrue(failed["unresolved_questions"])

    async def test_explicit_nonmaterial_questions_do_not_prevent_advisory_pass(self):
        plan = self.plan()
        result = await team.execute(plan, self.host())
        clean = team.finalize(
            result, self.ctx, self.repo,
            plan=plan, investigations=investigations(plan["n_justification"]["distinct_concerns"], self.ctx["changed_files"][0]),
            review_rationale="Synthetic fixture review",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[],
            unresolved_material=[{"question": "Optional display wording", "material": False}],
        )
        self.assertEqual("PASS", clean["review_status"])
        self.assertEqual(1, len(clean["unresolved_questions"]))

    async def test_likelihood_metadata_is_optional_but_invalid_values_rejected(self):
        valid = {
            "finding_id": "F1", "location": "payments.py:1",
            "claim": "Concurrent commit", "trigger": "retry",
            "evidence": "payments.py:1", "consequence": "duplicate",
            "severity": "high", "confidence": "medium",
            "likelihood": "low", "origin": "amplified-pre-existing",
            "amplification_reason": "New financial operation",
            "disposition": "decision-needed",
        }
        team._validate_finding(valid, {"payments.py"})
        valid["likelihood"] = "guaranteed"
        with self.assertRaisesRegex(team.TeamPlanningError, "likelihood"):
            team._validate_finding(valid, {"payments.py"})

    async def test_advisory_lead_can_report_complete_advisory_pass(self):
        plan = self.plan(implementer=True)
        self.assertEqual("advisory", plan["review_profile"])
        result = await team.execute(plan, self.host())
        final = team.finalize(
            result, self.ctx, self.repo,
            plan=plan, investigations=investigations(plan["n_justification"]["distinct_concerns"], self.ctx["changed_files"][0]),
            review_rationale="Synthetic fixture review",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=False, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", final["review_status"])
        self.assertEqual("advisory", final["review_profile"])
        self.assertFalse(final["reviewer_independent"])

    async def test_implementer_lead_never_passes_even_with_isolated_team(self):
        self.ctx["review_profile"] = "gate"
        plan = self.plan(implementer=True)
        result = await team.execute(plan, self.host())
        proof = team.finalize(
            result, self.ctx, self.repo,
            plan=plan, investigations=investigations(plan["n_justification"]["distinct_concerns"], self.ctx["changed_files"][0]),
            review_rationale="Synthetic fixture review",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=False, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("INCOMPLETE", proof["review_status"])
        self.assertFalse(proof["reviewer_independent"])

    async def test_workspace_mutation_invalidates_snapshot(self):
        (self.repo / "untracked.txt").write_text("initial\n")
        ctx = prepare_context(self.repo, allow_ocr=False)
        self.assertIn("workspace_fingerprint_sha256", ctx["target"])
        frozen = team.freeze(ctx, self.repo, risk_profile="R0",
                             concerns=[], task_available=False, isolated_tasks=False)
        result = await team.execute(frozen, None)
        (self.repo / "untracked.txt").write_text("mutated\n")
        out = team.finalize(
            result, ctx, self.repo,
            lead_reviewed_files=ctx["changed_files"],
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("INCOMPLETE", out["review_status"])
        self.assertIn("reviewed Git target/fingerprint changed", out["unresolved_questions"])

    async def test_missing_native_second_pass_evidence_blocks_r3(self):
        plan = self.plan(tasks=False)
        result = await team.execute(plan, None)
        bad = team.finalize(
            result, self.ctx, self.repo, lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("INCOMPLETE", bad["review_status"])
        supported = team.finalize(
            result, self.ctx, self.repo, lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
            plan=plan, investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
            review_rationale="Synthetic second-pass fixture",
            native_second_pass_evidence=["payments.py:1"],
        )
        self.assertEqual("PASS", supported["review_status"])

    async def test_execution_validator_rejects_inconsistent_team_records(self):
        from copy import deepcopy
        from execution_evidence import validate_execution, ExecutionEvidenceError
        plan = self.plan()
        result = await team.execute(plan, self.host())
        proof = team.finalize(
            result, self.ctx, self.repo, plan=plan,
            investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
            review_rationale="Synthetic fixture review",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", proof["review_status"])
        validate_execution(proof, plan)
        for label, corrupt in (
            ("duplicate Task", lambda p: p["team_members"][1].update(task_id=p["team_members"][0]["task_id"])),
            ("reused verifier", lambda p: p["independent_verification"].update(task_id=p["team_members"][0]["task_id"])),
            ("missing verifier", lambda p: p.update(independent_verification={"mode": "not-required"})),
            ("missing investigation", lambda p: p["investigations"].pop()),
            ("native bypass", lambda p: p.update(execution_mode="native-solo")),
            ("unknown capability", lambda p: p["capabilities"].update(isolated_tasks=None)),
            ("candidate silently dropped", lambda p: p.update(raw_findings=[{"finding_id": "F1"}])),
        ):
            altered = deepcopy(proof)
            corrupt(altered)
            with self.subTest(label=label), self.assertRaises(ExecutionEvidenceError):
                validate_execution(altered, plan)
                # A signed consumer without the preparation object also checks policy.
            with self.subTest(label=label, consumer="signed"), self.assertRaises(ExecutionEvidenceError):
                validate_execution(altered)

    async def test_live_pass_requires_correlated_delivered_exchange_and_frozen_profile(self):
        from copy import deepcopy
        from execution_evidence import validate_execution, ExecutionEvidenceError
        plan = self.plan(direct=True)
        result = await team.execute(plan, self.host(observe_direct=True))
        proof = team.finalize(
            result, self.ctx, self.repo, plan=plan,
            investigations=investigations(plan["n_justification"]["distinct_concerns"], "payments.py"),
            review_rationale="Synthetic live fixture",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", proof["review_status"])
        validate_execution(proof, plan)
        altered = deepcopy(proof)
        altered["peer_threads"] = [{"status": "delivered"}]
        with self.assertRaisesRegex(ExecutionEvidenceError, "direct peer exchange"):
            validate_execution(altered)
        altered = deepcopy(proof)
        altered["review_profile"] = "gate"
        with self.assertRaisesRegex(ExecutionEvidenceError, "frozen review_profile"):
            validate_execution(altered, plan)

    async def test_live_mode_still_relays_requests_the_audit_did_not_answer(self):
        plan = self.plan(concerns=["correctness", "reliability"], direct=True)
        host = self.host(requests=True, observe_direct=True)
        result = await team.execute(plan, host)
        self.assertEqual("team-live", result["execution_mode"])
        self.assertEqual(2, len(host.resumed))
        self.assertIn("Can two charges race?", [m.get("subject") for m in result["peer_threads"]])
        self.assertEqual([], result["unresolved_questions"])

    async def test_live_mode_keeps_a_request_the_audit_already_answered(self):
        plan = self.plan(concerns=["correctness", "reliability"], direct=True)
        host = self.host(requests=True, observe_direct=True, audit_subject="Can two charges race?")
        result = await team.execute(plan, host)
        self.assertEqual("team-live", result["execution_mode"])
        self.assertEqual([], host.resumed)
        self.assertEqual([], result["unresolved_questions"])

    def test_additional_source_inspection_does_not_expand_verdict_inventory(self):
        # Dependency exists on both sides of the final comparison; reverted.py
        # was added in the previous round and removed in the current one.
        git(self.repo, "checkout", "--detach", self.base)
        (self.repo / "dependency.py").write_text("value = 1\n")
        git(self.repo, "add", "dependency.py")
        git(self.repo, "commit", "-qm", "dependency fixture")
        self.base = git(self.repo, "rev-parse", "HEAD")
        (self.repo / "payments.py").write_text("amount=2\n")
        (self.repo / "reverted.py").write_text("temporary=1\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "previous round")
        prior = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "rm", "reverted.py")
        git(self.repo, "commit", "-qm", "revert path")
        self.head = git(self.repo, "rev-parse", "HEAD")
        self.ctx = prepare_context(self.repo, base=self.base, head=self.head, allow_ocr=False)
        delta = git(self.repo, "diff", "--name-only", prior, self.head).splitlines()
        # Supply the same delta shape as a frozen continuity plan, without
        # asserting evidence reuse in this inspection-scope unit test.
        self.ctx["continuity_plan"] = {"investigation_target": {"delta_files": delta}}
        plan = self.plan()
        self.assertEqual(["reverted.py"], plan["additional_investigation_files"])
        before = list(plan["changed_files"])
        team.validate_inspection_paths(["reverted.py", "dependency.py"], plan, additional=True)
        team.validate_inspection_paths(["payments.py", "reverted.py", "dependency.py"], plan)
        self.assertEqual(before, plan["changed_files"])
        with self.assertRaisesRegex(team.TeamPlanningError, "overlaps verdict inventory"):
            team.validate_inspection_paths(["payments.py"], plan, additional=True)
        with self.assertRaisesRegex(team.TeamPlanningError, "not pinned"):
            team.validate_inspection_paths(["missing.py"], plan, additional=True)
        with self.assertRaises(team.TeamPlanningError):
            team.validate_inspection_paths(["../outside.py"], plan, additional=True)
        with self.assertRaises(team.TeamPlanningError):
            team.validate_inspection_paths([{"path": "dependency.py"}], plan, additional=True)
        with self.assertRaises(team.TeamPlanningError):
            team._paths(["reverted.py"], set(plan["changed_files"]))

    async def test_finalized_evidence_lists_unreviewed_files(self):
        plan = self.plan()
        result = await team.execute(plan, self.host())
        proof = team.finalize(
            result, self.ctx, self.repo,
            plan=plan, investigations=investigations(plan["n_justification"]["distinct_concerns"], self.ctx["changed_files"][0]),
            review_rationale="Synthetic fixture review",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual([], proof["unreviewed_files"])
        prepared = {**self.ctx, "review_risk_profile": plan["risk_profile"], "team_plan": plan}
        validate_evidence(proof, prepared, self.repo, expected_context_sha256=context_sha256(prepared))
        partial = team.finalize(
            result, self.ctx, self.repo,
            plan=plan, investigations=investigations(plan["n_justification"]["distinct_concerns"], self.ctx["changed_files"][0]),
            review_rationale="Synthetic fixture review",
            lead_reviewed_files=["payments.py"],
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual(
            sorted(set(self.ctx["changed_files"]) - {"payments.py"}),
            partial["unreviewed_files"],
        )

    def test_verified_readme_outside_the_diff_is_a_valid_finding_location(self):
        (self.repo / "README.md").write_text("# Payments\n")
        git(self.repo, "add", "README.md")
        git(self.repo, "commit", "-q", "-m", "docs")
        head = git(self.repo, "rev-parse", "HEAD")
        finding = {
            "finding_id": "doc-1", "location": "README.md:1",
            "claim": "The guide still describes the old amount",
            "trigger": "amount change", "evidence": "README.md:1",
            "consequence": "An operator follows a stale step",
            "severity": "medium", "confidence": "high",
        }
        team._validate_finding(finding, {"payments.py"}, repo=self.repo, head=head)

    def test_unchanged_source_file_is_not_a_documentation_location(self):
        finding = {
            "finding_id": "src-1", "location": "tests.py:1",
            "claim": "A source file outside the diff",
            "trigger": "change", "evidence": "tests.py:1",
            "consequence": "unrelated",
            "severity": "low", "confidence": "low",
        }
        with self.assertRaisesRegex(team.TeamPlanningError, "changed file"):
            team._validate_finding(finding, {"payments.py"}, repo=self.repo, head=self.head)

    async def test_readme_finding_does_not_abort_the_specialist_batch(self):
        git(self.repo, "checkout", "-q", self.base)
        (self.repo / "README.md").write_text("# Payments\n")
        git(self.repo, "add", "README.md")
        git(self.repo, "commit", "-q", "-m", "docs")
        docs = git(self.repo, "rev-parse", "HEAD")
        (self.repo / "payments.py").write_text("amount=2\n")
        (self.repo / "tests.py").write_text("assert True\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "feature")
        head = git(self.repo, "rev-parse", "HEAD")
        ctx = prepare_context(self.repo, base=docs, head=head, allow_ocr=False)
        plan = team.freeze(
            ctx, self.repo, risk_profile="R2", concerns=["correctness", "reliability"],
            task_available=True, isolated_tasks=True, direct_peer_supported=False,
            lead_implemented_change=False, review_id="review-a",
        )
        host = self.host()
        host._repository = str(self.repo.resolve())
        host._target = dict(ctx["target"])
        original = host.task_batch
        finding = {
            "finding_id": "doc-1", "location": "README.md:1",
            "claim": "The guide still describes the old amount",
            "trigger": "amount change", "evidence": "README.md:1",
            "consequence": "An operator follows a stale step",
            "severity": "medium", "confidence": "high",
        }

        async def first_pass(requests):
            answers = await original(requests)
            if requests[0]["role"] == "finding-verifier":
                answers[0]["verified_findings"] = [{
                    "finding_id": "doc-1", "verification_status": "confirmed",
                    "location": "README.md:1",
                    "source_evidence": "README.md:1 names the old amount",
                }]
                return answers
            for answer in answers:
                if answer["role"] == "correctness-reviewer":
                    answer["candidate_findings"] = [finding]
            return answers

        host.task_batch = first_pass
        result = await team.execute(plan, host)
        self.assertEqual("README.md:1", result["raw_findings"][0]["location"])
        self.assertNotIn("README.md", result["changed_files"])

    async def _native_pass(self):
        from execution_evidence import validate_execution
        plan = self.plan(risk="R2", concerns=["correctness", "security"], tasks=False)
        result = await team.execute(plan, None)
        proof = team.finalize(
            result, self.ctx, self.repo, plan=plan,
            investigations=investigations(plan["cumulative_concerns"], "payments.py"),
            review_rationale="Native Round 1 fixture review",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", proof["review_status"])
        validate_execution(proof)
        return proof

    async def test_no_plan_pass_requires_review_round_and_round_one_identity(self):
        from copy import deepcopy
        from execution_evidence import validate_execution, ExecutionEvidenceError
        proof = await self._native_pass()
        omitted = deepcopy(proof)
        omitted.pop("review_round", None)
        with self.assertRaisesRegex(ExecutionEvidenceError, "review_round"):
            validate_execution(omitted)
        undersized = deepcopy(proof)
        undersized["review_round"] = 1
        undersized["round_risk_profile"] = "R1"
        undersized["round_concerns"] = ["correctness"]
        undersized["n_justification"] = dict(undersized["n_justification"])
        undersized["n_justification"]["distinct_concerns"] = ["correctness"]
        undersized["n_justification"]["minimum"] = 0
        undersized["n_justification"]["maximum"] = 1
        with self.assertRaisesRegex(ExecutionEvidenceError, "Round 1"):
            validate_execution(undersized)

    def test_no_plan_rejects_later_round_without_verified_continuity(self):
        from execution_evidence import validate_execution, ExecutionEvidenceError
        from review_execution_fixture import unverified_later_round_record
        proof = unverified_later_round_record(self.ctx["changed_files"])
        for extra in ({}, {"continuity_verified": True}, {"continuity": {"prior_evidence_refs": ["forged"]}}):
            with self.subTest(extra=extra), self.assertRaisesRegex(ExecutionEvidenceError, "verified continuity"):
                validate_execution({**proof, **extra})

    def test_verified_later_round_cannot_declare_empty_cumulative_r2_floor(self):
        from execution_evidence import validate_execution, ExecutionEvidenceError
        from review_execution_fixture import unverified_later_round_record
        proof = unverified_later_round_record(self.ctx["changed_files"])
        with self.assertRaisesRegex(ExecutionEvidenceError, "distinct cumulative concerns"):
            validate_execution(proof, continuity_verified=True)
        with self.assertRaisesRegex(team.TeamPlanningError, "distinct cumulative concerns"):
            self.plan(risk="R2", concerns=[], round_risk="R0", round_concerns=[])

    async def test_no_plan_pass_binds_distinct_concerns_to_round_concerns(self):
        continuity = await self.full_current_continuity()
        from copy import deepcopy
        from execution_evidence import validate_execution, ExecutionEvidenceError
        plan = self.plan(
            risk="R2", concerns=["correctness", "security"], tasks=False,
            round_risk="R1", round_concerns=["correctness"],
        )
        result = await team.execute(plan, None)
        proof = team.finalize(
            result, self.ctx, self.repo, plan=plan, continuity=continuity,
            investigations=investigations(plan["cumulative_concerns"], "payments.py"),
            review_rationale="Native Round 2 fixture review",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", proof["review_status"], proof.get("unresolved_questions"))
        mismatched = deepcopy(proof)
        mismatched["n_justification"] = dict(mismatched["n_justification"])
        mismatched["n_justification"]["distinct_concerns"] = ["security"]
        with self.assertRaisesRegex(ExecutionEvidenceError, "round_concerns"):
            validate_execution(mismatched, continuity_verified=True)

    async def test_finalizer_rejects_later_round_plan_without_reconciliation(self):
        plan = self.plan(risk="R2", concerns=["correctness", "security"], tasks=False,
                         round_risk="R1", round_concerns=["correctness"])
        result = await team.execute(plan, None)
        proof = team.finalize(
            result, self.ctx, self.repo, plan=plan,
            investigations=investigations(plan["cumulative_concerns"], "payments.py"),
            review_rationale="Plan alone cannot authorize later-round execution",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("INCOMPLETE", proof["review_status"])
        self.assertIn("later review rounds require verified continuity", proof["unresolved_questions"])

    def test_later_round_freeze_requires_continuity(self):
        with self.assertRaisesRegex(team.TeamPlanningError, "continuity"):
            team.freeze(
                self.ctx, self.repo, risk_profile="R3",
                concerns=["correctness", "reliability", "security"],
                task_available=True, isolated_tasks=True,
                risk_rationale="Fixture risk", capability_evidence="Fixture Task host",
                round_risk_profile="R1", round_concerns=["correctness"],
                round_risk_rationale="Declared later round without prior review",
                review_round=2,
            )

    async def test_round_two_activates_still_reachable_lens_when_tasks_exist(self):
        continuity = await self.full_current_continuity()
        plan = self.plan(
            risk="R2",
            concerns=["correctness", "security"],
            round_risk="R1",
            round_concerns=["correctness"],
        )
        self.assertEqual(["correctness-reviewer"], plan["selected_roles"])
        host = self.host()
        result = await team.execute(plan, host)
        dispatched = [request["role"] for batch in host.batches for request in batch]
        self.assertIn("security-reviewer", dispatched)
        activated = [item["role"] for item in result.get("floor_activations", [])]
        self.assertIn("security-reviewer", activated)
        proof = team.finalize(
            result, self.ctx, self.repo, plan=plan, continuity=continuity,
            investigations=investigations(["correctness", "security"], "payments.py"),
            review_rationale="Still-reachable security lens activated before PASS",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", proof["review_status"], proof.get("unresolved_questions"))
        from copy import deepcopy
        from execution_evidence import validate_execution, ExecutionEvidenceError
        missing = deepcopy(proof)
        missing["floor_activations"] = []
        with self.assertRaisesRegex(ExecutionEvidenceError, "still-reachable"):
            validate_execution(missing, continuity_verified=True)

    async def test_native_round_repeating_cumulative_concerns_still_activates_their_lenses(self):
        continuity = await self.full_current_continuity()
        from execution_evidence import validate_execution, ExecutionEvidenceError
        concerns = ["correctness", "security"]
        plan = self.plan(risk="R2", concerns=concerns, round_risk="R0", round_concerns=concerns)
        self.assertEqual([], plan["selected_roles"])
        result = await team.execute(plan, self.host())
        self.assertEqual(["correctness-reviewer", "security-reviewer"],
                         [item["role"] for item in result["floor_activations"]])
        proof = team.finalize(
            result, self.ctx, self.repo, plan=plan, continuity=continuity,
            investigations=investigations(concerns, "payments.py"),
            review_rationale="Cumulative lenses activated for a native round",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
        )
        self.assertEqual("PASS", proof["review_status"], proof.get("unresolved_questions"))
        with self.assertRaisesRegex(ExecutionEvidenceError, "still-reachable"):
            validate_execution({**proof, "floor_activations": []}, continuity_verified=True)

    async def test_lower_round_risk_activates_the_concern_its_cap_left_out(self):
        concerns = ["correctness", "security"]
        plan = self.plan(
            risk="R2", concerns=concerns, round_risk="R1", round_concerns=concerns,
            priorities={"correctness": {"rank": 1, "reason": "delta changes the amount"},
                        "security": {"rank": 2, "reason": "guard is indirectly affected"}},
        )
        self.assertEqual(["correctness-reviewer"], plan["selected_roles"])
        result = await team.execute(plan, self.host())
        self.assertEqual(["security-reviewer"], [item["role"] for item in result["floor_activations"]])

    async def test_cap_omission_at_equal_risk_activates_no_extra_specialist(self):
        concerns = ["contract", "correctness", "security", "reliability", "testing"]
        plan = self.plan(
            risk="R2", concerns=concerns,
            priorities={concern: {"rank": rank, "reason": f"fixture evidence for {concern}"}
                        for rank, concern in enumerate(concerns, 1)},
        )
        self.assertEqual(4, len(plan["selected_roles"]))
        result = await team.execute(plan, self.host())
        self.assertEqual([], result["floor_activations"])

    async def test_floor_specialist_relay_requests_are_relayed_not_dropped(self):
        plan = self.plan(
            risk="R2",
            concerns=["correctness", "security"],
            round_risk="R1",
            round_concerns=["correctness"],
        )
        host = self.host()
        original = host.task_batch

        async def batch(requests):
            replies = await original(requests)
            for reply in replies:
                if reply["role"] == "security-reviewer":
                    reply["relay_requests"] = [{
                        "recipient_role": "correctness-reviewer", "kind": "challenge",
                        "subject": "Can the guard be bypassed?",
                        "requested_action": "Trace the authorization guard",
                        "evidence_refs": ["payments.py:1"],
                    }]
            return replies

        host.task_batch = batch
        result = await team.execute(plan, host)
        self.assertTrue(result["peer_threads"])
        self.assertEqual([], result["pending_relay_requests"])
        self.assertEqual([], result["unresolved_questions"])

    async def test_pending_floor_relay_can_be_resumed(self):
        plan = self.plan(
            risk="R2",
            concerns=["correctness", "security"],
            round_risk="R1",
            round_concerns=["correctness"],
        )
        host = self.host()
        original = host.task_batch

        async def batch(requests):
            replies = await original(requests)
            for reply in replies:
                if reply["role"] == "security-reviewer":
                    reply["relay_requests"] = [{
                        "recipient_role": "correctness-reviewer", "kind": "challenge",
                        "subject": f"Floor question {i}",
                        "requested_action": "Trace the authorization guard",
                        "evidence_refs": ["payments.py:1"],
                    } for i in range(2)]
            return replies

        host.task_batch = batch
        paused = await team.execute(plan, host, relay_budget=1)
        self.assertEqual(1, len(paused["pending_relay_requests"]))
        resumed = await team.resume_relay(plan, paused, host, relay_budget=5)
        self.assertEqual([], resumed["pending_relay_requests"])
        self.assertEqual([], resumed["unresolved_questions"])
        self.assertEqual(6, len(resumed["peer_threads"]))

    async def test_round_specialist_can_challenge_a_floor_specialist(self):
        plan = self.plan(
            risk="R2", concerns=["correctness", "reliability"],
            round_risk="R1", round_concerns=["correctness"],
        )
        result = await team.execute(plan, self.host(requests=True))
        self.assertEqual(["reliability-reviewer"], [item["role"] for item in result["floor_activations"]])
        self.assertEqual(["challenge", "response", "resolution"],
                         [message["kind"] for message in result["peer_threads"]])
        self.assertEqual("reliability-reviewer", result["peer_threads"][0]["recipient_role"])
        self.assertEqual([], result["unresolved_questions"])

    async def test_round_and_floor_requests_share_one_relay_budget(self):
        plan = self.plan(
            risk="R2", concerns=["correctness", "reliability"],
            round_risk="R1", round_concerns=["correctness"],
        )
        host = self.host(requests=True)
        original = host.task_batch

        async def batch(requests):
            replies = await original(requests)
            for reply in replies:
                if reply["role"] == "reliability-reviewer":
                    reply["relay_requests"] = [{
                        "recipient_role": "correctness-reviewer", "kind": "challenge",
                        "subject": "Is the retry idempotent?",
                        "requested_action": "Trace the retry path",
                        "evidence_refs": ["payments.py:1"],
                    }]
            return replies

        host.task_batch = batch
        paused = await team.execute(plan, host, relay_budget=1)
        self.assertEqual(3, len(paused["peer_threads"]))
        self.assertEqual(["reliability-reviewer"],
                         [sender for sender, _ in paused["pending_relay_requests"]])

    async def test_direct_exchange_with_a_floor_specialist_is_not_relayed_again(self):
        plan = self.plan(
            risk="R2", concerns=["correctness", "reliability"], direct=True,
            round_risk="R1", round_concerns=["correctness"],
        )
        host = self.host(requests=True, observe_direct=True, audit_subject="Can two charges race?")
        result = await team.execute(plan, host)
        self.assertEqual("team-live", result["execution_mode"])
        self.assertEqual([], host.resumed)

    async def test_floor_critical_candidate_in_r0_round_reaches_isolated_verifier(self):
        continuity = await self.full_current_continuity()
        plan = self.plan(
            risk="R2",
            concerns=["correctness", "security"],
            round_risk="R0",
            round_concerns=[],
        )
        self.assertEqual("native-solo", plan["execution_mode"])
        host = self.host()
        original = host.task_batch
        candidate = {"finding_id": "F1", "location": "payments.py:1",
                     "claim": "Authorization bypass", "trigger": "fixture input",
                     "evidence": "payments.py:1 source guard", "consequence": "material loss",
                     "severity": "critical", "confidence": "high", "blocking": True}

        async def batch(requests):
            replies = await original(requests)
            if requests[0]["role"] == "finding-verifier":
                replies[0]["verified_findings"] = [{
                    "finding_id": "F1", "verification_status": "refuted",
                    "location": "payments.py:1", "source_evidence": "Inspected fixture guard"}]
            else:
                for reply in replies:
                    if reply["role"] == "security-reviewer":
                        reply["candidate_findings"] = [candidate]
            return replies

        host.task_batch = batch
        result = await team.execute(plan, host)
        self.assertEqual("isolated-agent", result["independent_verification"]["mode"])
        self.assertEqual([], result["candidate_verification_pending"])
        proof = team.finalize(
            result, self.ctx, self.repo, plan=plan, continuity=continuity,
            investigations=investigations(["correctness", "security"], "payments.py"),
            review_rationale="Floor critical candidate independently refuted",
            lead_reviewed_files=list(self.ctx["changed_files"]),
            lead_independent=True, normalized_findings=[], verified_blockers=[], unresolved_material=[],
            finding_dispositions={"F1": "refuted"},
        )
        self.assertEqual("PASS", proof["review_status"], proof.get("unresolved_questions"))


if __name__ == "__main__":
    unittest.main()
