"""design_rev1.py -- critic r130 (light re-check, predicate needs): graph_form.md REV 1's stated rules, implemented
FROM THE TEXT as a thread simulation. Copied from r125's examples/design.py (rev 0 rules) and updated where rev 1
changed them. Parsing / Thompson NFAs / checker DFAs are borrowed read-only from pgraph. Not product.

Rev 1 rules implemented (line numbers of graph_form.md at 29ea9b08a):
- 3.4 resolution table :237-244, SPAN rows FIRST: span-pending -> kept whatever its checker state (RES_MODE=rev1).
  RES_MODE=literal keeps rev 0's order (the r125 F1 defect) as the mutated arm.
- 3.4 SPAN TEST :233: span checker accepting XOR pol=out -> drop and pass, else die.
- 2.1 table :134-137, first-match: a lookaround whose body is a set of single characters is `ctx-node` -> A_CTX,
  which reads the SUBJECT's adjacent byte (today's context atom: the previous byte / the per-upcoming-atom views,
  "In one page" :80); a bounded multi-character body is `product`: lookahead = an UPCOMING obligation (3.4),
  lookbehind = a CONSUMED-side checker over the bytes already read (gchk, primed from before `from`, 3.6), modelled
  as the body's suffix DFA over subject[:pos].
- 1.3 :119 operand-context, the anchors half: a SPAN checker's body is built with START/END views at the SPAN pair's
  points (pgraph's region_dfa with ^ $ \\A \\z \\Z as the stretch's ends). The HOST's anchors: rev 1 states the same
  rule (:119) but no construction; HOST_ANCHOR=subject lowers them in place (a context view on the subject,
  the host lowering in place, :188), HOST_ANCHOR=stretch models `$` as "the host's exit comes next" (a pseudo
  obligation 'E' that dies on any byte and is dropped at its SPAN TEST) -- the stated intent.
- 7.2 :474 the formability query, LITERAL: "exists a thread at a SPAN TEST with a non-span obligation pending, or a
  CONSUMED-side checker or A_CTX crossed before the host's first byte" -> operand-context compile error.
- END view :246; ACCEPT/priority :250-258 forward rows; forward subsumption :262 (rev 1: WHATEVER their dist).
"""
import os, sys
T = os.environ["PTREE"]
sys.path.insert(0, os.path.join(T, "docs/dev/lanes/predgraph1_evidence"))
_a = sys.argv; sys.argv = [sys.argv[0]]
import pgraph as P
sys.argv = _a
RES_MODE = os.environ.get("RES_MODE", "rev1")
HOST_ANCHOR = os.environ.get("HOST_ANCHOR", "subject")
SUBSUME = os.environ.get("SUBSUME", "1") == "1"
SUBRULE = os.environ.get("SUBRULE", "rev1")   # rev0: also require equal dist (rev 0 :192, the mutated arm)
NODIST = [False]          # WHOLE-mode state counting: `dist` absent (F8 (i))
SUBJ = [None]             # the subject (A_CTX and consumed-side checkers read it); None = unknown (the query)
QFLAG = []                # formability query hits

class Die(Exception): pass
class OperandContext(Exception): pass

class Machine:
    def __init__(self):
        self.n = P.NFA(); self.chk = []; self.lb = {}; self.ctxset = {}
    def add_chk(self, d, kind):
        self.chk.append((d, kind)); return len(self.chk) - 1

def lit(text, flags="", ci=False):
    env = P.Env(); f = env.file("prog", i=ci); P.CUR_ENV[0] = env
    return P.parse_literal(text, flags, f, env)

def single_set(sub):
    """the ctx-node row's evidence: the body is ONE character edge start -> final (a set of single characters)"""
    es = sub.E[sub.start]
    if len(es) == 1 and es[0][0] == "c" and es[0][2] == sub.final and not sub.E[sub.final]:
        return sub.eff[sub.start][0]
    return None

