"""Loads the skill's own suite (skills/session-wrap/tests) so one command from the repo root runs every test:

    python -m unittest discover -s tests -v
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.join(os.path.dirname(HERE), "skills", "session-wrap", "tests", "test_session_wrap.py")


def load_tests(loader, tests, pattern):
    name = "test_session_wrap"
    module = sys.modules.get(name)
    if module is None or os.path.abspath(getattr(module, "__file__", "")) != SUITE:
        spec = importlib.util.spec_from_file_location(name, SUITE)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    tests.addTests(loader.loadTestsFromModule(module))
    return tests
