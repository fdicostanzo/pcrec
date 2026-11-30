#!/usr/bin/env python3
"""growth.py -- lane predblow1: where the automaton's state count explodes.

MEASUREMENT, NOT PRODUCT. Families of patterns at sizes n, 2n, 4n...; for each:
the Thompson NFA size, the WHOLE-match DFA (the region judged whole: built by
subset construction, then minimal) and the SEARCH form (match-end detector, the
whole DFA of (?s:.)*(?:X)). DFAs are COMPLETE (a dead state counts when present)
over the prototype's alphabet (ASCII + four code points + OTHER), partitioned
into byte classes. Imports, read-only:
  docs/dev/lanes/predgraph1_evidence/pgraph.py   (parser, product, DFA)
  studies/dfacap_spike/tdfa.py                   (tagged DFA: registers, copies)
  studies/andspike/p2cb.py via pgraph.P2Pat      (libpcre2, the answer oracle)
and RUNS the main tree's build/pcrec (read-only, one pattern per run, under
scripts/watchdog) for pcrec's own machine sizes and caps.

Run: python3 -I -B growth.py [quick]   (last line RESULT: PASS|FAIL; exit !=0 iff FAIL)
GROWTH_SABOTAGE=<name> plants one defect; each must turn its own check red (the two
minimizer plants also move counts that later checks read, so those go red too):
  nomin    -- the "minimal" count is the built count        (check MIN-LANG)
  badmin   -- pgraph's minimizer stops after one round       (check MIN-INDEP)
  flipacc  -- one measured DFA state's accept bit is flipped (check LANG)
  linexp   -- a linear family is declared exponential        (check CLASS)
  theory   -- the hand-worked 2^(n+1)+1 is taken as 2^n+1     (check THEORY)
  keepsame -- a rewrite that changes answers is claimed same (check STEER)
  lazyskip -- the lazy simulation ignores loop-entry edges   (check LAZY)
"""
import itertools
import math
import os
import random
import re as pyre
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "predgraph1_evidence"))
sys.path.insert(0, os.path.join(ROOT, "studies", "dfacap_spike"))
import pgraph as P  # noqa: E402
import tdfa as TD  # noqa: E402

SAB = os.environ.get("GROWTH_SABOTAGE", "")
QUICK = "quick" in sys.argv[1:]
MAIN = "/home/pcrec/projects/pcrec"
PCREC = os.path.join(MAIN, "build", "pcrec")
WATCHDOG = os.path.join(ROOT, "scripts", "watchdog")
SCR = os.path.join(os.environ.get("PCREC_TMPDIR", "/var/tmp/pcrec-" + os.environ.get("USER", "pcrec")),
                   "scratch", "predblow1")
os.makedirs(SCR, exist_ok=True)
P.DET_CAP[0] = 300000

ENV = P.Env()
FILE = ENV.file("prog")
P.CUR_ENV[0] = ENV
FAILS = []


def out(*a):
    print(*a, flush=True)


def check(name, ok, detail=""):
    out("CHECK %-10s %s %s" % (name, "ok  " if ok else "FAIL", detail))
    if not ok:
        FAILS.append(name)


# ----------------------------------------------------------------------
# sabotage hooks on the imported prototype
# ----------------------------------------------------------------------
_real_min = P.DFA.minimize
if SAB == "badmin":
    def _one_round(self):
        n = len(self.T)
        part = [int(a) for a in self.acc]
        sig, new = {}, []
        for q in range(n):
            new.append(sig.setdefault((part[q], tuple(part[t] for t in self.T[q])), len(sig)))
        m = P.DFA(self.blocks)
        k = len(sig)
        m.T, m.acc = [None] * k, [False] * k
        for q in range(n):
            m.T[new[q]] = [new[t] for t in self.T[q]]
            m.acc[new[q]] = self.acc[q]
        m.q0 = new[self.q0]
        return m.finish()
    P.DFA.minimize = _one_round


MIN_DEGENERATE = []


def minimal(d):
    """pgraph's minimizer, plus a wrapper for ONE defect found by this lane: when every
    state has the same accept bit, Moore's loop stops on round one with labels {1} (or
    {0}) and indexes past a one-element table (IndexError). The minimal DFA there is
    one state; we build it here and count the occurrences."""
    if SAB == "nomin":
        return d
    if len(set(d.acc)) == 1 and SAB != "badmin":
        MIN_DEGENERATE.append(len(d.T))
        m = P.DFA(d.blocks)
        m.T, m.acc, m.q0 = [[0] * len(d.blocks)], [d.acc[0]], 0
        return m.finish()
    return d.minimize()