def build(expr):
    M = Machine(); n = M.n
    M.span_entry = []                                          # host entry states (after SPAN START)
    def emit(e, a, b):
        if e[0] == 'rx':
            sub = P.compile_region(e[1]); off = len(n.E)
            for es in sub.E: n.E.append([P.shift(x, off) if x[0] != 'l' else ('l',) + x[1:4] + (x[4] + off,) + x[5:] for x in es])
            n.E[a].append(('e', sub.start + off)); n.E[sub.final + off].append(('e', b))
        elif e[0] == 'seq':
            cur = a
            for k, x in enumerate(e[1:]):
                nxt = b if k == len(e) - 2 else n.st(); emit(x, cur, nxt); cur = nxt
        elif e[0] == 'and':
            host, (breg, neg) = e[1], e[2]
            if RES_MODE == 'literal':
                d = P.determinize(P.compile_region(breg)).minimize() if hasattr(P.DFA, 'minimize') else P.determinize(P.compile_region(breg))
            else:
                d = P.region_dfa(breg, world_all=False)            # 1.3/3.3: START/END views at the SPAN pair's points
            k = M.add_chk(d, 'S')
            s1, s2 = n.st(), n.st()
            n.E[a].append(('ss', k, neg, s1)); M.span_entry.append(s1)
            emit(host, s1, s2)
            n.E[s2].append(('st', k, neg, b))
    n.start, n.final = n.st(), n.st()
    emit(expr, n.start, n.final)
    lid = {}
    for es in n.E:
        for x in es:
            if x[0] == 'l':
                sub, ahead = x[1], x[2]
                S = single_set(sub)
                if S is not None and RES_MODE != 'literal_noctx':
                    M.ctxset[id(sub)] = S                         # row `ctx-node` -> A_CTX
                elif ahead:
                    if id(sub) not in lid: lid[id(sub)] = M.add_chk(P.look_dfa(sub, True), 'L')
                else:
                    M.lb[id(sub)] = P.look_dfa(sub, False)        # row `product`, consumed side: Sigma*.X
    M.lid = lid
    n.recache()
    return M

def resolve(M, obl):
    out = set()
    for ob in obl:
        kind, k, q, pol = ob
        if kind == 'E': out.add(ob); continue                    # host `$` pseudo obligation (HOST_ANCHOR=stretch)
        d = M.chk[k][0]
        acc, dead = d.acc[q], d.dead[q]
        if RES_MODE == 'rev1die' and kind == 'S' and dead and pol: raise Die()   # mutated arm: r125's spanfirst (dies early)
        if RES_MODE != 'literal' and kind == 'S':
            out.add(ob); continue                                 # rev 1 :239 span-pending | any | kept
        if pol and acc: continue
        if pol and dead: raise Die()
        if (not pol) and acc: raise Die()
        if (not pol) and dead: continue
        out.add(ob)
    return frozenset(out)

ACCEPT = 'ACC'
WORD = set(map(ord, "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"))

def subj_ok_ctx(S, ahead, neg, pos):
    s = SUBJ[0]
    if s is None: return None                                     # unknown subject (the query): both
    if ahead: hit = pos < len(s) and P.sym(s[pos]) in S
    else: hit = pos > 0 and P.sym(s[pos - 1]) in S
    return hit != neg

def subj_ok_asrt(k, pos):
    s = SUBJ[0]
    if s is None: return None
    n = len(s)
    if k == 'A': return pos == 0
    if k == 'z': return pos == n
    if k == 'Z': return pos == n or (pos == n - 1 and s[pos] == "\n")
    if k in 'bB':
        l = pos > 0 and ord(s[pos - 1]) in WORD; r = pos < n and ord(s[pos]) in WORD
        return (l != r) == (k == 'b')
    raise Die("asrt %s not modelled" % k)

def lb_ok(d, neg, pos):
    s = SUBJ[0]
    if s is None: return None
    q = d.q0
    for ch in s[:pos]: q = d.step(q, P.sym(ch))
    return d.acc[q] != neg

