#!/usr/bin/env python3
"""See it work in 10 seconds, on any OS, with nothing installed:

    python demo.py

It plays three sessions in a temporary folder with the real helper script, then deletes the folder. Nothing in your
home folder is read or changed, and no AI model is called: the files are written the way the skill tells an agent to.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SW = os.path.join(ROOT, "skills", "session-wrap", "bin", "session_wrap.py")
SAMPLE = os.path.join(ROOT, "examples", "sample-handoff.md")
NAME = "project_shop_handoff_20260302.md"


def run(env, *args):
    proc = subprocess.run([sys.executable, SW] + list(args), env=env, capture_output=True, text=True,
                          encoding="utf-8")
    return (proc.stdout + proc.stderr).strip()


def say(title, text=""):
    print("\n--- %s ---" % title)
    if text:
        print(text)


def main():
    for stream in (sys.stdout, sys.stderr):  # a Windows console may not print every character in the handoff list
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    tmp = tempfile.mkdtemp(prefix="agents-are-hard-demo-")
    try:
        mem = os.path.join(tmp, "memory")
        os.makedirs(mem)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SESSION_WRAP", "CLAUDE"))}
        env.update(HOME=tmp, USERPROFILE=tmp, SESSION_WRAP_MEM=mem, CLAUDE_PROJECT_DIR=tmp,
                   SESSION_WRAP_CONFIG=os.path.join(tmp, "config.json"))
        show = lambda text: text.replace(mem, "<memory>")

        handoff = os.path.join(mem, NAME)
        shutil.copy(SAMPLE, handoff)
        say("Session 1: you say \"wrap up\"",
            "The agent writes the handoff (examples/sample-handoff.md), puts it on the list and checks it:")
        print(run(env, "retag", "--project", "shop", "--file", NAME, "--hook", "03-02: tax fix on staging"))
        print(show(run(env, "verify", "--project", "shop")))
        print("\nBy default it now opens session 2 with that prompt and archives session 1, where your tool can.")

        say("Session 2 starts", "Before you type anything, it is told what to read:")
        print(show(run(env, "check")))

        with open(handoff, "a", encoding="utf-8") as out:
            out.write("\n## LIVE STATE (heartbeat)\ndone: refund timeout reproduced on staging\n"
                      "in flight: failing test written, fix not started\nnext: fix the timeout, then run npm test\n")
        say("Session 2 dies mid-task", "It had saved a note after its last step. Then the laptop slept.")

        say("Session 3 starts", "It is told session 2 never finished, and where its last note is:")
        print(show(run(env, "check")))
        print("\nNothing was lost but the step that was running.")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:  # e.g. `python demo.py | head`: the reader left early, which is fine
        sys.stderr.close()
        os._exit(0)
