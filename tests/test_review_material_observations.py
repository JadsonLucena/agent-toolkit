"""Deterministic handoff regressions; fake host does not establish isolation."""
import asyncio
import copy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters/review"))
import team_orchestration as team


class MaterialObservationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()
        git("init")
        git("config", "user.name", "Fixture")
        git("config", "user.email", "fixture@example.test")
        (self.repo / "service.py").write_text("value = 1\n")
        (self.repo / "dependency.py").write_text("allowed = True\n")
        (self.repo / "many_lines.py").write_text(
            "".join(f"value_{i} = {i}\n" for i in range(1, 16)))
        (self.repo / "nested").mkdir()
        (self.repo / "nested" / "source.py").write_bytes(b"first\nsecond")
        (self.repo / "empty.py").write_bytes(b"")
        (self.repo / "source-link.py").symlink_to("dependency.py")
        (self.repo / "binary.dat").write_bytes(b"a\x00b")
        git("add", ".")
        git("commit", "-m", "fixture")
        head = git("rev-parse", "HEAD")
        self.plan = {
            "review_id": "r", "repository": str(self.repo), "target": {"head_sha": head},
            "scope": {}, "changed_files": ["service.py"], "risk_profile": "R1",
            "risk_rationale": "local fixture", "capability_evidence": "fake fixture",
            "selected_roles": ["security-reviewer"],
            "role_assignments": {"security-reviewer": {"reason": "security"}},
            "execution_mode": "team-relayed", "capabilities": {
                "task_available": True, "isolated_tasks": True, "direct_peer_supported": False},
            "n_justification": {}, "omitted_roles": {}, "verifier_required": False,
            "lead_implemented_change": False,
        }
        self.reply = {
            "review_id": "r", "repository": str(self.repo), "target": self.plan["target"],
            "verified_head_sha": head, "role": "security-reviewer", "task_id": "task-1",
            "reviewed_files": ["service.py"], "candidate_findings": [],
            "uncertainties": [], "relay_requests": [],
            "material_observations": [{"observation_id": "O1", "claim": "dependency is inspected",
                                      "scope": "admission", "evidence_refs": ["dependency.py:1"],
                                      "limitations": ["retry not assessed"]}],
        }

    def test_finding_free_unchanged_dependency_reaches_lead(self):
        reply = self.reply
        class Host:
            async def task_batch(self, requests):
                return [reply]
        result = asyncio.run(team.execute(self.plan, Host()))
        self.assertEqual([], result["raw_findings"])
        entry = result["specialist_observations"][0]
        self.assertEqual("security-reviewer", entry["role"])
        self.assertEqual("task-1", entry["task_id"])
        self.assertEqual(self.plan["target"], entry["target"])
        self.assertEqual(reply["material_observations"], entry["observations"])
        self.assertIsNone(result["review_status"])

    def test_optional_observations_and_invalid_observations(self):
        without_observations = copy.deepcopy(self.reply)
        del without_observations["material_observations"]
        team._validate_first_pass([without_observations], self.plan)
        original = self.reply["material_observations"][0]
        for bad in (
            [{**original, "evidence_refs": []}],
            [{**original, "evidence_refs": ["missing.py:1"]}],
            [{**original, "evidence_refs": ["../escape:1"]}],
            [{**original, "target": {"head_sha": "b" * 40}}],
            [original, original],
            [{**original, "claim": " "}],
            [{**original, "assumptions": [" "]}],
            [{**original, "limitations": "not an array"}],
        ):
            with self.subTest(bad=bad), self.assertRaises(team.TeamPlanningError):
                team._validate_first_pass([{**self.reply, "material_observations": bad}], self.plan)
        with self.assertRaises(team.TeamPlanningError):
            team._validate_first_pass([{**self.reply, "verified_head_sha": "b" * 40}], self.plan)

    def test_references_bind_to_regular_files_and_actual_line_bounds(self):
        original = self.reply["material_observations"][0]
        for workspace in (False, True):
            plan = copy.deepcopy(self.plan)
            if workspace:
                plan["target"]["workspace_fingerprint_sha256"] = "fixture"
            def validate(ref):
                reply = {**self.reply, "target": plan["target"],
                         "material_observations": [{**original, "evidence_refs": [ref]}]}
                return team._validate_first_pass([reply], plan)
            for valid in ("dependency.py:1", "nested/source.py:2", "nested/source.py:1-2"):
                with self.subTest(workspace=workspace, ref=valid):
                    validate(valid)
            for invalid in ("nested:1", "dependency.py:2", "dependency.py:999999",
                            "nested/source.py:1-3", "nested/source.py:2-1",
                            "empty.py:1", "source-link.py:1", "binary.dat:1"):
                with self.subTest(workspace=workspace, ref=invalid), self.assertRaises(team.TeamPlanningError):
                    validate(invalid)

    def test_commit_reference_uses_frozen_content_not_worktree(self):
        (self.repo / "dependency.py").write_text("changed\nsecond\n")
        observation = self.reply["material_observations"][0]
        observation["evidence_refs"] = ["dependency.py:2"]
        with self.assertRaisesRegex(team.TeamPlanningError, "source length"):
            team._validate_first_pass([self.reply], self.plan)
        plan = copy.deepcopy(self.plan)
        plan["target"]["workspace_fingerprint_sha256"] = "fixture"
        team._validate_first_pass([{**self.reply, "target": plan["target"]}], plan)

    def test_material_handoff_has_no_arbitrary_quotas_and_preserves_order(self):
        original = self.reply["material_observations"][0]
        observations = [
            {**original, "observation_id": f"O{i}", "claim": f"Distinct observation {i}"}
            for i in range(33, 0, -1)
        ]
        # More than twelve distinct, valid references and text items; a
        # legitimate long claim is not an invalid observation.
        observations[0]["claim"] = "a" * 2049
        observations[0]["evidence_refs"] = [f"many_lines.py:{i}" for i in range(1, 14)]
        observations[0]["assumptions"] = [f"Assumption {i}" for i in range(13)]
        observations[0]["related_obligations"] = [f"OB-{i}" for i in range(13)]
        observations[0]["limitations"] = [f"Limitation {i}" for i in range(13)]
        for workspace in (False, True):
            plan = copy.deepcopy(self.plan)
            if workspace:
                plan["target"]["workspace_fingerprint_sha256"] = "fixture"
            reply = {**self.reply, "target": plan["target"],
                     "material_observations": observations}
            class Host:
                async def task_batch(self, requests):
                    return [reply]
            with self.subTest(workspace=workspace), patch.object(
                    team, "_observation_source_bytes", wraps=team._observation_source_bytes) as read:
                result = asyncio.run(team.execute(plan, Host()))
                # One read per distinct source in this validation, even when
                # many valid observations refer to it.
                self.assertEqual(2, read.call_count)
            received = result["specialist_observations"][0]["observations"]
            self.assertEqual(observations, received)
            self.assertEqual([f"O{i}" for i in range(33, 0, -1)],
                             [item["observation_id"] for item in received])
            self.assertIsNone(result["review_status"])

    def test_host_reported_material_transfer_gap_is_retained(self):
        limitation = "Transport prevented retrieval of material retry evidence for AUTH-01"
        reply = {**self.reply, "uncertainties": [limitation]}
        class Host:
            async def task_batch(self, requests):
                return [reply]
        result = asyncio.run(team.execute(self.plan, Host()))
        self.assertEqual([limitation], result["specialist_uncertainties"])
        self.assertEqual(reply["material_observations"],
                         result["specialist_observations"][0]["observations"])
        self.assertIsNone(result["review_status"])
