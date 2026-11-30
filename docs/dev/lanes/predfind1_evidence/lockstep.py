#!/usr/bin/env python3
"""lockstep.py -- lane predfind1: k-fold `&` of regular filters, one product DFA
against k DFAs run in lockstep against a lazy (on-demand) product.

MEASUREMENT, NOT PRODUCT. The owner (record COND-FAMILY, "2026-11-30 OWNER, an
OBSERVATION and a QUESTION on state growth"): k-fold `&` of regular filters "is the
main form". Two families, k = 1..8, each judged WHOLE (the line is the stretch):
  JSONL    -- `/row1/ & /row2/ & ...`, rows 1-6 the manager's (scratch
              predfind1/inputs/jsonl.py: the frozen draft's E-JSONL rows written as
              regex, the ts range approximated), rows 7-8 ADDED by this lane;
  CONTAINS -- `/.*a.*/ & /.*b.*/ & ...` (predblow1's k-fold family).
For each k:
  (a) ONE product DFA: minimal states, classes, table = states x classes;
  (b) k DFAs IN LOCKSTEP: sum of minimal states and of tables; k steps per byte;
  (c) a LAZY product (states built on demand, cache kept across lines): states visited
      on a generated line set (seeded; seeds printed).
Answers on every line: (a) = (b) = (c) = python `re` spelling
`\\A(?=(?:row1)\\Z)(?=(?:row2)\\Z)...` (RUN; mismatches are findings).
"Classes" are over the prototype's alphabet (pgraph: ASCII + four code points + OTHER),
merged so two symbols share a class iff every state sends them to the same state. A
byte-level (UTF-8) table is NOT measured here.

Imports, read-only: docs/dev/lanes/predgraph1_evidence/pgraph.py (parser, `&`, DFA) and
docs/dev/lanes/predblow1_evidence/growth.py (measure_rx, measure_expr, its minimizer
wrapper). The explicit product and its minimizer below are this file's own (they share
nothing with pgraph's `&` construction or its Moore loop): check MIN-INDEP compares them.

Run: python3 -I -B lockstep.py [quick|nosab]   (last line RESULT: PASS|FAIL; exit != 0 iff FAIL)
  quick: JSONL and CONTAINS to k=4, no sabotage; nosab: full sizes, no sabotage.
LOCKSTEP_SABOTAGE=<name> plants one defect (run by the full mode in `quick` subprocesses);
each must turn its own check red:
  dropop    -- lockstep ignores the last operand             (check ANSWERS)
  easylines -- the line generator emits only junk lines      (check POPULATION)
  nominprod -- the explicit product neither collapses tuples holding a dead operand state
               into one dead state nor minimizes             (check MIN-INDEP)
  tsday     -- the ts row's day is written \d\d             (check PREMISE)
(A first version planted "not minimized" alone and "month range 0[1-6]": both MISSED, because
the dead-collapsed reachable product is already minimal on both families and the month range
does not change the state count; that is reported, not hidden: see the REACH line.)
  lazyskip  -- the lazy cache misses the state after a line's last byte (check LAZY)
"""
import os
import random
import re as pyre
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "predblow1_evidence"))
sys.path.insert(0, os.path.join(HERE, "..", "predgraph1_evidence"))
_argv = sys.argv
sys.argv = [sys.argv[0]]            # growth.py reads its own argv at import
import growth as G                  # noqa: E402
import pgraph as P                  # noqa: E402
sys.argv = _argv

SAB = os.environ.get("LOCKSTEP_SABOTAGE", "")
MODE = sys.argv[1] if len(sys.argv) > 1 else "all"
QUICK = MODE == "quick"
KMAX = 4 if QUICK else 8
SEED_JSONL, SEED_CONTAINS = 20261130, 1130
NLINES = 400
FAILS = []
SABOTAGES = ["dropop", "easylines", "nominprod", "tsday", "lazyskip"]
SAB_CHECK = {"dropop": "ANSWERS", "easylines": "POPULATION", "nominprod": "MIN-INDEP",
             "tsday": "PREMISE", "lazyskip": "LAZY"}
# the manager's measured minimal states for 1..6 rows (journal 2026-11-30; scratch pred/growth/jsonl.py)
PREMISE = [63, 150, 350, 786, 1714, 3618]


def out(*a):
    print(*a, flush=True)


def check(name, ok, detail=""):
    out("CHECK %-10s %s %s" % (name, "ok  " if ok else "FAIL", detail))
    if not ok:
        FAILS.append(name)


