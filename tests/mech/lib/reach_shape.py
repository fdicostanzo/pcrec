#!/usr/bin/env python3
"""reach_shape.py -- the ONE definition of a reach probe that cannot fail.

The runner matches each SAB_REACH_EXPECT line as a SUBSTRING of the probe's
output, so `then echo X; else echo NO-X; fi` with the expect X passes on both
branches and never says its witness expired.

THE RULE: refused when a line the probe's text PRINTS with echo or printf,
and that is not itself one of the expect lines, contains an expect line.
"Prints" means: a literal line of an echo (its arguments joined) or of a
printf (the format and each argument, split at the two characters \\n), any
quoting. Not read: an echo/printf that is piped, redirected to a file, or
inside `$(..)` or backticks (none of that reaches the probe's output as
written), and a script handed to `bash -c`.

  --row REACH EXPECT   one row; rc 1 and the message on stdout (the runner)
  --all DIR            every DIR/S*.sh; rc 1 if any is refused (make test)
"""
import subprocess
import sys

# words after which the next word is again a command
LEADERS = {"then", "else", "elif", "do", "if", "while", "until", "!", "{", "time"}


def closing(s, i):
    """Index just past the ')' that closes a '$(' whose body starts at i."""
    depth = 1
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c in "'\"":
            i = quoted(s, i)[1]
            continue
        depth += {"(": 1, ")": -1}.get(c, 0)
        i += 1
        if not depth:
            break
    return i


def quoted(s, i):
    """(value, index past it) of the quoted string that opens at i."""
    q, out = s[i], []
    i += 1
    while i < len(s) and s[i] != q:
        if q == '"' and s[i] == "\\" and i + 1 < len(s) and s[i + 1] in '"\\$`':
            out.append(s[i + 1])
            i += 2
        elif q == '"' and s.startswith("$(", i):
            j = closing(s, i + 2)     # opaque: its own quotes do not end ours
            out.append(s[i:j])
            i = j
        else:
            out.append(s[i])
            i += 1
    return "".join(out), i + 1


def tokens(s):
    """(is_operator, text) over the script's top level."""
    i, word = 0, None
    while i < len(s):
        c = s[i]
        if c in " \t\n;&|()<>":
            if c in "<>" and word is not None and word.isdigit():
                word = None if word != "2" else None
                fd = "2" if s[i - 1] == "2" else ""
            else:
                fd = ""
            if word is not None:
                yield False, word
                word = None
            if c in " \t":
                i += 1
                continue
            j = i + 1
            if c in "<>":
                while j < len(s) and s[j] in "<>&|":
                    j += 1
            elif c in ";&|" and s[j:j + 1] == c:
                j += 1
            yield True, fd + s[i:j]
            i = j
            continue
        if word is None:
            if c == "#":
                while i < len(s) and s[i] != "\n":
                    i += 1
                continue
            word = ""
        if c in "'\"":
            v, i = quoted(s, i)
            word += v
        elif c == "\\":
            word += s[i + 1:i + 2]
            i += 2
        elif s.startswith("$(", i):
            j = closing(s, i + 2)
            word += s[i:j]
            i = j
        elif c == "`":
            j = s.find("`", i + 1)
            j = len(s) if j < 0 else j + 1
            word += s[i:j]
            i = j
        else:
            word += c
            i += 1
    if word is not None:
        yield False, word


def printed(script):
    """The literal lines the script's own echo/printf commands print."""
    toks = list(tokens(script))
    i, start = 0, True
    while i < len(toks):
        op, t = toks[i]
        if op:
            start = not t.lstrip("2").startswith(("<", ">"))
            i += 1
            continue
        if not (start and t in ("echo", "printf")):
            start = start and (t in LEADERS or "=" in t.split("/")[0])
            i += 1
            continue
        args, hidden = [], False
        i += 1
        while i < len(toks):
            o, a = toks[i]
            if not o:
                args.append(a)
            elif a.lstrip("2").startswith((">", "<")):
                # `>&2` and `2>..` leave the line in the probe's output
                if a.startswith(">") and a != ">&":
                    hidden = True
                if a == ">&" and toks[i + 1:i + 2] != [(False, "2")]:
                    hidden = True
                i += 1          # the redirection's target is no argument
            else:
                hidden = hidden or a == "|"
                break
            i += 1
        start = False
        if hidden:
            continue
        if t == "echo":
            while args and args[0] in ("-n", "-e", "-E"):
                args.pop(0)
            args = [" ".join(args)]
        for a in args:
            yield from a.split("\\n")


def refusal(reach, expect):
    """None, or the message for a probe that cannot fail."""
    want = [e for e in expect.split("\n") if e.strip()]
    for line in printed(reach):
        if line in want:
            continue
        for e in want:
            if e in line:
                return (f"SAB_REACH prints '{line}', which holds the SAB_REACH_EXPECT line '{e}' "
                        "(matched as a substring), so the probe passes whether or not the witness "
                        "reaches: change the other line so it does not contain the expect "
                        "(e.g. 'miss: ...'), or make the expect the whole line that is wanted")
    return None


# no subshell per row: 2,600 forks cost 20 s
DUMP = r'''for f; do SAB_REACH= SAB_REACH_EXPECT=; . "$f" >/dev/null 2>&1
printf '%s\0%s\0%s\0' "${f##*/}" "$SAB_REACH" "$SAB_REACH_EXPECT"; done'''


def check_all(d):
    import glob
    files = sorted(glob.glob(glob.escape(d) + "/S*.sh"))
    out = subprocess.run(["bash", "-c", DUMP, "x", *files], capture_output=True,
                         check=True).stdout.decode("utf-8", "replace").split("\0")[:-1]
    rows = list(zip(out[0::3], out[1::3], out[2::3]))
    probed = bad = 0
    for name, reach, expect in rows:
        if not reach:
            continue
        probed += 1
        msg = refusal(reach, expect)
        if msg:
            bad += 1
            print(f"REFUSED {name}: {msg}")
    lost = len(files) - len(rows)
    print(f"reach-shape: {len(rows)} rows, {probed} with a probe, {bad} refused")
    if lost or not files:
        print(f"reach-shape: FAIL: {lost} of {len(files)} definitions did not load")
    return 1 if bad or lost or not files else 0


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--row":
        m = refusal(sys.argv[2], sys.argv[3])
        if m:
            print(m)
        sys.exit(1 if m else 0)
    if len(sys.argv) == 3 and sys.argv[1] == "--all":
        sys.exit(check_all(sys.argv[2]))
    sys.exit("usage: reach_shape.py --row REACH EXPECT | --all DIR")
