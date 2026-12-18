# session-wrap

Model-neutral end-of-session closeout: handoff memory, index tag, project state sync, resume prompt, and an optional
successor session in a user-chosen permission mode.

- Procedure for any agent: `WRAP.md`. WRAP.md is the full procedure and wins over SKILL.md where the two differ.
- Entry point for every tool (Claude Code, Copilot, Codex, ...): `SKILL.md`, the short form of WRAP.md.
- Deterministic helper: `python3 bin/session_wrap.py [--tool <tool>] {paths,config,retag,verify,check,recover,salvage,successor,audit,pointers,autowrap-check}` (Python 3.9+, stdlib only; Windows: `python` or `py -3`). Linux/macOS installs also get the shim ~/.local/bin/session_wrap.py.
- User config: `~/.config/session-wrap/config.json` (`mode` on-demand (default) or auto; successor `enabled`, `permission_mode`, `harness`, `max_gen`,
  per-project overrides). Example: `config.example.json`.
- Tests, from the repo root on any OS: `python -m unittest discover -s tests -v` (runs every suite; where `python` is
  not Python 3, use `python3` in its place).
- Resume hook: `hooks/session-resume.sh` (the plugin's SessionStart hook; `install.py --startup-check` wires the same
  check without Bash).
- Auto trigger (auto mode only): a PostToolUse + UserPromptSubmit hook running `session_wrap.py autowrap-check`.
- Install one copy per tool: the plugin or `install.py`, not both, or the skill is listed twice.
