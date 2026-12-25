#!/usr/bin/env python3
"""tests/litscan/gate_growth.py -- [K192] A RE-ASKED GATE READS THE SUBJECT ONCE,
and the reverse pass stops where the forward scan started (tuning.md 2.62).

    gate_growth.py PCREC [ROOT]                  the declared cells (memfn-reach)
    gate_growth.py PCREC [ROOT] --fuzz N SEED    opt-in: N generated patterns

Where the pre-check is a required run plus a necessary byte the run does not
hold, the engine loop's re-entry asks both again at each restart; without a
memory of the byte's last hit that is O(run hits x n) in ONE search. The
instrument is COUNTED WORK, never a clock: tests/compound/loads_drv.c counts
every subject byte the artifact loads or hands to memchr/memcmp, over
`prefix . unit*k . suffix`. The bounds share no source with the emitter:

  linear   T(2n) and T(4n) stay under 2 and 4 times T(n), plus 10%. A
           quadratic reads about x4 and x16.
  stop     a text whose last gate byte is near its start costs at most
           STOP_PER_BYTE loads a byte: the gate, asked again once the scan
           has passed its last hit, ends the search there. A kept hit never
           asked again scans the text to its end, with no answer moved.

  back     one match at the end of a long text: the bytes read BACKWARDS are at
           most the match and a few more, the same at n and 4n; with the
           pass's floor denied (--harness=no-rev-floor) they are the text, or
           the cell is not looking. No answer moves with that floor, so only
           a count sees it.

A `linear` or `stop` cell must also REACH the mechanism: its artifact holds a kept gate
(`size_t gate_<byte>_position`) or, for a control, holds none. CELL_FLOOR is a
literal, so a cell deleted from the table is a red.

--fuzz draws patterns `run middle byte` (literal, caseless, set and
lookaround runs; both encodings; the kit's presence denies), keeps those with
a kept gate, and holds each to `linear` and, by a driver linked against
libpcre2, to its answers: match or no match and the whole match's span, over
random subjects of the exact size, at every start offset (a find-all's own
starts among them). Captures are not compared. The driver and the artifact are
built with AddressSanitizer and UBSan, so a read outside the subject is a
failure. A pattern pcrec refuses is counted, not failed."""
import os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import pcrec_tmproot  # noqa: F401  (roots tempfile under the pcrec temp root)

CFLAGS = ["-O0", "-fno-pie", "-no-pie", "-fsanitize=kernel-address", "--param",
          "asan-instrumentation-with-call-threshold=0", "--param", "asan-stack=0",
          "--param", "asan-globals=0", "-fno-builtin-memchr", "-fno-builtin-memrchr",
          "-fno-builtin-memcmp", "-fno-builtin-memmem", "-w", "-fcf-protection=none"]
CC = os.environ.get("CC", "gcc")
N = 4096
CELL_FLOOR = 24
BACK_SLACK = 8        # the context byte below the floor, a lookbehind's bytes, the pre-check's own compare
STOP_PER_BYTE = 1.5

