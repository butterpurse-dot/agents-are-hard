# Session Wrap: the full procedure

WRAP.md is the full procedure and wins over SKILL.md where the two differ; SKILL.md is its short form, the entry
point tools that read skills load first.

Any agent can follow this file: Claude, Codex, Gemini, opencode, DeepSeek or a small free model. The fixed steps are
one script, called `SW` below:

    python3 "<this skill's folder>/bin/session_wrap.py" --tool <tool> <command>     (Windows: python or py -3)

`<tool>` is the tool you run in (`claude`, `copilot`, `codex`, ...). Each tool keeps its own handoffs, so two tools
never mix their histories. You write the words (the handoff and the resume prompt). The script decides the paths,
the list of current handoffs, whether a new session may start, and with which permissions.

**Never save a secret.** Before anything is written (a note, a handoff, a rules file, a database row, a prompt), leave
out API keys, tokens, passwords, private keys, account numbers and balances. Write where the value lives instead
("the deploy key is in the team vault"), never the value.

## Two switches: when a wrap runs, and how it ends

**How a wrap ends** (`on_wrap`), whatever the mode:
- **new-session** (the default): save the handoff (§0-§1, §3), run `SW verify --project <proj>`, then §4 starts the
  next session with the handoff's prompt, and §5 archives this chat last, once the new one is confirmed running.
- **prompt-only**: the same up to `SW verify`, then show the user the prompt it prints and tell them to start a new
  top-level chat with it. Nothing is started or archived. `"on_wrap": "prompt-only"` in the config makes this permanent.
- **The user turns it off for this session** ("don't start a new session", "just give me the prompt"): pass
  `--prompt-only` to `SW successor` for every wrap in this session. It answers `SUCCESSOR OFF`; show the prompt.
- **The user asks for a new session** ("start a new session", "new chat"): do §4-§5 for this wrap even when the
  config says prompt-only, passing `--user-asked` to `SW successor`.
- If `SW successor` prints `SUCCESSOR OFF`, or your tool cannot start or archive sessions (§4), show the prompt
  instead and tell the user why in one line. Never archive this chat unless a new one is running.

**When a wrap runs** (`mode`):
- **on-demand** (default): when the user asks, or calls the skill.
- **auto**: also by itself, when the chat is nearly full or the budget gate says stop (Triggers below), and §2 runs.
  A config written before these switches existed that sets `successor`, `auto_wrap` or `projects` counts as auto, so
  an upgrade changes nothing.

Handoffs keep each tool's own kind of file reference: Claude Code a file name (`--file <name>` to retag), Copilot a
full path (`--file <full path>`).

## Resume in the new chat
1. Check this chat is top-level: not a subagent, a branch, or a child of the old chat (Claude desktop app or Remote
   Control: `get_session` shows no parent, or `detached`). If it is a child, stop and tell the user.
2. Read the handoff and check its state again with live reads before working.
   In a shared folder, then run `SW used --project <proj> --file <its file name>` so later chats are not offered the
   same handoff. It shows again if that file changes.
3. Archive the chat named on the prompt's `Previous chat:` line if your tool can (Claude desktop app, claude.ai). Claude
   Code in a plain terminal and Copilot have no archive action we could confirm: tell the user in one line to close
   the old chat. Never archive the chat you are in.

## Crash recovery (one export the user picked)
`SW recover --project <proj> --export <file>` reads only that file: a Claude Code transcript (`.jsonl`) or a VS Code
"Chat: Export Chat..." file (`.json`). Anything else prints `UNSUPPORTED FORMAT` and writes nothing. It removes
private details by pattern (keys, tokens, passwords, emails, home paths, IP addresses, user and host names) and saves
a new `project_<proj>_recovered_<time>.md` marked UNVERIFIED. It never changes the current handoff or the list. Go
through it with the user, copy only what you checked into the handoff, then retag.

## The config file
`~/.config/session-wrap/config.json` (or `$SESSION_WRAP_CONFIG`). Every key is optional; a project's own settings
win over the top-level ones.
```json
{
  "on_wrap": "new-session",
  "mode": "on-demand",
  "successor": {"enabled": true, "harness": "claude-rc", "permission_mode": "default", "max_gen": 5},
  "projects": {"shop": {"successor": {"enabled": false}}}
}
```
- `on_wrap`: `new-session` (default) or `prompt-only`. `mode`: `on-demand` (default) or `auto`. See Two switches.
- `enabled`: false never starts a new session (everywhere, or for one project).
- `permission_mode`: passed to the new session as it is (Claude: `default`, `acceptEdits`, `plan`, `auto`,
  `bypassPermissions`). Default `default`. The agent never picks it; only the user's config does.
