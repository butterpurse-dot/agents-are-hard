# Contributing

Run every test from the repo root, on any OS:

```
python -m unittest discover -s tests -v
```

Where `python` is not Python 3, run the same with `python3` (Windows: `py -3`). It loads the skill's own suite
(`skills/session-wrap/tests`), the installer and recovery tests, the Bash hook tests (`tests/test.sh`, Linux and macOS)
and the animation check. Every test uses a temporary home folder and fake data; nothing touches your real setup.

The README animations in `docs/assets/` are generated. Change `tools/make_animations.py`, then run
`python tools/make_animations.py` and commit both. CI fails if a committed file differs by one byte; check it
yourself with `python tools/make_animations.py --check`.

A bug fix comes with a test that fails before the fix and passes after it.
