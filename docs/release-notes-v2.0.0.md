# agents-are-hard v2.0.0

The project formerly called `crashproof-handoff` (old links redirect here). It is 2.0.0 because two things change how
it behaves: the new name, and a wrap now opens the next session for you by default.

## What you get

- **"Wrap up" opens the next chat for you.** The handoff is saved and checked, the next session starts with it, and
  the old chat is archived, where your tool can. Say "just give me the prompt" to skip it for one session, or set
  `{"on_wrap": "prompt-only"}` to turn it off.
- **Crashes cost one step.** The agent keeps a short note after every step; the next session is told where it is.
- **Any agent.** Claude Code, Copilot CLI, Codex, Gemini CLI, opencode, Kilo Code, DeepSeek Harness, or anything that
  reads an instructions file.
- **Any OS.** Tested in CI on Ubuntu and Windows, Python 3.9 to 3.13, standard library only.
- **Try it in 10 seconds:** `python demo.py` in a clone. It installs nothing.

## Fixed since 1.3.0

- Windows junctions are now recognised (the installer saw them as plain folders).
- Two installs of the skill in the same place are recognised as one.
- The startup hook finds a working Python 3.9+ instead of the first `python` on the path.
- `check` and `verify` now agree with `pointers` and `retag` on full-path handoff links.
- Files with Windows line endings keep them when a handoff link is changed.
- `install.sh kilo` failed since 1.3.0; it works again.
- A session never starts from a handoff that fails its own check.

## Upgrade

`git pull` in your clone, then `python install.py`. Claude plugin users with the old name: run
`/plugin uninstall crashproof-handoff@crashproof-handoff`, then install `agents-are-hard` as the README shows.
