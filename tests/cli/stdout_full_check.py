#!/usr/bin/env python3
"""tests/cli/stdout_full_check.py -- output that could not be written is never exit 0 (K253).

  stdout_full_check.py PCREC

Every option `--help` lists is run in each of a few contexts (alone, beside a
pattern, a template, a file). A run that exits 0 and prints is a PRINTING FORM;
the same command is then run with stdout on /dev/full and must exit nonzero and
say so. The options are read from the help text, so a new one is here the day it
is documented; one that prints in no context is red, so that a new value shape
is added to VALUES and not passed over. Linux (/dev/full); elsewhere it says SKIP.
"""
import os, re, subprocess, sys, tempfile
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp

VALUES = {  # an option's value, by the word --help gives for it, or by the option itself
    "'X'": "a+b", "'T'": "<$1>", "FILE": "s.rxt", "F": "t.txt", "PREFIX": "pp", "ENCODING": "utf8", "OPTS": "no-lone-byte", "LIST": "all",
    "DIR": ".", "NAME": "pcre2", "SYNTAX": r"\d", "PATTERN": "a(b)", "N:ATTRS": "1:consume", "LANGS": "c",
    "LANG:HEADER": "c:<stdint.h>", "FRAGMENT:LINE": "f.rxt:1", "WANT": "claim", "E": "vm", "R": "none", "V": "shared",
    "CLASS:V[,CLASS:V...]": "find:shared", "refuse|degrade": "degrade", "N": "100000000",
    "--target": "t", "--backtrack-frames": "100", "--tune": "1", "--pattern-esc": None, "-o": "-",
}
CONTEXTS = [[], ["--pattern", "a+b", "-o", "-"], ["--pattern", "a+b"], ["--pattern", "(a|b)\\1", "--engine=vm", "--features", "all"],
            ["--pattern", "a(?C1)b", "--features", "all", "-o", "-"], ["--pattern", '"a+b"', "-o", "-"],
            ["-o", "-", "s.rxt"], ["-o", "-"], ["e.rxt", "-o", "-"], [r"\d"], ["--list-syntax"],
            ["--allow-code=c", "--pattern", "ab", "-o", "-"]]
MIN_FORMS = 143    # half of 287 printing runs, 2026-12-24
MIN_OPTIONS = 30   # half of 60
FULL = "/dev/full"


def options(help_text):
    """(option, its value's word or None, how the two are joined) of every option the help lists."""
    out = []
    for line in help_text.splitlines():
        m = re.match(r"  (-\S.*)$", line)
        if not m:
            continue
        for part in re.split(r", (?=-)", re.split(r"\s{2,}", m.group(1))[0]):
            o = re.match(r"(--?[a-zA-Z][\w-]*)(?:\[=[^\]]*\])?(?:(=| )('.'|[A-Z][A-Z:|]*(?:\[\S*)?|V|refuse\|degrade)(?= |$))?", part)
            out.append((o.group(1), o.group(3), o.group(2)))
    return out


def main():
    pcrec = os.path.abspath(sys.argv[1])
    if not os.path.exists(FULL):
        print("SKIP: no /dev/full here: nothing stands in for a full disk")
        return 0
    bad, forms, silent = [], 0, []
    with tempfile.TemporaryDirectory() as d:
        frag = "pattern ab\nname one\n"
        for name, text in (("s.rxt", "target t = one\n\n" + frag), ("f.rxt", frag), ("t.txt", "<$1>"),
                           ("e.rxt", 'include "f.rxt"\n\npattern z\n')):
            with open(os.path.join(d, name), "w") as f:
                f.write(text)

        def run(argv, out):
            return subprocess.run([pcrec, *argv], cwd=d, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.PIPE)

        opts = options(run(["--help"], subprocess.PIPE).stdout.decode())
        for opt, word, join in opts:
            value = VALUES.get(opt, VALUES.get(word, word))
            head = [opt] if value is None else [opt + "=" + value] if join == "=" else [opt, value]
            printed = 0
            for ctx in CONTEXTS:
                argv = head + ctx
                cp = run(argv, subprocess.PIPE)
                if cp.returncode != 0 or not cp.stdout:
                    continue
                printed += 1
                with open(FULL, "wb") as full:
                    cp = run(argv, full)
                if cp.returncode == 0 or b"write error on stdout" not in cp.stderr:
                    bad.append("%s > %s: exit %d, %r" % (" ".join(argv), FULL, cp.returncode, cp.stderr[-120:]))
            forms += printed
            if not printed:
                silent.append(" ".join(head))
    for b in bad:
        print("FAIL: " + b)
    for s in silent:
        print("FAIL: `%s` printed in no context: give it a value (VALUES) or a context it prints in" % s)
    if forms < MIN_FORMS:
        print("FAIL: population: %d printing runs, under the floor %d" % (forms, MIN_FORMS))
    if len(opts) < MIN_OPTIONS:
        print("FAIL: population: %d options read from --help, under the floor %d" % (len(opts), MIN_OPTIONS))
    if bad or silent or forms < MIN_FORMS or len(opts) < MIN_OPTIONS:
        return 1
    print("PASS: %d options of --help, %d printing runs: each is refused on a full disk" % (len(opts), forms))
    return 0


if __name__ == "__main__":
    sys.exit(main())