# ----------------------------------------------------------------------
# measuring one pattern / one expression
# ----------------------------------------------------------------------
def region(rx, flags=""):
    return P.parse_literal(rx, flags, FILE, ENV)


def nfa_size(r):
    n = P.compile_region(P.desugar(r, True))
    chars = sum(1 for es in n.E for e in es if e[0] == "c")
    return len(n.E), chars


def dfa_of(r):
    """(built DFA, minimal DFA) of a region judged whole; None on the cap."""
    try:
        d = P.region_dfa(r, world_all=True)
    except P.Blowup:
        return None, None
    return d, minimal(d)


def measure_rx(rx, flags="", search=True):
    t0 = time.time()
    r = region(rx, flags)
    ns, nc = nfa_size(r)
    d, m = dfa_of(r)
    row = dict(rx=rx, nfa=ns, chars=nc, wb=len(d.T) if d else None, wm=len(m.T) if m else None,
               dfa=d, mdfa=m)
    if search:
        rs = region("(?s:.)*(?:" + rx + ")", flags)
        d2, m2 = dfa_of(rs)
        row.update(sb=len(d2.T) if d2 else None, sm=len(m2.T) if m2 else None, sdfa=d2)
    row["sec"] = time.time() - t0
    return row


def measure_expr(e):
    t0 = time.time()
    v = P.resolve(P.parse_expr(e, FILE, ENV))
    comp = isinstance(v, P.CompVal)
    r = v.r if comp else v
    if isinstance(r, P.Auto):
        ns = len(r.nfa.E); nc = sum(1 for es in r.nfa.E for x in es if x[0] == "c")
    else:
        ns, nc = nfa_size(r)
    d, m = dfa_of(r)
    if comp and d is not None:
        d = d.complement(); m = minimal(d)
    return dict(rx=e, nfa=ns, chars=nc, wb=len(d.T) if d else None, wm=len(m.T) if m else None,
                dfa=d, mdfa=m, sec=time.time() - t0)


# ----------------------------------------------------------------------
# an INDEPENDENT minimal-state count (Brzozowski: determinize the reverse
# twice), sharing nothing with pgraph's Moore refinement
# ----------------------------------------------------------------------
def brz_count(d):
    n, k = len(d.T), len(d.blocks)
    reach = d.reach()

    def det_reverse(T, starts, finals, nstates):
        rev = [[[] for _ in range(k)] for _ in range(nstates)]
        for q in range(nstates):
            for c in range(k):
                rev[T[q][c]][c].append(q)
        s0 = frozenset(starts)
        ids, order, T2 = {s0: 0}, [s0], []
        i = 0
        while i < len(order):
            S = order[i]; row = []
            for c in range(k):
                Tn = frozenset(p for q in S for p in rev[q][c])
                if Tn not in ids:
                    ids[Tn] = len(order); order.append(Tn)
                row.append(ids[Tn])
            T2.append(row); i += 1
        fin = [i for i, S in enumerate(order) if any(q in finals for q in S)]
        return T2, fin, len(order)
    # trim to reachable states, then reverse-determinize twice
    T1, f1, n1 = det_reverse(d.T, [q for q in reach if d.acc[q]], {d.q0}, n)
    T2, f2, n2 = det_reverse(T1, f1, {0}, n1)
    # T2 is the minimal TRIM-reachable DFA; the empty set is its dead state iff present
    return n2


# ----------------------------------------------------------------------
# growth classification over doublings
# ----------------------------------------------------------------------
def degrees(ns, cs):
    out_ = []
    for (n1, c1), (n2, c2) in zip(zip(ns, cs), zip(ns[1:], cs[1:])):
        if c1 and c2 and n2 > n1:
            out_.append(math.log(c2 / c1) / math.log(n2 / n1))
    return out_


def classify(ns, cs):
    if any(c is None for c in cs):
        return "over-cap"
    if len(set(cs)) == 1:
        return "constant"
    ds = degrees(ns, cs)
    if ds[-1] < 0.2:
        return "constant"
    if len(ds) >= 2 and ds[-1] > 2.5 and ds[-1] > ds[-2] * 1.3:
        return "exponential"
    if ds[-1] < 1.4:
        return "linear"
    if ds[-1] < 2.4:
        return "quadratic"
    return "poly(%.1f)" % ds[-1]


