# r/ClaudeAI

**Title:** I got tired of re-explaining my project to every new Claude Code session, so I made "wrap up" hand off properly

Say "wrap up" and Claude Code writes a handoff (verified state, next steps, the rules you gave it), a script checks
nothing is missing, then it opens the next session with the handoff loaded and archives the old chat. In the desktop
app that's fully hands-free; in a plain terminal you get one prompt to paste.

If the session crashes instead, it was already saving a short note after every step, and the next session is told
exactly where it stopped.

Free, MIT, Python standard library only. Try it without installing anything: clone and run `python demo.py`.

https://github.com/butterpurse-dot/agents-are-hard

---

# r/LocalLLaMA

**Title:** Session handoffs for local-model coding agents (opencode, Kilo Code, DeepSeek): no lock-in, plain files

If you run coding agents on local or open models, context windows fill fast and every new session starts blank.
This keeps a handoff as a plain Markdown file per project: what's verified, what's in flight, next steps, rules.
Any agent that reads an instructions file can use it; `bash install.sh opencode` (or kilo, dsh, generic) copies two
files and prints the lines to add. Nothing calls home, nothing needs an API key.

I've run it by hand with opencode on a DeepSeek model and with DeepSeek Harness. Kilo Code lists the skill but I
haven't run the full loop there yet.

https://github.com/butterpurse-dot/agents-are-hard

---

# r/ChatGPTCoding

**Title:** "Hi! How can I help you today?" is the worst thing a coding agent can say after a 3-hour session

So I built a handoff for it. Say "wrap up": the agent saves a checked handoff and the next session starts from it.
If it crashes, the next session finds the last step it saved. Works with Codex CLI, Copilot CLI, Claude Code,
Gemini CLI, opencode and anything that reads an instructions file.

A script checks every handoff has the same sections before anything uses it, so a half-written note never becomes
the next session's truth.

`python demo.py` shows it in a few seconds: https://github.com/butterpurse-dot/agents-are-hard