- `harness`: how a new session starts. `claude-rc` (Claude, through Remote Control or the desktop app), `command`
  (any other command-line agent, for example `"command": ["codex", "exec", "{prompt}"]`, with the placeholders
  `{prompt} {mode} {project} {title} {gen}`; `claude` or `hermes` anywhere in it is refused), or `none` (never start one).
- `max_gen`: the most sessions in a row (default 5). `memory_dir`: where handoffs live.
- `shared_dir`: a folder that outlives the machine and is shared by one project's chats (default
  `/mnt/project-files`; `""` turns it off; the `SESSION_WRAP_SHARED` variable overrides). When it exists and is
  writable, handoffs go to `<shared_dir>/session-wrap/<tool>/`; otherwise they stay on the local disk. `memory_dir`
  and `SESSION_WRAP_MEM` win over it.
- `shared_max_age_days`: the startup check ignores shared handoffs older than this (default 7), and those already
  marked used.
- **What differs in a shared folder.** Everyone in the project can write there, so the startup check lists only files
  named like handoffs (never links out of the folder), prints none of their content, and ignores `session-wrap.conf`.
  It reads the files, not `MEMORY.md`: the index there is for people, has no lock, and may lose a line when two chats
  write at once. Each chat writes `project_<p>_handoff_<date>_<chat>.md`, from `SESSION_WRAP_CHAT` or
  `CLAUDE_CODE_SESSION_ID`; with neither, `paths` warns before you overwrite. Never write secrets into a handoff:
  `verify` and `successor` refuse common shapes there, but patterns miss things.
- `auto_wrap`: `{enabled, pct, window_tokens, gate_cmd, project_cmd}` for auto mode's own trigger (Triggers below).
  `project_cmd` names the project from `{cwd}`; without it, the git top-level folder name is used.
- A misspelled or unknown key is an error, so a typo never leaves something running by accident. Project names match
  in any case.
- See what applies to a project: `SW config --project <proj>`.

## Triggers: when a wrap runs by itself (auto mode only)
In auto mode a wrap does not wait to be asked. It runs on the first of these:
1. **The AUTO-WRAP line.** The hook `SW autowrap-check` (Claude Code PostToolUse and UserPromptSubmit) adds one line,
   `AUTO-WRAP (session-wrap): <reason> ...`, when the chat reaches `auto_wrap.pct` of `auto_wrap.window_tokens`, or
   when `auto_wrap.gate_cmd` (your budget check) exits 75. It fires once per session. Then: finish the current step,
   start nothing new, and run this whole procedure.
2. The user says "wrap", "hand off", "save the session" or "stop for budget".
3. The session's own work is done: no next step it can act on.

**Budget stop** (the gate exited 75): wrap fully (§1-§3, §5) but start no new session now, because it would be stopped
too. Write `SUCCESSOR DEFERRED: budget gate` under `## In flight`; the next session that starts picks up from the list.

**A session that died or will not wrap** (killed, crashed, no answer to "wrap now" within 10 minutes): another session
runs `SW salvage --project <proj> --transcript <its .jsonl> --repo <its repo>`. It uses no model: git facts, the last
summary, the last prompts and answers, with private details removed, saved as a new UNVERIFIED draft that never replaces
the current handoff. Read the draft, copy what you can check into the handoff, retag it, then do §3-§5 for it. Never
rebuild a handoff from memory.

## 0. Notes while you work (any mode)
After each finished step, and before any long or risky step (a big refactor, a deploy, a database migration), update
only the project's current handoff file (create it if there is none): a `## LIVE STATE (heartbeat)` block with what
just finished, what is running and the next step. Replace the block each time, never add a second one; keep it under
15 lines.
- Do not retag, touch a database or write the resume prompt here: those happen at the wrap. At the wrap, fold the
  block into the verified state and delete it.
- A crash now costs one step. At the next start, `SW check` lists every handoff that still has the block as
  `UNWRAPPED HEARTBEAT`, even one that was never put on the list.

## 1. The handoff (every wrap, any project)
Get the path with `SW paths --project <proj>` (it prints `memory_dir`, `memory_index` and `handoff`). Write the handoff
there from live reads. Then put it on the list: `SW retag --project <proj> --tag "<LABEL>" --file <handoff file>
--hook "<date time: one-line state>"`. LABEL is the text the project's line already uses after `READ FIRST FOR` (for
example `SHOP` or `MY APP / WEB`); leave `--tag` out when it is the project name. Retag removes the project's older
`(current)` line and writes the new one in its place, so exactly one is current. `removed 0` for a project that already
had a line means the label is wrong: fix it and run it again.