def show_family(title, expect, ns, rows, key="sm"):
    out("")
    out("FAMILY %s   [expected: %s; graded on %s]" % (title, expect, key))
    out("  %-38s %6s %6s %7s %7s %7s %7s %6s" % ("pattern", "NFA", "chars", "whole", "w-min", "search", "s-min", "sec"))
    for r in rows:
        out("  %-38s %6s %6s %7s %7s %7s %7s %6.1f" % (r["rx"][:38], r["nfa"], r["chars"], r.get("wb"), r.get("wm"),
                                                    r.get("sb", "-"), r.get("sm", "-"), r["sec"]))
    cs = [r.get(key) for r in rows]
    ratios = ["%.2f" % (b / a) for a, b in zip(cs, cs[1:]) if a and b]
    got = classify(ns, cs)
    out("  sizes n=%s  %s=%s  ratio per step=%s  degrees=%s  -> %s" % (
        ns, key, cs, ratios, ["%.2f" % d for d in degrees(ns, cs)], got))
    return got


# ----------------------------------------------------------------------
# the families
# ----------------------------------------------------------------------
WORDS = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel", "india", "juliet",
         "kilo", "lima", "mike", "november", "oscar", "papa", "quebec", "romeo", "sierra", "tango",
         "uniform", "victor", "whiskey", "xray", "yankee", "zulu", "able", "baker", "dog", "easy",
         "fox", "george", "how", "item", "jig", "king", "love", "nan", "oboe", "peter", "queen",
         "roger", "sugar", "tare", "uncle", "william", "xerox", "yoke", "zebra", "ace", "bat", "cat",
         "dot", "elf", "fig", "gum", "hat", "ink", "jam", "key", "lid", "map", "nut", "owl"]

LIN = [4, 8, 16, 32] if QUICK else [4, 8, 16, 32, 64]
EXP = [3, 6, 12] if QUICK else [2, 4, 8, 14]
SMALLX = [2, 4, 8]

# (title, expected class, sizes, n -> pattern, graded key)
PLAIN = [
    ("class [a-z]{n} (anchored count)", "linear", LIN, lambda n: "[a-z]{%d}" % n, "wm"),
    ("alternation of n literals", "linear", [4, 8, 16, 32] if QUICK else [4, 8, 16, 32, 64],
     lambda n: "(?:" + "|".join(WORDS[:n]) + ")", "sm"),
    ("a{n}", "linear", LIN, lambda n: "a{%d}" % n, "wm"),
    ("a{0,n}", "linear", LIN, lambda n: "a{0,%d}" % n, "wm"),
    ("a{n,}", "linear", LIN, lambda n: "a{%d,}" % n, "wm"),
    ("a{1,n} search (bound after nothing)", "constant", LIN, lambda n: "a{1,%d}" % n, "sm"),
    ("nested (a{n}){n} (counts multiply)", "quadratic", [2, 4, 8, 16], lambda n: "(?:a{%d}){%d}" % (n, n), "wm"),
    ("nested (a{0,n}b){n}", "quadratic", [2, 4, 8, 16], lambda n: "(?:a{0,%d}b){%d}" % (n, n), "wm"),
    ("DISJOINT tail: a[^a]{n} search", "linear", LIN, lambda n: "a[^a]{%d}" % n, "sm"),
    ("DISJOINT tail: a[b-z]{n} search", "linear", LIN, lambda n: "a[b-z]{%d}" % n, "sm"),
    ("OVERLAP tail: a.{n} search (n-th from end)", "exponential", EXP, lambda n: "a.{%d}" % n, "sm"),
    ("OVERLAP tail: a[a-z]{n} search", "exponential", EXP, lambda n: "a[a-z]{%d}" % n, "sm"),
    ("OVERLAP tail: x\\w{n} search", "exponential", EXP, lambda n: "x\\w{%d}" % n, "sm"),
    ("textbook (a|b)*a(a|b){n} whole", "exponential", EXP, lambda n: "(?:a|b)*a(?:a|b){%d}" % n, "wm"),
    ("a.{0,n} search (window: a in last n+1)", "linear", LIN, lambda n: "a.{0,%d}" % n, "sm"),
    ("a.{n,} search (at least n after an a)", "linear", [2, 4, 8, 16], lambda n: "a.{%d,}" % n, "sm"),
    ("a.{n,} search, BUILT subset DFA (not minimal)", "exponential", [2, 4, 8, 16], lambda n: "a.{%d,}" % n, "sb"),
    ("a[^a]{0,n}a search (gap between a's)", "linear", LIN, lambda n: "a[^a]{0,%d}a" % n, "sm"),
    ("a.{0,n}b search (b within n of SOME a)", "linear", LIN, lambda n: "a.{0,%d}b" % n, "sm"),
    ("ab.{n} search (two-char head)", "exponential", EXP, lambda n: "ab.{%d}" % n, "sm"),
    ("anchored \\Aa.{n} search", "linear", LIN, lambda n: "\\Aa.{%d}" % n, "sm"),
    ("(?i) a.{n} search", "exponential", EXP, lambda n: "a.{%d}" % n, "sm"),
    ("\\b(?:n literals)\\b search", "linear", [4, 8, 16, 32], lambda n: "\\b(?:" + "|".join(WORDS[:n]) + ")\\b", "sm"),
    ("\\w+\\b repeated n times: (?:\\w+\\b\\W){n}", "linear", LIN[:4], lambda n: "(?:\\w+\\b\\W){%d}" % n, "wm"),
    ("\\ba.{n} search (\\b before overlap)", "exponential", EXP, lambda n: "\\ba.{%d}" % n, "sm"),
    ("(?m)^a.{n}$ search (line anchors)", "linear", LIN, lambda n: "(?m)^a.{%d}$" % n, "sm"),
]
FLAGS = {"(?i) a.{n} search": "i"}

