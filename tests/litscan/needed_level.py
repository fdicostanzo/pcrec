#!/usr/bin/env python3
"""tests/litscan/needed_level.py -- [K249] A SEARCH KEEPS THE TEST "IS THE
NEEDED BYTE STILL AHEAD?" UNLESS THE SEARCH IT RUNS PROVES IT
(docs/spec/tuning.md §2.29).

    needed_level.py PCREC      (run by tests/memfn/run_handoff_reach.sh)

LEVEL: one `rx_search` over prefix . unit*k . suffix at n, 2n and 4n, a text
with no match, held to two counts a byte of text. BLOCKS: the BASIC BLOCKS of
the emitted C it enters (gcc -fsanitize-coverage=trace-pc: a count, no clock
and no `perf`). SCANNED: the bytes its `memchr` calls read, by the driver's own
`memchr`, which stands in for libc's. A search that runs the pre-check first
answers in a few blocks at every length. The landmark walk asks it once the
landmarks that failed have paid for it, so it may read the text about once. A
text with ONE landmark is the control: the walk has nothing left to do there,
and a test would read the text a second time. Where the walk goes over to its
forward scan the test may read the text once more than that scan does, and
never twice more. The level is held, never only
the growth: a walk without the test is linear too.

TEXT: REQ_WHY and REQ_HANDOFF by hand. The `dominated` rows are the control in
the other direction: what the search looks for IS the needed byte."""
import concurrent.futures as cf, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib"))
import pcrec_tmproot  # noqa: F401,E402  (roots tempfile under the pcrec temp root)

