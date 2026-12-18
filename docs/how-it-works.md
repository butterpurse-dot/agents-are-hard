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

## Automatic mode

Off by default. With `"mode": "auto"` in `~/.config/session-wrap/config.json`, a wrap also starts the next session
by itself and archives the old one. See WRAP.md.