PRED = [
    ("A & B, linear operands (mod counters a-count%n, b-count%(n+1))", "quadratic", [2, 4, 8, 16],
     lambda n: "/(?:b*ab*){%d}*|b*/ & /(?:a*ba*){%d}*|a*/" % (n, n + 1)),
    ("k-fold & of 'contains letter i' (k operands)", "exponential", [2, 4, 8],
     lambda k: " & ".join("/(?s:.)*%s(?s:.)*/" % "abcdefghijklmnop"[i] for i in range(k))),
    ("A & B, n-th-from-end & b-count%n (exp x linear)", "exponential", EXP[:3],
     lambda n: "/(?s:.)*a(?s:.){%d}/ & /[^b]*(?:(?:b[^b]*){%d})*/" % (n, n)),
    ("[ab]* & ~(ambiguous B = [ab]*a[ab]{n})", "exponential", EXP,
     lambda n: "/[ab]*/ & ~/[ab]*a[ab]{%d}/" % n),
    ("[ab]* & ~(unambiguous B = [ab]*ab{n})", "linear", LIN,
     lambda n: "/[ab]*/ & ~/[ab]*ab{%d}/" % n),
    ("~(A & ~B), filter-only nest (B ambiguous)", "exponential", EXP[:3],
     lambda n: "/[ab]*/ & ~(/[ab]*/ & ~/[ab]*a[ab]{%d}/)" % n),
    ("A & B where B is a{n} (count meets loop)", "linear", LIN, lambda n: "/[ab]*/ & /a{%d}/" % n),
    ("a hole with n values ${[\"w1\",...]}", "linear", [4, 8, 16, 32],
     lambda n: "/x${[" + ",".join('"%s"' % w for w in WORDS[:n]) + "]}y/"),
    ("lookahead checker: .*(?=a.{n}b).* whole", "exponential", EXP,
     lambda n: "/(?s:.)*(?=a(?s:.){%d}b)(?s:.)*/" % n),
    ("lookbehind checker: (?<=a.{n})b search", "exponential", EXP,
     lambda n: "/(?s:.)*(?<=a(?s:.){%d})b/" % n),
    ("k lookaheads (?=.*l_i) (k operands)", "exponential", [2, 4, 8],
     lambda k: "/" + "".join("(?=(?s:.)*%s)" % "abcdefghijklmnop"[i] for i in range(k)) + "(?s:.)*/"),
]

NUMS = [10, 100, 1000, 10000]


CONST = ["a+", "a*", "(?:ab)+", "[a-z]+", "a+b+c+", "(?:a|b)*", "\\w+@\\w+\\.com", "[^\\n]*x"]


def run_plain():
    out("")
    out("SHAPES WITH NO SIZE PARAMETER")
    for rx in CONST:
        r = measure_rx(rx)
        out("  %-18s NFA=%-4s whole min=%-4s search min=%-4s" % (rx, r["nfa"], r["wm"], r["sm"]))
    res = {}
    for title, expect, ns, gen, key in PLAIN:
        rows = [measure_rx(gen(n), FLAGS.get(title, "")) for n in ns]
        res[title] = (expect, ns, rows, show_family(title, expect, ns, rows, key), key)
    return res


