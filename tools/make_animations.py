#!/usr/bin/env python3
"""Writes the README animations in docs/assets/ as plain animated SVG (CSS keyframes, no script, no fonts to fetch).

The output depends only on this file: no clock, no randomness, no host data, LF line ends. Run it again and every byte
is the same, which CI checks:

    python tools/make_animations.py           write the files
    python tools/make_animations.py --check   exit 1 if a committed file differs from what this script makes
"""
import os
import sys
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "assets")
W, H = 760, 260
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
BG, FG, DIM, GOOD, BAD, ACCENT = "#0d1117", "#e6edf3", "#8b949e", "#3fb950", "#f85149", "#d29922"


def frame(title, body, loop):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" xml:space="preserve" '
        'aria-labelledby="t">\n<title id="t">%s</title>\n<style>\n'
        "text{font-family:%s;font-size:15px;fill:%s;white-space:pre}\n.dim{fill:%s}.good{fill:%s}.bad{fill:%s}"
        ".acc{fill:%s}.big{font-size:20px;font-weight:700}\n"
        "@media (prefers-reduced-motion: reduce){*{animation:none!important;opacity:1!important}}\n%s</style>\n"
        '<rect width="%d" height="%d" rx="12" fill="%s"/>\n%s</svg>\n'
        % (W, H, W, H, escape(title), FONT, FG, DIM, GOOD, BAD, ACCENT, loop, W, H, BG, body))


def keyframes(name, start, end, total):
    """Visible from second `start` to second `end` of a `total`-second loop, with short fades."""
    a, b = 100.0 * start / total, 100.0 * end / total
    fade = 100.0 * 0.3 / total
    return ("@keyframes %s{0%%{opacity:0}%.2f%%{opacity:0}%.2f%%{opacity:1}%.2f%%{opacity:1}%.2f%%{opacity:0}"
            "100%%{opacity:0}}\n.%s{opacity:0;animation:%s %.1fs linear infinite}\n"
            % (name, a, min(a + fade, b), max(b - fade, a), b, name, name, total))


def text(x, y, s, cls=""):
    return '<text x="%d" y="%d"%s>%s</text>\n' % (x, y, ' class="%s"' % cls if cls else "", escape(s))


def story():
    """The problem and the fix in three beats."""
    total = 12.0
    css = keyframes("s1", 0, 4, total) + keyframes("s2", 4, 7, total) + keyframes("s3", 7, 12, total)
    css += ("@keyframes fill{0%{width:0}30%{width:520px}100%{width:520px}}\n"
            ".bar{animation:fill 12s linear infinite}\n")
    s1 = (text(40, 60, "Hour 3 of a long session", "big") +
          text(40, 100, "Your agent knows the bug, the branch, the half-done fix,") +
          text(40, 124, "and the three things you told it never to do.") +
          '<rect x="40" y="160" width="520" height="16" rx="8" fill="#21262d"/>\n'
          '<rect class="bar" x="40" y="160" width="0" height="16" rx="8" fill="%s"/>\n' % GOOD +
          text(580, 174, "context", "dim"))
    s2 = (text(40, 60, "Then the laptop sleeps.", "big bad") +
          text(40, 100, "The terminal dies. The context window is gone.") +
          text(40, 140, "New session: \"Hi! How can I help you today?\"", "dim") +
          text(40, 200, "Everything it knew: gone.", "bad"))
    s3 = (text(40, 60, "With agents-are-hard", "big good") +
          text(40, 100, "It saved as it went. The new session reads that first:") +
          text(56, 140, "RESUME POINTERS", "acc") +
          text(56, 164, "- SHOP: fix in review, tests green, step 7 of 9") +
          text(56, 188, "- rule: never touch the payments table") +
          text(40, 228, "\"Picking up at step 7.\"", "good"))
    body = ('<g class="s1">\n%s</g>\n<g class="s2">\n%s</g>\n<g class="s3">\n%s</g>\n' % (s1, s2, s3))
    return frame("A long agent session crashes; the next one resumes from the handoff", body, css)


def terminal():
    """What `wrap up` does, typed out line by line."""
    lines = [
        ("> wrap up", "acc"),
        ("  saved      project_shop_handoff_20260302.md", "good"),
        ("  listed     READ FIRST FOR SHOP (current)", "good"),
        ("  verified   6 sections, no loose ends", "good"),
        ("  next chat  paste the prompt below", ""),
        ("", ""),
        ("--- new chat, any folder, any agent ---", "dim"),
        ("  Resume shop. Read the handoff first.", ""),
        ("  RESUME POINTERS: SHOP -> read before working", "acc"),
    ]
    total, step = 12.0, 0.9
    css, body = "", ""
    for i, (line, cls) in enumerate(lines):
        if not line:
            continue
        name = "l%d" % i
        css += keyframes(name, 0.4 + step * i, total - 0.4, total)
        body += '<g class="%s">%s</g>\n' % (name, text(32, 40 + 24 * i, line, cls).rstrip("\n"))
    return frame("Saying wrap up saves, lists and checks a handoff; the next chat resumes from it", body, css)


def box(x, y, w, label, sub, color):
    return ('<rect x="%d" y="%d" width="%d" height="62" rx="10" fill="#161b22" stroke="%s" stroke-width="2"/>\n'
            % (x, y, w, color) + text(x + 14, y + 26, label, "") + text(x + 14, y + 48, sub, "dim"))