# ----------------------------------------------------------------------
# the rows (manager's six, verbatim from inputs/jsonl.py; two added)
# ----------------------------------------------------------------------
ws = r'[ \t]*'
s = r'"(?:[^"\\\n]|\\.)*"'
num = r'-?\d+(?:\.\d+)?'
lit = r'(?:true|false|null)'
val = f'(?:{s}|{num}|{lit})'
MA = f'{ws}{s}{ws}:{ws}{val}{ws}'


def row(k, V):
    return r'\{' + f'(?:{MA},)*{ws}"{k}"{ws}:{ws}{V}{ws}(?:,{MA})*' + r'\}'


TS = r'"2024-0[1-3]-(?:0[1-9]|[12]\d|3[01])"'
if SAB == "tsday":
    TS = r'"2024-0[1-3]-\d\d"'
LV = r'"error"'
MSG = r'"(?:[^"\\\n]|\\.)*timeout(?:[^"\\\n]|\\.)*"'
JROWS = [('ts', TS), ('level', LV), ('msg', MSG), ('host', r'"web\d"'), ('code', r'5\d\d'), ('user', s),
         # rows 7-8: ADDED by this lane (not the draft's), to reach k = 8
         ('svc', r'"(?:auth|billing)"'), ('lat', r'[1-9]\d{2,}')]
JSONL = [row(k, V) for k, V in JROWS]
CONTAINS = [r'.*%s.*' % c for c in "abcdefgh"]


# ----------------------------------------------------------------------
# line sets (seeded)
# ----------------------------------------------------------------------
def jsonl_lines(seed, n):
    rng = random.Random(seed)
    out_ = []
    for _ in range(n):
        if SAB == "easylines":
            out_.append("junk %d" % rng.randrange(10 ** 6)); continue
        good = lambda: rng.random() < 0.78  # noqa: E731
        f = {}
        f['ts'] = '"2024-%02d-%02d"' % ((rng.randint(1, 3) if good() else rng.randint(4, 12)), rng.randint(1, 28))
        f['level'] = '"error"' if good() else '"%s"' % rng.choice(["warn", "info", "debug", "Error"])
        if good():
            f['msg'] = '"%s"' % rng.choice(["db timeout after 3s", "timeout", "upstream \\\"timeout\\\" (retry)",
                                            "read timeout on /api/v1"])
        else:
            f['msg'] = '"%s"' % rng.choice(["ok", "slow query", "time out", "connection reset"])
        f['host'] = '"web%d"' % rng.randint(0, 9) if good() else '"%s"' % rng.choice(["db1", "web12", "cache3"])
        f['code'] = str(rng.choice([500, 502, 503, 599])) if good() else str(rng.choice([200, 404, 301, 5000]))
        f['user'] = '"u%d"' % rng.randint(1, 999) if good() else rng.choice(["null", "42", "true"])
        f['svc'] = '"%s"' % (rng.choice(["auth", "billing"]) if good() else rng.choice(["search", "Auth", "bill"]))
        f['lat'] = str(rng.randint(100, 9999)) if good() else rng.choice(["7", "42", "099", "12.5"])
        keys = list(f)
        for k in keys:                       # each key absent with a small probability
            if rng.random() < 0.04:
                del f[k]
        for extra in ("req", "region"):      # members the rows do not name
            if rng.random() < 0.5:
                f[extra] = '"%s"' % rng.choice(["x1", "eu-west", "a b"])
        items = list(f.items())
        rng.shuffle(items)
        sp = rng.choice(["", " "])
        out_.append("{" + ("," + sp).join('"%s"%s:%s%s' % (k, sp, sp, v) for k, v in items) + "}")
    return out_


def contains_lines(seed, n):
    rng = random.Random(seed)
    out_ = []
    for _ in range(n):
        if SAB == "easylines":
            out_.append("x" * rng.randint(1, 9)); continue
        L = rng.randint(6, 40)
        out_.append("".join(rng.choice("abcdefghx") for _ in range(L)))
    return out_


# ----------------------------------------------------------------------
# DFAs: one operand (pgraph via growth.py), the explicit product, minimization
# ----------------------------------------------------------------------
SYMS = sorted(P.U)


def operand_dfa(rx):
    return G.measure_rx(rx, search=False)["mdfa"]


