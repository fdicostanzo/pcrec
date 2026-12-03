"""predmodel.py (adopted 2026-12-01 by lane graphdesign5 from r136's `design_rev3.py`,
docs/dev/reviews/2026-12-01-r136-gfdesign-pred4/; rules and defaults unchanged, one arm added):
  PEEK_LIFE=scope -- graph_form.md REV 4's rule [r136 K1]: a PEEK-read member lives to the end of its scope and is
  then dropped (the host `^`/`\\A` member at its SPAN TEST, as `drop`), never counts toward ACCEPT's "obl empty"
  test, and re-entering a span starts a fresh member (any older member of that checker is removed at SPAN START).
  The defaults ARE rev 4's rule (PEEK_MODE=member PEEK_LIFE=scope, r137 J2). r137 J1 (applied, keyed): the INNERMOST
  span claims a host `^` and a PEEK reads only its own checker's member (graph_form.md 1.3). `keep` (+ PEEK_READ=all) is kept as rev 3's plant.
  (`verdict` and `0`, 7.5's other PEEK members, are not modelled here: hand-worked.)
Original header follows.
design_rev3.py -- critic r136 (light re-check, predicate needs): graph_form.md REV 3's stated rules, implemented
FROM THE TEXT as a thread simulation. Copied from r134's design_rev2.py and updated where rev 3 changed a rule; every
rev 2 arm is kept so the r134 runs reproduce. Line cites are to graph_form_rev3.md (bc3fca12a, 726 lines).

Rev 3 changes implemented:
- 3.4 :322 the PEEK row FIRST: "span-pending, PEEK-read ... dead -> kept ... never a thread death" and :323-324 the two
  dead rows restricted to TESTED span obligations (the SPAN checker, the host `$`/`\\z`/`\\Z` member).
  PEEK_MODE (default 'member' with PEEK_LIFE 'scope', rev 4's rule, since r137 J2; 'exempt' was the default before):
    exempt : r134's arm, rev 3's rule as r134 modelled it: the host `^` holds iff no byte since START (no member kept).
    member : rev 3's TEXT read literally (1.3 :160): a PEEK-read member (chk, state) is ADDED at SPAN START, steps on
             each byte, is KEPT when dead (3.4 :322), and the `^` PEEK reads it. Rev 3 does not state the member's
             lifetime, so PEEK_LIFE picks it: drop = removed at its SPAN TEST (r134's span arm did this);
             keep = rev 3's "kept" with no removal rule (it survives its SPAN TEST). PEEK_READ picks what a PEEK reads
             when a thread carries more than one member of the same checker (possible only under keep):
             any = holds if any member is in its start state; all = holds only if every one is.
    span   : rev 2's rule (the member under the pol=in dead row), the r134 arm.
- 7.2 :619 query wording (SPAN members not readers): unchanged rule, r134's model already implemented it.
- 3.4 :345 / 7.2 :621 WHOLE: the WHOLE build `(?:P)\\z`, end anchor inside: `wholein()` (the drivers now print it
  as WHOLE); `anchored_post()` (rev 2's 7.2 shape) and `wholerun()` (r125's post-filter) kept as plants.
- New construct ('plus', e) (a host loop around an expression, e.g. around a spliced `${... & ...}`), used by the
  lifetime witnesses.
Everything else (2.1 rows, the reach query, SPAN TEST, END view, ACCEPT/priority, subsumption) is rev 2's text,
unchanged in rev 3 at :319-357 and :619 (checked by reading).
"""
import os, sys
T = os.environ["PTREE"]
sys.path.insert(0, os.path.join(T, "docs/dev/lanes/predgraph1_evidence"))
_a = sys.argv; sys.argv = [sys.argv[0]]
import pgraph as P
sys.argv = _a
RES_MODE = os.environ.get("RES_MODE", "rev2")
HOST_ANCHOR = os.environ.get("HOST_ANCHOR", "rev2")
PEEK_MODE = os.environ.get("PEEK_MODE", "member")   # r137 J2: the defaults are rev 4's rule
PEEK_LIFE = os.environ.get("PEEK_LIFE", "scope")
PEEK_READ = os.environ.get("PEEK_READ", "any")
QUERY = os.environ.get("QUERY", "rev2")
SUBSUME = os.environ.get("SUBSUME", "1") == "1"
SUBRULE = os.environ.get("SUBRULE", "rev1")
NODIST = [False]
SUBJ = [None]
QFLAG = []
WHOLE_IN = [False]
NORMFRESH = os.environ.get("NORMFRESH", "1") == "1"   # 0: state key without bytes-since-START (r130's counting)

