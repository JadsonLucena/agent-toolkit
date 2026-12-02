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
        self.assertEqual(8, len(fixtures))
        groups = {}
        for case_id, fixture in fixtures.items():
            catalog = json.loads((EVAL / fixture["catalog"]).read_text())
            self.assertIn(case_id, {case["id"] for case in catalog["cases"]})
            groups.setdefault(case_id.rsplit("-", 1)[0], set()).add(fixture["polarity"])
            if fixture["polarity"] == "defect":
                self.assertNotEqual(fixture["expected_base"], fixture["expected_head"])
            else:
                self.assertEqual(fixture["expected_base"], fixture["expected_head"])
        self.assertEqual(4, len(groups))
        self.assertTrue(all(value == {"defect", "non-defect"} for value in groups.values()))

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
                        if revision == "head_sha":
                            expected_paths.update(fixture["head_files"])
                        self.assertEqual(expected_paths, set(paths))
                        witness = subprocess.run([sys.executable, "-B", "-c", fixture["witness"]],
                                                 cwd=repo, capture_output=True, text=True, timeout=30)
                        self.assertEqual(0, witness.returncode, witness.stderr)
                        self.assertEqual(fixture[expected], json.loads(witness.stdout))


if __name__ == "__main__":
    unittest.main()
