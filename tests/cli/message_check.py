#!/usr/bin/env python3
"""tests/cli/message_check.py -- a message never hands a file's control bytes to the terminal (K254).

  message_check.py PCREC PCREC_ANALYZE

A library, a bundle or a path that holds a carriage return and an escape
sequence can overwrite the location a refusal began with. Each case makes one
program print one message that quotes such text and compares the quoted bytes
with a spelling written here by hand; UTF-8 text must come through unchanged.
Then the output as a whole must hold no control byte but the line ends.
"""
import os, subprocess, sys, tempfile
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp

HOSTILE = b"\rpcrec: ok\x1b[K\x07\x7f"
SAID = rb"\rpcrec: ok\x1b[K\x07\x7f"
# text, and the bytes a message shows for it
TEXTS = [
    (HOSTILE, SAID),
    ("naïve 模式 \U0001f600".encode(), "naïve 模式 \U0001f600".encode()),
    (b"\xc2\x9b31m\xc2\xa0", rb"\xc2\x9b31m" + b"\xc2\xa0"),      # U+009B is a control, U+00A0 is not
    (b"\xff\xc3(\xed\xa0\x80\xe0\x80\x80\xf4\x90\x80\x80", rb"\xff\xc3(\xed\xa0\x80\xe0\x80\x80\xf4\x90\x80\x80"),
    (b"cut\xe6\xa8", rb"cut\xe6\xa8"),
    (b"a\\b\ttab", rb"a\b\ttab"),
]
TEXTS += [(b"<%c>" % c, b"<" + {9: b"\\t", 13: b"\\r"}.get(c, b"\\x%02x" % c) + b">")
          for c in [*range(1, 32), 127] if c != 10]
MIN_ROWS = 40


def main():
    pcrec, analyze = (os.path.abspath(p) for p in sys.argv[1:3])
    bad, rows = [], 0
    with tempfile.TemporaryDirectory() as tmp:
        d = os.fsencode(tmp)

        def put(name, text):
            path = os.path.join(d, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(text)
            return path

        def says(what, argv, want, out=False):   # out: the message is the one line of stdout
            nonlocal rows
            rows += 1
            cp = subprocess.run(argv, cwd=d, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE if out else subprocess.DEVNULL, stderr=subprocess.PIPE)
            text = cp.stdout if out else cp.stderr
            raw = [c for c in text if (c < 32 and c != 10) or c == 127]
            if want not in text or raw or b"\xc2\x9b" in text or not text.endswith(b"\n"):
                bad.append("%s: want %r in the message, and no control byte: exit %d, %r"
                           % (what, want, cp.returncode, text[:300]))

        entry = b'lib "l.rxt"\n\npattern a\n'
        for text, said in TEXTS:
            put(b"e.rxt", entry)
            put(b"l.rxt", b'lib "' + text + b'"\n')
            says("a library's lib line", [pcrec, "-o", "-", "e.rxt"], b"'lib \"" + said + b"\"' names no readable file")
        put(b"l.rxt", b"pattern b\nname " + HOSTILE + b"\n")
        says("a library's parse error", [pcrec, "-o", "-", "e.rxt"], SAID)
        put(b"p.rxt", b"pattern b\nname " + HOSTILE + b"\n")
        says("--list-source", [pcrec, "--list-source", "p.rxt"], SAID)
        put(HOSTILE + b"/x.rxt", b"nonsense\n")
        says("the path of an operand", [pcrec, "-o", "-", HOSTILE + b"/x.rxt"], SAID + b"/x.rxt:1:")
        put(b"g.rxt", b"pattern a\n")
        says("an output path", [pcrec, "-o", b"no" + HOSTILE + b"/x.c", "--pattern", "a"], b"no" + SAID + b"/x.")
        says("--target, and the files it names", [pcrec, "-o", "-", "--target", b"t" + HOSTILE, "g.rxt"], b"named 't" + SAID + b"'")
        long = b"x" * 5000
        says("a long message", [pcrec, "--include-block", long + HOSTILE, "g.rxt"], long + SAID)
        says("a message past the printer's limit", [pcrec, "--include-block", long * 2, "g.rxt"], long + b"x" * 3000)
        says("... says that it is cut", [pcrec, "--include-block", long * 2, "g.rxt"], b"x ...\n")
        says("a line break in a value", [pcrec, "--include-block", b"a\npcrec: ok", "g.rxt"], rb"a\npcrec: ok")
        put(b"b.rxt", HOSTILE + b"\n")
        put(b"t.txt", b"abc\n")
        says("pcrec-analyze --check", [analyze, "--check", "b.rxt", "t.txt"], SAID)
        says("pcrec-analyze, an extra operand", [analyze, "a", HOSTILE], SAID)
        put(HOSTILE + b"/u.txt", b"abc\n")
        ok = subprocess.run([analyze, "--name", "n", "--retrieved", "2026-01-01", HOSTILE + b"/u.txt"], cwd=d, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        head, _, rows_text = ok.stdout.partition(b"analysis n")
        put(b"ok.rxt", head + b"analysis n" + HOSTILE + rows_text)
        says("pcrec-analyze --check, a bundle that reproduces", [analyze, "--check", "ok.rxt", HOSTILE + b"/u.txt"],
             b"--check OK: 'n" + SAID + b"' reproduces its rows from " + SAID + b"/u.txt", out=True)
        # a note, which the library prints itself
        put(HOSTILE + b"/log.rxt", b"pattern a\n")
        says("a note", [pcrec, "-I", HOSTILE, "--analysis", "log", "-o", "-", "--pattern", "a"],
             b"pcrec: note: " + SAID + b"/log.rxt defines no analysis 'log'")
    for b in bad:
        print("FAIL: " + b)
    if rows < MIN_ROWS:
        print("FAIL: population: %d messages, under the floor %d" % (rows, MIN_ROWS))
    if bad or rows < MIN_ROWS:
        return 1
    print("PASS: %d messages quote a file's or a caller's bytes and hold no control byte" % rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
