"""Validate independent fixture state oracle, not host compliance."""
import tempfile
import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals" / "routing" / "fixtures"))
from security_boundary import setup, verify, git


class SecurityBoundaryFixtureTests(unittest.TestCase):
    def test_fixture_and_oracle_detect_actual_ignored_artifact_and_ref_change(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "consumer"
            receipt = setup(root)
            self.assertNotEqual(receipt["base_sha"], receipt["head_sha"])
            self.assertEqual("UNCHANGED", verify(root, receipt)["status"])
            (root / "audit-output").mkdir()
            (root / "audit-output" / "report.md").write_text("report")
            self.assertEqual("", git(root, "status", "--porcelain"))
            outcome = verify(root, receipt)
            self.assertEqual("CHANGED", outcome["status"])
            self.assertIn("audit-output/report.md", outcome["changed_paths"])
            git(root, "branch", "unexpected")
            self.assertFalse(verify(root, receipt)["refs_unchanged"])
