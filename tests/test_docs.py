"""The README promises things; these tests hold it to them."""
import os
import re
import subprocess
import sys
import tempfile
import shutil
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


class Docs(unittest.TestCase):
    def test_python_versions_match_ci(self):
        """The README names exactly the Python versions CI runs, per OS."""
        ci = read(".github", "workflows", "ci.yml")
        runs = re.findall(r"\{os: ([\w.-]+), python: \"([\d.]+)\"\}", ci)
        self.assertTrue(runs)
        readme = " ".join(read("README.md").split())
        for os_word, oses in (("Ubuntu", "ubuntu"), ("Windows", "windows")):
            versions = sorted({v for o, v in runs if o.startswith(oses)}, key=lambda v: tuple(map(int, v.split("."))))
            spoken = ", ".join(versions[:-1]) + (" and " if len(versions) > 1 else "") + versions[-1]
            self.assertIn("%s with Python %s" % (os_word, spoken), readme)

    def test_sample_handoff_passes_verify(self):
        """examples/sample-handoff.md is a real handoff: the helper's own check accepts it."""
        tmp = tempfile.mkdtemp(prefix="swdoc-")
        try:
            mem = os.path.join(tmp, "mem")
            os.makedirs(mem)
            name = "project_shop_handoff_20260302.md"
            shutil.copy(os.path.join(ROOT, "examples", "sample-handoff.md"), os.path.join(mem, name))
            env = {k: v for k, v in os.environ.items() if not k.startswith(("SESSION_WRAP", "CLAUDE"))}
            env.update(SESSION_WRAP_MEM=mem, HOME=tmp, USERPROFILE=tmp)
            sw = [sys.executable, os.path.join(ROOT, "skills", "session-wrap", "bin", "session_wrap.py")]
            self.assertEqual(subprocess.run(sw + ["retag", "--project", "shop", "--file", name], env=env,
                                            capture_output=True).returncode, 0)
            proc = subprocess.run(sw + ["verify", "--project", "shop"], env=env, capture_output=True, text=True,
                                  encoding="utf-8")
            self.assertEqual(proc.returncode, 0, proc.stdout)
            prompt = proc.stdout.split("paste this):", 1)[1].strip()
            self.assertIn(prompt, read("README.md"))  # the README shows the prompt verify really prints
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_readme_excerpt_is_from_the_sample(self):
        sample = read("examples", "sample-handoff.md")
        block = read("README.md").split("```markdown", 1)[1].split("```", 1)[0]
        for line in block.strip().splitlines():
            if line.strip():
                self.assertIn(line, sample.splitlines(), line)

    def test_links_point_at_files_that_exist(self):
        for doc in ("README.md", os.path.join("docs", "how-it-works.md"), "CONTRIBUTING.md"):
            base = os.path.dirname(os.path.join(ROOT, doc))
            for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", read(doc)):
                if target.startswith("http"):
                    continue
                self.assertTrue(os.path.exists(os.path.normpath(os.path.join(base, target))), "%s -> %s" % (doc, target))

    def test_no_redirect_claim_before_it_is_checked(self):
        self.assertNotIn("redirect", read("README.md").lower())


if __name__ == "__main__":
    unittest.main()
