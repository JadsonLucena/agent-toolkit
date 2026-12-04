"""Regression tests for Git source identity; no SSH signer required."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters" / "review"))
sys.path.insert(0, str(ROOT / "adapters" / "github"))
from git_scope import GitScopeError, git_inventory, workspace_fingerprint
from guarded_pr import GateError, require_safe_index, run_checks


class GitStateIntegrityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.file = self.repo / "app.py"
        self.file.write_text("value = 1\n")
        (self.repo / ".gitignore").write_text("local.cfg\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo).decode().strip()

    def inventory(self):
        return git_inventory(repo=self.repo, timeout=10, from_ref=None,
                             to_ref=None, commit_ref=None)

    def test_inverse_staged_and_unstaged_are_not_omitted(self):
        self.file.write_text("value = 2\n")
        self.git("add", "app.py")
        self.file.write_text("value = 1\n")
        result = self.inventory()
        self.assertEqual(["app.py"], result["changed_files"])
        self.assertEqual(["app.py"], result["target"]["workspace_multiple_versions"])
        self.assertEqual(["app.py"], result["target"]["workspace_sources"]["staged"])
        self.assertEqual(["app.py"], result["target"]["workspace_sources"]["unstaged"])

    def test_executable_mode_changes_fingerprint(self):
        path = self.repo / "run.sh"
        path.write_text("exit 0\n")
        path.chmod(0o644)
        before = workspace_fingerprint(self.repo, 10)
        path.chmod(0o755)
        self.assertNotEqual(before, workspace_fingerprint(self.repo, 10))

    def test_hidden_flags_are_rejected_in_both_consumers(self):
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                self.git("update-index", "--" + flag, "app.py")
                try:
                    with self.assertRaises(GitScopeError):
                        self.inventory()
                    with self.assertRaises(GateError):
                        require_safe_index(self.repo)
                finally:
                    self.git("update-index", "--no-" + flag, "app.py")

    def test_checks_use_commit_not_author_ignored_or_modified_content(self):
        (self.repo / "local.cfg").write_text("override")
        self.file.write_text("value = 2\n")
        state = {"repo": self.repo, "head": self.git("rev-parse", "HEAD"),
                 "checks": {"tests": [sys.executable, "-c",
                     "from pathlib import Path; assert Path('app.py').read_text() == 'value = 1\\n'; assert not Path('local.cfg').exists()"]}}
        self.assertEqual(["tests"], run_checks(state, 30))
