"""Repro tests for the PR #3 review findings. Each test failed on the code before the fix.

Findings (numbers match the PR description):
  1  install.py missed Windows directory junctions (os.path.islink is False for them).
  2  install.py compared skills *parents* only, so an aliased folder made it move a live install.
  3  The startup hooks picked a Python that might not run (Windows Store stub, a deleted venv).
  4  `check` and `verify` disagreed with `retag` on full-path pointers and on tags with spaces.
  5  WRAP.md and SKILL.md disagreed on which file is the procedure and when auto-only steps run.
  6  WRAP.md told on-demand saves to leave the resume prompt in a loose file.
  7  The test command differed between README, AGENTS.md and the test files.
  8  The documented command did not run every suite (and used python3, which Windows lacks).

Run (every OS, from the repo root):  python -m unittest discover -s tests -v
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "session-wrap")
SW = os.path.join(SKILL, "bin", "session_wrap.py")
HOOK = os.path.join(ROOT, "hooks", "session-resume.sh")
TEST_CMD = "python -m unittest discover -s tests -v"
SECTIONS = ("## State (verified)", "## In flight", "## NOT done / unproven", "## Next steps",
            "## Decisions / rules", "## How to resume")
IO_REPARSE_TAG_MOUNT_POINT = 0xA0000003


def load_install():
    spec = importlib.util.spec_from_file_location("sw_install_under_test", os.path.join(ROOT, "install.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def dir_link(target, link):
    """A directory link the way users make them: a symlink on POSIX, a junction on Windows (no admin rights)."""
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", link, target], check=True, capture_output=True)
    else:
        os.symlink(target, link, target_is_directory=True)


def remove_link(link):
    if os.name == "nt":
        os.rmdir(link)  # removes the junction itself, never what it points to
    else:
        os.remove(link)


class Home(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="swfix-")
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.home)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def p(self, *parts):
        return os.path.join(self.home, *parts)

    def env(self, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SESSION_WRAP", "CLAUDE"))}
        env.update(HOME=self.home, USERPROFILE=self.home, PWD=self.home)
        env.update(extra)
        return env

    def run_py(self, *args, python=None, **extra):
        return subprocess.run([python or sys.executable] + list(args), cwd=self.home, env=self.env(**extra),
                              capture_output=True, text=True, encoding="utf-8")

    def install(self, *args, python=None):
        proc = self.run_py(os.path.join(ROOT, "install.py"), *args, python=python)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc

    def listed(self, top):
        return int(os.path.isfile(self.p(top, "skills", "session-wrap", "SKILL.md")))


# --------------------------------------------------------------------------- 1
class Finding1Junctions(Home):
    def test_junction_seen_without_isjunction(self):
        """Python 3.9-3.11 have no os.path.isjunction; the reparse tag still marks a junction."""
        inst = load_install()
        fake = types.SimpleNamespace(st_reparse_tag=IO_REPARSE_TAG_MOUNT_POINT, st_mode=0o040755)
        with mock.patch.object(inst.os, "lstat", return_value=fake):
            self.assertTrue(inst._is_junction(self.p("x")))
        plain = types.SimpleNamespace(st_mode=0o040755)  # POSIX stat result: no reparse tag
        with mock.patch.object(inst.os, "lstat", return_value=plain):
            self.assertFalse(inst._is_junction(self.p("x")))

    def test_junction_canonical_is_replaced_not_written_through(self):
        """A junction at ~/.agents/skills/session-wrap must be moved aside, never filled through."""
        inst = load_install()
        canonical = self.p(".agents", "skills", "session-wrap")
        write(os.path.join(canonical, "SKILL.md"), "---\nname: session-wrap\n---\nOLD\n")
        real_is_junction = inst._is_junction
        with mock.patch.object(inst, "_is_junction", side_effect=lambda p: p == canonical or real_is_junction(p)):
            installer = inst.Installer(self.home, dry_run=True)
            moved = []
            installer.backup = lambda path: moved.append(path)
            installer.copy_file = lambda src, dst: None
            installer.install_skill(())
        self.assertIn(canonical, moved)

    @unittest.skipUnless(os.name == "nt", "directory junctions exist on Windows only")
    def test_real_junctions_on_windows(self):
        outside = os.path.join(self.tmp, "elsewhere", "session-wrap")
        write(os.path.join(outside, "SKILL.md"), "---\nname: session-wrap\n---\nNOT YOURS\n")
        canonical = self.p(".agents", "skills", "session-wrap")
        os.makedirs(os.path.dirname(canonical))
        subprocess.run(["cmd", "/c", "mklink", "/J", canonical, outside], check=True, capture_output=True)
        self.install()
        self.assertEqual(read(os.path.join(outside, "SKILL.md")), "---\nname: session-wrap\n---\nNOT YOURS\n")
        self.assertFalse(load_install()._is_junction(canonical))
        entry = self.p(".claude", "skills", "session-wrap")
        if os.path.lexists(entry):
            shutil.rmtree(entry) if not (os.path.islink(entry) or load_install()._is_junction(entry)) else os.rmdir(entry)
        os.makedirs(os.path.dirname(entry), exist_ok=True)
        subprocess.run(["cmd", "/c", "mklink", "/J", entry, canonical], check=True, capture_output=True)
        proc = self.install()  # a junction to the canonical copy is already right: leave it
        self.assertNotIn("backed up", proc.stdout)
        self.assertNotIn("<-- check", proc.stdout)
        self.assertEqual(self.listed(".claude"), 1)
        self.install("--uninstall")
        self.assertEqual(self.listed(".claude") + self.listed(".agents"), 0)
        self.assertTrue(os.path.isfile(os.path.join(outside, "SKILL.md")))


# --------------------------------------------------------------------------- 2
class Finding2Aliases(Home):
    def test_copilot_folder_linked_to_claude_folder(self):
        """~/.copilot/skills -> ~/.claude/skills: the Copilot duplicate IS the Claude link; keep it."""
        os.makedirs(self.p(".claude", "skills"))
        os.makedirs(self.p(".copilot"))
        dir_link(self.p(".claude", "skills"), self.p(".copilot", "skills"))
        for _ in range(2):
            proc = self.install()
            self.assertNotIn("backed up", proc.stdout)
            self.assertNotIn("<-- check", proc.stdout)
            self.assertEqual(self.listed(".claude"), 1)
            self.assertEqual(self.listed(".agents"), 1)

    def test_entry_is_the_canonical_folder(self):
        """~/.claude/skills/session-wrap is itself a link to the canonical folder through another path."""
        self.install()
        entry = self.p(".claude", "skills", "session-wrap")
        remove_link(entry)
        dir_link(self.p(".agents", "skills", "session-wrap"), self.p("via"))
        dir_link(self.p("via"), entry)
        proc = self.install()
        self.assertNotIn("backed up", proc.stdout)
        self.assertEqual(self.listed(".claude"), 1)


# --------------------------------------------------------------------------- 3
class Finding3Python(Home):
    def test_hook_uses_base_python_not_a_venv(self):
        """--startup-check run from a venv must not point the hook at the venv (deleting it breaks startup)."""
        venv = os.path.join(self.tmp, "venv")
        subprocess.run([sys.executable, "-m", "venv", "--without-pip", venv], check=True, capture_output=True)
        vpy = os.path.join(venv, "Scripts", "python.exe") if os.name == "nt" else os.path.join(venv, "bin", "python")
        self.install("--startup-check", python=vpy)
        hook = json.loads(read(self.p(".claude", "settings.json")))["hooks"]["SessionStart"][0]["hooks"][0]
        exe = hook["command"]
        self.assertTrue(os.path.isfile(exe), exe)
        self.assertFalse(os.path.normcase(os.path.abspath(exe)).startswith(os.path.normcase(os.path.abspath(venv))),
                         exe)
        copilot = read(self.p(".copilot", "hooks", "session-wrap.json"))
        self.assertNotIn(os.path.basename(venv) + os.sep, copilot.replace("\\\\", "\\"))

    @unittest.skipUnless(shutil.which("bash"), "bash is not installed")
    def test_shell_hook_skips_a_python_that_does_not_run(self):
        """A `python3` on PATH that cannot run (Windows Store stub, broken install) must not end the check."""
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)

        def script(name, body):
            write(os.path.join(bindir, name), "#!/bin/sh\n" + body + "\n")
            os.chmod(os.path.join(bindir, name), 0o755)
        script("python3", "echo 'Python was not found; run without arguments to install' >&2\nexit 9009")
        script("python", 'exec "%s" "$@"' % sys.executable.replace("\\", "/"))
        path = bindir
        if os.name == "nt":  # Git Bash's own tools (dirname) live next to its DLLs: keep that folder, it has no python
            path += os.pathsep + os.path.dirname(shutil.which("dirname"))
        else:
            for tool in ("dirname", "sh"):
                script(tool, 'exec "%s" "$@"' % shutil.which(tool))
        mem = os.path.join(self.tmp, "mem")
        write(os.path.join(mem, "MEMORY.md"),
              "- [h](project_shop_handoff_1.md) \u2014 \u2605READ FIRST FOR SHOP (current)\u2605 shop state\n")
        write(os.path.join(mem, "project_shop_handoff_1.md"), "x\n")
        proc = subprocess.run([shutil.which("bash"), HOOK], capture_output=True, text=True, encoding="utf-8",
                              env=self.env(PATH=path, SESSION_WRAP_MEM=mem))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("shop state", proc.stdout)
        self.assertNotIn("9009", proc.stdout + proc.stderr)


# --------------------------------------------------------------------------- 4
class Finding4Pointers(Home):
    def sw(self, *args, mem):
        return subprocess.run([sys.executable, SW] + list(args), capture_output=True, text=True, encoding="utf-8",
                              env=self.env(SESSION_WRAP_MEM=mem))

    def handoff(self, path, heartbeat=False):
        body = "# handoff\n\n" + "\n\nx\n\n".join(SECTIONS) + "\n\nx\n"
        if heartbeat:
            body += "\n## LIVE STATE (heartbeat)  \nstep 3 in flight\n"
        body += "\n## RESUME PROMPT\n```\nResume.\nPrevious chat: copilot s-1\n```\n"
        write(path, body)
        return path

    def test_full_path_pointer_heartbeat_seen_by_check(self):
        """retag takes a full path; verify reads that file; check must scan the same file for a heartbeat."""
        mem = os.path.join(self.tmp, "mem")
        full = self.handoff(os.path.join(self.tmp, "docs dir", "project_shop_handoff_1.md"), heartbeat=True)
        self.assertEqual(self.sw("retag", "--project", "shop", "--file", full, mem=mem).returncode, 0)
        verify = self.sw("verify", "--project", "shop", mem=mem)
        self.assertIn("heartbeat block still present", verify.stdout)
        check = self.sw("check", mem=mem).stdout
        self.assertIn("UNWRAPPED HEARTBEAT", check)
        self.assertIn(full, check)

    def test_heartbeat_with_trailing_space_same_in_check_and_verify(self):
        mem = os.path.join(self.tmp, "mem")
        self.handoff(os.path.join(mem, "project_shop_handoff_1.md"), heartbeat=True)
        self.sw("retag", "--project", "shop", "--file", "project_shop_handoff_1.md", mem=mem)
        self.assertIn("heartbeat block still present", self.sw("verify", "--project", "shop", mem=mem).stdout)
        self.assertIn("UNWRAPPED HEARTBEAT", self.sw("check", mem=mem).stdout)

    def test_tags_with_spaces_are_not_duplicates(self):
        """retag accepts `--tag "MY APP"`; check must not call MY APP and MY WEB the same project."""
        mem = os.path.join(self.tmp, "mem")
        for project, tag in (("app", "MY APP"), ("web", "MY WEB")):
            name = "project_%s_handoff_1.md" % project
            self.handoff(os.path.join(mem, name))
            self.assertEqual(self.sw("retag", "--project", project, "--tag", tag, "--file", name,
                                     mem=mem).returncode, 0)
            self.assertEqual(self.sw("verify", "--project", project, "--tag", tag, mem=mem).returncode, 0)
        out = self.sw("check", mem=mem).stdout
        self.assertIn("READ FIRST FOR MY APP", out)
        self.assertNotIn("WARN", out)

    def test_rules_config_matches_spaced_tag_and_only_that_tag(self):
        """session-wrap.conf names a tag as retag writes it; SHOP must not also pick up SHOPPING's pointer."""
        mem = os.path.join(self.tmp, "mem")
        repo = os.path.join(self.tmp, "my shop")
        os.makedirs(repo)
        write(os.path.join(mem, "MEMORY.md"),
              "- [a](a.md) \u2014 \u2605READ FIRST FOR MY SHOP (current)\u2605 mine\n"
              "- [b](b.md) \u2014 \u2605READ FIRST FOR MY SHOPPING (current)\u2605 other\n")
        write(os.path.join(mem, "a.md"), "x\n")
        write(os.path.join(mem, "b.md"), "x\n")
        write(os.path.join(mem, "rules.md"), "RULES TEXT\n")
        write(os.path.join(mem, "now.md"), "NOW TEXT\n")
        write(os.path.join(mem, "session-wrap.conf"), "my shop | MY SHOP | rules.md | now.md\n")
        out = subprocess.run([sys.executable, SW, "check"], capture_output=True, text=True, encoding="utf-8",
                             env=self.env(SESSION_WRAP_MEM=mem, CLAUDE_PROJECT_DIR=repo)).stdout
        self.assertIn("RULES TEXT", out)
        self.assertIn("NOW TEXT", out)
        self.assertIn("mine", out)
        self.assertNotIn("other", out)

    def test_two_current_lines_for_a_spaced_tag_are_duplicates(self):
        mem = os.path.join(self.tmp, "mem")
        write(os.path.join(mem, "MEMORY.md"),
              "- [a](a.md) \u2014 \u2605READ FIRST FOR MY APP (current)\u2605\n"
              "- [b](b.md) \u2014 \u2605READ FIRST FOR MY APP (current)\u2605\n")
        write(os.path.join(mem, "a.md"), "x\n")
        write(os.path.join(mem, "b.md"), "x\n")
        self.assertIn("WARN two live handoff pointers (mark the older one superseded): MY APP",
                      self.sw("check", mem=mem).stdout)
        self.assertIn("2 current index lines for MY APP", self.sw("verify", "--project", "x", "--tag", "MY APP",
                                                                   mem=mem).stdout)


