"""Runs tests/test.sh, the tests for the Bash hook wrapper hooks/session-resume.sh, inside the one test command:

    python -m unittest discover -s tests -v
"""
import os
import shutil
import subprocess
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


@unittest.skipIf(os.name == "nt", "the Bash hook is for Linux and macOS; its tests use POSIX symlinks")
@unittest.skipUnless(shutil.which("bash"), "bash is not installed")
class HookWrapper(unittest.TestCase):
    def test_hook_wrapper(self):
        proc = subprocess.run([shutil.which("bash"), os.path.join(HERE, "test.sh")], capture_output=True, text=True,
                              encoding="utf-8")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertRegex(proc.stdout, r"passed \d+, failed 0")
