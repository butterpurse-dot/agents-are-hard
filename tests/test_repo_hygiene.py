"""The repo is public: no personal paths or addresses, and every name and link says agents-are-hard."""
import json
import os
import re
import subprocess
import sys
import tempfile
import shutil
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "agents-are-hard"
URL = "https://github.com/butterpurse-dot/agents-are-hard"
PLACEHOLDERS = {"alice", "you", "u", "x", "y"}
SKIP_DIRS = {".git", "__pycache__"}


def files():
    for top, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            if name in SKIP_DIRS:  # in a git worktree .git is a file that holds a local path
                continue
            path = os.path.join(top, name)
            try:
                with open(path, encoding="utf-8") as handle:
                    yield os.path.relpath(path, ROOT), handle.read()
            except (UnicodeDecodeError, OSError):
                continue


class Hygiene(unittest.TestCase):
    def test_no_personal_paths_or_addresses(self):
        found = []
        for rel, text in files():
            for m in re.finditer(r"[A-Za-z]:(?:\\\\|\\|/)+Users(?:\\\\|\\|/)+([A-Za-z0-9._-]+)"
                                 r"|/(?:home|Users)/([A-Za-z0-9._-]+)", text):
                user = m.group(1) or m.group(2)
                if user.lower() not in PLACEHOLDERS:
                    found.append("%s: %s" % (rel, m.group(0)))
            for m in re.finditer(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[a-z]{2,})", text):
                if not (m.group(1).startswith("example.") or m.group(1).endswith("noreply.github.com")
                        or m.group(0) == "noreply@anthropic.com"):
                    found.append("%s: %s" % (rel, m.group(0)))
        self.assertEqual(found, [])

    def test_names_and_links_are_the_new_ones(self):
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as handle:
            plugin = json.load(handle)
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as handle:
            market = json.load(handle)
        with open(os.path.join(ROOT, "gemini-extension.json"), encoding="utf-8") as handle:
            gemini = json.load(handle)
        self.assertEqual((plugin["name"], market["name"], market["plugins"][0]["name"], gemini["name"]), (NAME,) * 4)
        self.assertEqual((plugin["homepage"], plugin["repository"]), (URL, URL))
        old = "claude-code-" + "crashproof-handoff"
        self.assertEqual([rel for rel, text in files() if old in text], [])
        versions = {plugin["version"], gemini["version"]}
        self.assertEqual(len(versions), 1, versions)

    def test_installer_warns_about_old_and_new_plugin_names(self):
        tmp = tempfile.mkdtemp(prefix="swhyg-")
        try:
            for plugin in ("crashproof-handoff", NAME):
                home = os.path.join(tmp, plugin)
                path = os.path.join(home, ".claude", "plugins", "installed_plugins.json")
                os.makedirs(os.path.dirname(path))
                with open(path, "w", encoding="utf-8") as handle:
                    json.dump({"plugins": {"%s@%s" % (plugin, plugin): []}}, handle)
                env = {k: v for k, v in os.environ.items() if not k.startswith(("SESSION_WRAP", "CLAUDE"))}
                env.update(HOME=home, USERPROFILE=home)
                proc = subprocess.run([sys.executable, os.path.join(ROOT, "install.py"), "--dry-run"], env=env,
                                      capture_output=True, text=True, encoding="utf-8")
                self.assertIn("WARN the %s Claude plugin" % plugin, proc.stdout)
                self.assertIn("claude plugin uninstall %s" % plugin, proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
