#!/usr/bin/env bash
# Kept for old links: the demo is now demo.py, which runs on any OS.
cd "$(dirname "${BASH_SOURCE[0]}")" && exec "$(command -v python3 || command -v python)" demo.py "$@"