# --------------------------------------------------------------------------- 5, 6
class Finding5And6Docs(unittest.TestCase):
    def setUp(self):
        self.skill = read(os.path.join(SKILL, "SKILL.md"))
        self.wrap = read(os.path.join(SKILL, "WRAP.md"))
        self.agents = read(os.path.join(SKILL, "AGENTS.md"))

    def section(self, text, heading):
        match = re.search(r"^## %s.*?(?=^## |\Z)" % re.escape(heading), text, re.M | re.S)
        self.assertIsNotNone(match, heading)
        return match.group(0)

    def test_one_statement_of_roles(self):
        """Every entry file says the same thing: WRAP.md is the procedure and wins; SKILL.md is its short form."""
        role = "WRAP.md is the full procedure and wins over SKILL.md"
        for name, text in (("SKILL.md", self.skill), ("WRAP.md", self.wrap), ("AGENTS.md", self.agents)):
            self.assertIn(role, " ".join(text.split()), name)

    def test_auto_only_sections_say_so(self):
        """Triggers and section 2 run only in auto mode; sections 4 and 5 only when a wrap ends in a new session."""
        for heading, scope in (("Triggers", "auto mode only"), ("2. ", "auto mode only"), ("4. ", "new-session only"),
                               ("5. ", "new-session only")):
            first = self.section(self.wrap, heading).splitlines()[0]
            self.assertIn(scope, first, first)

    def test_on_demand_prompt_lives_in_the_handoff(self):
        """verify reads the prompt from `## RESUME PROMPT` in the handoff; no doc may send it to a loose file."""
        sec3 = self.section(self.wrap, "3. ")
        self.assertIn("## RESUME PROMPT", sec3)
        for name, text in (("SKILL.md", self.skill), ("WRAP.md", self.wrap)):
            self.assertNotIn(".resume.txt", text, name)

    def test_completion_list_is_per_mode(self):
        completion = self.section(self.wrap, "Completion")
        for step, scope in (("§2", "auto mode only"), ("§4", "new-session only"), ("§5", "new-session only")):
            line = next(l for l in completion.splitlines() if l.lstrip("- ").startswith(step))
            self.assertIn(scope, line, line)