def run_pred():
    res = {}
    for title, expect, ns, gen in PRED:
        rows = []
        for n in ns:
            try:
                rows.append(measure_expr(gen(n)))
            except P.FormError as e:
                rows.append(dict(rx=gen(n), nfa="-", chars="-", wb=None, wm=None, sec=0.0, err=str(e)))
        res[title] = (expect, ns, rows, show_family(title, expect, ns, rows, "wm"), "wm")
        for r in rows:
            if "err" in r:
                out("  (n=%s refused: %s)" % (r["rx"][:30], r["err"]))
    out("")
    out("FAMILY numeric hole ${<N} (a count from a hole; states vs the VALUE N)")
    out("  %-10s %8s %8s %8s" % ("N", "NFA", "w-built", "w-min"))
    for N in NUMS:
        r = measure_expr("<%d" % N)
        out("  %-10s %8s %8s %8s" % (N, r["nfa"], r["wb"], r["wm"]))
    return res


# ----------------------------------------------------------------------
# captures: tagged DFA (registers and copies), studies/dfacap_spike/tdfa.py
# ----------------------------------------------------------------------
CAPS = [
    ("(a|b)*(a)(a|b){n} search (overlap + capture)", [2, 4, 8], lambda n: "(a|b)*(a)(a|b){%d}" % n),
    ("(a{0,n})(a{0,n}) (two adjacent counted)", [2, 4, 8, 16], lambda n: "(a{0,%d})(a{0,%d})" % (n, n)),
    ("(\\w+)\\s(\\w+) repeated n: ((\\w+)\\s){n}", [1, 2, 4, 8], lambda n: "((\\w+)\\s){%d}" % n),
    ("(a|ab)(c|bcd)(d*) fixed (PCRE priority)", [1], lambda n: "(a|ab)(c|bcd)(d*)"),
    ("(x+x+)+y nested loops", [1], lambda n: "(x+x+)+y"),
]


def run_caps():
    out("")
    out("CAPTURES (tagged DFA, search form; untagged = same NFA without tag identity)")
    out("  %-36s %5s %8s %8s %5s %6s %6s" % ("pattern", "n", "untag", "tagged", "regs", "copies", "sets"))
    rows = []
    for title, ns, gen in CAPS:
        for n in ns:
            pat = gen(n)
            try:
                nfa = TD.compile_pattern(pat.encode())
                u = TD.TDFA(nfa, tagged=False, max_states=60000).stats()
                t = TD.TDFA(TD.compile_pattern(pat.encode()), tagged=True, max_states=60000).stats()
                out("  %-36s %5s %8s %8s %5s %6s %6s" % (pat[:36], n, u["states"], t["states"], t["regs"], t["copies"], t["sets"]))
                rows.append((title, n, u, t))
            except (TD.TooBig, TD.Unsupported) as e:
                out("  %-36s %5s  %s: %s" % (pat[:36], n, type(e).__name__, e))
    return rows


# ----------------------------------------------------------------------
# pcrec itself (main tree build, run read-only): table sizes per machine
# ----------------------------------------------------------------------
def pcrec_states(pat, enc="byte", extra=()):
    o = os.path.join(SCR, "pc_%d.c" % os.getpid())
    cmd = [WATCHDOG, "-s", "120", "-m", "4g", "-S", "predblow1", "--", PCREC, "--features", "all", "--no-captures", "-e", enc,
           "-o", o, "--pattern", pat] + list(extra)
    p = subprocess.run(cmd, capture_output=True, text=True)
    res = dict(rc=p.returncode, err=p.stderr.strip().splitlines()[-1:] if p.returncode else [])
    if p.returncode == 0 and os.path.exists(o):
        t = open(o).read()
        m = pyre.search(r'#define RX_ENGINE "(\w+)"', t)
        res["engine"] = m.group(1) if m else "?"
        m = pyre.search(r'\.engine_why = (NULL|"[^"]*")', t)
        res["why"] = m.group(1) if m else "?"
        for m in pyre.finditer(r'static const unsigned (?:char|short|int) rx_(\w+?)_byte_class\[256\] = \{([^}]*)\}', t):
            mach = m.group(1)
            ncls = max(int(x) for x in pyre.findall(r"\d+", m.group(2))) + 1
            n = pyre.search(r"rx_%s_next_state\[(\d+)\]" % mach, t)
            if n:
                res[mach] = int(n.group(1)) // ncls
        res["bytes"] = len(t)
    for f in (o, o[:-2] + ".h"):
        if os.path.exists(f):
            os.remove(f)
    return res


