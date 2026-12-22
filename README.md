# agents-are-hard

[![tests](https://github.com/butterpurse-dot/agents-are-hard/actions/workflows/ci.yml/badge.svg)](https://github.com/butterpurse-dot/agents-are-hard/actions/workflows/ci.yml)
![works with any coding agent](docs/assets/badge-agents.svg)
![Python 3.9+, standard library only](docs/assets/badge-python.svg)
[![MIT license](docs/assets/badge-license.svg)](LICENSE)

**Clean handoffs between sessions, for any AI coding agent.** Say "wrap up" and the next session starts from a
checked handoff. If a session crashes or runs out of room instead, it already saved as it went, so the next one still
picks up where it left off instead of starting from "Hi! How can I help you today?"

![A long agent session crashes; the next one resumes from the handoff](docs/assets/story.svg)

**Try it in 10 seconds** (Python 3.9+, installs nothing, touches only a temp folder):

```
git clone https://github.com/butterpurse-dot/agents-are-hard.git
cd agents-are-hard
python demo.py
```

It plays three sessions: one wraps up, one dies mid-task, and the third is told exactly where to pick up.

## The story you already know

You spend three hours with an agent. It learns the bug, the branch, the half-done fix and the three things you told
it never to touch. Then the laptop sleeps, or the chat fills up. The new session knows nothing, so you explain it
all again, and it still forgets the rule that mattered.

Games fixed this long ago with save points. This gives your agent one, and a proper handover when you stop.

## How it works

![Work saves notes as it goes; a clean wrap up or a crash both lead to a new chat that reads the handoff](docs/assets/flow.svg)

1. **While you work,** the agent keeps a short "where I am" note after every step. A crash costs one step, not the
   afternoon.
2. **When you say "wrap up",** it writes a full handoff, checks that nothing is missing, and opens the next chat
   with it loaded (see [hands-free handoff](#hands-free-handoff-no-copy-and-paste)). Where your tool can't open
   chats, you get one prompt to paste instead.
3. **When the next chat starts,** in any folder, it reads the handoff first. If the last chat died without wrapping
   up, it says so and points at the last note.

Passwords, keys and tokens never go into a handoff. It says where a secret lives, never the secret.

## What a handoff looks like

A shortened copy of [the full example](examples/sample-handoff.md):

```markdown
## State (verified)
- Branch `fix-checkout`, last commit `a1b2c3d`: the checkout total now includes tax (`npm test` passes, 212 tests).

## Next steps
1. Answer the review on the pull request.
2. Reproduce the refund timeout on staging and write a failing test first.

## Decisions / rules
- Never touch the payments table by hand (owner, 2026-02-28).
```

And the prompt it hands you for the next chat:

```
Resume shop. Read the handoff project_shop_handoff_20260302.md first.
Verified state: checkout tax fix on staging, review pending, refunds broken.
First: answer the review, then reproduce the refund timeout.
Never touch the payments table by hand.
Previous chat: claude shop-checkout-fix
```

**The first message of your next chat, before and after:**

| Without it | With it |
|---|---|
| "Hi! How can I help you today?" | "Resuming shop: tax fix is on staging, one review open." |
| You re-explain the bug, the branch and the rules. | "Next: answer the review, then the refund timeout." |
| It edits the payments table again. | "Rule noted: never touch the payments table by hand." |

![Saying wrap up saves, lists and checks a handoff; the next chat resumes from it](docs/assets/wrap-up.svg)

## Install

Use one way per tool, or the skill shows up twice.

**Claude Code, Copilot CLI and Codex, on any OS** (needs Python 3.9 or newer):

```
git clone https://github.com/butterpurse-dot/agents-are-hard.git
cd agents-are-hard
python install.py                    # Windows: py -3 install.py
python install.py --startup-check    # optional: show your handoffs at the start of every session
```

It prints how many times each tool sees the skill (1 is right). Run it again to upgrade; anything it replaces is
backed up first. `--uninstall` removes it and never touches your handoffs. `--dry-run` only shows what would change.

**Claude Code plugin:**

```
/plugin marketplace add butterpurse-dot/agents-are-hard
/plugin install agents-are-hard@agents-are-hard
```

**Gemini CLI:**

```
gemini extensions install https://github.com/butterpurse-dot/agents-are-hard
```

**opencode, Kilo Code, DeepSeek Harness or any other agent** (from the clone above):

```
bash install.sh opencode      # or kilo, dsh, codex, generic, claude
```

It copies two files and prints the few lines to add to your agent's instructions file. It never edits your
settings for you.

**Used `crashproof-handoff` before?** Same project, new name, and old links redirect here. If you had the Claude plugin, remove it first with
`/plugin uninstall crashproof-handoff@crashproof-handoff`, then install as above.

## Use

- **Stopping:** say "wrap up" (or `/session-wrap`). The next chat opens by itself where your tool can; otherwise
  paste the prompt it prints into a new chat.
- **Starting:** nothing to do. The new chat is told which handoff to read.
- **A chat crashed:** export it and ask the agent to recover it. You get a draft marked UNVERIFIED to check first.
  [How it works](docs/how-it-works.md) has the command.


## Hands-free handoff: no copy and paste

This is on by default. Say "wrap up" (or "start a new session") and the agent saves the handoff, opens the next
session with it already loaded, checks it is running, and archives the old chat. You never copy, paste or close
anything.

- **Just this once:** say "just give me the prompt" and the rest of that session only prints the prompt.
- **Never:** add one line to `~/.config/session-wrap/config.json`. "Start a new session" still works for that one time.

```json
{"on_wrap": "prompt-only"}
```

**Which tools can do it:**

| Where you work | Opens the next session | Archives the old chat |
|---|---|---|
| Claude desktop app | yes | yes |
| Claude Code with Remote Control | yes, after a one-time setup for a stronger permission mode (WRAP.md, "Adapter: Remote Control") | yes |
| Codex, opencode or any other command-line agent | yes, with `"successor": {"harness": "command", ...}` | no: it tells you to close it |
| Claude Code in a plain terminal, Copilot | no: you get the prompt to paste | no |

**Brakes built in:**

- **Nothing starts from a bad handoff.** If the handoff would fail its own check (a missing section, unfinished
  notes, no prompt), no session starts and you are told why.
- **The old chat stays until the new one runs.** If the new session cannot start, you get the prompt instead.
- **Permissions stay yours.** The new session gets the `permission_mode` you set (`default` asks before risky steps).
- **A chain stops by itself.** At most `max_gen` sessions in a row (5 unless you change it), a session that changed
  nothing starts no other, and the same next session is never started twice within an hour.
- **One switch per project, and typos fail.** `"projects": {"shop": {"successor": {"enabled": false}}}` turns it off
  for one project. A misspelled setting is an error, so it never runs by accident.

**Want it to wrap by itself too?** `"mode": "auto"` also wraps when the chat is 70% full, then ends the same way.
[How it works](docs/how-it-works.md#hands-free-handoff) has that setup and the full example config.

## Cloud sessions that start on a fresh disk

A cloud chat's disk is gone when it ends. Where the project has a shared folder (`/mnt/project-files`, as in Claude
projects), handoffs are saved there instead, and the next chat of that project is shown the newest one at start.
A handoff already resumed, or older than 7 days, is not loaded again. Elsewhere nothing changes. Set `shared_dir` and
`shared_max_age_days` in the config to change either ([details](skills/session-wrap/WRAP.md#the-config-file)). This
covers one project; it does not carry state between projects.

## Works with

| Agent | How the new chat finds the handoff | Run by hand with a real agent (Nov 2026) |
|---|---|---|
| Claude Code | runs a check by itself at start | yes: check ran, skill listed |
| GitHub Copilot CLI | runs a check by itself at start | install tested; not run live |
| Codex CLI | runs a check by itself at start (you allow it once) | skill found; check not run live |
| Gemini CLI | runs a check by itself at start | extension loads, skill listed; check not run live |
| opencode | one line in its instructions file | yes, with a DeepSeek model |
| DeepSeek Harness | one line in its instructions file | yes |
| Kilo Code | one line in its instructions file | skill listed; line not run live |
| Anything else | one line in its instructions file | no |

Any model works. A check the tool runs by itself is stronger than a line the model has to follow. The installers are
tested in CI too (`install.py` on Ubuntu and Windows, `install.sh` on Ubuntu); the right column is what the author
ran by hand with the real agent.

## Limits

- The notes during work depend on the model following the skill. The start-of-session check is plain code with tests.
- A crash recovery removes private details by pattern, and patterns miss things. Read the draft before sharing it.
- Windows runs the full test suite in CI on every change, but nobody has used it live on Windows yet.

## Tests

```
python -m unittest discover -s tests -v
```

One command, from the repo root, on Linux, macOS and Windows. CI runs it on every change: Ubuntu with Python 3.9,
3.10 and 3.13, and Windows with Python 3.9 and 3.13. The pictures above are drawn by `tools/make_animations.py`
from code alone, and CI checks every byte still matches. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[how it works](docs/how-it-works.md).

## Help it reach someone

If it saved you one "let me explain everything again", a star helps other people find it. Ideas and fixes are welcome:
start with the [good first issues](docs/good-first-issues.md).

## License

MIT
