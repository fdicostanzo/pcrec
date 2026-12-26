#!/usr/bin/env python3
"""one_pass_caret_check.py HBIN -- a pattern with a start anchor on some branches, searched in one pass behind the
test-only lever `--harness=one-pass-caret` (docs/design/caret_scan_design.md, unit U-A3; run by run_fallback_table.sh, (g)).

HBIN is build/pcrec-harness.
SHAPES: which patterns take the one-pass search and which keep today's, and what a first run that did not fit became (the
  lever's FIRSTRUN lines). By hand, from the design's list. Every other pattern's artifact must be TODAY'S to the byte.
MESSAGES: each line the compiler says is said once, and is the shipped artifact's.
ANSWERS: one_pass_caret_cells.tsv, libpcre2's answers recorded by `--record`: a search from every start and a match-here at
  every position with captures, and the find-all list. Read under the lever; the default is asked too, so a cell only
  one of them misses is told apart from a cell recorded wrong.
WORK: the texts on which a lost test for a needed byte or run costs a walk (needed_level.py's measure and caps).
Re-record after editing CELLS:  one_pass_caret_check.py --record"""
import concurrent.futures as cf, ctypes, ctypes.util, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../lib"), os.path.join(HERE, "../litscan")]
import pcrec_tmproot  # noqa: F401,E402  (roots tempfile under the pcrec temp root)
import needed_level  # noqa: E402
TSV = os.path.join(HERE, "one_pass_caret_cells.tsv")
CC = os.environ.get("CC", "gcc")

# two hundred captures under a count: a small machine and a VM program that fits only at a smaller unroll factor
MANY = "(?:^|x)(?:%s){3,20}z" % "|".join("(%s%s)" % (a, b) for a in "abcdefghijklm" for b in "abcdefghijklmnop"[:16])[:200 * 5 - 1]

# (options, pattern, DFA_SCAN or "today" for today's artifact, the compile's own FIRSTRUN lines)
SHAPES = [
    ("", r"(?:^|b)[a-c]+\d", "landmark-walk", ""),
    ("", r"(?:a|^)+b", "landmark-walk", ""),
    ("", r"(?(DEFINE)(^d|e))(?1)f", "landmark-walk", ""),      # a called group's `^`
    ("", r"(*UCP)(?:^|a)\Bb", "cover", ""),
    # ends in a needed RUN of two bytes or more: the landmark walk would test one byte of it
    ("", r"(?:^|,)a.*zz", "unanchored", ""),
    # no split: its part F could not host the look-behind
    ("", r"(?<=key=)[a-z]+[^#]*d(?:$|^)", "unanchored", ""),
    ("", r"\w$|^x\s\b$|\s$", "compound", ""),                  # K261's pattern: a split, as today
    ("-e utf8", r"(?:^|\s)\p{L}+\d", "unanchored", "lost-match-here drop-anchored > held ships"),
    # one attempt today, one attempt still: the tree says so, or the machine does
    ("", r"(?<n>^a){0}(?&n)b", "today", ""),
    ("", r"^abc|(?!)x", "today", "ended one-attempt"),
    ("", r"^abc|\b\Bx", "today", "ended one-attempt"),
    ("", r"a{0,4}^", "today", "ended one-attempt"),
    # the rows before `ordinary`
    ("", r"(?m)^abc", "today", ""),
    ("", r"(?:^|\Ga)b", "today", ""),
    # a machine that does not fit: today's compile answers
    ("", r"(?:^|x)a{0,65535}b", "today", "ended sel1-collapse"),          # before the row is known
    ("", r"^[ab]{14}a[ab]*c\z|(?m)(?:^|x)b\z", "today", "ended sel1-collapse"),
    ("", r"(?:^|a)(?=[ab]{10}\d)\w+z", "today", "ended decline-product"),
    ("", r"^z|(?<=[bdfhjlnp])1|(?<=[cdghklop])2|(?<=[efghmnop])3|(?<=[i-p])4", "today", "ended sel1-drop"),
    ("-e utf8", r"(?:^|\s)(\p{L}{2,5})\d\p{L}+", "today", "ended prefilter-collapse"),
    ("-e utf8", r"(?:^|\s)(\p{L}+)\d\p{L}+", "today", "ended drop-prefilter"),
    ("-e utf8", r"(?:^|\s)\p{L}+\d\p{L}+", "today", "ended decline-dfa-size"),
    ("-e utf8 --size-cap=refuse", r"(?:^|\s)\p{L}+\d", "today", "ended refuse"),
    ("", MANY, "today", "ended prefilter-collapse"),
    ("", r"(?:^|x)[ab]*a[ab]{12}c", "today", "lost-match-here match-here-limit > held dropped"),
]
SAYS = [("-e byte", r"(?:^|x)[ab]*a[ab]{12}c", 3), ("-e utf8", r"(?:^|\s)\p{L}+\d", 3)]   # lines the compiler says

