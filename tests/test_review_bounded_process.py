"""Executable resource limit regressions; no external tools or network."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters" / "review"))
from bounded_process import capture, OutputLimitError


class BoundedProcessTests(unittest.TestCase):
    def run_child(self, code, **kwargs):
        with tempfile.TemporaryDirectory() as directory:
            return capture([sys.executable, "-c", code], cwd=Path(directory),
                           timeout=kwargs.pop("timeout", 5), max_bytes=4096, **kwargs)

    def test_complete_output_and_stdin(self):
        result = self.run_child("import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())",
                                input_bytes=b"fixture")
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"fixture", result.stdout)

    def test_large_stdout_and_stderr_fail_without_waiting_for_child_exit(self):
        for stream in ("stdout", "stderr"):
            with self.subTest(stream=stream), self.assertRaises(OutputLimitError):
                self.run_child(f"import sys,time; sys.{stream}.write('x'*65536); "
                               f"sys.{stream}.flush(); time.sleep(60)")

    def test_stalled_child_is_stopped(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            self.run_child("import time; time.sleep(60)", timeout=0.1)
