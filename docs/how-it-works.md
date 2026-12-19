# How it works

The short version is in the [README](../README.md). This page is for when you want to look under the hood.

## The files

| What | Where | What it is for |
|---|---|---|
| Handoff | `project_<name>_handoff_<date>.md` | What is done, what is running, what is next, the rules. One per wrap. |
| List of current handoffs | `MEMORY.md` in the same folder | One line per project that says which handoff to read first. |
| Rules file (optional) | `<name>_rules.md`, listed in `session-wrap.conf` | Rules that must load in full at every start, for one project. |

They live in one folder per tool, so two tools never mix their histories:

- Claude Code: `~/.claude/projects/<your home folder as a name>/memory/`
- any other tool: `~/.session-wrap/<tool>/memory/`

Print yours with `python ~/.agents/skills/session-wrap/bin/session_wrap.py --tool <tool> check --dir`.

## What the agent reads

- [`WRAP.md`](../skills/session-wrap/WRAP.md): the full procedure. It wins if it and SKILL.md ever differ.
- [`SKILL.md`](../skills/session-wrap/SKILL.md): the short form that tools load first.

## The start-of-session check

`session_wrap.py check` runs when a session starts (a "hook": a command your tool runs by itself at that moment).
It prints the list of current handoffs, warns about a missing handoff or two current ones for one project, and
names any handoff a session left half-written. Tools without hooks get one line in their instructions file
(`AGENTS.md`, the file many agents read at start) telling the model to run it.

## Recovering a crashed chat

Export the chat (Claude Code keeps a `.jsonl` file; VS Code has "Chat: Export Chat..."), then:

```
python ~/.agents/skills/session-wrap/bin/session_wrap.py --tool claude recover --project shop --export chat.jsonl
```

It reads only that file, removes keys, tokens, emails and home paths, and saves a new draft marked UNVERIFIED.
Your current handoff is never replaced. Read the draft before you copy anything from it.

## Hands-free handoff

The README shows how to turn it on and which tools support it. Two switches, each on its own:

| Setting | What it changes | Default |
|---|---|---|
| `"on_wrap": "prompt-only"` | wraps end by printing the prompt instead of opening the next session | `new-session`: open it and archive this one |
| `"mode": "auto"` | wraps also run by themselves when the chat is nearly full | `on-demand`: only when you ask |

Saying "just give me the prompt" turns the new session off for the rest of that session; "start a new session" opens
one for that wrap whatever `on_wrap` says. The full example is
[`config.example.json`](../skills/session-wrap/config.example.json).

**The 70% check (auto mode).** Claude Code tells the skill how full the chat is only through a hook. Add this to
`~/.claude/settings.json` under `hooks`, for both `PostToolUse` and `UserPromptSubmit`
(Windows: `py -3` in place of `python3`, and the full path in place of `~`, since not every shell expands it):

```json
{"hooks": [{"type": "command", "command": "python3 ~/.agents/skills/session-wrap/bin/session_wrap.py autowrap-check"}]}
```

It does nothing unless `"mode": "auto"` is set, and it fires once per session.

**Other command-line agents.** `"harness": "command"` starts any agent you name, with `{prompt}` replaced by the
resume prompt, for example `"command": ["codex", "exec", "{prompt}"]`. It refuses `claude` there: Claude sessions are
started through Remote Control or the desktop app, so they can be archived and stay out of each other's way.

Everything else, step by step, is in [WRAP.md](../skills/session-wrap/WRAP.md) (sections 4 and 5).
