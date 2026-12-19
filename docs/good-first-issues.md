# Good first issues

Small, useful changes for a first pull request. Each one needs a test that fails before and passes after.

1. **Recover from one more export format.** `recover` reads Claude Code `.jsonl` and VS Code chat exports. Add one
   more (for example Codex CLI or opencode session files), with a fake sample in the test.
2. **A `check` that says "no handoffs yet".** Run by hand with nothing saved, `check` prints nothing (on purpose, so a
   startup hook stays quiet). Add a flag that says so in words for people running it by hand.
3. **Confirm VS Code's Copilot agent reads `~/.agents/skills`.** Try it, then update the Limits section in the README
   with what you saw.
4. **Run it live on Windows** with Claude Code or Copilot CLI and report what happened. CI covers the tests; nobody
   has run a real agent there yet.
5. **One more agent in `install.sh`.** Add a target for an agent that reads an instructions file, with a test in
   `tests/test.sh` section 13.
6. **Make the demo prettier.** `demo.py` prints plain text; colour that turns off when the output is not a terminal.