PCREC_FAMS = [
    ("a.{n} byte", "byte", [4, 8, 12, 13, 14, 15, 16], lambda n: "a.{%d}" % n),
    ("a[^a]{n} byte", "byte", [4, 8, 16, 64, 256], lambda n: "a[^a]{%d}" % n),
    ("x\\w{n} byte", "byte", [4, 8, 12, 14, 16], lambda n: "x\\w{%d}" % n),
    ("\\w{n} byte", "byte", [4, 16, 64], lambda n: "\\w{%d}" % n),
    ("\\w{n} utf8", "utf8", [4, 16, 64], lambda n: "\\w{%d}" % n),
    ("\\p{L}{n} utf8", "utf8", [4, 16, 64], lambda n: "\\p{L}{%d}" % n),
    ("x\\p{L}{n} utf8", "utf8", [4, 8, 12], lambda n: "x\\p{L}{%d}" % n),
    ("\\b\\w+\\b (n=1) utf8 / byte", "utf8", [1], lambda n: "\\b\\w+\\b"),
    ("(?:\\b\\w{n}\\b) utf8", "utf8", [4, 16], lambda n: "\\b\\w{%d}\\b" % n),
    ("(?:\\b\\w{n}\\b) byte", "byte", [4, 16], lambda n: "\\b\\w{%d}\\b" % n),
    ("a{1,n} byte", "byte", [10, 100, 1000], lambda n: "a{1,%d}" % n),
    ("a{n} byte (pcrec)", "byte", [100, 1000, 5000], lambda n: "a{%d}" % n),
    ("a.{n,} byte", "byte", [4, 8, 16, 32, 64], lambda n: "a.{%d,}" % n),
    ("a.{0,n} byte", "byte", [4, 16, 64, 256], lambda n: "a.{0,%d}" % n),
    ("(?:a|b)*a(?:a|b){n} byte", "byte", [8, 12, 14, 15], lambda n: "(?:a|b)*a(?:a|b){%d}" % n),
]


def run_pcrec():
    out("")
    out("PCREC (main tree build/pcrec --no-captures, read-only run; states = next_state cells / classes per machine)")
    if not os.path.exists(PCREC):
        out("  build/pcrec absent: section NOT RUN")
        return []
    rows = []
    for title, enc, ns, gen in PCREC_FAMS:
        for n in ns:
            r = pcrec_states(gen(n), enc)
            mach = " ".join("%s=%s" % (k, r[k]) for k in ("forward", "reverse", "anchored", "landmark") if k in r)
            out("  %-26s n=%-5s engine=%-4s %s  why=%s %s" % (title, n, r.get("engine", "-"), mach, r.get("why", "-"),
                                                       " ".join(r["err"])))
            rows.append((title, n, r))
    return rows


# ----------------------------------------------------------------------
# lazy DFA: states actually visited on a subject (built on demand)
# ----------------------------------------------------------------------
def lazy_visited(rx, subj):
    """On-the-fly subset simulation over the plain NFA; returns distinct subsets."""
    r = region("(?s:.)*(?:" + rx + ")")
    n = P.product(P.compile_region(P.desugar(r, True)), [], True)

    def close(S):
        o, todo = set(S), list(S)
        while todo:
            q = todo.pop()
            for e in n.E[q]:
                if SAB == "lazyskip" and e[0] == "ls":
                    continue
                for t in (P.eps_targets(e) or []):
                    if t not in o:
                        o.add(t); todo.append(t)
        return frozenset(o)
    S = close({n.start})
    seen = {S}
    for ch in subj:
        c = P.sym(ch)
        S = close({e[2] for q in S for j, e in enumerate(n.E[q]) if e[0] == "c" and c in n.eff[q][j]})
        seen.add(S)
    return len(seen)


def built_visited(rx, subj):
    d = P.region_dfa(region("(?s:.)*(?:" + rx + ")"), world_all=True)
    q, seen = d.q0, {d.q0}
    for ch in subj:
        q = d.step(q, P.sym(ch)); seen.add(q)
    return len(seen), len(d.T)


# ----------------------------------------------------------------------
# steering rewrites: answers compared on random subjects, python re AND libpcre2
# ----------------------------------------------------------------------
STEER = [
    # (trouble, rewrite, claim, note); claim in {"same-spans", "same-matches", "differs"}
    ("a.{4}", "a.{4,}", "same-matches", "a bound -> unbounded tail: exponential -> linear"),
    ("a.{4}", "a[^a]{4}", "differs", "disjoint tail class: a different question"),
    ("a.{4}", "(?=a.{4})", "same-matches", "lookahead checker: same yes/no, empty match"),
    ("x\\w{4}", "x\\w{4,}", "same-matches", "unbounded tail"),
    (".*a.{4}", ".*+a.{4}", "differs", "possessive head: never matches"),
    ("(?:a|b)*a(?:a|b){4}", "(?>(?:a|b)*)a(?:a|b){4}", "differs", "atomic head: never matches"),
    ("a.{4}", "\\Aa.{4}", "differs", "anchoring asks a different question"),
    ("a{1,3}", "a+", "same-matches", "owner's example: the loop is cheaper and the yes/no is the same"),
    ("a{1,3}", "a+", "differs", "owner's example, spans: a run of 4+ a's splits differently"),
]
if SAB == "keepsame":
    STEER.append(("a.{4}", "a[^a]{4}", "same-matches", "SABOTAGE"))


