"""design.py -- critic r125 lens `examples`: graph_form.md rev 0's Part 3.4 rules (closure/resolution/accept
tables, payload canonicalization) and Part 5.4's closure, IMPLEMENTED FROM THE SUBJECT'S TEXT, as a thread
simulation (a DFA state = the ordered thread list; a run of the simulation = a run of the DFA).
Parsing/Thompson NFA/checker DFAs are borrowed from pgraph (read-only import). Not product.
RES_MODE=literal : the resolution table first-match as printed (graph_form.md:170-179)
RES_MODE=spanfirst: the span-pending row moved first (the critic's reading of the intent)
"""
import os, sys
T = os.environ["PTREE"]
sys.path.insert(0, os.path.join(T, "docs/dev/lanes/predgraph1_evidence"))
_a = sys.argv; sys.argv = [sys.argv[0]]
import pgraph as P
sys.argv = _a
RES_MODE = os.environ.get("RES_MODE", "literal")
PLANT = os.environ.get("PLANT", "")
TENT = [0]
SUBSUME = os.environ.get("SUBSUME", "1") == "1"

class Die(Exception): pass

class Machine:
    """host NFA (pgraph NFA + extra edge kinds) + checkers"""
    def __init__(self):
        self.n = P.NFA(); self.chk = []   # chk[i] = (dfa, kind) kind 'L' lookahead (anchored X), 'S' span
    def add_chk(self, d, kind):
        self.chk.append((d, kind)); return len(self.chk) - 1

def lit(text, flags="", ci=False):
    env = P.Env(); f = env.file("prog", i=ci); P.CUR_ENV[0] = env
    return P.parse_literal(text, flags, f, env)

def build(expr):
    """expr: ('rx', region) | ('and', expr, (region, neg)) ; returns Machine with start/final."""
    M = Machine()
    n = M.n
    def emit(e, a, b):
        if e[0] == 'rx':
            sub = P.compile_region(e[1]); off = len(n.E)
            for es in sub.E: n.E.append([P.shift(x, off) if x[0] != 'l' else ('l',) + x[1:4] + (x[4] + off,) + x[5:] for x in es])
            n.E[a].append(('e', sub.start + off)); n.E[sub.final + off].append(('e', b))
        elif e[0] == 'and':
            host, (breg, neg) = e[1], e[2]
            d = P.determinize(P.compile_region(breg))          # 3.3: ANCHORED form, minimized
            d = d.minimize()
            k = M.add_chk(d, 'S')
            s1, s2 = n.st(), n.st()
            n.E[a].append(('ss', k, neg, s1))                  # SPAN START at the host's entry
            emit(host, s1, s2)
            n.E[s2].append(('st', k, neg, b))                  # SPAN TEST at the host's exit
        elif e[0] == 'loop':                                   # (?:X)+ with a separator region
            body, sep = e[1], e[2]
            L, x1 = n.st(), n.st()
            n.E[a].append(('e', L))
            emit(body, L, x1)
            x2 = n.st(); emit(('rx', sep), x1, x2)
            n.E[x2].extend([('e', L), ('e', b)])
    n.start, n.final = n.st(), n.st()
    emit(expr, n.start, n.final)
    # lookahead edges: a checker per distinct body
    lid = {}
    for es in n.E:
        for x in es:
            if x[0] == 'l':
                if not x[2]: raise Die("lookbehind not modelled")
                if id(x[1]) not in lid: lid[id(x[1])] = M.add_chk(P.look_dfa(x[1], True), 'L')
    M.lid = lid
    n.recache()
    return M

def resolve(M, obl):
    """the resolution table (graph_form.md:170-179), first-match. Returns new obl or raises Die."""
    out = set()
    for ob in obl:
        kind, k, q, pol = ob    # pol True = in, False = out
        d = M.chk[k][0]
        acc, dead = d.acc[q], d.dead[q]
        if RES_MODE == 'spanfirst' and kind == 'S':
            if dead and pol: raise Die()
            out.add(ob); continue
        if pol and acc: continue                    # DISCHARGED
        if pol and dead: raise Die()
        if (not pol) and acc: raise Die()
        if (not pol) and dead: continue             # DISCHARGED
        if kind == 'S': out.add(ob); continue       # span-pending: kept
        out.add(ob)                                 # live, not accepting: kept
    return frozenset(out)

ACCEPT = 'ACC'