class Die(Exception): pass
class OperandContext(Exception): pass

class Machine:
    def __init__(self):
        self.n = P.NFA(); self.chk = []; self.lb = {}; self.lbreach = {}; self.ctxset = {}; self.peek = set(); self.peekof = {}
        self.capb = 1
    def add_chk(self, d, kind):
        self.chk.append((d, kind)); return len(self.chk) - 1

def lit(text, flags="", ci=False):
    env = P.Env(); f = env.file("prog", i=ci); P.CUR_ENV[0] = env
    return P.parse_literal(text, flags, f, env)

def single_set(sub):
    es = sub.E[sub.start]
    if len(es) == 1 and es[0][0] == "c" and es[0][2] == sub.final and not sub.E[sub.final]:
        return sub.eff[sub.start][0]
    return None

def maxw(sub):
    """the body's maximum width in characters (the BEFORE reach of a lookbehind, bytes = characters here)"""
    memo, onstk = {}, set()
    def go(s):
        if s == sub.final: return 0
        if s in memo: return memo[s]
        if s in onstk: return 10**6
        onstk.add(s); best = -10**9
        for e in sub.E[s]:
            if e[0] == 'c': best = max(best, 1 + go(e[2]))
            elif e[0] in ('e',): best = max(best, go(e[1]))
            elif e[0] in ('t',): best = max(best, go(e[3]))
            elif e[0] in ('ls',): best = max(best, go(e[2]))
            elif e[0] in ('lb',): best = max(best, go(e[2]), go(e[3]))
            elif e[0] in ('a', 'r', 'x'): best = max(best, go(e[-1]))
            elif e[0] == 'l': best = max(best, go(e[4]))
        onstk.discard(s); memo[s] = best; return best
    return go(sub.start)

def build(expr):
    M = Machine(); n = M.n
    def emit(e, a, b):
        if e[0] == 'rx':
            sub = P.compile_region(e[1]); off = len(n.E)
            for es in sub.E: n.E.append([P.shift(x, off) if x[0] != 'l' else ('l',) + x[1:4] + (x[4] + off,) + x[5:] for x in es])
            n.E[a].append(('e', sub.start + off)); n.E[sub.final + off].append(('e', b))
        elif e[0] == 'seq':
            cur = a
            for k, x in enumerate(e[1:]):
                nxt = b if k == len(e) - 2 else n.st(); emit(x, cur, nxt); cur = nxt
        elif e[0] == 'plus':
            m = n.st(); emit(e[1], a, m); n.E[m].append(('e', a)); n.E[m].append(('e', b))   # greedy: loop back first
        elif e[0] == 'and':
            host, (breg, neg) = e[1], e[2]
            if RES_MODE == 'literal':
                d = P.determinize(P.compile_region(breg))
            else:
                d = P.region_dfa(breg, world_all=False)
            k = M.add_chk(d, 'S')
            s1, s2 = n.st(), n.st()
            n.E[a].append(('ss', k, neg, s1))
            lo = len(n.E)
            emit(host, s1, s2)
            for s in range(lo, len(n.E)):
                for x in n.E[s]:
                    if x[0] == 'a' and x[1] == 'A' and id(x) not in M.peekof: M.peek.add(k); M.peekof[id(x)] = k   # r137 J1: the INNERMOST span claims its host `^`
            n.E[s2].append(('st', k, neg, b))
    n.start, n.final = n.st(), n.st()
    emit(expr, n.start, n.final)
    lid = {}
    for es in n.E:
        for x in es:
            if x[0] == 'l':
                sub, ahead = x[1], x[2]
                S = single_set(sub)
                if S is not None:
                    M.ctxset[id(sub)] = S
                elif ahead:
                    if id(sub) not in lid: lid[id(sub)] = M.add_chk(P.look_dfa(sub, True), 'L')
                else:
                    M.lb[id(sub)] = P.look_dfa(sub, False)
                    M.lbreach[id(sub)] = maxw(sub); M.capb = max(M.capb, M.lbreach[id(sub)])
    M.lid = lid
    n.recache()
    return M

