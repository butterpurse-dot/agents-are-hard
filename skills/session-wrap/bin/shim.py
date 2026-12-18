#!/usr/bin/env python3
"""Installed as ~/.local/bin/session_wrap.py by install.py (Linux/macOS).

A command guard that allows only programs under ~/.local/bin (or another allow-listed folder) lets agents call the
skill through this file. Works both as `~/.local/bin/session_wrap.py <cmd>` and `python3 ~/.local/bin/session_wrap.py <cmd>`.
"""
import os
import runpy
import sys

HOME = os.environ.get("HOME") or os.environ.get("USERPROFILE") or os.path.expanduser("~")  # as session_wrap.py
CANDIDATES = [os.path.join(HOME, d, "skills", "session-wrap", "bin", "session_wrap.py")
              for d in (".agents", ".claude")]
TARGET = next((c for c in CANDIDATES if os.path.isfile(c)), CANDIDATES[-1])

if __name__ == "__main__":
    if not os.path.isfile(TARGET):
        sys.exit("session_wrap shim: %s not found (skill not installed on this machine)" % " or ".join(CANDIDATES))
    sys.argv[0] = TARGET
    runpy.run_path(TARGET, run_name="__main__")
