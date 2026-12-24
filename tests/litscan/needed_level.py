#!/usr/bin/env python3
"""tests/litscan/needed_level.py -- [K249] A SEARCH KEEPS THE TEST "IS THE
NEEDED BYTE STILL AHEAD?" UNLESS WHAT IT RUNS ON EVERY CALL PROVES IT
(docs/spec/tuning.md §2.29).

    needed_level.py PCREC      (run by tests/memfn/run_handoff_reach.sh)

LEVEL: one `rx_search` over prefix . unit*k at n, 2n and 4n, a text without
the needed byte, counted in the BASIC BLOCKS of the emitted C it enters
(gcc -fsanitize-coverage=trace-pc: a count, no clock and no `perf`, and libc's
own `memchr` adds nothing). A search that runs the pre-check first answers in a
few blocks at every length. The landmark walk asks it after its first landmark
gave no match, so it may read the text once: its cap is blocks a byte. The
level is held, never only the growth: a walk without the test is linear too.

TEXT: REQ_WHY and REQ_HANDOFF by hand. The `dominated` rows are the control in
the other direction: what the search looks for IS the needed byte."""
import concurrent.futures as cf, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib"))
import pcrec_tmproot  # noqa: F401,E402  (roots tempfile under the pcrec temp root)

CC = os.environ.get("CC", "gcc")
N = 4096
FEW = 0.02      # blocks a byte: the pre-check answers, the text is not walked
ONCE = 4.0      # the walk's one verify over the text (2 measured; 12 without the test)
# (pattern, encoding, prefix, unit, search_from, cap in blocks a byte)
LEVEL = [
    # the landmark walk looks for its own byte alone
    (r"(?<=x)q[^;]*;", "byte", b"x", b"q", 0, ONCE),
    (r"[a-z]+@x", "utf8", b"a", b"a@", 0, FEW),
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "utf8", b"", b"a@", 0, FEW),
    # the start scan runs in one start state, and this call begins in another
    (r"(?>(?<!a)z)", "byte", b"", b"a", 1, FEW),
    (r"\bz\w*", "byte", b"", b"a", 1, FEW),
    (r"(?:\b|a)*a", "byte", b"", b"b", 1, FEW),
    (r"\bab(?:cab)*d", "byte", b"", b"a", 1, FEW),
    # the first attempt runs ahead of the scan
    (r"(?m)^a[^\n]*\n", "byte", b"", b"a", 0, FEW),
    # ... and only an attempt at position 0 can run on
    (r"(?m)^(?:a|\Ab[^\n]*)\n", "byte", b"", b"b", 0, FEW),
    # the character walk looks for no byte
    (r"(*UCP)\bx", "utf8", b"", b"a", 0, FEW),
]
# (pattern, encoding, DFA_SCAN, REQ_WHY, REQ_HANDOFF)
TEXT = [
    (r"(?<=x)q[^;]*;", "byte", "landmark-walk", "emitted", "none"),
    (r"[a-z]+@x", "byte", "landmark-walk", "emitted", "none"),
    (r"a(?:b|c)*d", "byte", "landmark-walk", "dominated", "none"),
    (r"(?<=a)a*b", "byte", "landmark-walk", "dominated", "none"),
    (r"(*UCP)\bx", "utf8", "char-step", "emitted", "none"),
    (r"(*UCP)\b\w+@", "utf8", "char-step", "emitted", "none"),
    (r"(*UCP)\bfoo\b", "utf8", "char-step", "emitted", "none"),
    (r"(*UCP)x\b\w+@", "utf8", "char-step", "emitted", "none"),   # matches nothing
    (r"(?>(?<!a)z)", "byte", "unanchored", "emitted", "0"),
    (r"x\d*", "byte", "unanchored", "dominated", "none"),
    (r"(?m)^a[^\n]*\n", "byte", "attempt", "emitted", "none"),
    (r"[a-z]+@x$", "byte", "rev-end", "dominated", "none"),
    (r"a[bc]d", "byte", "cover", "dominated", "none"),
]
LEVEL_FLOOR, TEXT_FLOOR = 10, 13
DRV = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.h"
static unsigned long blocks;
__attribute__((no_sanitize_coverage)) void __sanitizer_cov_trace_pc(void) { blocks++; }
int main(int ac, char **av)
{
    /* unit, repeats, from; the prefix is stdin's one line */
    static unsigned char p[64];
    size_t np = fread(p, 1, sizeof p, stdin), nu = strlen(av[1]), k = strtoul(av[2], 0, 10);
    unsigned char *s = malloc(np + nu * k + 1);
    ptrdiff_t c[RX_NCAPS + 1][2];
    (void)ac;
    memcpy(s, p, np);
    for (size_t i = 0; i < k; i++) memcpy(s + np + i * nu, av[1], nu);
    blocks = 0;
    int rc = (int)rx_search(s, np + nu * k, strtoul(av[3], 0, 10), c);
    unsigned long b = blocks;
    printf("%d %zu %lu\n", rc, np + nu * k, b);
    return 0;
}
"""


def emit(pcrec, d, pat, enc):
    r = subprocess.run([pcrec, "-p", "rx", "--features", "all", "-e", enc, "-o", d + "/rx.c",
                        "--pattern", pat], capture_output=True)
    if r.returncode:
        raise RuntimeError("does not compile: " + r.stderr.decode("latin1")[:200])
    return open(d + "/rx.c", encoding="latin1").read()


def level(a):
    pcrec, (pat, enc, prefix, unit, frm, cap) = a
    name = "level %s (%s, %r from %d)" % (pat, enc, (prefix + unit).decode() + "..", frm)
    with tempfile.TemporaryDirectory(prefix="needlevel.") as d:
        try:
            emit(pcrec, d, pat, enc)
            open(d + "/drv.c", "w").write(DRV)
            subprocess.run([CC, "-O1", "-w", "-fsanitize-coverage=trace-pc", "-I" + d, "-c",
                            d + "/rx.c", "-o", d + "/rx.o"], check=True)
            subprocess.run([CC, "-O1", "-w", "-I" + d, d + "/drv.c", d + "/rx.o", "-o", d + "/x"],
                           check=True)
            got = [tuple(map(int, subprocess.run(
                [d + "/x", unit.decode(), str(N * m // len(unit)), str(frm)], input=prefix,
                capture_output=True, timeout=120, check=True).stdout.split())) for m in (1, 2, 4)]
        except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as e:
            return False, "%s: %s" % (name, e)
    # a count of 0 is a build without the instrumentation, never a fast search
    ok = all(rc == 0 and 0 < b <= cap * n for rc, n, b in got)
    return ok, "%s: blocks %s, cap %.2f a byte" % (name, [b for _, _, b in got], cap)


def text(a):
    pcrec, (pat, enc, *want) = a
    name = "text %s (%s)" % (pat, enc)
    with tempfile.TemporaryDirectory(prefix="needlevel.") as d:
        try:
            c = emit(pcrec, d, pat, enc)
        except RuntimeError as e:
            return False, "%s: %s" % (name, e)
    got = [(re.search(r'^#define RX_%s "(.*)"$' % n, c, re.M) or [0, "<absent>"])[1]
           for n in ("DFA_SCAN", "REQ_WHY", "REQ_HANDOFF")]
    return got == want, "%s: %s, expected %s" % (name, got, want)


def main():
    pcrec = os.path.abspath(sys.argv[1])
    with cf.ThreadPoolExecutor(int(os.environ.get("PROCS") or os.cpu_count() or 1)) as ex:
        lv = list(ex.map(level, [(pcrec, c) for c in LEVEL]))
        tx = list(ex.map(text, [(pcrec, c) for c in TEXT]))
    for ok, line in lv + tx:
        print(("ok   " if ok else "FAIL ") + line)
    bad = sum(not ok for ok, _ in lv + tx)
    if len(lv) < LEVEL_FLOOR or len(tx) < TEXT_FLOOR:
        print("FAIL a row list lost a member: %d level, %d text" % (len(lv), len(tx)))
        bad += 1
    print("the needed byte is tested on every call that does not prove it: %d levels, %d stamps, %d bad"
          % (len(lv), len(tx), bad))
    return bad != 0


if __name__ == "__main__":
    sys.exit(main())