def resolve(M, obl):
    out = set()
    for ob in obl:
        kind, k, q, pol = ob
        if kind in ('E', 'U'): out.add(ob); continue
        if kind == 'P':
            if q == 1 and PEEK_MODE == 'span' and RES_MODE == 'rev2': raise Die()   # N6 pol=in dead row on the PEEK member
            out.add(ob); continue
        d = M.chk[k][0]
        acc, dead = d.acc[q], d.dead[q]
        if RES_MODE == 'rev2' and kind == 'S':
            if dead and pol: raise Die()                       # :294
            if dead and not pol: continue                      # :295 DISCHARGED
            out.add(ob); continue                              # :296
        if RES_MODE == 'rev1' and kind == 'S':
            out.add(ob); continue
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
    if s is None: return None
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
    query = SUBJ[0] is None
    def upcoming(obl, fresh):
        return obl | {('U', -1, 1, True)} if (query and fresh is not None and QUERY == 'rev2') else obl
    def walk(s, obl, dist, st, fresh):
        nonlocal certain
        if certain is not None: return
        key = (s, obl, dist, fresh)
        if key in seen: return
        seen.add(key)
        if s == n.final:
            if WHOLE_IN[0] and pos != n_end: return            # :316 the end anchor inside, before N_ACCEPT
            ob = obl
            if pos == n_end:
                o2 = set()
                for (kind, k, q, pol) in ob:
                    if kind == 'S': o2.add((kind, k, q, pol)); continue
                    if kind in ('E', 'U', 'P'): continue
                    if pol: return
                ob = frozenset(o2)
            if PEEK_LIFE == 'scope': ob = frozenset(o for o in ob if o[0] != 'P')   # rev 4 [r136 K1]: never counts toward "obl empty"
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
                k = x[1]
                if k in 'bB':
                    if QUERY == 'rev1':
                        if fresh == 0: QFLAG.append("A_CTX \\%s crossed before the host's first byte" % k)
                        ob2 = obl
                    else:
                        if fresh is not None and fresh < 1: QFLAG.append("\\%s: consumed side, 0 bytes since START < before reach 1" % k)
                        ob2 = upcoming(obl, fresh)
                    ok = subj_ok_asrt(k, pos)
                    if ok is None or ok: walk(x[2], ob2, dist, st, fresh)
                    continue
                if HOST_ANCHOR in ('stretch', 'rev2') and fresh is not None and k in ('Z', 'z'):
                    walk(x[2], obl | {('E', -1, 0, True)}, dist, st, fresh); continue
                if HOST_ANCHOR == 'rev2' and fresh is not None and k == 'A':
                    if PEEK_MODE == 'span':
                        if any(o[0] == 'P' and o[2] == 0 for o in obl): walk(x[2], obl, dist, st, fresh)
                    elif PEEK_MODE == 'member':
                        mem = [o for o in obl if o[0] == 'P' and o[1] == M.peekof.get(id(x))]   # r137 J1: a PEEK reads its own checker's member
                        ok = any(o[2] == 0 for o in mem) if PEEK_READ == 'any' else (bool(mem) and all(o[2] == 0 for o in mem))
                        if ok: walk(x[2], obl, dist, st, fresh)
                    else:
                        if fresh == 0: walk(x[2], obl, dist, st, fresh)
                    continue
                ok = subj_ok_asrt(k, pos)
                if ok is None or ok: walk(x[2], obl, dist, st, fresh)
            elif t == 'l':
                sub, ahead, neg = x[1], x[2], x[3]
                if id(sub) in M.ctxset:                           # A_CTX (row ctx-node)
                    ob2 = obl
                    if QUERY == 'rev1':
                        if fresh == 0: QFLAG.append("A_CTX crossed before the host's first byte")
                    else:
                        if ahead: ob2 = upcoming(obl, fresh)
                        elif fresh is not None and fresh < 1: QFLAG.append("A_CTX (behind): 0 bytes since START < before reach 1")
                    ok = subj_ok_ctx(M.ctxset[id(sub)], ahead, neg, pos)
                    if ok is None or ok: walk(x[4], ob2, dist, st, fresh)
                elif not ahead:                                   # CONSUMED-side checker
                    if QUERY == 'rev1':
                        if fresh == 0: QFLAG.append("consumed-side checker crossed before the host's first byte")
                    else:
                        r = M.lbreach[id(sub)]
                        if fresh is not None and fresh < r: QFLAG.append("consumed-side checker: %d bytes since START < before reach %d" % (fresh, r))
                    ok = lb_ok(M.lb[id(sub)], neg, pos)
                    if ok is None or ok: walk(x[4], obl, dist, st, fresh)
                else:                                             # UPCOMING obligation
                    k = M.lid[id(sub)]
                    try: o2 = resolve(M, obl | {('L', k, M.chk[k][0].q0, not neg)})
                    except Die: continue
                    walk(x[4], o2, dist, st, fresh)
            elif t == 'ss':
                k = x[1]
                add = {('S', k, M.chk[k][0].q0, not x[2])}
                if HOST_ANCHOR == 'rev2' and PEEK_MODE in ('span', 'member') and k in M.peek: add.add(('P', k, 0, True))
                base0 = frozenset(o for o in obl if not (o[0] == 'P' and o[1] == k)) if PEEK_LIFE == 'scope' else obl   # rev 4 [r136 K1]: re-entry = a fresh member
                try: o2 = resolve(M, base0 | add)
                except Die: continue
                walk(x[3], o2, dist, st, 0)
            elif t == 'st':
                k = x[1]
                pend = [o for o in obl if o[0] in ('L', 'U')]
                if pend: QFLAG.append("an upcoming reader (%s) still unresolved at SPAN TEST" % ("obligation" if any(o[0] == 'L' for o in pend) else "A_CTX after half / \\b after byte"))
                mine = [o for o in obl if o[0] == 'S' and o[1] == k]
                base = frozenset(ob for ob in obl if ob[0] not in ('E', 'U') and not (ob[0] == 'P' and ob[1] == k and not (PEEK_MODE == 'member' and PEEK_LIFE == 'keep')))
                if not mine: walk(x[3], base, dist, st, None); continue
                o = mine[0]
                if M.chk[k][0].acc[o[2]] != (not o[3]):
                    walk(x[3], frozenset(ob for ob in base if ob != o), dist, st, None)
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
                if PEEK_LIFE == 'scope': ob = frozenset(o for o in ob if o[0] != 'P')   # rev 4 [r136 K1]
                if not ob:
                    if not prune: out.append(('CERT', st, pos - dist))
                    else: certain = (st, pos - dist)
                else: out.append((ACCEPT, ob, dist, st))
            continue
        walk(s, obl, dist, st, fresh)
        if certain is not None: break
    if SUBSUME:
        kept = []
        for th in out:
            s, obl = th[0], th[1]
            fr = th[5] if len(th) > 5 else None
            if any(k[0] == s and k[1] <= obl and (SUBRULE != 'rev0' or k[2] == th[2]) and (len(k) <= 5 or k[5] == fr) for k in kept): continue
            kept.append(th)
        out = kept
    return out, certain

