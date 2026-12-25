#!/usr/bin/env python3
"""tests/litscan/text_first.py -- [PAIR] AFTER A HIT THE TEXT IS TESTED FIRST
(docs/spec/tuning.md §2.61; memfn/src/window_test.c, wf_test_to).

    text_first.py PCREC      (run by tests/memfn/run_handoff_reach.sh)

One row per shape of a window search's candidate test, as emitted and under
`--memfn=no-text-first`: the ORDER of its tests, written by hand. A run compare
reads as its literal, any other test as its offsets, `C` being the candidate.
The order is a speed and never an answer, so no answer check can see it."""
import re
import subprocess
import sys

OFF = "--memfn=no-text-first"
ROWS = [  # (pattern, encoding, the order as emitted, the order switched)
    (r"(?:(?<=b)|(?<=x))cd", "utf8", ['"cd"', "-1"], ["-1", '"cd"']),   # the byte in front (pairwhy's cell B)
    (r"[ab]/user", "byte", ['"user"', "0"], ["0", '"user"']),           # a class in front
    (r".{3}cat", "byte", ['"at"', "0", "1", "2"], ["0", "1", "2", '"at"']),  # several, in ascending order
    (r"x.{3}abcde", "byte", ['"abcd"', '"bcde"', "1", "2", "3"], ["1", "2", "3", '"abcd"', '"bcde"']),  # two word loads
    (r"abc[0-9]de", "byte", ['"de"', "0", "2", "3"], ["0", "2", "3", '"de"']),  # `b` is searched for: `a`, `c` are no run
]


def order(pcrec, pat, enc, opts):
    r = subprocess.run([pcrec, "-p", "rx", "--features", "all", "-e", enc] + opts + ["-o", "-", "--pattern", pat],
                       capture_output=True, timeout=60)
    if r.returncode:
        return "refused: " + r.stderr.decode("latin1")[:200]
    t = [l for l in r.stdout.decode("latin1").splitlines() if "scan_position = ({" in l and '"' in l]
    if len(t) != 1:
        return "%d searches with a run compare" % len(t)
    m = re.search(r"\)\) break; if \((.*?)\) \{ rx_mf\d+_f = 1;", t[0])
    if not m:
        return "no candidate test"
    out = []
    for c in m[1].split(" && "):
        lit = re.search(r'("[^"]*")', c)
        off = re.search(r"_c(?: ([+-]) (\d+))?\]", c)
        v = lit[1] if lit else str(int((off[1] or "+") + (off[2] or "0"))) if off else "?"
        if not out or out[-1] != v:     # a set's second comparison
            out.append(v)
    return out


def main():
    failed = 0
    for pat, enc, on, off in ROWS:
        for opts, want in (([], on), ([OFF], off)):
            got = order(sys.argv[1], pat, enc, opts)
            failed += got != want
            print("%s: text first: %s (%s, %s): %s%s" % ("PASS" if got == want else "FAIL", pat, enc, opts[0] if opts else "as emitted",
                                                          got, "" if got == want else ", expected %s" % want))
    print("text first: %d patterns both ways, %d failed" % (len(ROWS), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