# (kind, kept gates, pattern, encoding, extra flags, unit, suffix or for `stop` the prefix; `back` reads no gate count)
P9 = ["--memfn=no-fd-pres-pick"]
CELLS = [
    ("linear", 1, r"(?<=ab)ab[a-z]*q", "byte", [], b"abab ", b"q"),
    ("linear", 1, r"(?i:select)\d+x", "byte", [], b"sElEcT1 ", b"x"),
    ("linear", 1, r"(?i:select)\d+x", "utf8", [], b"sElEcT1 ", b"x"),
    ("linear", 1, r"(?i:cat)[a-z]*7", "byte", [], b"cat ", b"7"),
    ("linear", 1, r"z[ac]?(?=cde)", "byte", [], b"cde", b"zcde"),
    ("linear", 1, r"(?:ab|cd|aqr|cst){8}z", "byte", [], b"cdcdcdcdcdcdcdcd ", b"z"),
    ("linear", 1, r"(a|bc)[a-z]{8}.q", "byte", [], b"bcabcdefgh- ", b"q"),
    # K < 0: the run inside the lookbehind, on a machine primed for it
    ("linear", 1, r"(?<=te)\d*(?:z.|.z)", "byte", [], b"tex ", b"te1z."),
    # no run at all (the landmark is a byte), and an artifact with three gates:
    # both reached only under the deny
    ("linear", 1, r"a.{0,3}q", "byte", P9, b"q ", b"aq"),
    ("linear", 3, r"x.{0,3}ab.{0,3}q[0-9]*7", "byte", P9, b"ab q ", b"xabq7"),
    ("linear", 0, r"ab[a-z]*q", "byte", [], b"ab ", b"q"),
    ("linear", 0, r"(ab)c?userpass", "byte", ["--engine=vm"], b"userpass ", b"ab"),
    # [K101] the two-stream caseless run asked again by every find-all call
    ("linear", 0, r"(?i)cat[0-9]*", "byte", [], b"the cat sat ", b""),
    ("stop", 1, r"(?<=ab)ab[a-z]*q", "byte", [], b"abab ", b"q "),
    ("stop", 1, r"(?i:select)\d+x", "byte", [], b"sElEcT1 ", b"x "),
    ("stop", 1, r"(?i:cat)[a-z]*7", "byte", [], b"cat ", b"7 "),
    # three gates; the byte that runs out (x) is not the first one asked
    ("stop", 3, r"x.{0,3}ab.{0,3}q[0-9]*7", "byte", P9, b"ab q 7 ", b"x "),
    ("back", 0, r"(?i)error: (.*)", "byte", ["--no-captures"], b"d ab c. ", b"error: disk"),
    ("back", 0, r"\bkey=[a-z]+[^#]*d\b", "byte", ["--no-captures"], b"d ab c. ", b"key=ad"),
    ("back", 0, r"\bkey=[a-z]+[^#]*d\b", "utf8", ["--no-captures"], b"d ab c. ", b"key=ad"),
    ("back", 0, r"(?<=key=)[a-z]+[^#]*d\b", "byte", [], b"d ab c. ", b"key=ad"),   # K < 0
    ("back", 0, r"[a-z]{0,3}foo[^#]*;", "byte", [], b"d ab c. ", b"abfoo;"),        # K > 0, re-entered
    # the character walk has its own two loop breaks: a one-byte and a longer character read back
    ("back", 0, r"(*UCP)\bfoo[^#]*;", "utf8", [], b"d ab c. ", b"foo;"),
    ("back", 0, r"(*UCP)\bfoo[^#]*;", "utf8", [], "é aé. ".encode(), b"foo;"),
]


def build(pcrec, root, d, pat, enc, flags):
    """Compiles `pat` into `d`/rx.c and the load counter; the C text, or None."""
    r = subprocess.run([pcrec, "-p", "rx", "--features", "all", "-e", enc, *flags,
                        "-o", d + "/rx.c", "--pattern", pat], capture_output=True)
    if r.returncode:
        if b"internal error" in r.stderr:
            raise RuntimeError(r.stderr.decode("latin1")[:300])
        return None
    return open(d + "/rx.c", encoding="latin1").read()


def counter(root, d):
    subprocess.run([CC, *CFLAGS, "-I" + d, "-c", d + "/rx.c", "-o", d + "/rx.o"], check=True)
    subprocess.run([CC, "-O1", "-w", "-no-pie", "-fno-builtin", "-I" + d,
                    root + "/tests/compound/loads_drv.c", d + "/rx.o", "-o", d + "/loads"],
                   check=True)


