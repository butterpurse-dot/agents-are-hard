#!/usr/bin/env bash
# session-resume.sh: SessionStart hook for the session-wrap skill (thin wrapper).
#
# The startup check lives in session_wrap.py (`check`) so it also runs on Windows
# without Bash. It prints (stdout becomes session context):
#   1. every MEMORY.md line tagged "READ FIRST FOR <PROJECT>" not marked superseded;
#   2. UNWRAPPED HEARTBEAT: handoffs still holding a heartbeat block (unfinished work);
#   3. warnings: two live pointers for one project, a pointer to a missing file;
#   4. for projects in <MEM>/session-wrap.conf: that project's rules and now files.
#
#   session-resume.sh [--dir | --json | --copilot-json]
#
# Needs Python 3.9+ (python3, python or py -3; SESSION_WRAP_PYTHON overrides). SESSION_WRAP_MEM overrides the memory dir;
# SESSION_WRAP_TOOL picks a tool's own memory dir. A missing helper exits 0, silent.
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
S=""
# next to this hook first (plugin, opencode, dsh), then where install.py and install.sh put the skill (kilo keeps
# its hook under ~/.config/kilo but its skills under ~/.kilo)
for c in "$D/../skills/session-wrap/bin/session_wrap.py" \
         "$HOME/.agents/skills/session-wrap/bin/session_wrap.py" \
         "$HOME/.claude/skills/session-wrap/bin/session_wrap.py" \
         "$HOME/.kilo/skills/session-wrap/bin/session_wrap.py"; do
  [ -f "$c" ] && { S="$c"; break; }
done
[ -n "$S" ] || exit 0
# Use the first Python 3.9+ that actually runs. `command -v` alone is not enough: Windows ships python3.exe and
# python.exe stubs that only open the Store, and an old python may be Python 2. SESSION_WRAP_PYTHON wins if set.
ok() { "$@" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; }
if [ -n "${SESSION_WRAP_PYTHON:-}" ] && ok "$SESSION_WRAP_PYTHON"; then exec "$SESSION_WRAP_PYTHON" "$S" check "$@"; fi
for c in python3 python "py -3"; do
  # shellcheck disable=SC2086  # "py -3" is a command and its argument
  if ok $c; then exec $c "$S" check "$@"; fi
done
exit 0