def answers(rx, subjects):
    c = pyre.compile(rx)
    p2 = P.P2Pat(rx)
    py = [P.py_findall(c, s) for s in subjects]
    pc = [p2.findall(s) for s in subjects]
    return py, pc


def run_steer():
    out("")
    out("STEERING rewrites (random subjects over {a,b,x,\\n}, length 0..14; python re and libpcre2 FIND-ALL)")
    rng = random.Random(7)
    subj = ["".join(rng.choice("aaabx\n") for _ in range(rng.randrange(15))) for _ in range(3000)]
    subj += ["aaaa", "aaaaaaa", "abbbbb", "axxxxa"]
    bad = []
    for t, w, claim, note in STEER:
        pt, ct = answers(t, subj)
        pw, cw = answers(w, subj)
        oracle_ok = pt == ct and pw == cw
        same_spans = pt == pw
        same_matches = [bool(x) for x in pt] == [bool(x) for x in pw]
        ex = next((s for s, x, y in zip(subj, pt, pw) if (x != y if claim != "same-matches" else bool(x) != bool(y))), None)
        if claim == "same-spans": ok = same_spans
        elif claim == "same-matches": ok = same_matches
        else: ok = not same_spans
        st = measure_rx(t)["sm"]
        if w.startswith("(?="):
            sw = "n/a (a lookahead at the region's end reads past it)"
        else:
            try:
                sw = measure_rx(w)["sm"]
            except P.FormError as e:
                sw = "n/a (prototype: %s)" % e
        out("  %-22s -> %-26s claim=%-12s spans-same=%-5s matches-same=%-5s re==pcre2=%-5s s-min %s -> %s  %s%s" % (
            t, w, claim, same_spans, same_matches, oracle_ok, st, sw, note,
            ("  first difference: %r" % ex) if ex is not None and claim != "same-matches" else ""))
        if not (ok and oracle_ok):
            bad.append((t, w, claim))
    return bad


# ----------------------------------------------------------------------
# main
# ----------------------------------------------------------------------
def lang_check(rows):
    """Every measured plain DFA (smallest size of each family) against python re.fullmatch,
    exhaustive over {a,b,x,\\n} up to length 6."""
    alpha = "abx\n"
    subs = [""] + ["".join(p) for k in range(1, 7) for p in itertools.product(alpha, repeat=k)]
    bad = 0
    tested = 0
    for title, (expect, ns, rs, got, key) in rows.items():
        r = rs[0]
        d = r["mdfa"]
        if d is None:
            continue
        if SAB == "flipacc" and tested == 3:
            d.acc[d.step(d.q0, P.sym("a"))] ^= True
        fl = pyre.I if title in FLAGS else 0
        c = pyre.compile(r["rx"].replace("\\z", "\\Z"), fl)
        for s in subs:
            if bool(P._dfa_run(d, s)) != bool(c.fullmatch(s)):
                bad += 1
                break
        tested += 1
    return tested, bad


