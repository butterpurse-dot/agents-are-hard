**Title:** Show HN: Agents-are-hard – clean handoffs between AI coding agent sessions

**URL:** https://github.com/butterpurse-dot/agents-are-hard

**Text:**

Every long session with a coding agent ends the same way. The chat fills up or the laptop sleeps, and the next
session starts with "Hi! How can I help you today?" You explain the bug, the branch and the rules again, and it
still forgets the one rule that mattered.

This is a small skill that fixes that for any coding agent that reads a SKILL.md or an instructions file (Claude
Code, Copilot CLI, Codex, Gemini CLI, opencode, Kilo Code and others):

- While it works, the agent keeps a short "where I am" note after every step. A crash costs one step.
- When you say "wrap up", it writes a handoff with fixed sections (verified state, in flight, next steps, rules),
  a script checks nothing is missing, and the next session starts with it loaded. The old chat is archived where
  the tool allows it; elsewhere you get one prompt to paste.
- At the start of every session, a plain script (not the model) lists your handoffs and warns about any session that
  died mid-task.

It's Python 3.9+, standard library only. CI runs the tests on Ubuntu and Windows. The README animations are drawn by
a script and CI checks they regenerate byte for byte. `python demo.py` plays the whole thing in a temp folder in a
few seconds.

Honest limits: the notes during work depend on the model following the skill; the startup check is plain code. It
hasn't been run live on Windows with a real agent yet, only the test suite.

I'd love to hear how you hand work between sessions today.
