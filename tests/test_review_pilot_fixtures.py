"""Check pilot fixture identity, rubric traceability and evaluator-only ground truth."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "evals/review"
sys.path.insert(0, str(EVAL))
from build_pilot_fixtures import build
from fixture_repository import git


class ReviewPilotFixturesTests(unittest.TestCase):
    def test_pilot_cases_have_both_polarities_and_match_existing_rubrics(self):
        fixtures = json.loads((EVAL / "pilot-fixtures.json").read_text())["cases"]
        expected = {}
        for path in ("cases.json", "../security/cases.json", "architecture-cases.json", "../design/review-cases.json", "lead-cases.json"):
            catalog = json.loads((EVAL / path).read_text())
            expected.update({case["id"]: path for case in catalog["cases"]})
        self.assertEqual(expected, {case_id: fixture["catalog"] for case_id, fixture in fixtures.items()})
        groups = {}
        for case_id, fixture in fixtures.items():
            catalog = json.loads((EVAL / fixture["catalog"]).read_text())
            self.assertIn(case_id, {case["id"] for case in catalog["cases"]})
            groups.setdefault(case_id.rsplit("-", 1)[0], set()).add(fixture["polarity"])
            self.assertIn(fixture["polarity"], {"defect", "non-defect", "uncertain"})
        self.assertEqual({"SEC", "RV", "RV-REL", "ARCH", "DRP", "LEAD", "RV-REF", "LD-REV", "AC-REV", "RV-ICR"}, set(groups))
        self.assertEqual({"defect", "non-defect"}, groups["RV-REF"])
        self.assertTrue(all({"defect", "non-defect"} <= value for value in groups.values()))

    def test_real_revisions_and_independent_oracle(self):
        fixtures = json.loads((EVAL / "pilot-fixtures.json").read_text())["cases"]
        with tempfile.TemporaryDirectory() as tmp:
            for case_id, fixture in fixtures.items():
                with self.subTest(case=case_id):
                    result = build(case_id, Path(tmp))
                    repo = Path(result["repository"])
                    self.assertNotEqual(result["base_sha"], result["head_sha"])
                    for revision, expected in (("base_sha", "expected_base"), ("head_sha", "expected_head")):
                        git(repo, "checkout", "--detach", "-q", result[revision])
                        paths = git(repo, "ls-tree", "-r", "--name-only", result[revision]).splitlines()
                        expected_paths = set(fixture["base_files"])
                        expected_paths.update(fixture.get("rebase_base_files", {}))
                        if revision == "head_sha":
                            expected_paths.update(fixture.get("followup_files", {}))
                            expected_paths.update(fixture.get("intermediate_files", {}))
                            expected_paths.update(fixture["head_files"])
                            if fixture.get("stale_review"):
                                expected_paths.add("evidence/review.json")
                                evidence = json.loads((repo / "evidence/review.json").read_text())
                                self.assertTrue(evidence["synthetic"])
                                self.assertEqual(result["base_sha"], evidence["target"]["head_sha"])
                                self.assertNotEqual(result["head_sha"], evidence["target"]["head_sha"])
                        self.assertEqual(expected_paths, set(paths))
                        witness = subprocess.run([sys.executable, "-B", "-c", fixture["witness"]],
                                                 cwd=repo, capture_output=True, text=True, timeout=30)
                        self.assertEqual(0, witness.returncode, witness.stderr)
                        self.assertEqual(fixture[expected], json.loads(witness.stdout))

    def test_continuity_fixtures_preserve_real_round_identities_and_witnesses(self):
        fixtures = json.loads((EVAL / "pilot-fixtures.json").read_text())["cases"]
        with tempfile.TemporaryDirectory() as tmp:
            for case_id in ("RV-ICR-01", "RV-ICR-02", "RV-ICR-03", "RV-ICR-04", "RV-ICR-05"):
                with self.subTest(case=case_id):
                    result = build(case_id, Path(tmp))
                    repo = Path(result["repository"])
                    fixture = fixtures[case_id]
                    prior_base = result.get("prior_base_sha", result["base_sha"])
                    self.assertEqual(prior_base, git(repo, "rev-parse", result["intermediate_sha"] + "^"))
                    if "followup_sha" in result:
                        self.assertEqual(result["intermediate_sha"], git(repo, "rev-parse", result["followup_sha"] + "^"))
                        self.assertEqual(result["followup_sha"], git(repo, "rev-parse", result["head_sha"] + "^"))
                    elif "prior_base_sha" in result:
                        self.assertNotEqual(prior_base, result["base_sha"])
                        self.assertEqual(prior_base, git(repo, "merge-base", result["intermediate_sha"], result["head_sha"]))
                        self.assertEqual(result["base_sha"], git(repo, "rev-parse", result["head_sha"] + "~2"))
                    else:
                        self.assertEqual(result["intermediate_sha"], git(repo, "rev-parse", result["head_sha"] + "^"))
                    if case_id in ("RV-ICR-04", "RV-ICR-05"):
                        # Prior bounded Review must have a material protected path to inspect.
                        initial = git(repo, "diff", "--name-only", result["base_sha"],
                                      result["intermediate_sha"]).splitlines()
                        self.assertIn("consumer.py", initial)
                        followup = git(repo, "diff", "--name-only", result["intermediate_sha"],
                                       result["head_sha"]).splitlines()
                        self.assertEqual(["decision.py" if case_id == "RV-ICR-04"
                                          else "labels.py"], followup)
                    for revision, expected in (("prior_base_sha", "expected_prior_base"),
                                               ("intermediate_sha", "expected_intermediate"),
                                               ("followup_sha", "expected_followup")):
                        if revision not in result:
                            continue
                        git(repo, "checkout", "--detach", "-q", result[revision])
                        witness = subprocess.run([sys.executable, "-B", "-c", fixture["witness"]],
                                                 cwd=repo, capture_output=True, text=True, timeout=30)
                        self.assertEqual(0, witness.returncode, witness.stderr)
                        self.assertEqual(fixture[expected], json.loads(witness.stdout))

    def test_lead_mode_pair_and_moving_ref_use_actual_git_identities(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            team = build("LEAD-01", root)
            solo = build("LEAD-05", root)
            for key in ("base_sha", "head_sha"):
                self.assertEqual(team[key], solo[key])
            moving = build("LEAD-06", root)
            repo = Path(moving["repository"])
            self.assertEqual(moving["intermediate_sha"], git(repo, "rev-parse", moving["moving_ref"]))
            self.assertEqual(moving["base_sha"], git(repo, "rev-parse", moving["intermediate_sha"] + "^"))
            self.assertEqual(moving["intermediate_sha"], git(repo, "rev-parse", moving["head_sha"] + "^"))
            git(repo, "update-ref", "refs/heads/" + moving["moving_ref"],
                moving["head_sha"], moving["intermediate_sha"])
            self.assertEqual(moving["head_sha"], git(repo, "rev-parse", moving["moving_ref"]))


if __name__ == "__main__":
    unittest.main()