`SW check` (the start-of-session check that `install.py --startup-check` wires up) prints every current line, for every
project, at the start of each session. Putting the line on the list is what makes the next session read the handoff.
A tool without that check reads `memory_index` itself at the start.

**Six sections, always, filled from live reads, never from memory:**
1. `## State (verified)`: repo, branch, latest commit, what shipped, each with the command or file that proved it.
2. `## In flight`: everything still running (jobs, branches, timers, agents): where, its id, how to check it, what
   done looks like.
3. `## NOT done / unproven`: everything open, failing (with the exact error) or claimed but not checked. Never leave
   this out, even when it is empty.
4. `## Next steps`: in order, each one clear enough to start without asking.
5. `## Decisions / rules`: what the user decided or ruled this session, with dates.
6. `## How to resume`: exact paths, commands and files to read first.
Add the date, the time, the machine, and ids (commit hashes, ticket ids). If `handoff-audit` is installed, `SW audit`
checks every handoff on the machine for these; fix each FAIL for your project. Without it, `SW audit` says it is not
installed, and `SW verify` (§3) still checks the sections.

**Rules carry forward.** A new rule from the user, a command that works or a lesson that cost time goes into the
project's rules file the moment it is given, not only into a handoff. List that file in `session-wrap.conf` (see
`examples/session-wrap.conf`) so `SW check` loads it in full at every start. Keep it short; replace lines rather than
add. At the wrap, check: anything the user had to say twice this session must now be in it. Also rewrite the project's
short "now" file (current state and next steps), because the start-of-session text is cut at about 10,000 characters.

## 2. Database copy (auto mode only: it writes to a database)
Skip this unless the mode is auto and the project keeps its handoffs in a database too (example tables:
`examples/state-store.sql`). Then write the resume prompt and new decisions there, one INSERT per row, with the
credentials from the database client's own password file, never typed inline. Never write one project's tables from
another project's session. A project without a database keeps the §1 handoff as its record.

## 3. The resume prompt (every wrap)
Write the prompt for the next chat as a fenced block under a `## RESUME PROMPT` heading inside the handoff, never in a
separate file. `SW verify` reads it there and prints it. With prompt-only, show that printed prompt to the user; with
new-session, §4 passes the handoff itself as `--prompt-file`, and the script takes the same block from it. The list
already points the next session at the handoff, so the prompt adds only checks to run first and the open decisions.
Template:
```
Resume <project>. Read the handoff <handoff file> first.
Verified state: <one line: latest commit, what is live, what is blocked>.
First: <checks to run before working>.
Then my decision on <open question>: (a) <recommended> (b) ... (c) ...
Verify before claiming anything is done.
Previous chat: <tool> <session id, or its title if the tool shows no id>
```
The `Previous chat:` line is required: `SW verify` fails without it, and the new chat uses it to archive the old one.
Keep the prompt short: pointers and decisions, not a copy of the state.

## 4. Start the next session (new-session only)
Skip this with prompt-only. Do it with tools, never by asking the user to.

1. **Should one start?**
   - Yes, when the handoff has next steps the agent can do without the user.
   - No, when only the user can do what is left (payments, logins, a decision). Say what waits on them and stop.
   - Chain guard: if this session was itself started this way (its first message says `SUCCESSOR GEN n`) and it changed
     nothing (no commit, deploy or file besides the handoff), start no other. A chain that does no work stops.
   - The tool's own limit applies too (Claude: `get_session` with no id shows `lineage.depth` and `limit`; if depth is
     limit minus 1 or more, start none and say so).
2. **Ask the script:** `SW successor --project <proj> --prompt-file <the handoff file> [--user-asked | --prompt-only]
   --gen <n+1> --parent <this session id> --task "<first next step, plain words, at most 50 characters>"`. It refuses
   a handoff that would fail `SW verify`. The title it prints reads like `shop: fix refund timeout (successor GEN 2,
   03-02 17:40)`; use it as it is.
   - `SUCCESSOR OFF: ...` (turned off, past `max_gen`, harness `none`, or the user asked for the prompt only): start
     nothing. Put the line in the handoff and show the prompt.
   - harness `command`: the script starts the agent in the background and prints its `pid` and `log`. The same GEN never
     starts twice within an hour. Check the log shows the agent started.
   - harness `claude-rc`: the script prints JSON (`permission_mode`, `title`, `tags`, `prompt`, `spawn_request`). Use
     the desktop adapter below if you have its tools, otherwise the Remote Control adapter, with exactly those values.
3. **Record** the new session's id (or pid), machine, permission mode and GEN under `## In flight`, and in your last
   message.
4. **The prompt goes in, not in a file.** The new session's first message is the resume prompt plus the script's chain
   lines. A new session without it is a failed wrap.
