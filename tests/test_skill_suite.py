"""Loads the skill's own suite (skills/session-wrap/tests) so one command from the repo root runs every test:

    python -m unittest discover -s tests -v
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITES = os.path.join(os.path.dirname(HERE), "skills", "session-wrap", "tests")


def load_tests(loader, tests, pattern):
    for name in ("test_session_wrap", "test_shared"):  # test_shared imports from the first
        path = os.path.join(SUITES, name + ".py")
        module = sys.modules.get(name)
        if module is None or os.path.abspath(getattr(module, "__file__", "")) != path:
            spec = importlib.util.spec_from_file_location(name, path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
        tests.addTests(loader.loadTestsFromModule(module))
    return tests
