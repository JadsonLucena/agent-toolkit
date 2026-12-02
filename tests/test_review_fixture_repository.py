"""Deterministic materialization and isolation regressions."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals/review"))
from fixture_repository import materialize, git


class FixtureRepositoryTests(unittest.TestCase):
    def test_same_files_have_same_revision_and_no_hooks_or_parent_redirection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.dict(os.environ, {"GIT_DIR": str(root / "unexpected.git")}):
                a = materialize("FIX-01", root / "a", {"x.py": "x = 1\n"}, {"x.py": "x = 2\n"})
                b = materialize("FIX-01", root / "b", {"x.py": "x = 1\n"}, {"x.py": "x = 2\n"})
            self.assertEqual(a["base_sha"], b["base_sha"])
            self.assertEqual(a["head_sha"], b["head_sha"])
            self.assertFalse((root / "unexpected.git").exists())
            self.assertEqual("x.py", git(Path(a["repository"]), "diff", "--name-only", a["base_sha"], a["head_sha"]))

    def test_invalid_paths_and_existing_case_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in ("../outside", "/absolute", ".git/config", "x/../outside", "x\\y"):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    materialize("FIX-01", root, {path: "bad"}, {"ok": "ok"})
            with self.assertRaises(ValueError):
                materialize("../escape", root, {"x": "1"}, {"x": "2"})
            first = materialize("FIX-01", root, {"x": "1"}, {"x": "2"})
            with self.assertRaises(FileExistsError):
                materialize("FIX-01", root, {"x": "3"}, {"x": "4"})
            self.assertEqual(first["head_sha"], git(Path(first["repository"]), "rev-parse", "HEAD"))

    def test_blind_testing_fixture_does_not_contain_witness_in_either_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            builder = ROOT / "evals/review/build_testing_fixtures.py"
            result = subprocess.run([sys.executable, str(builder), "--case", "TR-02",
                                     "--out", tmp, "--blind"], capture_output=True, text=True, check=True)
            built = json.loads(result.stdout)
            self.assertIsNone(built["witness"])
            for ref in ("base_sha", "head_sha"):
                self.assertNotIn("witness/", git(Path(built["repository"]), "ls-tree", "-r", "--name-only", built[ref]))
            self.assertTrue((Path(built["repository"]) / "tests/test_service.py").is_file())


if __name__ == "__main__":
    unittest.main()