class Tab:
    """A complete DFA as a table over SYMBOL CLASSES: T[q][cls[sym]]; acc; dead."""
    def __init__(self, T, acc, q0, cls):
        self.T, self.acc, self.q0, self.cls = T, acc, q0, cls

    @staticmethod
    def of_pgraph(d):
        cls = {c: d.cls[c] for c in SYMS}
        return Tab([list(r) for r in d.T], list(d.acc), d.q0, cls)

    def dead(self):
        n = len(self.T)
        rev = [[] for _ in range(n)]
        for q in range(n):
            for t in self.T[q]:
                rev[t].append(q)
        live = {q for q in range(n) if self.acc[q]}
        todo = list(live)
        while todo:
            q = todo.pop()
            for p in rev[q]:
                if p not in live:
                    live.add(p); todo.append(p)
        return [q not in live for q in range(n)]

    def nclasses(self):
        """symbols merged iff every state sends them to one state (the table's real width)"""
        ncls = max(self.cls.values()) + 1
        cols = {tuple(self.T[q][c] for q in range(len(self.T))) for c in range(ncls)}
        return len(cols)


def explicit_product(tabs):
    """BFS over reachable tuples; any tuple holding a dead component is the ONE dead state."""
    deads = [t.dead() for t in tabs]
    key = {c: tuple(t.cls[c] for t in tabs) for c in SYMS}
    rcls_ids = {}
    cls = {}
    for c in SYMS:
        cls[c] = rcls_ids.setdefault(key[c], len(rcls_ids))
    reps = [None] * len(rcls_ids)
    for c in SYMS:
        if reps[cls[c]] is None:
            reps[cls[c]] = key[c]
    DEAD = "dead"
    start = tuple(t.q0 for t in tabs)
    if any(deads[i][start[i]] for i in range(len(tabs))):
        start = DEAD
    ids, order = {start: 0}, [start]
    T, acc = [], []
    i = 0
    while i < len(order):
        S = order[i]
        if S == DEAD:
            T.append([0] * len(reps)); acc.append(False)
            T[i] = [i] * len(reps)
        else:
            acc.append(all(tabs[j].acc[S[j]] for j in range(len(tabs))))
            row_ = []
            for rk in reps:
                N = tuple(tabs[j].T[S[j]][rk[j]] for j in range(len(tabs)))
                if SAB != "nominprod" and any(deads[j][N[j]] for j in range(len(tabs))):
                    N = DEAD
                if N not in ids:
                    ids[N] = len(order); order.append(N)
                row_.append(ids[N])
            T.append(row_)
        i += 1
    return Tab(T, acc, 0, cls), ids


def moore(tab):
    """This file's own minimization (Moore refinement); returns (minimal Tab, block of each state)."""
    n = len(tab.T)
    part = [1 if a else 0 for a in tab.acc]
    nb = len(set(part))
    while True:
        sig, new = {}, []
        for q in range(n):
            new.append(sig.setdefault((part[q], tuple(part[t] for t in tab.T[q])), len(sig)))
        part = new
        if len(sig) == nb:
            break
        nb = len(sig)
    k = nb
    T, acc = [None] * k, [False] * k
    for q in range(n):
        T[part[q]] = [part[t] for t in tab.T[q]]
        acc[part[q]] = tab.acc[q]
    return Tab(T, acc, part[tab.q0], tab.cls), part


# ----------------------------------------------------------------------
# running the three forms on lines
# ----------------------------------------------------------------------
def run_product(tab, dead, line):
    q, steps = tab.q0, 0
    for ch in line:
        if dead[q]:
            break
        q = tab.T[q][tab.cls[P.sym(ch)]]; steps += 1
    return tab.acc[q] and not dead[q], steps


def run_lockstep(tabs, deads, line):
    ops = tabs[:-1] if (SAB == "dropop" and len(tabs) > 1) else tabs
    qs = [t.q0 for t in ops]
    steps = 0
    for ch in line:
        if any(deads[j][qs[j]] for j in range(len(ops))):
            break
        c = P.sym(ch)
        for j, t in enumerate(ops):
            qs[j] = t.T[qs[j]][t.cls[c]]; steps += 1
    return all(ops[j].acc[qs[j]] for j in range(len(ops))), steps