def closure(M, seeds, pos, n_end, prune=True):
    """seeds: ordered list of (state, obl, dist, start). Returns ordered list of threads and the first certain
    accept (start, end) if any. Dedup on (state, payload); a certain accept prunes the lower threads."""
    n = M.n
    out, seen = [], set()
    certain = None
    def walk(s, obl, dist, st):
        nonlocal certain
        if certain is not None: return
        key = (s, obl, dist)
        if key in seen: return
        seen.add(key)
        if s == n.final:
            ob = obl
            if pos == n_end:   # END view: non-span obligations resolve as if their checker died
                o2 = set()
                for (kind, k, q, pol) in ob:
                    if kind == 'S': o2.add((kind, k, q, pol)); continue
                    if pol: return
                ob = frozenset(o2)
            if not ob:
                if not prune:
                    out.append(('CERT', st, pos - (dist or 0))); return
                certain = (st, pos - (dist or 0)); return
            TENT[0] += 1
            if PLANT == "accept":       # plant: the tentative accept treated as certain (accepts unresolved)
                if not prune: out.append(('CERT', st, pos - (dist or 0))); return
                certain = (st, pos - (dist or 0)); return
            out.append((ACCEPT, ob, 0 if dist is None else dist, st))
            if PLANT == "prune" and prune:   # plant: the tentative accept prunes its shadow
                certain = ('TENT',)
            return
        for x in n.E[s]:
            t = x[0]
            if t in ('e',): walk(x[1], obl, dist, st)
            elif t == 't': walk(x[3], obl, dist, st)
            elif t == 'ls': walk(x[2], obl, dist, st)
            elif t == 'lb': walk(x[2], obl, dist, st); walk(x[3], obl, dist, st)
            elif t == 'l':   # UPCOMING N_CHK: add (chk, start, pol), resolve at once
                k = M.lid[id(x[1])]
                try: o2 = resolve(M, obl | {('L', k, M.chk[k][0].q0, not x[3])})
                except Die: continue
                walk(x[4], o2, dist, st)
            elif t == 'ss':  # SPAN START: add (chk, start, pol) marked span-pending, then resolve (after every addition)
                k = x[1]
                try: o2 = resolve(M, obl | {('S', k, M.chk[k][0].q0, not x[2])})
                except Die: continue
                walk(x[3], o2, dist, st)
            elif t == 'st':  # SPAN TEST: the span obligation's state accepting XOR (pol=out) -> drop and pass; else die
                k = x[1]
                mine = [o for o in obl if o[0] == 'S' and o[1] == k]
                if not mine:
                    # the obligation was already removed (discharged) by the resolution table: TEST has no row for it.
                    if os.environ.get("ABSENT", "pass") == "pass": walk(x[3], obl, dist, st)
                    continue
                o = mine[0]
                if M.chk[k][0].acc[o[2]] != (not o[3]):
                    rest = obl - {o}
                    if os.environ.get("TESTEND") == "1":   # mutated arm: non-span obligations resolve at TEST as at END
                        if any(ob[0] == 'L' and ob[3] for ob in rest): continue
                        rest = frozenset(ob for ob in rest if ob[0] != 'L')
                    walk(x[3], rest, dist, st)
            elif t == 'c':
                out.append((s, obl, dist, st, x))
    for (s, obl, dist, st) in seeds:
        if s == ACCEPT:   # a tentative thread carried over
            if certain is None and (s, obl, dist) not in seen:
                seen.add((s, obl, dist))
                ob = obl
                if pos == n_end:
                    o2 = set()
                    dead = False
                    for (kind, k, q, pol) in ob:
                        if kind == 'S': o2.add((kind, k, q, pol)); continue
                        if pol: dead = True
                    if dead: continue
                    ob = frozenset(o2)
                if not ob:
                    if not prune: out.append(('CERT', st, pos - dist))
                    else: certain = (st, pos - dist)
                else: out.append((ACCEPT, ob, dist, st))
            continue
        walk(s, obl, dist, st)
        if certain is not None: break
    # canonicalization (graph_form.md:192): drop a lower (s,P2) when a higher (s,P1) has P1.obl <= P2.obl and
    # neither holds a tentative accept with a different dist
    if SUBSUME:
        kept = []
        for th in out:
            s, obl, dist = th[0], th[1], th[2]
            if any(k[0] == s and k[1] <= obl and k[2] == dist for k in kept): continue
            kept.append(th)
        out = kept
    return out, certain

