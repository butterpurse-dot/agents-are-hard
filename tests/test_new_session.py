"""Start the next session and archive this one: its own switch (on_wrap), not tied to automatic mode.

When the user says "wrap up", calls the skill, or asks for a new session, the wrap can start the next session with the
handoff's prompt. These tests drive the helper's `successor` step, the part the code decides.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SW = os.path.join(ROOT, "skills", "session-wrap", "bin", "session_wrap.py")
SECTIONS = ("## State (verified)", "## In flight", "## NOT done / unproven", "## Next steps",
            "## Decisions / rules", "## How to resume")


def handoff(sections=SECTIONS, heartbeat=False, prompt="Resume shop.\nPrevious chat: claude s-9"):
    body = "# handoff\n\n" + "\n\nx\n\n".join(sections) + "\n\nx\n"
    if heartbeat:
        body += "\n## LIVE STATE (heartbeat)\nstep 3\n"
    if prompt is not None:
        body += "\n## RESUME PROMPT\n```\n%s\n```\n" % prompt
    return body


class NewSession(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="swnew-")
        self.cfg = os.path.join(self.tmp, "config.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def config(self, cfg):
        with open(self.cfg, "w", encoding="utf-8") as handle:
            json.dump(cfg, handle)

    def run_sw(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SESSION_WRAP", "CLAUDE"))}
        env.update(SESSION_WRAP_SHARED="", HOME=self.tmp, USERPROFILE=self.tmp, SESSION_WRAP_CONFIG=self.cfg,
                   SESSION_WRAP_MEM=os.path.join(self.tmp, "mem"))
        return subprocess.run([sys.executable, SW] + list(args), env=env, capture_output=True, text=True,
                              encoding="utf-8")

    def successor(self, text=None, *extra):
        path = os.path.join(self.tmp, "project_shop_handoff_1.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(handoff() if text is None else text)
        return self.run_sw("successor", "--project", "shop", "--prompt-file", path, "--gen", "1",
                           "--parent", "s-9", *extra)

    def started(self, proc):
        """True when the helper handed back a session to start (claude-rc JSON), not an OFF line."""
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc.stdout.lstrip().startswith("{") and json.loads(proc.stdout)["action"] == "claude-rc"

    def test_switch_works_without_automatic_mode(self):
        self.config({"on_wrap": "new-session"})
        out = json.loads(self.run_sw("config", "--project", "shop").stdout)
        self.assertEqual((out["mode"], out["on_wrap"]), ("on-demand", "new-session"))
        proc = self.successor()
        self.assertTrue(self.started(proc), proc.stdout)
        self.assertIn("Resume shop.\\nPrevious chat: claude s-9", proc.stdout)  # the handoff's own prompt

    def test_default_starts_a_new_session(self):
        """Owner 2026-12-19: on by default, with no config at all and with a config that does not set on_wrap."""
        self.assertTrue(self.started(self.successor()))
        self.config({})
        self.assertEqual(json.loads(self.run_sw("config", "--project", "shop").stdout)["on_wrap"], "new-session")
        self.assertTrue(self.started(self.successor()))

    def test_user_can_turn_it_off_for_this_session(self):
        for cfg in ({}, {"on_wrap": "new-session"}):
            self.config(cfg)
            proc = self.successor(None, "--prompt-only")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("SUCCESSOR OFF: the user asked for the prompt only in this session", proc.stdout)

    def test_prompt_only_config_opts_out_unless_the_user_asks(self):
        self.config({"on_wrap": "prompt-only"})
        self.assertIn("SUCCESSOR OFF: on_wrap is prompt-only", self.successor().stdout)
        self.assertTrue(self.started(self.successor(None, "--user-asked")))

    def test_explicit_prompt_only_wins_over_automatic_mode(self):
        self.config({"mode": "auto", "on_wrap": "prompt-only"})
        self.assertIn("SUCCESSOR OFF: on_wrap is prompt-only", self.successor().stdout)

    def test_older_auto_config_still_starts_sessions(self):
        self.config({"mode": "auto"})
        self.assertTrue(self.started(self.successor()))

    def test_brakes_still_hold_when_the_user_asks(self):
        self.config({"projects": {"shop": {"successor": {"enabled": False}}}})
        self.assertIn("SUCCESSOR OFF: disabled by config", self.successor(None, "--user-asked").stdout)
        self.config({"successor": {"max_gen": 0}})
        self.assertIn("SUCCESSOR OFF: GEN 1 exceeds max_gen 0", self.successor(None, "--user-asked").stdout)

    def test_no_session_from_an_unverified_handoff(self):
        marker = os.path.join(self.tmp, "ran")
        self.config({"on_wrap": "new-session", "successor": {
            "harness": "command", "command": [sys.executable, "-c", "open(%r, 'w')" % marker]}})
        for bad, why in ((handoff(sections=SECTIONS[:-1]), "missing section ## How to resume"),
                         (handoff(heartbeat=True), "heartbeat block still present"),
                         (handoff(prompt=None), "no fenced block under ## RESUME PROMPT"),
                         (handoff(prompt="Resume shop."), "no 'Previous chat:' line")):
            proc = self.successor(bad)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("SUCCESSOR OFF: handoff not verified", proc.stdout)
            self.assertIn(why, proc.stdout)
        self.assertFalse(os.path.exists(marker))
        proc = self.successor()  # the same config with a good handoff does start it, so the check above means something
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        for _ in range(50):
            if os.path.exists(marker):
                break
            time.sleep(0.1)
        self.assertTrue(os.path.exists(marker))

    def test_config_typos_and_bad_values_fail(self):
        for cfg, words in (({"on_warp": "new-session"}, "unknown key 'on_warp'"),
                           ({"on_wrap": "yes"}, "on_wrap is not one of"),
                           ({"projects": {"shop": {"sucessor": {}}}}, "projects.shop has unknown key")):
            self.config(cfg)
            proc = self.run_sw("config", "--project", "shop")
            self.assertEqual(proc.returncode, 2, proc.stdout)
            self.assertIn(words, proc.stderr)

    def test_installer_says_how_a_wrap_ends(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SESSION_WRAP", "CLAUDE"))}
        env.update(SESSION_WRAP_SHARED="", HOME=self.tmp, USERPROFILE=self.tmp, SESSION_WRAP_CONFIG=self.cfg)
        for cfg, words in (({}, "opening the next session"), ({"on_wrap": "new-session"}, "opening the next session"),
                           ({"on_wrap": "prompt-only"}, "Say 'start a new session'")):
            self.config(cfg)
            out = subprocess.run([sys.executable, os.path.join(ROOT, "install.py"), "--dry-run"], env=env,
                                 capture_output=True, text=True, encoding="utf-8").stdout
            self.assertIn(words, out)


if __name__ == "__main__":
    unittest.main()