- Never work around a refusal: a safety check, the lineage limit, the user's "no" or `REFUSED:` from the script. Report it.

### Adapter: Claude desktop app
Use it when this session has the tools `start_session`, `detach_session`, `set_session_permission_mode`,
`set_remote_control` and `get_session`. Prefer it over Remote Control when you have both. Run the wrap in a turn the
user's own message started: in a turn an automatic event started, `start_session` refuses. Then finish §1-§3 and start
the session in the next turn a message starts (step 6 covers no such turn).
1. `start_session` with `initiation` "user_asked", `context` "fresh", the script's `title`, `prompt` = the resume
   prompt, and two or three lines of goal and limits as `background`. Use the project's own folder (normally this
   session's `cwd`; never a new worktree, never a cloud session). `permission_mode`: the script's mode, unless it is
   above this session's own; then this session's own, and step 3 raises it.
2. **Never leave it as a child.** Call `detach_session` on the new id at once: a child is archived with its parent.
3. If its mode is below the script's, `set_session_permission_mode` to the script's mode.
4. `set_remote_control` on. If the app has sidebar sections, file the new session, this one and their linked sessions
   in the project's section, so they stay together.
5. Check with `get_session <id>`: the mode, Remote Control on, no parent (or `detached`), the same `cwd`, the title,
   and that it has run its first turn. Quote these in your last message.
6. If `start_session` says this is a Remote Control turn, use the Remote Control adapter. If it refuses because an
   automatic event started the turn, do not use any other way to start one: offer it instead (`start_session` with
   `initiation` "own_initiative", same title and prompt, one click for the user), note that in the handoff and keep
   this chat open.

### Adapter: Remote Control (Claude Code)
Needs the session tools `list_sessions`, `get_session`, `create_session`, `send_message` and `list_events`, and a
one-time setup: a session can only create sessions in a permission mode up to its own, so a stronger mode needs a
"spawner": a Remote Control bridge started with a settings file that allows that mode, running as its own top-level
session named `<machine>-successor`.
1. **Already there?** `list_sessions mine`: if a session with the script's title was created in the last hour, check it
   (step 4) and stop.
2. **Find the spawner** (only when the mode is above this session's): a session titled `<machine>-successor`, not
   archived, `get_session` showing the needed mode and connected. If there are several, use the newest connected one.
3. **Create the session through the spawner**, so it never hangs off this one: `send_message` it exactly the script's
   `spawn_request`, with `<ENV>` replaced by the project's environment id (this session's own when it runs in the
   project's folder; else the newest from `list_environments`). Paste the prompt as text, never as `@path`. With no
   spawner: `create_session` directly (refused for a mode above this session's). Whether a direct child survives its
   parent's archive is not proven, so then keep this chat open and say so.
4. **Check it is live within 3 minutes:** `list_sessions mine` shows the title; `get_session <id>` shows the mode,
   connected, not failed; `list_events <id>` shows at least one assistant event and the resume prompt as its first user
   message. On failure, retry once; then write `SUCCESSOR FAILED: <exact error>` in the handoff and tell the user.

## 5. Archive this chat (new-session only)
Skip this with prompt-only: the new chat archives the old one (see Resume). After §4 is checked, archive this chat when
all of these hold: the new session is live and not a child (or none was needed), the handoff names every open item, and
nothing still runs that only this chat watches (background commands, waits, helpers). Archive last, after your final
message: desktop app `archive_session` "self"; Remote Control `get_session` with no id, then `archive_session` with
its id. Keep it open, and say why in one line, while the user is still talking in it or when the new session failed.

## Completion (check and quote each)
- **First, nothing dropped.** Go through the whole conversation and list every decision, open item, correction and rule
  from this session. For each, quote it and where it landed (handoff line, rules file line or database row), or mark
  `DROPPED: <reason>`. "I think it's covered" is not enough. Write down anything missing, then list again.
- §1: `SW retag` printed `RETAGGED` (with `removed 1` or more unless the project is new); `SW audit` has no FAIL for
  this project, where `handoff-audit` is installed.
- §2 (auto mode only): for a database project, the newest `session_handoff` row is from now, with the rows you wrote.
  Otherwise say the project has no database.
- §3: the prompt is in the handoff under `## RESUME PROMPT`, and `SW verify --project <proj>` printed `VERIFIED`.
- §4 (new-session only): the new session's id (or pid), its permission mode and proof it is live, or the reason none
  started (`SUCCESSOR OFF`, only the user can act, chain guard, lineage limit, `SUCCESSOR FAILED`). It is top-level,
  not a child of this chat.
- §5 (new-session only): this chat archived as the last step, or the one-line reason it stays open.