# --------------------------------------------------------------------------- 7, 8
class Finding7And8TestCommand(unittest.TestCase):
    DOCS = ("README.md", os.path.join("skills", "session-wrap", "AGENTS.md"), os.path.join("tests", "test_portable.py"),
            os.path.join("skills", "session-wrap", "tests", "test_session_wrap.py"), "CONTRIBUTING.md")

    def test_every_doc_gives_the_same_command(self):
        for rel in self.DOCS:
            text = read(os.path.join(ROOT, rel))
            self.assertIn(TEST_CMD, text, rel)
            for other in re.findall(r"python3? -m (?:unittest|pytest)[^`\n]*", text):
                self.assertEqual(other.strip(), TEST_CMD, "%s still documents: %s" % (rel, other))

    def test_the_command_reaches_every_suite(self):
        """`-s tests` from the repo root must load the skill's own suite and the hook wrapper tests too."""
        suite = unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"), top_level_dir=os.path.join(ROOT, "tests"))
        names = set()

        def walk(s):
            for t in s:
                if isinstance(t, unittest.TestSuite):
                    walk(t)
                else:
                    names.add(type(t).__module__ + "." + type(t).__name__)
        walk(suite)
        self.assertTrue(any("test_session_wrap" in n for n in names), sorted(names)[:5])
        self.assertTrue(any("HookWrapper" in n for n in names), sorted(names)[:5])
        self.assertFalse(any("ModuleImportFailure" in n or "LoadTestsFailure" in n for n in names), names)


if __name__ == "__main__":
    unittest.main()