def arrow(x1, y1, x2, y2, color):
    return ('<path d="M%d %dL%d %d" stroke="%s" stroke-width="2.5" fill="none" marker-end="url(#h)"/>\n'
            % (x1, y1, x2, y2, color))


def flow():
    """The whole idea in one picture: work, notes, then either way out leads to the same handoff."""
    total = 10.0
    steps = [  # (name, start second) each piece appears in order and stays until the loop ends
        ("f0", 0.2), ("f1", 1.2), ("f2", 2.2), ("f3", 3.4), ("f4", 4.6), ("f5", 5.8)]
    css = "".join(keyframes(name, start, total - 0.3, total) for name, start in steps)
    body = ('<defs><marker id="h" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            'orient="auto"><path d="M0 0L10 5L0 10z" fill="%s"/></marker></defs>\n' % DIM)
    parts = {
        "f0": box(24, 98, 150, "You + agent", "working", FG),
        "f1": arrow(176, 129, 214, 129, DIM) + box(216, 98, 170, "Saves notes", "after every step", ACCENT),
        "f2": arrow(388, 120, 452, 62, DIM) + box(454, 30, 128, '"wrap up"', "clean stop", GOOD),
        "f3": arrow(388, 138, 452, 196, DIM) + box(454, 166, 128, "Crash", "laptop died", BAD),
        "f4": arrow(584, 62, 610, 112, DIM) + arrow(584, 196, 610, 146, DIM),
        "f5": box(612, 98, 136, "New chat", "reads handoff", GOOD),
    }
    for name, _start in steps:
        body += '<g class="%s">\n%s</g>\n' % (name, parts[name])
    return frame("Work saves notes as it goes; a clean wrap up or a crash both lead to a new chat that reads the handoff",
                 body, css)


def badge(label, value, color):
    """A flat README badge drawn here, so the README loads nothing from a badge service."""
    lw, vw = 7 * len(label) + 12, 7 * len(value) + 12
    w = lw + vw
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="20" role="img" aria-label="%s: %s">\n'
            '<title>%s: %s</title>\n<rect width="%d" height="20" rx="3" fill="#555"/>\n'
            '<rect x="%d" width="%d" height="20" rx="3" fill="%s"/>\n<rect x="%d" width="4" height="20" fill="%s"/>\n'
            '<g fill="#fff" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11">\n'
            '<text x="6" y="14">%s</text>\n<text x="%d" y="14">%s</text>\n</g>\n</svg>\n'
            % (w, escape(label), escape(value), escape(label), escape(value), w, lw, vw, color, lw, color,
               escape(label), lw + 6, escape(value)))


def social():
    """The 1280x640 picture GitHub shows when the repo link is shared (static: link previews do not animate)."""
    sw, sh = 1280, 640
    rows = [
        (96, 150, "big", FG, "agents are hard."),
        (96, 222, "mid", DIM, "Sessions crash. Chats fill up. The next one forgets everything."),
        (96, 330, "mono", DIM, "you    > wrap up"),
        (96, 372, "mono", GOOD, "agent  > handoff saved and checked: VERIFIED"),
        (96, 414, "mono", GOOD, "agent  > next session started with it; this chat archived"),
        (96, 470, "mono", BAD, "crash  > laptop slept mid-task"),
        (96, 512, "mono", GOOD, "next   > resuming from the last note. Nothing lost but one step."),
        (96, 556, "small", ACCENT, "Clean handoffs for any AI coding agent  \u00b7  github.com/butterpurse-dot/agents-are-hard"),
    ]
    size = {"big": "72px;font-weight:700", "mid": "28px", "mono": "26px", "small": "22px"}
    body = "".join('<text x="%d" y="%d" style="font-size:%s;fill:%s">%s</text>\n'
                   % (x, y, size[k], c, escape(t)) for x, y, k, c, t in rows)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" '
            'xml:space="preserve" aria-labelledby="t">\n<title id="t">agents-are-hard: clean handoffs for any AI '
            'coding agent</title>\n<style>text{font-family:%s;white-space:pre}</style>\n'
            '<rect width="%d" height="%d" fill="%s"/>\n<rect x="48" y="48" width="%d" height="%d" rx="18" '
            'fill="none" stroke="#30363d" stroke-width="2"/>\n%s</svg>\n'
            % (sw, sh, sw, sh, FONT, sw, sh, BG, sw - 96, sh - 96, body))


FILES = {
    "flow.svg": flow,
    "story.svg": story,
    "wrap-up.svg": terminal,
    "social-preview.svg": social,
    "badge-license.svg": lambda: badge("license", "MIT", "#2f81f7"),
    "badge-agents.svg": lambda: badge("works with", "any coding agent", "#3fb950"),
    "badge-python.svg": lambda: badge("python", "3.9+ stdlib only", "#d29922"),
}


def main(argv):
    check = argv[1:] == ["--check"]
    if argv[1:] and not check:
        sys.stderr.write(__doc__)
        return 2
    bad = 0
    for name, make in sorted(FILES.items()):
        data = make().encode("utf-8")
        path = os.path.join(OUT, name)
        if check:
            try:
                with open(path, "rb") as handle:
                    same = handle.read() == data
            except OSError:
                same = False
            if not same:
                print("DIFFERS %s (run: python tools/make_animations.py)" % os.path.relpath(path, ROOT))
                bad += 1
            else:
                print("OK %s" % os.path.relpath(path, ROOT))
        else:
            os.makedirs(OUT, exist_ok=True)
            with open(path, "wb") as handle:
                handle.write(data)
            print("wrote %s" % os.path.relpath(path, ROOT))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
