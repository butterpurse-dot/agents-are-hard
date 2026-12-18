# agents-are-hard

**Clean handoffs between sessions, for any AI coding agent.** Say "wrap up" and the next session starts from a
checked handoff. If a session crashes or runs out of room instead, it already saved as it went, so the next one still
picks up where it left off instead of starting from "Hi! How can I help you today?"

![A long agent session crashes; the next one resumes from the handoff](docs/assets/story.svg)

## The story you already know

You spend three hours with an agent. It learns the bug, the branch, the half-done fix and the three things you told
it never to touch. Then the laptop sleeps, the terminal dies, or the context fills up. The new session knows nothing.
You explain it all again, and it still forgets the rule that mattered.

Games solved this decades ago with save points. This gives your agent one, and a proper handover when you stop.

## What it does

- **Saves as it goes.** After each finished step the agent writes a short "where I am" note. A crash costs one step,
  not the afternoon.
- **Wraps up properly.** Say "wrap up". The agent writes a handoff (what is done, what is in flight, what is next,
  the rules you gave it), checks it, and hands you one prompt for your next chat.
- **Resumes anywhere.** The next session, in any folder, starts by reading that handoff. One line per project tells
  it which file to read.
- **Notices when a session died.** If a session stopped without wrapping up, the next one is told, and told where
  the last saved state is.
- **Keeps secrets out.** Keys, tokens and passwords never go into a handoff. The handoff says where a value lives,
  never the value.

![Saying wrap up saves, indexes and verifies a handoff; the next chat resumes from it](docs/assets/wrap-up.svg)

## Install

Pick one way per tool, or the skill shows up twice.

**Any OS, for Claude Code, Copilot CLI and Codex (needs Python 3.9 or newer, no Bash):**

```
git clone https://github.com/butterpurse-dot/agents-are-hard.git
cd agents-are-hard
python install.py                    # where python is not Python 3, use python3 (Windows: py -3)
python install.py --startup-check    # optional: check for handoffs at the start of every session
```

It installs the skill once, links it for each tool, and prints how many times each tool lists it (1 is right).
Running it again upgrades; anything it replaces is backed up first to `~/.session-wrap/backup/<time>/`.
`python install.py --uninstall` removes it and never touches your handoffs. `--dry-run` shows what would change.

**Claude Code plugin:**

```
/plugin marketplace add butterpurse-dot/agents-are-hard
/plugin install agents-are-hard@agents-are-hard
```

**Gemini CLI extension:**

```
gemini extensions install https://github.com/butterpurse-dot/agents-are-hard
```

**opencode, Kilo Code, DeepSeek Harness or any agent that reads `AGENTS.md`** (from the clone above):

```
bash install.sh opencode      # or kilo, dsh, codex, generic, claude
```

It copies two files and prints the few lines to add to your agent's instructions. It never edits a settings file
for you.

**Coming from `crashproof-handoff`?** This is the same project, renamed. Old links redirect here. If you used the
Claude plugin, remove the old one first: `/plugin uninstall crashproof-handoff@crashproof-handoff`, then install as
above.

## Use

- **End of a session:** say "wrap up" (or `/session-wrap`). Paste the prompt it prints into a new chat.
- **Start of a session:** nothing to do. The startup check, or your agent's instructions, show the handoffs to read.
- **A chat crashed:** export it and run
  `python ~/.agents/skills/session-wrap/bin/session_wrap.py --tool claude recover --project <name> --export <file>`.
  It reads only that file, strips private details and saves a draft marked UNVERIFIED for you to review.

By default nothing is started, archived or sent anywhere: a wrap only writes the handoff and its index line. An
opt-in automatic mode (start the next session and archive this one by itself) is described in
[`WRAP.md`](skills/session-wrap/WRAP.md).

## Works with

| Agent | How it resumes | Tested |
|---|---|---|
| Claude Code | startup hook | live: hook fired, skill listed |
| GitHub Copilot CLI | startup hook | install and listing, in tests |
| Codex CLI | startup hook (you approve it once) | skill discovered |
| Gemini CLI | extension hook | extension validates, skill listed |
| opencode | instruction in `AGENTS.md` | live with a DeepSeek model |
| DeepSeek Harness | instruction in `~/.dsh/AGENTS.md` | live, headless |
| Kilo Code | instruction in `~/.config/kilo/AGENTS.md` | skill listed |
| Anything else | instruction in `AGENTS.md` | not tested |

Nothing is tied to one model. Where an agent has no startup hook, resuming is an instruction the model has to
follow, which is weaker than a hook.

## Where things live

- Handoffs: `~/.claude/projects/<home>/memory/` for Claude Code, `~/.session-wrap/<tool>/memory/` for other tools,
  so two tools never mix their histories. `session_wrap.py --tool <tool> check --dir` prints the folder.
- `MEMORY.md` in that folder is the index: one `READ FIRST FOR <PROJECT> (current)` line per project.
- The procedure the agent follows: [`WRAP.md`](skills/session-wrap/WRAP.md) (full) and
  [`SKILL.md`](skills/session-wrap/SKILL.md) (short form; WRAP.md wins if they differ).

## Limits

- Saving as it goes depends on the model following the skill. The startup check is plain code with tests.
- Private details are removed by patterns when recovering a crashed chat. Patterns miss things: read a draft
  before you paste it anywhere public.
- On Windows, the tests run in CI on every change, but the tools have not been run live there yet.

## Tests

```
python -m unittest discover -s tests -v
```

One command, from the repo root, on Linux, macOS and Windows: it runs the installer, helper and animation tests,
and the Bash hook tests where Bash is the hook's shell (Linux and macOS). CI runs it on Ubuntu and Windows with Python 3.9 and 3.13. The animations above are generated by
`python tools/make_animations.py`, and CI checks every byte matches. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