def stepobl(M, obl, c):
    o = set()
    for (kind, k, q, pol) in obl:
        if kind == 'E': raise Die()
        if kind == 'U':
            if q > 1: o.add((kind, k, q - 1, pol))
            continue
        if kind == 'P': o.add((kind, k, 1, pol)); continue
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
            seeds.append((x[2], o2, dist, st, None if fresh is None else min(fresh + 1, M.capb)))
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
    """r125/r130's WHOLE evaluation: prune OFF, every certain accept whose end is n (an end post-filter)."""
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

def wholein(M, s):
    """3.4's WHOLE row (:316): the end anchor inside the machine before N_ACCEPT, the pruning forward machine run
    anchored at 0 (subsumption on, as stated)."""
    WHOLE_IN[0] = True
    try:
        r = run(M, s, anchored=True)
    finally:
        WHOLE_IN[0] = False
    return r is not None and r[0] == 0 and r[1] == len(s)

def anchored_post(M, s):
    """7.2 :581's final-pattern WHOLE: the SEARCHED artifact's anchored entry, its end compared with n afterwards."""
    r = run(M, s, anchored=True)
    return r is not None and r[1] == len(s)

def formability(M, cap=20000):
    SUBJ[0] = None; del QFLAG[:]
    count_states(M, cap=cap)
    if QFLAG: raise OperandContext(QFLAG[0])

def count_states(M, cap=200000, whole=False):
    SUBJ[0] = None
    sets = []
    for s, es in enumerate(M.n.E):
        for x in es:
            if x[0] == 'c': sets.append(x[1].eff())
    for d, _ in M.chk: sets.extend(d.blocks)
    reps = [next(iter(b)) for b in P.partition(sets)]
    BIG = 10**9
    NODIST[0] = whole
    def norm(ths): return tuple(('CERT',) if t[0] == 'CERT' else (t[0], t[1], 0 if whole else t[2]) if t[0] == ACCEPT else (t[0], t[1], t[2], id(t[4]), t[5] if NORMFRESH else 0) for t in ths)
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