# (encoding, pattern, subjects)
CELLS = [
    ("byte", r"(?:^|b)[a-c]+\d", ["ab1", "xbc1 b", "a\nba2ab3", "1ab", "bb1bb1"]),
    ("byte", r"(?:^|,)a(b*)", ["ab,abb,a", ",a", "xa,", "a\na"]),
    ("byte", r"(^|,)(\w+)", ["ab,cd", ",,x", "\nab,c"]),
    ("byte", r"(?:a|^)+b", ["aab", "bab", "xb", "aaxab"]),
    ("byte", r"(?(DEFINE)(^d|e))(?1)f", ["dfef", "xdf", "ef"]),
    ("byte", r"(*UCP)(?:^|a)\Bb", ["ab", "b", "aab", "xab b"]),
    ("byte", r"(?:^|\W)x*", ["xx xx", "", " ", "a,xx"]),
    ("byte", r"(?:^|(?<=ab))c", ["cabc", "abcc", "xc"]),
    ("byte", r"(?<=key=)[a-z]+[^#]*d(?:$|^)", ["key=ad", "key=abd\n", "xkey=add"]),
    ("byte", r"(?m)(?:^|x)b\z|^c", ["a\nb", "xb", "c\nxb", "ab"]),
    # a set of every byte beside `^`: two rows of the context list, never one
    ("byte", r"(?:^|b)(?=[\x00-\xff])a", ["aba", "cab", "ab"]),
    ("byte", r"(^a)?+(b|c)", ["abc", "cab", "ac"]),
    ("byte", r"a?(?:^b|c)", ["bac", "abc", "ab"]),
    ("byte", r"(?:^|a)b\Kc", ["bcabc", "abc", "bbc"]),
    ("byte", r"(?:^|a)++b", ["b", "aab", "xaab"]),
    ("byte", r"(?=(^|b)a)(?1)\w", ["aba", "xba", "a", "abab"]),
    ("byte", r"b(?:^|c)|^$", ["bc", "", "bbc"]),
    ("byte", r"(?:^|\n)$", ["a\n", "\n\n", ""]),
    ("byte", r"\w$|^x\s\b$|\s$", ["x ", "ab", "a b "]),
    ("byte", r"(?:^|,)a.*zz", ["azz,azz", "ba,azz", "a,z"]),
    ("utf8", "(?:^|\u00e9)a+", ["a\u00e9aa", "\u00e9a", "xa\u00e9"]),
    ("utf8", r"(?:^|\s)\p{L}+\d", ["\u00e9a1 b2", "x\u00e91", "a \u00e91"]),
    ("utf8", "(?:^|[^a])\u00e9$", ["\u00e9", "\u20ac\u00e9", "a\u00e9\n"]),
]
FLOORS = (24, 23, 77)      # shapes, patterns with answers, texts

# needed_level.py's cells, under the lever: (pattern, encoding, prefix, unit, suffix, blocks a byte, bytes scanned a byte)
FEW = needed_level.FEW
WORK = [
    # `front`: a search that begins later, as a find-all's second does, over a text without the needed byte
    (r"(?:^|,)[^,;]*;", "byte", b"", b"aba", b"", FEW, 1.1, 1),
    # ... and the same in front of the landmark walk
    (r"(?:^|x)q[^;]*;", "byte", b"", b"xq", b"", FEW, 1.1),
    # `run`: the needed run's bytes are there and the run is not
    (r"(?:^|,)a.*zz", "byte", b"", b"a", b",az", FEW, 3.1),
    (r"(?:^|x)[^#]*##(?=;)", "utf8", b"", b"x#a#", b"", FEW, 1.1),
]
DRV = r"""
#include <stdio.h>
#include <string.h>
#include "rx.h"
static void caps(ptrdiff_t (*c)[2]) { for (int i = 0; i < RX_NCAPS; i++) if (c[i][0] < 0) printf("%s_", i ? "," : ""); else printf("%s%td-%td", i ? "," : "", c[i][0], c[i][1]); }
int main(int ac, char **av)
{
    unsigned char s[256]; size_t n = strlen(av[1]) / 2; ptrdiff_t c[RX_NCAPS][2]; (void)ac;
    for (size_t i = 0; i < n; i++) { unsigned x; sscanf(av[1] + 2 * i, "%2x", &x); s[i] = (unsigned char)x; }
    int u8 = av[2][0] == 'u';
    for (size_t p = 0; p <= n; p++) {
        if (u8 && p < n && (s[p] & 0xC0) == 0x80) continue;
        int r = rx_search(s, n, p, c); if (p) printf(" "); if (r == 1) caps(c); else if (r) printf("E%d", r); else printf("-"); }
    printf("\t");
    for (size_t p = 0; p <= n; p++) {
        if (u8 && p < n && (s[p] & 0xC0) == 0x80) continue;
        rx_ctx x; memset(&x, 0, sizeof x); x.subject = s; x.len = n; x.pos = p;
        ptrdiff_t r = rx_match_caps(&x, c); if (p) printf(" "); if (r != rx_match(&x)) printf("!"); if (r >= 0) caps(c); else if (r != -1) printf("E%td", r); else printf("-"); }
    printf("\t"); rx_iter it = RX_ITER_INIT(s, n); int k = 0;
    while (k < 50 && rx_next(&it, c)) printf("%s%td-%td", k++ ? " " : "", c[0][0], c[0][1]);
    if (!k) printf("-"); if (it.rc < 0) printf(" E%d", it.rc);
    printf("\n"); return 0;
}
"""


