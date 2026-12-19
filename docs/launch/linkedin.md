Every developer using AI coding agents knows this moment: three hours into a session, the agent finally understands
the bug, the branch and the rules you care about. Then the context fills up, and the next session starts from zero.

I built agents-are-hard, a free, open-source handoff for coding agents:

• Say "wrap up" and the agent writes a handoff with fixed sections, a script checks it, and the next session starts
  with it loaded.
• If a session crashes, it was saving a short note after every step, so the next one picks up where it stopped.
• It works with Claude Code, GitHub Copilot CLI, Codex, Gemini CLI, opencode, Kilo Code and others.

It's MIT licensed, uses only Python's standard library, and is tested on Ubuntu and Windows.

https://github.com/butterpurse-dot/agents-are-hard

How does your team carry context from one agent session to the next?