def step(M, threads, c, pos):
    seeds = []
    for th in threads:
        if th[0] == ACCEPT:
            s, obl, dist, st = th
            try:
                o2 = frozenset(stepobl(M, obl, c))
                seeds.append((ACCEPT, resolve(M, o2), dist + 1, st))
            except Die: pass
            continue
        s, obl, dist, st, x = th
        cs = [c]
        if CLOSURE and x[1].mk in ("open", "file"):   # 5.4: union over re-casings c' of the JOINT step on c'
            cs = orbit(c)
        for c1 in cs:
            if c1 in x[1].eff():
                try:
                    o2 = resolve(M, frozenset(stepobl(M, obl, c1)))
                except Die: continue
                seeds.append((x[2], o2, dist, st))
    return seeds

CLOSURE = os.environ.get("CLOSURE", "") == "1"
def orbit(c):
    if c >= 0 and c < 128 and chr(c).isalpha(): return [c, ord(chr(c).swapcase())]
    return [c]

def stepobl(M, obl, c):
    return {(kind, k, M.chk[k][0].step(q, c), pol) for (kind, k, q, pol) in obl}

def run(M, s, anchored, start=0):
    """leftmost-first scan from `start`; returns (start, end) of the last recorded accept, or None"""
    syms = [P.sym(ch) for ch in s]
    n_end = len(s)
    threads = []
    restart = True
    rec = None
    pos = start
    while True:
        seeds = [(ACCEPT,) + th[1:4] if th[0] == ACCEPT else (th[0], th[1], th[2], th[3]) for th in threads]
        # rebuild: non-accept threads are carried as post-step seeds already; see below
        seeds = threads
        if restart and (not anchored or pos == start):
            seeds = seeds + [(M.n.start, frozenset(), None, pos)]
        threads, certain = closure(M, seeds, pos, n_end)
        if certain is not None:
            if certain != ('TENT',): rec = certain
            restart = False
        if anchored: restart = False
        if pos == n_end or (not threads and not restart): break
        threads = step(M, threads, syms[pos], pos)
        pos += 1
    return rec

def whole(M, s):
    r = run(M, s, True)
    # WHOLE: the stretch is the subject: recompute requiring end == n (anchored at both ends):
    return wholerun(M, s)

def wholerun(M, s):
    """WHOLE: `\\A(?:P)\\z`: anchored at 0, an accept counts only if its END is n; no pruning (set)."""
    syms = [P.sym(ch) for ch in s]; n_end = len(s)
    threads, _ = closure(M, [(M.n.start, frozenset(), None, 0)], 0, n_end, prune=False)
    hit = any(t[0] == 'CERT' and t[2] == n_end for t in threads)
    pos = 0
    while pos < n_end:
        threads = step(M, [t for t in threads if t[0] != 'CERT'], syms[pos], pos); pos += 1
        threads, _ = closure(M, threads, pos, n_end, prune=False)
        hit = hit or any(t[0] == 'CERT' and t[2] == n_end for t in threads)
    return hit

def count_states(M, anchored=True, cap=200000):
    """subset construction over ordered thread lists (start positions dropped: not part of identity);
    WHOLE-anchored machine (prune on certain accept as dfa.c does). Returns the number of DFA states."""
    sets = []
    for s, es in enumerate(M.n.E):
        for x in es:
            if x[0] == 'c': sets.append(x[1].eff())
    for d, _ in M.chk: sets.extend(d.blocks)
    blocks = P.partition(sets)
    reps = [next(iter(b)) for b in blocks]
    BIG = 10**9
    def norm(ths): return tuple((t[0], t[1], t[2]) if t[0] == ACCEPT else (t[0], t[1], t[2], id(t[4])) for t in ths)
    th0, c0 = closure(M, [(M.n.start, frozenset(), None, 0)], 0, BIG)
    start = (norm(th0), c0 is not None)
    ids = {start: 0}; todo = [(start, th0)]
    while todo:
        key, ths = todo.pop()
        for c in reps:
            sd = step(M, ths, c, 0)
            th2, c2 = closure(M, sd, 1, BIG)
            k2 = (norm(th2), c2 is not None)
            if k2 not in ids:
                ids[k2] = len(ids); todo.append((k2, th2))
                if len(ids) > cap: return None
    return len(ids)