def closure(M, seeds, pos, n_end, prune=True):
    n = M.n
    out, seen = [], set()
    certain = None
    def walk(s, obl, dist, st, fresh):
        nonlocal certain
        if certain is not None: return
        key = (s, obl, dist)
        if key in seen: return
        seen.add(key)
        if s == n.final:
            ob = obl
            if pos == n_end:
                o2 = set()
                for (kind, k, q, pol) in ob:
                    if kind == 'S': o2.add((kind, k, q, pol)); continue
                    if kind == 'E': continue
                    if pol: return
                ob = frozenset(o2)
            if not ob:
                if not prune: out.append(('CERT', st, pos - (dist or 0))); return
                certain = (st, pos - (dist or 0)); return
            out.append((ACCEPT, ob, 0 if dist is None else dist, st))
            return
        for x in n.E[s]:
            t = x[0]
            if t == 'e': walk(x[1], obl, dist, st, fresh)
            elif t == 't': walk(x[3], obl, dist, st, fresh)
            elif t == 'ls': walk(x[2], obl, dist, st, fresh)
            elif t == 'lb': walk(x[2], obl, dist, st, fresh); walk(x[3], obl, dist, st, fresh)
            elif t == 'a':
                if fresh and x[1] in 'bB': QFLAG.append(("A_CTX \\%s crossed before the host's first byte" % x[1]))
                if HOST_ANCHOR == 'stretch' and fresh is not None and x[1] in ('Z', 'z'):
                    walk(x[2], obl | {('E', -1, 0, True)}, dist, st, fresh); continue
                ok = subj_ok_asrt(x[1], pos)
                if ok is None or ok: walk(x[2], obl, dist, st, fresh)
            elif t == 'l':
                sub, ahead, neg = x[1], x[2], x[3]
                if id(sub) in M.ctxset:                           # A_CTX (row ctx-node)
                    if fresh: QFLAG.append("A_CTX crossed before the host's first byte")
                    ok = subj_ok_ctx(M.ctxset[id(sub)], ahead, neg, pos)
                    if ok is None or ok: walk(x[4], obl, dist, st, fresh)
                elif not ahead:                                   # CONSUMED-side checker (gchk)
                    if fresh: QFLAG.append("consumed-side checker crossed before the host's first byte")
                    ok = lb_ok(M.lb[id(sub)], neg, pos)
                    if ok is None or ok: walk(x[4], obl, dist, st, fresh)
                else:                                             # UPCOMING obligation
                    k = M.lid[id(sub)]
                    try: o2 = resolve(M, obl | {('L', k, M.chk[k][0].q0, not neg)})
                    except Die: continue
                    walk(x[4], o2, dist, st, fresh)
            elif t == 'ss':
                k = x[1]
                try: o2 = resolve(M, obl | {('S', k, M.chk[k][0].q0, not x[2])})
                except Die: continue
                walk(x[3], o2, dist, st, True)
            elif t == 'st':
                k = x[1]
                pend = [o for o in obl if o[0] == 'L']
                if pend: QFLAG.append("a non-span obligation pending at SPAN TEST")
                mine = [o for o in obl if o[0] == 'S' and o[1] == k]
                if not mine: walk(x[3], obl, dist, st, None); continue
                o = mine[0]
                if M.chk[k][0].acc[o[2]] != (not o[3]):
                    rest = frozenset(ob for ob in obl if ob != o and ob[0] != 'E')
                    walk(x[3], rest, dist, st, None)
            elif t == 'c':
                out.append((s, obl, dist, st, x, fresh))
    for sd in seeds:
        s, obl, dist, st = sd[:4]
        fresh = sd[4] if len(sd) > 4 else None
        if s == ACCEPT:
            if certain is None and (s, obl, dist) not in seen:
                seen.add((s, obl, dist))
                ob = obl
                if pos == n_end:
                    dead = any(kind == 'L' and pol for (kind, k, q, pol) in ob)
                    if dead: continue
                    ob = frozenset(o for o in ob if o[0] == 'S')
                if not ob:
                    if not prune: out.append(('CERT', st, pos - dist))
                    else: certain = (st, pos - dist)
                else: out.append((ACCEPT, ob, dist, st))
            continue
        walk(s, obl, dist, st, fresh)
        if certain is not None: break
    if SUBSUME:                                                   # rev 1 :262 forward: WHATEVER their dist
        kept = []
        for th in out:
            s, obl = th[0], th[1]
            if any(k[0] == s and k[1] <= obl and (SUBRULE != 'rev0' or k[2] == th[2]) for k in kept): continue
            kept.append(th)
        out = kept
    return out, certain