def record():
    """libpcre2's answers for CELLS, in the driver's own format."""
    L = ctypes.CDLL(ctypes.util.find_library("pcre2-8") or "libpcre2-8.so.0"); V = ctypes.c_void_p; Z = ctypes.c_size_t; U = ctypes.c_uint32
    L.pcre2_compile_8.restype = V; L.pcre2_compile_8.argtypes = [ctypes.c_char_p, Z, U, V, V, V]
    L.pcre2_match_data_create_from_pattern_8.restype = V; L.pcre2_match_data_create_from_pattern_8.argtypes = [V, V]
    L.pcre2_match_8.argtypes = [V, ctypes.c_char_p, Z, Z, U, V, V]; L.pcre2_get_ovector_count_8.argtypes = [V]
    L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(ctypes.c_ssize_t); L.pcre2_get_ovector_pointer_8.argtypes = [V]
    v = ctypes.create_string_buffer(64); L.pcre2_config_8.argtypes = [U, V]; L.pcre2_config_8(11, v)
    out = ["# written by one_pass_caret_check.py --record; every answer is libpcre2 %s's" % v.value.decode(),
           "# encoding, pattern, subject (hex), a search from every start, a match-here at every position, the find-all list"]
    for enc, p, subjects in CELLS:
        pb = p.encode(enc if enc == "utf8" else "latin1"); e = ctypes.c_int(); o = Z()
        co = L.pcre2_compile_8(pb, len(pb), 0x80000 if enc == "utf8" else 0, ctypes.byref(e), ctypes.byref(o), None)
        assert co, p
        m = L.pcre2_match_data_create_from_pattern_8(co, None); ov = L.pcre2_get_ovector_pointer_8(m); k = L.pcre2_get_ovector_count_8(m)
        for t in subjects:
            s = t.encode("utf8" if enc == "utf8" else "latin1")
            ask = lambda fr, fl: [(ov[2 * i], ov[2 * i + 1]) for i in range(k)] if fr <= len(s) and L.pcre2_match_8(co, s, len(s), fr, fl, m, None) >= 0 else None
            show = lambda x: "-" if x is None else ",".join("_" if a < 0 else "%d-%d" % (a, b) for a, b in x)
            at = [i for i in range(len(s) + 1) if enc != "utf8" or i == len(s) or s[i] & 0xC0 != 0x80]
            nxt = lambda i: next((j for j in at if j > i), len(s) + 1)
            al, x = [], ask(0, 0)
            while x and len(al) < 50:
                a, b = x[0]; al.append("%d-%d" % (a, b))
                x = ask(b, 0) if a != b else (ask(b, 0x80000008) or ask(nxt(b), 0)) if b < len(s) else None
            out.append("\t".join((enc, p, s.hex(), " ".join(show(ask(i, 0)) for i in at), " ".join(show(ask(i, 0x80000000)) for i in at), " ".join(al) or "-")))
    with open(TSV, "w", encoding="utf8") as f: f.write("\n".join(out) + "\n")
    print("recorded %d texts of %d patterns" % (len(out) - 2, len(CELLS)))


