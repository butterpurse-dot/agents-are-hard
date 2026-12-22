"""Handoffs in a project's shared folder: two working folders with their own homes, sharing only that folder."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from test_session_wrap import ROOT, SCRIPT, handoff_text


class TestShared(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="swshared-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.shared = os.path.join(self.tmp, "project-files")
        os.makedirs(self.shared)
        self.a, self.b = self.machine("a"), self.machine("b")

    def machine(self, name):
        home = os.path.join(self.tmp, name)
        os.makedirs(os.path.join(home, ".claude"))
        return home

    def cli(self, home, *args, shared=None, config=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SESSION_WRAP", "CLAUDE"))}
        cfg = os.path.join(home, "config.json")
        with open(cfg, "w", encoding="utf-8") as handle:
            json.dump(config or {}, handle)
        env.update(HOME=home, USERPROFILE=home, SESSION_WRAP_CONFIG=cfg,
                   SESSION_WRAP_SHARED=self.shared if shared is None else shared)
        return subprocess.run([sys.executable, os.path.join(ROOT, SCRIPT)] + list(args), cwd=home, env=env,
                              capture_output=True, text=True, encoding="utf-8")

    def wrap(self, home, project, prompt="Resume.", extra=""):
        path = json.loads(self.cli(home, "paths", "--project", project).stdout)["handoff"]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(handoff_text(prompt) + extra)
        self.assertEqual(self.cli(home, "retag", "--project", project, "--file", os.path.basename(path)).returncode, 0)
        return path

    def age(self, path, days):
        stamp = time.time() - days * 86400
        os.utime(path, (stamp, stamp))

    def test_other_machine_finds_the_handoff_newest_first(self):
        old = self.wrap(self.a, "zeta")
        self.age(old, 1)
        new = self.wrap(self.a, "alpha")
        self.assertTrue(new.startswith(self.shared))
        out = self.cli(self.b, "check").stdout
        self.assertLess(out.index("FOR ALPHA"), out.index("FOR ZETA"))
        self.assertEqual(self.cli(self.b, "verify", "--project", "alpha").returncode, 0)

    def test_without_the_folder_the_local_disk_is_used(self):
        for shared in ("", os.path.join(self.tmp, "absent")):
            path = json.loads(self.cli(self.a, "paths", "--project", "p", shared=shared).stdout)["handoff"]
            self.assertTrue(path.startswith(os.path.join(self.a, ".claude")), path)

    def test_config_sets_the_folder_and_memory_dir_wins(self):
        def path(config):
            env_free = dict(os.environ)
            env_free.pop("SESSION_WRAP_SHARED", None)
            cfg = os.path.join(self.a, "c.json")
            with open(cfg, "w", encoding="utf-8") as handle:
                json.dump(config, handle)
            env_free.update(HOME=self.a, USERPROFILE=self.a, SESSION_WRAP_CONFIG=cfg)
            out = subprocess.run([sys.executable, os.path.join(ROOT, SCRIPT), "paths", "--project", "p"],
                                 env=env_free, capture_output=True, text=True)
            return json.loads(out.stdout)["memory_dir"]
        self.assertTrue(path({"shared_dir": self.shared}).startswith(self.shared))
        own = os.path.join(self.tmp, "own")
        self.assertEqual(path({"shared_dir": self.shared, "memory_dir": own}), own)

    def test_used_handoff_is_not_loaded_again_until_it_changes(self):
        path = self.wrap(self.a, "p")
        self.assertIn("USED", self.cli(self.b, "used", "--project", "p").stdout)
        self.assertEqual(self.cli(self.machine("c"), "check").stdout, "")
        with open(path, "a", encoding="utf-8") as handle:
            handle.write("\n## LIVE STATE (heartbeat)\nworking\n")
        self.assertIn("UNWRAPPED HEARTBEAT", self.cli(self.machine("d"), "check").stdout)

    def test_old_handoff_is_not_loaded(self):
        path = self.wrap(self.a, "p")
        self.age(path, 8)
        self.assertEqual(self.cli(self.b, "check").stdout, "")
        self.assertIn("FOR P", self.cli(self.b, "check", config={"shared_max_age_days": 30}).stdout)

    def test_local_disk_keeps_old_handoffs(self):
        path = json.loads(self.cli(self.a, "paths", "--project", "p", shared="").stdout)["handoff"]
        os.makedirs(os.path.dirname(path))
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(handoff_text("x"))
        self.cli(self.a, "retag", "--project", "p", "--file", os.path.basename(path), shared="")
        self.age(path, 400)
        self.assertIn("FOR P", self.cli(self.a, "check", shared="").stdout)

    def test_secrets_fail_verify_without_being_printed(self):
        fake = "ghp_" + "A1" * 18
        for i, line in enumerate((fake, "api_key = q8Zr2mPw9xLk", "-----BEGIN RSA PRIVATE KEY-----")):
            self.wrap(self.a, "s%d" % i, extra=line + "\n")
            result = self.cli(self.a, "verify", "--project", "s%d" % i)
            self.assertEqual(result.returncode, 1, line)
            self.assertIn("possible secret", result.stdout)
            self.assertNotIn(line, result.stdout)
        self.wrap(self.a, "ok", extra="Token: in the password manager\nfix token_count=12\n")
        self.assertEqual(self.cli(self.a, "verify", "--project", "ok").returncode, 0)

    def test_parallel_retags_lose_no_line(self):
        first = self.wrap(self.a, "seed")
        mem = os.path.dirname(first)
        script = os.path.join(ROOT, SCRIPT)
        env = dict(os.environ, HOME=self.a, SESSION_WRAP_MEM=mem)
        procs = [subprocess.Popen([sys.executable, script, "retag", "--project", "p%d" % n, "--file", "f.md"],
                                  env=env, stdout=subprocess.DEVNULL) for n in range(8)]
        self.assertEqual([p.wait() for p in procs], [0] * 8)
        with open(os.path.join(mem, "MEMORY.md"), encoding="utf-8") as handle:
            self.assertEqual(handle.read().count("READ FIRST FOR"), 9)


if __name__ == "__main__":
    unittest.main()