class Lazy:
    """A lazy product: a state is a tuple of operand states, built (cached) the first time it is reached."""
    def __init__(self, tabs, deads):
        self.tabs, self.deads = tabs, deads
        self.cache = {}            # tuple -> {sym class key: next tuple}
        self.seen = set()
        self.misses = 0

    def run(self, line):
        S = tuple(t.q0 for t in self.tabs)
        self.seen.add(S)
        for idx, ch in enumerate(line):
            if any(self.deads[j][S[j]] for j in range(len(S))):
                break
            c = P.sym(ch)
            k = tuple(t.cls[c] for t in self.tabs)
            row_ = self.cache.setdefault(S, {})
            if k not in row_:
                self.misses += 1
                row_[k] = tuple(self.tabs[j].T[S[j]][k[j]] for j in range(len(S)))
            S = row_[k]
            if not (SAB == "lazyskip" and idx == len(line) - 1):
                self.seen.add(S)
        ok = all(self.tabs[j].acc[S[j]] for j in range(len(S))) and \
            not any(self.deads[j][S[j]] for j in range(len(S)))
        return ok


# ----------------------------------------------------------------------
# one family
# ----------------------------------------------------------------------
def py_spelling(rows):
    return pyre.compile(r'\A' + ''.join(r'(?=(?:%s)\Z)' % r for r in rows))


def pgraph_and_min(rows):
    e = ' & '.join('/' + r.replace('/', r'\/') + '/' for r in rows)
    m = G.measure_expr(e)
    return m["wm"], m["wb"]


def family(name, rows, lines, pgraph_kmax, manager=None):
    out("")
    out("FAMILY %s  (%d lines, %d bytes, longest %d; WHOLE; classes over the prototype alphabet)" % (
        name, len(lines), sum(len(l) for l in lines), max(len(l) for l in lines)))
    out("  %-2s | %-24s | %-27s | %-28s | %-9s | %s" % (
        "k", "(a) product: min st x cls", "(b) lockstep: sum st, table",
        "(c) lazy: visited / reachable", "holds", "steps/byte (a) (b)"))
    tabs_all = [Tab.of_pgraph(operand_dfa(r)) for r in rows]
    deads_all = [t.dead() for t in tabs_all]
    nbytes = sum(len(l) for l in lines)
    res = []
    for k in range(1, len(rows) + 1):
        t0 = time.time()
        tabs, deads = tabs_all[:k], deads_all[:k]
        built, ids = explicit_product(tabs)
        if SAB == "nominprod":
            mtab, part = built, list(range(len(built.T)))
        else:
            mtab, part = moore(built)
        mdead = mtab.dead()
        pm = pb = None
        if k <= pgraph_kmax:
            pm, pb = pgraph_and_min(rows[:k])
        lazy = Lazy(tabs, deads)
        py = py_spelling(rows[:k])
        mism, holds, only_last = [], 0, 0
        sa = sb = 0
        for line in lines:
            a, st_a = run_product(mtab, mdead, line)
            b, st_b = run_lockstep(tabs, deads, line)
            c = lazy.run(line)
            d = py.match(line) is not None
            sa += st_a; sb += st_b
            holds += d
            if k >= 2 and not d and py_spelling(rows[:k - 1]).match(line):
                only_last += 1
            if not (a == b == c == d):
                mism.append((line, a, b, c, d))
        # replay: the reachable-tuple ids every line visits, read back through the explicit product
        inv = {v: kk for kk, v in ids.items()}
        bdead = built.dead()
        replay = set()
        for line in lines:
            q = built.q0
            replay.add(inv[q])
            for ch in line:
                if bdead[q]:
                    break
                q = built.T[q][built.cls[P.sym(ch)]]
                replay.add(inv[q])
        lazy_seen = {S if not any(deads[j][S[j]] for j in range(k)) else "dead" for S in lazy.seen}
        st_lock = sum(len(t.T) for t in tabs)
        tb_lock = sum(len(t.T) * t.nclasses() for t in tabs)
        ncls = mtab.nclasses()
        r = dict(k=k, min=len(mtab.T), built=len(built.T), cls=ncls, table=len(mtab.T) * ncls,
                 lock_states=st_lock, lock_table=tb_lock, lazy=len(lazy_seen), lazy_misses=lazy.misses,
                 replay=len(replay), lazy_eq_replay=(lazy_seen == replay), holds=holds, only_last=only_last,
                 mism=mism, pgraph_min=pm, pgraph_built=pb, sa=sa, sb=sb, sec=time.time() - t0,
                 nlines=len(lines))
        res.append(r)
        out("  %-2d | %6d x %3d = %9d | %6d, %9d | %6d / %-6d (misses %6d) | %4d/%-4d | %.2f %.2f%s" % (
            k, r["min"], ncls, r["table"], st_lock, tb_lock, r["lazy"], r["built"], lazy.misses,
            holds, len(lines), sa / nbytes, sb / nbytes,
            "" if pm is None else "  pgraph & route: min %d, built %d" % (pm, pb)))
        out("       per-operand minimal states: %s; mismatches %d; lines failing only on operand k: %d; %.1fs" % (
            [len(t.T) for t in tabs], len(mism), only_last, r["sec"]))
        for m in mism[:3]:
            out("       MISMATCH %r: product %s lockstep %s lazy %s re %s" % m)
    return res


