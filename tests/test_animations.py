"""The README animations are generated, not drawn: tools/make_animations.py must reproduce every committed byte."""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    spec = importlib.util.spec_from_file_location("make_animations", os.path.join(ROOT, "tools", "make_animations.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Animations(unittest.TestCase):
    def test_committed_files_match_the_generator(self):
        gen = load()
        for name, make in sorted(gen.FILES.items()):
            with open(os.path.join(ROOT, "docs", "assets", name), "rb") as handle:
                self.assertEqual(handle.read(), make().encode("utf-8"), name)

    def test_output_is_stable(self):
        gen = load()
        for name, make in sorted(gen.FILES.items()):
            self.assertEqual(make(), make(), name)
            self.assertNotIn("\r", make(), name)
            self.assertNotIn("<script", make().lower(), name)
            self.assertNotIn("http", make().replace("http://www.w3.org/2000/svg", ""), name)  # nothing fetched

    def test_readme_shows_them(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as handle:
            readme = handle.read()
        for name in load().FILES:
            if name == "social-preview.svg":  # shown where the repo link is shared, not in the README
                continue
            self.assertIn("docs/assets/%s" % name, readme)

    def test_social_preview_is_github_size(self):
        svg = load().FILES["social-preview.svg"]()
        self.assertIn('width="1280" height="640"', svg)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "docs", "assets", "social-preview.png")))