def stepobl(M, obl, c):
    o = set()
    for (kind, k, q, pol) in obl:
        if kind == 'E': raise Die()                              # host `$`: a byte after it leaves the stretch
        o.add((kind, k, M.chk[k][0].step(q, c), pol))
    return o

def step(M, threads, c, pos):
    seeds = []
    for th in threads:
        if th[0] == ACCEPT:
            s, obl, dist, st = th
            try: seeds.append((ACCEPT, resolve(M, frozenset(stepobl(M, obl, c))), 0 if NODIST[0] else dist + 1, st))
            except Die: pass
            continue
        s, obl, dist, st, x, fresh = th
        if c in x[1].eff():
            try: o2 = resolve(M, frozenset(stepobl(M, obl, c)))
            except Die: continue
            seeds.append((x[2], o2, dist, st, False if fresh is not None else None))
    return seeds

def run(M, s, anchored=False, start=0):
    SUBJ[0] = s
    syms = [P.sym(ch) for ch in s]; n_end = len(s)
    threads, restart, rec, pos = [], True, None, start
    while True:
        seeds = threads
        if restart and (not anchored or pos == start):
            seeds = seeds + [(M.n.start, frozenset(), None, pos, None)]
        threads, certain = closure(M, seeds, pos, n_end)
        if certain is not None:
            rec = certain; restart = False
        if anchored: restart = False
        if pos == n_end or (not threads and not restart): break
        threads = step(M, threads, syms[pos], pos); pos += 1
    return rec

def findall(M, s):
    out, pos = [], 0
    while pos <= len(s):
        m = run(M, s, False, pos)
        if not m: break
        out.append(m); pos = m[1] + (1 if m[1] == m[0] else 0)
    return out

def wholerun(M, s):
    SUBJ[0] = s
    syms = [P.sym(ch) for ch in s]; n_end = len(s)
    threads, _ = closure(M, [(M.n.start, frozenset(), None, 0, None)], 0, n_end, prune=False)
    hit = any(t[0] == 'CERT' and t[2] == n_end for t in threads)
    pos = 0
    while pos < n_end:
        threads = step(M, [t for t in threads if t[0] != 'CERT'], syms[pos], pos); pos += 1
        threads, _ = closure(M, threads, pos, n_end, prune=False)
        hit = hit or any(t[0] == 'CERT' and t[2] == n_end for t in threads)
    return hit

def formability(M, cap=20000):
    """7.2's query, literal, over the reachable thread lists (subject unknown: A_CTX/anchors/lookbehinds pass)."""
    SUBJ[0] = None; del QFLAG[:]
    count_states(M, cap=cap)
    if QFLAG: raise OperandContext(QFLAG[0])

def count_states(M, cap=200000, whole=False):
    """subset construction over thread lists; whole=True drops `dist` (F8 (i)); start threads injected at every
    position for a SEARCHED machine (unanchored)."""
    SUBJ[0] = None
    sets = []
    for s, es in enumerate(M.n.E):
        for x in es:
            if x[0] == 'c': sets.append(x[1].eff())
    for d, _ in M.chk: sets.extend(d.blocks)
    reps = [next(iter(b)) for b in P.partition(sets)]
    BIG = 10**9
    NODIST[0] = whole
    def norm(ths): return tuple(('CERT',) if t[0] == 'CERT' else (t[0], t[1], 0 if whole else t[2]) if t[0] == ACCEPT else (t[0], t[1], t[2], id(t[4])) for t in ths)
    th0, c0 = closure(M, [(M.n.start, frozenset(), None, 0, None)], 0, BIG, prune=not whole)
    start = (norm(th0), c0 is not None)
    ids = {start: 0}; todo = [(start, th0)]
    try:
        while todo:
            key, ths = todo.pop()
            for c in reps:
                sd = step(M, [t for t in ths if t[0] != 'CERT'], c, 0)
                if not whole: sd = sd + [(M.n.start, frozenset(), None, 1, None)]
                th2, c2 = closure(M, sd, 1, BIG, prune=not whole)
                if whole: th2 = [t for t in th2 if t[0] != 'CERT']
                k2 = (norm(th2), c2 is not None)
                if k2 not in ids:
                    ids[k2] = len(ids); todo.append((k2, th2))
                    if len(ids) > cap: return None
        return len(ids)
    finally:
        NODIST[0] = False