CC = os.environ.get("CC", "gcc")
N = 4096
FEW = 0.02      # blocks a byte: the pre-check answers, the text is not walked
ONCE = 4.0      # the walk's one verify over the text (2 measured; 12 without the test)
PART = 1.0      # the walk up to a 32nd of the text read (0.2 to 0.4 measured; 6 and more without the test)
ALL = 9.0       # every landmark walked: the needed byte is there (6 measured)
# (pattern, encoding, prefix, unit, suffix, cap in blocks a byte, cap in bytes scanned a byte
#  [, bytes `x` ahead of the search's start, for each byte of the text it searches])
LEVEL = [
    # the landmark walk looks for its own byte alone: one verify reads the text and pays for the test
    (r"(?<=x)q[^;]*;", "byte", b"x", b"q", b"", ONCE, 1.1),
    # landmarks that fail in the verify, and in the walk back
    (r"[a-z]+@x", "utf8", b"a", b"a@", b"", PART, 1.2),
    (r"[a-z]+@x", "byte", b"", b"@", b"", PART, 1.2),
    # the first verify reads past the second landmark: the test ahead of the forward scan
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "utf8", b"", b"a@", b"", PART, 1.2),
    # ONE landmark: its own search reads the text, and nothing else does (the needed byte last,
    # or a test asked too early would end the call)
    (r"[a-z]+@x", "byte", b"a@ ", b"a", b"x", FEW, 1.1),
    (r"[a-z]+@xyz", "byte", b"a@ ", b"z", b"", FEW, 1.1),
    # the needed byte once, at the end: one test a call, never one a landmark
    (r"(?<=x)q[^;]*;", "byte", b"", b"q ", b";", ALL, 2.1),
    # two landmarks, then the forward scan, which is a `memchr` that meets nothing: the test ahead
    # of it doubles the call, and no more
    (r"e[a-z]*@[a-z@]*;", "byte", b"e@e@", b"-", b";", FEW, 2.1),
    # the same after a landmark that paid for the test: it is not asked again
    (r"e[a-z]*@[a-z@]*;", "byte", b"b" * 1000 + b"@ e@e@", b"-", b";", ONCE, 2.3),
    # a search that starts late: the 32nd is of the text it searches, not of the subject
    (r"[a-z]+@x", "byte", b"", b"a@", b"", PART, 1.2, 63),
    # the character walk looks for no byte
    (r"(*UCP)\bx", "utf8", b"", b"a", b"", FEW, 1.1),
    # and starts at the word its test found (D232): what lies before the word is not walked
    (r"(*UCP)\bfoo\b", "utf8", b"", b"a", b"xfoo", FEW, 1.1),
    (r"(*UCP)\b\w{2}foo", "utf8", b"", b"a", b"foo", FEW, 1.1),
]
# (pattern, encoding, DFA_SCAN, REQ_WHY, REQ_HANDOFF)
TEXT = [
    (r"(?<=x)q[^;]*;", "byte", "landmark-walk", "emitted", "none"),
    (r"[a-z]+@x", "byte", "landmark-walk", "emitted", "none"),
    # the landmark's byte is no reason to leave another needed byte untested
    (r"(?<=a)a*b", "byte", "landmark-walk", "dominated", "none"),
    (r"[0-9]+-[0-9]+", "byte", "landmark-walk", "dominated", "none"),
    # a landmark of two bytes proves neither of them
    (r"(?<=x|;)\w{2}[@;][^;]*;(?<=;)", "byte", "landmark-walk", "emitted", "none"),
    # a run is needed and no single byte: the walk tests no run
    (r"(?i)sel(?:ab)*ect", "byte", "landmark-walk", "untestable", "none"),
    (r"(*UCP)\bx", "utf8", "char-step", "emitted", "0"),
    (r"(*UCP)\bfoo\b", "utf8", "char-step", "emitted", "0"),
    # two characters of at most 4 bytes, and the run begins at the last byte of the second
    (r"(*UCP)\b\w{2}foo", "utf8", "char-step", "emitted", "7"),
    # the needed byte at no fixed distance: tested, no start handed over
    (r"(*UCP)\b\w+@", "utf8", "char-step", "emitted", "none"),
    (r"(*UCP)x\b\w+@", "utf8", "char-step", "emitted", "none"),   # matches nothing
    # a call that begins after an `a` does not run the scan, and still counts on it
    (r"(?>(?<!a)z)", "byte", "unanchored", "dominated", "none"),
    (r"x\d*", "byte", "unanchored", "dominated", "none"),
    # nor does the first attempt, which runs ahead of the newline search
    (r"(?m)^a[^\n]*\n", "byte", "attempt", "dominated", "none"),
    (r"[a-z]+@x$", "byte", "rev-end", "dominated", "none"),
    (r"a[bc]d", "byte", "cover", "dominated", "none"),
]
LEVEL_FLOOR, TEXT_FLOOR = 13, 16
DRV = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.h"
static unsigned long blocks, scanned;
__attribute__((no_sanitize_coverage)) void __sanitizer_cov_trace_pc(void) { blocks++; }
#undef memchr     /* a macro over the function in newer C libraries */
__attribute__((no_sanitize_coverage)) void *memchr(const void *s, int c, size_t n)
{
    const unsigned char *p = s;
    size_t i = 0;
    while (i < n && p[i] != (unsigned char)c) i++;
    scanned += i < n ? i + 1 : n;
    return i < n ? (void *)(p + i) : 0;
}
int main(int ac, char **av)
{
    /* prefix, unit, repeats, suffix, bytes ahead of the search's start for each byte of the rest */
    size_t np = strlen(av[1]), nu = strlen(av[2]), k = strtoul(av[3], 0, 10), ns = strlen(av[4]);
    size_t n = np + nu * k + ns, at = n * strtoul(av[5], 0, 10);
    unsigned char *all = malloc(at + n + 1), *s = all + at;
    ptrdiff_t c[RX_NCAPS + 1][2];
    (void)ac;
    memset(all, 'x', at);
    memcpy(s, av[1], np);
    for (size_t i = 0; i < k; i++) memcpy(s + np + i * nu, av[2], nu);
    memcpy(s + n - ns, av[4], ns);
    blocks = scanned = 0;
    int rc = (int)rx_search(all, at + n, at, c);
    unsigned long b = blocks;
    printf("%d %zu %lu %lu\n", rc, n, b, scanned);
    return 0;
}
"""


def emit(pcrec, d, pat, enc):
    r = subprocess.run((pcrec if isinstance(pcrec, list) else [pcrec]) + ["-p", "rx", "--features", "all", "-e", enc, "-o", d + "/rx.c",
                        "--pattern", pat], capture_output=True)
    if r.returncode:
        raise RuntimeError("does not compile: " + r.stderr.decode("latin1")[:200])
    return open(d + "/rx.c", encoding="latin1").read()


def counts(pcrec, pat, enc, prefix, unit, suffix, late=0):
    """(return code, bytes of text, blocks entered, bytes scanned) of one search, at n, 2n and 4n"""
    with tempfile.TemporaryDirectory(prefix="needlevel.") as d:
        emit(pcrec, d, pat, enc)
        open(d + "/drv.c", "w").write(DRV)
        subprocess.run([CC, "-O1", "-w", "-fsanitize-coverage=trace-pc", "-I" + d, "-c",
                        d + "/rx.c", "-o", d + "/rx.o"], check=True)
        subprocess.run([CC, "-O1", "-w", "-I" + d, d + "/drv.c", d + "/rx.o", "-o", d + "/x"],
                       check=True)
        return [tuple(map(int, subprocess.run(
            [d + "/x", prefix, unit, str(N * m // len(unit)), suffix, str(late)],
            capture_output=True, timeout=120, check=True).stdout.split())) for m in (1, 2, 4)]


def level(a):
    pcrec, (pat, enc, prefix, unit, suffix, cap, scap, *late) = a
    late = late[0] if late else 0
    name = "level %s (%s, %r)" % (pat, enc, "%s (%s)*%s" % (
        prefix.decode() if len(prefix) < 40 else "%d bytes" % len(prefix), unit.decode(), suffix.decode()))
    name += " from %d times its length" % late if late else ""
    try:
        got = counts(pcrec, pat, enc, prefix, unit, suffix, late)
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as e:
        return False, "%s: %s" % (name, e)
    # a count of 0 is a build without the instrumentation, never a fast search
    # and one of 0 bytes scanned is a `memchr` the driver's did not stand in for
    ok = all(rc == 0 and 0 < b <= cap * n and 0 < c <= scap * n for rc, n, b, c in got)
    return ok, "%s: blocks %s, cap %.2f a byte; scanned %s, cap %.1f a byte" % (
        name, [g[2] for g in got], cap, [g[3] for g in got], scap)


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
    print("the needed byte is tested where the search does not prove it: %d levels, %d stamps, %d bad"
          % (len(lv), len(tx), bad))
    return bad != 0


if __name__ == "__main__":
    sys.exit(main())