def emit(cc, opts, pat, d):
    """(exit code, artifact, the compiler's own lines, FIRSTRUN lines of the compile itself)"""
    f = d + "/rx.c"
    r = subprocess.run(cc + ["-p", "rx", "--features", "all", "-o", f] + opts.split() + ["--pattern", pat], capture_output=True, timeout=120)
    er = r.stderr.decode("utf8", "replace").split("\n")
    return (r.returncode, open(f, encoding="utf8", errors="replace").read() if r.returncode == 0 else "",
            [l for l in er if l.startswith("pcrec: ")], [" ".join(l.split("\t")[2:]) for l in er if l.startswith("FIRSTRUN\t-\t")])


def shape(a):
    hbin, (opts, pat, want, first) = a
    name = "shape %s %s" % (pat[:70], opts)
    with tempfile.TemporaryDirectory(prefix="onepass.") as d:
        os.mkdir(d + "/t"); on = emit([hbin, "--harness=one-pass-caret"], opts, pat, d); off = emit([hbin], opts, pat, d + "/t")
    got = " > ".join(on[3])
    if got != first: return False, "%s: the first run reads '%s', expected '%s'" % (name, got, first)
    if want == "today":
        same = on[:3] == off[:3]
        return same, name + (": today's compile" if same else ": not today's compile (exit code, artifact or messages)")
    scan = (re.search(r'^#define RX_DFA_SCAN "(.*)"$', on[1], re.M) or [0, "<absent>"])[1]
    return scan == want and on[1] != off[1], "%s: %s, expected %s" % (name, scan, want)


def says(a):
    hbin, (opts, pat, n) = a
    with tempfile.TemporaryDirectory(prefix="onepass.") as d: m = emit([hbin, "--harness=one-pass-caret"], opts, pat, d)[2]
    return len(m) == n and len(set(m)) == n, "messages %s %s: %d lines, %d different, expected %d" % (pat, opts, len(m), len(set(m)), n)


def answers(a):
    hbin, enc, pat, rows = a
    with tempfile.TemporaryDirectory(prefix="onepass.") as d:
        got = {}
        open(d + "/drv.c", "w").write(DRV)
        for arm, lever in (("lever", ["--harness=one-pass-caret"]), ("default", [])):
            w = d + "/" + arm; os.mkdir(w)
            if emit([hbin] + lever, "-e " + enc, pat, w)[0]: return False, "answers %s (%s): the %s refuses it" % (pat, enc, arm)
            subprocess.run([CC, "-O1", "-w", "-I" + w, d + "/drv.c", w + "/rx.c", "-o", w + "/x"], check=True)
            got[arm] = [subprocess.run([w + "/x", s, enc], capture_output=True, text=True, timeout=60).stdout.rstrip("\n") for s, _ in rows]
        moved = open(d + "/lever/rx.c").read() != open(d + "/default/rx.c").read()
    bad = ["%s on %s: [%s], libpcre2 [%s]" % (arm, s, g, w) for arm in got for (s, w), g in zip(rows, got[arm]) if g != w]
    if not moved: bad.append("the lever does not move it")
    return not bad, "answers %s (%s): %s" % (pat, enc, "; ".join(bad[:2]) or "%d texts" % len(rows))


def main():
    if sys.argv[1:] == ["--record"]: return record()
    hbin = os.path.abspath(sys.argv[1])
    cells = {}
    for l in open(TSV, encoding="utf8"):
        if l[0] != "#": e, p, s, w = l.rstrip("\n").split("\t", 3); cells.setdefault((e, p), []).append((s, w))
    nt = sum(map(len, cells.values()))
    with cf.ThreadPoolExecutor(int(os.environ.get("PROCS") or os.cpu_count() or 1)) as ex:
        r = [ex.submit(shape, (hbin, s)) for s in SHAPES] + [ex.submit(says, (hbin, s)) for s in SAYS]
        r += [ex.submit(answers, (hbin, e, p, rows)) for (e, p), rows in cells.items()]
        r += [ex.submit(needed_level.level, ([hbin, "--harness=one-pass-caret"], c)) for c in WORK]
        r = [x.result() for x in r]
    if (len(SHAPES), len(cells), nt) < FLOORS or [(e, p) for e, p, _ in CELLS] != list(cells):
        r.append((False, "a list lost a member, or the recorded answers are not CELLS' (--record): %d shapes, %d patterns, %d texts" % (len(SHAPES), len(cells), nt)))
    for ok, line in r: print(("PASS: " if ok else "FAIL: ") + "one-pass caret " + line)
    return any(not ok for ok, _ in r)


if __name__ == "__main__":
    sys.exit(main())
