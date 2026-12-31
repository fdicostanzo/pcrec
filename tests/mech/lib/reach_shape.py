#!/usr/bin/env python3
"""reach_shape.py -- the ONE definition of a reach probe that cannot fail.

The runner matches each SAB_REACH_EXPECT line as a SUBSTRING of the probe's
output, so `then echo X; else echo NO-X; fi` with the expect X passes on both
branches and never says its witness expired.

(A digits-only expect line is matched as a WHOLE line, lib/reach_fake.sh, so
the rule passes it over.)

THE RULE: refused when the text of an echo or printf in the probe, not itself
one of the expect lines, contains an expect line. The text is read by pattern,
not by a shell parser, and errs towards refusing: an echo that is piped or
inside `$(..)` counts too (one written to a file does not), and the way out is
to word it differently. Not seen: a text put together at run time (a variable, a printf
format and its arguments, two echoes on one line).

  --row REACH EXPECT   one row; rc 1 and the message on stdout (the runner)
  --all DIR            every DIR/S*.sh; rc 1 if any is refused (make test)
"""
import glob
import re
import subprocess
import sys

PIECE = r"""(?:"(?:\\.|[^"\\])*"|'[^']*'|\\.|[^\s;|&()<>"'\\])"""
WORD = re.compile(PIECE + "+", re.S)
SAYS = re.compile(r"(?:^|[;&|({!\n`]|\b(?:then|else|do|command|builtin)\b)\s*(echo|printf)((?:[ \t]+"
                  + PIECE + "+)*)", re.S)


def printed(script):
    """The texts the script's echo and printf commands are given."""
    # a lookahead, so that an echo inside another one's text is found too
    script = script.replace("\\\n", " ")
    for m in re.finditer("(?=%s)" % SAYS.pattern, script, re.S):
        rest = script[m.end(2):]
        errors_only = m.group(2).endswith((" 2", "\t2")) and rest.startswith(">")      # 2>file
        if re.match(r"\s*>>?\s*[^&\s]", rest) and not errors_only:
            continue                    # into a file: not the probe's output
        words = [re.sub(r"""\\(.)|["']""", lambda q: q.group(1) and q.group(0) or "", w)
                 for w in WORD.findall(m.group(2))]
        while words and re.fullmatch("-[neE]+", words[0]):
            words.pop(0)
        for text in [" ".join(words)] if m.group(1) == "echo" else words:
            yield from (line.strip() for line in text.split("\\n"))


def refusal(reach, expect):
    """None, or the message for a probe that cannot fail."""
    want = [e for e in expect.split("\n") if e.strip()]
    for line in printed(reach):
        for e in want:
            if e in line and line not in want and not e.strip().isdigit():
                return (f"SAB_REACH prints '{line}', which holds the SAB_REACH_EXPECT line '{e}' "
                        "(matched as a substring), so the probe can pass when the witness is missed: "
                        "change the other line so it does not contain the expect (e.g. 'miss: ...')")
    return None


# no subshell per row: 2,600 forks cost 20 s
DUMP = r'''for f; do SAB_REACH= SAB_REACH_EXPECT=; . "$f" >/dev/null 2>&1
printf '%s\0%s\0%s\0' "${f##*/}" "$SAB_REACH" "$SAB_REACH_EXPECT"; done'''


def check_all(d):
    files = sorted(glob.glob(glob.escape(d) + "/S*.sh"))
    out = subprocess.run(["bash", "-c", DUMP, "x", *files], capture_output=True,
                         check=True).stdout.decode("utf-8", "replace").split("\0")[:-1]
    rows = [r for r in zip(out[0::3], out[1::3], out[2::3]) if r[1]]
    bad = [(n, m) for n, reach, expect in rows if (m := refusal(reach, expect))]
    for name, msg in bad:
        print(f"REFUSED {name}: {msg}")
    # the files that name a probe, counted without the shell: a row whose
    # source stops half way would be unprobed and unseen
    named = sum(bool(re.search(rb"^\s*SAB_REACH=.", open(f, "rb").read(), re.M)) for f in files)
    print(f"reach-shape: {len(rows)} with a probe, {len(bad)} refused")
    if not files or named != len(rows):
        print(f"reach-shape: FAIL: {named} definitions name a probe, {len(rows)} loaded one")
        return 1
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--row":
        m = refusal(sys.argv[2], sys.argv[3])
        if m:
            print(m)
        sys.exit(1 if m else 0)
    if len(sys.argv) == 3 and sys.argv[1] == "--all":
        sys.exit(check_all(sys.argv[2]))
    sys.exit("usage: reach_shape.py --row REACH EXPECT | --all DIR")