def loads(d, prefix, unit, n, suffix):
    """(subject length, loads) of the find-all over prefix . unit*k . suffix."""
    out = subprocess.run([d + "/loads", prefix.hex(), unit.hex(), str(n // len(unit)), suffix.hex()],
                         capture_output=True, text=True, timeout=120, check=True).stdout.split()
    return int(out[0]), int(out[3])


def back(d, unit, suffix, n):
    """(matches, bytes read backwards) of the find-all over unit*k . suffix."""
    out = subprocess.run([d + "/loads", "", unit.hex(), str(n // len(unit)), suffix.hex()],
                         capture_output=True, text=True, timeout=120, check=True).stdout.split()
    return int(out[2]), int(out[4])


def back_cell(pcrec, root, d, pat, enc, flags, unit, suffix):
    """The floor's cell: (ok, why) from the compiler and from its harness twin with the floor denied."""
    harness = os.environ.get("PCREC_HARNESS") or os.path.join(os.path.dirname(pcrec), "pcrec-harness")
    got = []
    for b, x in ((pcrec, []), (harness, ["--harness=no-rev-floor"])):
        if build(b, root, d, pat, enc, flags + x) is None:
            return False, "does not compile " + " ".join(x)
        counter(root, d)
        got += [back(d, unit, suffix, N), back(d, unit, suffix, 4 * N)]
    m, b = zip(*got)
    cap = len(suffix) + BACK_SLACK
    return (m == (1, 1, 1, 1) and b[0] <= cap and b[1] <= cap and b[2] > N * 0.5 and b[3] > 4 * N * 0.5,
            "%d / %d bytes read back at n, 4n (at most %d); without the floor %d / %d; matches %s" % (*b[:2], cap, *b[2:], m))


def linear(d, unit, suffix):
    t = [loads(d, b"", unit, N * m, suffix)[1] for m in (1, 2, 4)]
    return t[1] <= 2.2 * t[0] and t[2] <= 4.4 * t[0], "loads %d / %d / %d at n, 2n, 4n" % tuple(t)


def cell(a):
    pcrec, root, (kind, ngate, pat, enc, flags, unit, edge) = a
    name = "%s %s (%s%s)" % (kind, pat, enc, " " + " ".join(flags) if flags else "")
    with tempfile.TemporaryDirectory(prefix="gategrow.") as d:
        try:
            if kind == "back":
                ok, why = back_cell(pcrec, root, d, pat, enc, flags, unit, edge)
                return ok, "%s: %s" % (name, why)
            c = build(pcrec, root, d, pat, enc, flags)
            if c is None:
                return False, name + ": does not compile"
            got = len(set(re.findall(r"size_t gate_(\d+)_position", c)))
            counter(root, d)
            if kind == "linear":
                ok, why = linear(d, unit, edge)
            else:
                n, t = loads(d, edge, unit, 4 * N, b"")
                ok, why = t <= STOP_PER_BYTE * n, "%d loads over %d bytes" % (t, n)
            if got != ngate:
                ok, why = False, "%s; %d kept gate(s), expected %d" % (why, got, ngate)
            return ok, "%s: %s" % (name, why)
        except (RuntimeError, subprocess.SubprocessError) as e:
            return False, "%s: %s" % (name, e)


# ---- --fuzz ---------------------------------------------------------------

ANSWERS = r"""
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.h"
static const char *const piece[] = { PIECES };
#define NP (sizeof piece / sizeof piece[0])
int main(int argc, char **argv)
{
    int err; PCRE2_SIZE off; unsigned long long cells = 0, hits = 0;
    pcre2_code *re = pcre2_compile((PCRE2_SPTR)PATTERN, PCRE2_ZERO_TERMINATED, OPTS, &err, &off, NULL);
    if (!re || argc < 2) return 3;
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, NULL);
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
    srand((unsigned)atoi(argv[1]));
    for (int it = 0; it < 1500; it++) {
        char buf[256]; size_t n = 0;
        for (int k = rand() % 14; k > 0; k--) {
            const char *p = piece[(size_t)rand() % NP];
            memcpy(buf + n, p, strlen(p)); n += strlen(p);
        }
        unsigned char *s = malloc(n);   /* exact size (glibc: non-NULL at 0): ASan sees any overread */
        memcpy(s, buf, n);
        for (size_t at = 0; at <= n; at++) {
            if ((OPTS & PCRE2_UTF) && at < n && (s[at] & 0xC0) == 0x80) continue;
            ptrdiff_t sp[RX_NCAPS][2];
            int want = pcre2_match(re, s, n, at, 0, md, NULL) > 0, got = rx_search(s, n, at, sp);
            cells++; hits += (unsigned)want;
            int same = want == (got > 0) &&
                       (!want || ((size_t)sp[0][0] == ov[0] && (size_t)sp[0][1] == ov[1]));
            if (!same) {
                printf("DIFF at %zu of \"%.*s\": pcre2 %d pcrec %d\n", at, (int)n, (char *)s, want, got);
                return 1;
            }
        }
        free(s);
    }
    pcre2_match_data_free(md); pcre2_code_free(re);   /* LeakSanitizer is on too */
    printf("%llu %llu\n", cells, hits);
    return 0;
}
"""


def draw(rng):
    """One (pattern, encoding, flags, unit, gate byte, subject pieces)."""
    run = "".join(rng.choice("abc") for _ in range(rng.randint(2, 4)))
    form = rng.choice(["%s", "(?i:%s)", "(?<=%s)", "[ab]%s", "%s[a-c]", "(%s)", "(?<=b)%s", "x?%s", "(?:%s)+"]) % run
    mid = rng.choice(["[a-c]*", r"\d*", "[a-z]*?", ".{0,3}", "[ab]{1,4}", "(?:c|ab)*", "", ".*", "[^c]*"])
    g = rng.choice("qz7~")
    tail = rng.choice([g, g + "?" + g, "(%s)" % g, g + r"\b", "%s|%s%s" % (g, "c", g), "(?=%s)." % g,
                       g + "w"])
    if "|" in tail:
        tail = "(?:%s)" % tail
    pat = form + mid + tail if rng.random() < .8 else tail + mid + form
    enc = rng.choice(["byte", "byte", "utf8"])
    flags = rng.choice([[], [], [], P9, ["--memfn=no-pres-set-lead"], ["--memfn=no-lone-byte"], ["--memfn=no-pair-price"], ["--memfn=no-text-first"]])
    pieces = [run, run, run.upper(), run + g, g, g + "w", " ", "x", "c", "1", run[:-1], run[1:]]
    if enc == "utf8":
        pieces.append("\u00e9")
    return pat, enc, flags, run.encode() + b" ", (g + "w").encode(), pieces


def fuzz_one(a):
    pcrec, root, i, (pat, enc, flags, unit, suffix, pieces) = a
    with tempfile.TemporaryDirectory(prefix="gatefuzz.") as d:
        name = "%s (%s %s)" % (pat, enc, " ".join(flags))
        try:
            c = build(pcrec, root, d, pat, enc, flags)
            if c is None:
                return "refused"
            if not re.search(r"size_t gate_\d+_position", c):
                return None
            q = lambda s: '"%s"' % "".join("\\%03o" % b for b in s.encode())
            opts = "(PCRE2_UTF | PCRE2_MATCH_INVALID_UTF)" if enc == "utf8" else "0"
            open(d + "/a.c", "w").write(ANSWERS.replace("PIECES", ", ".join(map(q, pieces)))
                                        .replace("PATTERN", q(pat)).replace("OPTS", opts))
            subprocess.run([CC, "-O1", "-w", "-fsanitize=address,undefined",
                            "-fno-sanitize-recover=undefined", "-I" + d, d + "/a.c", d + "/rx.c", "-o", d + "/a",
                            "-lpcre2-8"], check=True)
            r = subprocess.run([d + "/a", str(i)], capture_output=True, timeout=120)
            if r.returncode:
                return False, "%s: %s" % (name, (r.stdout + r.stderr).decode("latin1")[:600]), 0
            counter(root, d)
            for u in (unit, unit[:-1] + b"\n"):
                ok, why = linear(d, u, suffix)
                if not ok:
                    return False, "%s: %s" % (name, why), 0
            return True, name, int(r.stdout.split()[1])
        except (RuntimeError, subprocess.SubprocessError) as e:
            return False, "%s: %s" % (name, e), 0


def fuzz(pcrec, root, n, seed, jobs):
    rng = random.Random(seed)
    todo = [(pcrec, root, i, draw(rng)) for i in range(n)]
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(fuzz_one, todo))
    refused = res.count("refused")
    got = [r for r in res if r and r != "refused"]
    bad = [r for r in got if not r[0]]
    for r in bad:
        print("FAIL: fuzz " + r[1])
    print("gate fuzz: %d patterns drawn, %d refused, %d with a kept gate, %d failed, %d matching cells"
          % (n, refused, len(got), len(bad), sum(r[2] for r in got)))
    return 1 if bad or not got else 0


def main():
    av = sys.argv[1:]
    jobs = min(6, os.cpu_count() or 1)
    extra = []
    if "--fuzz" in av:
        i = av.index("--fuzz")
        extra, av = av[i + 1:i + 3], av[:i]
    pcrec = av[0]
    root = os.path.abspath(av[1] if len(av) > 1 else os.path.join(HERE, "..", ".."))
    if extra:
        return fuzz(pcrec, root, int(extra[0]), int(extra[1]), jobs)
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(cell, [(pcrec, root, c) for c in CELLS]))
    bad = [m for ok, m in res if not ok]
    for ok, m in res:
        print(("PASS: gate growth " if ok else "FAIL: gate growth ") + m)
    if len(res) < CELL_FLOOR:
        bad.append("floor")
        print("FAIL: gate growth: %d cells, below the floor of %d" % (len(res), CELL_FLOOR))
    print("gate growth: %d cells, %d failed" % (len(res), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
