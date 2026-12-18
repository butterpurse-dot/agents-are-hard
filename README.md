# agents-are-hard

**Clean handoffs between sessions, for any AI coding agent.** Say "wrap up" and the next session starts from a
checked handoff. If a session crashes or runs out of room instead, it already saved as it went, so the next one still
picks up where it left off instead of starting from "Hi! How can I help you today?"

![A long agent session crashes; the next one resumes from the handoff](docs/assets/story.svg)

## The story you already know

You spend three hours with an agent. It learns the bug, the branch, the half-done fix and the three things you told
it never to touch. Then the laptop sleeps, or the chat fills up. The new session knows nothing, so you explain it
all again, and it still forgets the rule that mattered.

Games fixed this long ago with save points. This gives your agent one, and a proper handover when you stop.

## How it works

![Work saves notes as it goes; a clean wrap up or a crash both lead to a new chat that reads the handoff](docs/assets/flow.svg)

1. **While you work,** the agent keeps a short "where I am" note after every step. A crash costs one step, not the
   afternoon.
2. **When you say "wrap up",** it writes a full handoff, checks that nothing is missing, and gives you one prompt
   to paste into your next chat.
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

- **Stopping:** say "wrap up" (or `/session-wrap`), then paste the prompt it prints into a new chat.
- **Starting:** nothing to do. The new chat is told which handoff to read.
- **A chat crashed:** export it and ask the agent to recover it. You get a draft marked UNVERIFIED to check first.
  [How it works](docs/how-it-works.md) has the command.

Nothing is started, closed or sent anywhere unless you turn on hands-free mode.

## Hands-free mode: no copy and paste

Turn it on and a wrap does the rest: it writes the handoff, starts the next session with the prompt already typed
in, checks the new session is running, and then archives the old one. You never open or type into the new chat.

Put this in `~/.config/session-wrap/config.json` (the full example is
[`config.example.json`](skills/session-wrap/config.example.json)):

```json
{
  "mode": "auto",
  "successor": {"harness": "claude-rc", "permission_mode": "default", "max_gen": 5},
  "auto_wrap": {"pct": 70, "window_tokens": 200000}
}
```

- **When it wraps:** when you say "wrap up", when the agent's own work is done, or when the chat is 70% full
  (`pct` of `window_tokens`; set that to your model's limit). The 70% check needs one more hook, the
  `autowrap-check` line in [how it works](docs/how-it-works.md#hands-free-mode).
- **Permissions:** the new session starts with the `permission_mode` you set, nothing more. `default` asks you
  before risky steps; change it only if you mean to.

**Which tools can do it:**

| Where you work | Starts the next session | Archives the old one |
|---|---|---|
| Claude desktop app | yes | yes |
| Claude Code with Remote Control | yes, after a one-time setup (WRAP.md, "Adapter: claude-rc") | yes |
| Codex, opencode or any other command-line agent | yes (`"harness": "command"`) | no: it tells you to close the old one |
| Claude Code in a plain terminal, Copilot | no | no: you get the prompt to paste, as without this mode |

**Brakes built in:**

- **A chain stops by itself.** At most `max_gen` sessions in a row (5 unless you change it), and a session that
  changed nothing does not start another.
- **No session for nothing.** If only you can do what is left (a payment, a login), it stops and tells you.
- **No doubles.** The same next session is never started twice within an hour.
- **One switch per project.** `"projects": {"shop": {"successor": {"enabled": false}}}` turns it off for one project.
- **Typos fail loudly.** An unknown setting is an error, so a typo never leaves it running by accident.

## Works with

| Agent | How the new chat finds the handoff | Tried for real |
|---|---|---|
| Claude Code | runs a check by itself at start | yes: check ran, skill listed |
| GitHub Copilot CLI | runs a check by itself at start | install tested; not run live |
| Codex CLI | runs a check by itself at start (you allow it once) | skill found; check not run live |
| Gemini CLI | runs a check by itself at start | extension loads, skill listed; check not run live |
| opencode | one line in its instructions file | yes, with a DeepSeek model |
| DeepSeek Harness | one line in its instructions file | yes |
| Kilo Code | one line in its instructions file | skill listed; line not run live |
| Anything else | one line in its instructions file | no |

Any model works. A check the tool runs by itself is stronger than a line the model has to follow.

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

## License

MIT
