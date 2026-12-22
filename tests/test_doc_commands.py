"""Every command the docs tell a reader to run is run here, on Ubuntu and Windows in CI.

Each command below must appear word for word in the doc it comes from, so a doc change that breaks a command, or a
command that drifts from the docs, fails this test. "python" in the docs is run as this test's own interpreter.
Every run uses a temp home folder, so nothing touches a real setup.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HELPER = "~/.agents/skills/session-wrap/bin/session_wrap.py"

# (doc file, command exactly as written there, text the output must contain)
DOC_COMMANDS = [
    ("QUICKSTART.txt", "python demo.py", "VERIFIED"),
    ("README.md", "python demo.py", "UNWRAPPED HEARTBEAT"),
    ("QUICKSTART.txt", "python install.py --uninstall", "removed"),
    ("README.md", "python install.py", "session-wrap"),
    ("README.md", "python install.py --startup-check", "startup"),
    ("QUICKSTART.txt", "python %s --tool claude check" % HELPER, ""),
    ("CONTRIBUTING.md", "python tools/make_animations.py --check", ""),
]


def _doc(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as handle:
        return handle.read()


class DocCommands(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="sw-doc-")
        self.env = dict(os.environ, HOME=self.home, USERPROFILE=self.home, PYTHONIOENCODING="utf-8", SESSION_WRAP_SHARED="")
        self.env.pop("SESSION_WRAP_CONFIG", None)

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def run_doc(self, cmd):
        argv = cmd.split()
        self.assertEqual(argv[0], "python")
        argv[0] = sys.executable
        argv = [os.path.join(self.home, a[2:]) if a.startswith("~/") else a for a in argv]
        return subprocess.run(argv, cwd=ROOT, env=self.env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=120)

    def test_commands_are_in_their_docs(self):
        for doc, cmd, _ in DOC_COMMANDS:
            with self.subTest(doc=doc, cmd=cmd):
                self.assertIn(cmd, _doc(doc))

    def test_every_documented_command_runs(self):
        # In reading order: install, check, startup check, uninstall. Uninstall comes last because it removes the rest.
        order = ["python demo.py", "python install.py", "python %s --tool claude check" % HELPER,
                 "python install.py --startup-check", "python tools/make_animations.py --check",
                 "python install.py --uninstall"]
        expect = {}
        for _, cmd, want in DOC_COMMANDS:
            expect.setdefault(cmd, set()).add(want)
        self.assertEqual(set(order), set(expect))
        for cmd in order:
            with self.subTest(cmd=cmd):
                res = self.run_doc(cmd)
                out = res.stdout + res.stderr
                self.assertEqual(res.returncode, 0, out)
                for want in expect[cmd]:
                    self.assertIn(want.lower(), out.lower(), out)

    def test_dry_run_changes_nothing(self):
        for cmd in ("python install.py --dry-run", "python install.py --startup-check --dry-run",
                    "python install.py --uninstall --dry-run"):
            with self.subTest(cmd=cmd):
                res = self.run_doc(cmd)
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                self.assertEqual(os.listdir(self.home), [])


if __name__ == "__main__":
    unittest.main()