def main():
    t0 = time.time()
    out("growth.py -- lane predblow1 (sabotage=%r, quick=%s)" % (SAB, QUICK))
    # PREMISE: the manager's script (scratch/pred/growth/g.py) printed the BUILT count twice:
    # it calls d.minimize() and discards the returned DFA. So its numbers are subset-construction counts.
    out("")
    out("PREMISE (manager's 12 rows; 'mgr' = what the manager's script printed)")
    mgr = [("a+", 4), ("a{1,3}", 5), ("a{1,100}", 102), (".*a+", 5), (".*a{1,3}", 4), (".*a{1,100}", 4),
           (".*a.{4}", 34), (".*a.{8}", 514), (".*a.{12}", 8194), (".*a[^a]{0,4}a", 14),
           (".*a[^a]{0,8}a", 22), (".*a[^a]{0,12}a", 30)]
    prem_ok = True
    mins = {}
    for rx, n in mgr:
        r = measure_rx(rx, search=False)
        mins[rx] = r["wm"]
        out("  %-18s mgr=%-6s built=%-6s minimal=%-6s  %s" % (rx, n, r["wb"], r["wm"], "" if r["wb"] == n else "MISMATCH"))
        prem_ok &= r["wb"] == n
    check("PREMISE", prem_ok, "the manager's numbers re-run identically as BUILT (subset) counts")
    check("MIN-LANG", mins[".*a+"] == mins[".*a{1,3}"] == mins[".*a{1,100}"],
          ".*a+ / .*a{1,3} / .*a{1,100} are one language: minimal %s %s %s" % (
              mins[".*a+"], mins[".*a{1,3}"], mins[".*a{1,100}"]))

    plain = run_plain()
    pred = run_pred()

    # independent minimality on every measured DFA up to 20000 states
    nchk = nbad = 0
    worst = None
    for rows in list(plain.values()) + list(pred.values()):
        for r in rows[2]:
            for dk, mk in (("dfa", "wm"), ("sdfa", "sm")):
                d = r.get(dk)
                if d is None or len(d.T) > 20000:
                    continue
                b = brz_count(d)
                nchk += 1
                if b != r[mk]:
                    nbad += 1; worst = worst or (r["rx"], dk, b, r[mk])
    check("MIN-INDEP", nchk > 50 and nbad == 0,
          "pgraph minimal == Brzozowski count on %d DFAs, %d differ%s" % (nchk, nbad, (" e.g. %r" % (worst,)) if worst else ""))

    tested, bad = lang_check(plain)
    check("LANG", tested >= 20 and bad == 0, "minimal whole DFA == python re.fullmatch, exhaustive {a,b,x,\\n}^<=6, %d patterns, %d disagree" % (tested, bad))

    classes = dict((k, (v[0], v[3])) for k, v in list(plain.items()) + list(pred.items()))
    if SAB == "linexp":
        classes["a{n} (sabotage)"] = ("exponential", plain["a{n}"][3])
    wrong = [(k, e, g) for k, (e, g) in classes.items() if e != g]
    check("CLASS", not wrong, "%d families graded; mismatches: %s" % (len(classes), wrong))

    tb = plain["textbook (a|b)*a(a|b){n} whole"]
    want = [(2 ** (n + 1) if SAB != "theory" else 2 ** n) + 1 for n in tb[1]]
    got = [r["wm"] for r in tb[2]]
    check("THEORY", got == want, "(a|b)*a(a|b){n}: hand-worked 2^(n+1) live + 1 dead = %s, measured %s" % (want, got))

    caps = run_caps()
    pc = run_pcrec()

    out("")
    out("LAZY DFA (states visited while scanning a random 20,000-char subject over {a,b,x,\\n})")
    rng = random.Random(11)
    subj = "".join(rng.choice("aabx\n" + "abx" * 4) for _ in range(20000))
    lz_ok = True
    for rx in ["a.{4}", "a.{8}", "a.{12}", "x\\w{12}"]:
        lv = lazy_visited(rx, subj)
        bv, tot = built_visited(rx, subj)
        out("  %-10s lazily visited=%-6s (built DFA run: %s of %s built states)" % (rx, lv, bv, tot))
        lz_ok &= lv == bv
    check("LAZY", lz_ok, "on-the-fly subsets visited == built-DFA states visited, on every row")

    bad = run_steer()
    check("STEER", not bad, "every claim held on python re and libpcre2; failing: %s" % bad)

    if not SAB and "nosab" not in sys.argv[1:]:
        out("")
        out("SABOTAGE MATRIX (each plant re-runs this script in quick mode, in parallel)")
        want = {"nomin": "MIN-LANG", "badmin": "MIN-INDEP", "flipacc": "LANG", "linexp": "CLASS",
                "theory": "THEORY", "keepsame": "STEER", "lazyskip": "LAZY"}
        procs = {k: subprocess.Popen([sys.executable, "-I", "-B", os.path.abspath(__file__), "quick", "nosab"],
                                     env=dict(os.environ, GROWTH_SABOTAGE=k), stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True) for k in want}
        sab_ok = True
        for k, pr in procs.items():
            o, _ = pr.communicate()
            last = o.strip().splitlines()[-1] if o.strip() else ""
            hit = pr.returncode != 0 and last.startswith("RESULT: FAIL") and want[k] in last
            sab_ok &= hit
            out("  %-9s -> rc=%d %-60s %s" % (k, pr.returncode, last, "caught by " + want[k] if hit else "NOT CAUGHT"))
        check("SABOTAGE", sab_ok, "every plant turned its own check red")
    out("")
    out("elapsed %.0f s" % (time.time() - t0))
    out("RESULT: %s%s" % ("FAIL" if FAILS else "PASS", (" (%s)" % ", ".join(FAILS)) if FAILS else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