def main():
    out("lockstep.py  mode=%s  sabotage=%s  seeds: JSONL %d, CONTAINS %d; %d lines each" % (
        MODE, SAB or "-", SEED_JSONL, SEED_CONTAINS, NLINES))
    out("JSONL rows (k-th row = the k-th filter): " + ", ".join(k for k, _ in JROWS[:KMAX]) +
        "  (rows 1-6 the manager's, 7-8 this lane's)")
    jl = jsonl_lines(SEED_JSONL, NLINES)
    cl = contains_lines(SEED_CONTAINS, NLINES)
    out("sample JSONL line: %s" % jl[0])
    pg_k = 4 if QUICK else 6
    J = family("JSONL rows `/row1/ & ... & /rowk/`", JSONL[:KMAX], jl, pg_k)
    C = family("CONTAINS `/.*a.*/ & /.*b.*/ & ...`", CONTAINS[:KMAX], cl, KMAX)
    out("")
    allr = J + C
    nm = sum(len(r["mism"]) for r in allr)
    check("ANSWERS", nm == 0, "product = lockstep = lazy = python re spelling on every line: %d mismatches over %d (k, line) runs" % (
        nm, sum(r["nlines"] for r in allr)))
    pop_ok = all(r["holds"] > 0 and r["holds"] < r["nlines"] and (r["k"] == 1 or r["only_last"] > 0) for r in allr)
    check("POPULATION", pop_ok, "every (family, k) has holding and failing lines, and (k>=2) a line failing ONLY on operand k")
    mi = [(r["k"], r["min"], r["pgraph_min"]) for r in allr if r["pgraph_min"] is not None]
    check("MIN-INDEP", all(a == b for _, a, b in mi),
          "this file's product+Moore minimal == pgraph `&` + its minimizer, %d (family, k) pairs: %s" % (
              len(mi), [x for x in mi if x[1] != x[2]] or "all equal"))
    got = [r["min"] for r in J[:6]]
    want = PREMISE[:len(got)]
    check("PREMISE", got == want, "the manager's JSONL k=1..%d minimal states %s, re-run %s" % (len(got), want, got))
    lz = [(r["k"], r["lazy"], r["replay"]) for r in allr if not r["lazy_eq_replay"]]
    check("LAZY", not lz, "the lazy cache's visited states == the states the explicit product visits on replay: %s" % (
        lz or "equal in every (family, k)"))
    eq = [(r["k"], r["built"], r["min"]) for r in allr]
    out("REACH (observation, not a check): the reachable product of the k minimal operand DFAs, with every tuple "
        "holding a dead operand state merged into one dead state, is already minimal in %d of %d (family, k): %s" % (
            sum(1 for _, b_, m in eq if b_ == m), len(eq),
            [x for x in eq if x[1] != x[2]] or "reachable == minimal everywhere"))
    if MODE == "all" and not SAB:
        out("")
        out("SABOTAGE (each plant in a `quick` subprocess; it must turn its own check red)")
        okall = True
        for sname in SABOTAGES:
            env = dict(os.environ, LOCKSTEP_SABOTAGE=sname)
            p = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), "quick"],
                               env=env, capture_output=True, text=True, timeout=1800)
            red = [l.split()[1] for l in p.stdout.splitlines() if l.startswith("CHECK") and " FAIL" in l]
            want_ = SAB_CHECK[sname]
            hit = want_ in red and p.returncode != 0
            okall &= hit
            out("  %-10s -> red: %s (rc %d) %s" % (sname, red, p.returncode, "ok" if hit else "MISSED " + want_))
        check("SABOTAGE", okall, "%d plants, each turned its own check red" % len(SABOTAGES))
    out("")
    out("RESULT: %s" % ("PASS" if not FAILS else "FAIL (%s)" % ", ".join(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
