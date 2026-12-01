"""Literal model of graph_form.md Part 3 (rev 0) rules, forward + reverse search.

Implements, as written: N_CHK sides (3.1), payload (obl set, dist) + gchk (3.2),
closure arm table / resolution table / END-view rule / ACCEPT+priority table with
tentative accepts and shadow / subsumption (3.4), priming (3.6).
Readings where the text is silent are parameters (see Opts).

PROVENANCE: written by r126's SIMULATE critic (docs/dev/reviews/2026-12-01-r126-graphform/SIMULATE.md),
copied from its scratch by lane graphdesign2 (2026-12-01) and extended, never softened: Opts.rev1 (rev 1's
direction-columned subsumption, graph_form.md 3.4) and Opts.rev_prime (a plant: reverse priming skipped), Opts.rev_nonew=False (a plant: the
RESOLVE twin admits new accepts below `from`; the start filter `st < frm` then applies per state).
rev 1's rules = rev1=True rev_scan=min rev_accept=min rev_lower=past (graph_form.md 3.9).
Rev 3 additions (lane graphdesign4, 2026-12-01; no default changes): Machine(..., anchored=) builds the UNWRAPPED
forward NFA of the match-here `Job.adfa` / retry `Job.nedfa` (r133 SEEDS' copy, adopted); the token `\\z` parses to
an end-of-subject assertion node 'eos' that passes only in the END view (r134 M3's WHOLE build, `(?:P)\\z`).
No committed pool holds `\\z`, so every earlier run is unchanged.
"""
import itertools, sys

# ---------------- parser ----------------
class P:
    def __init__(s, t): s.t, s.i = t, 0
    def peek(s): return s.t[s.i] if s.i < len(s.t) else None
    def eat(s, c=None):
        ch = s.t[s.i]
        if c is not None and ch != c: raise ValueError('expected %s at %d' % (c, s.i))
        s.i += 1; return ch

ALLCH = None  # filled per alphabet

def parse(t):
    p = P(t); n = alt(p)
    if p.peek() is not None: raise ValueError('trailing at %d' % p.i)
    return n

def alt(p):
    br = [seq(p)]
    while p.peek() == '|': p.eat(); br.append(seq(p))
    return br[0] if len(br) == 1 else ('alt', br)

def seq(p):
    it = []
    while p.peek() not in (None, '|', ')'): it.append(quant(p))
    return ('cat', it)

def quant(p):
    a = atom(p)
    while True:
        c = p.peek()
        if c in ('*', '+', '?'):
            p.eat(); lo, hi = {'*': (0, None), '+': (1, None), '?': (0, 1)}[c]
        elif c == '{':
            j = p.t.index('}', p.i); body = p.t[p.i + 1:j]; p.i = j + 1
            if ',' in body:
                x, y = body.split(','); lo = int(x); hi = int(y) if y else None
            else: lo = hi = int(body)
        else: return a
        greedy = True
        if p.peek() == '?': p.eat(); greedy = False
        a = ('rep', a, lo, hi, greedy)

def atom(p):
    c = p.eat()
    if c == '(':
        if p.t.startswith('?:', p.i): p.i += 2; k = None
        elif p.t.startswith('?=', p.i): p.i += 2; k = (False, False)
        elif p.t.startswith('?!', p.i): p.i += 2; k = (False, True)
        elif p.t.startswith('?<=', p.i): p.i += 3; k = (True, False)
        elif p.t.startswith('?<!', p.i): p.i += 3; k = (True, True)
        else: k = None
        b = alt(p); p.eat(')')
        if k is None: return b
        return ('look', k[0], k[1], b)
    if c == '.': return ('chars', None)
    if c == '[':
        neg = False
        if p.peek() == '^': p.eat(); neg = True
        s = set(); first = True
        while p.peek() != ']' or first:
            first = False
            x = p.eat()
            if p.peek() == '-' and p.t[p.i + 1] != ']':
                p.eat(); y = p.eat(); s |= {chr(k) for k in range(ord(x), ord(y) + 1)}
            else: s.add(x)
        p.eat(']')
        return ('chars', ('neg' if neg else 'pos', frozenset(s)))
    if c == '\\':
        c = p.eat()
        if c == 'z': return ('eos',)   # rev 3: end-of-subject assertion (r134 M3's WHOLE build)
    return ('chars', ('pos', frozenset([c])))

def chset(spec, A):
    if spec is None: return frozenset(A)
    k, s = spec
    return frozenset(s & set(A)) if k == 'pos' else frozenset(set(A) - s)

def rev_ast(n):
    k = n[0]
    if k == 'cat': return ('cat', [rev_ast(x) for x in reversed(n[1])])
    if k == 'alt': return ('alt', [rev_ast(x) for x in n[1]])
    if k == 'rep': return ('rep', rev_ast(n[1]), n[2], n[3], n[4])
    if k == 'look': return ('look', n[1], n[2], n[3])  # body reversed at checker build
    return n

def has_look(n):
    k = n[0]
    if k == 'look': return True
    if k in ('cat', 'alt'): return any(has_look(x) for x in n[1])
    if k == 'rep': return has_look(n[1])
    return False

def cwmax(n):
    k = n[0]
    if k == 'chars': return 1
    if k == 'cat':
        t = 0
        for x in n[1]:
            w = cwmax(x)
            if w is None: return None
            t += w
        return t
    if k == 'alt':
        ws = [cwmax(x) for x in n[1]]
        return None if None in ws else max(ws)
    if k == 'rep':
        w = cwmax(n[1])
        if n[3] is None: return 0 if w == 0 else None
        return None if w is None else w * n[3]
    if k == 'look': return 0
    if k == 'eos': return 0

# ---------------- NFA ----------------
class NFA:
    def __init__(s): s.n = []
    def new(s, *a): s.n.append(list(a)); return len(s.n) - 1

def build(nfa, node, nxt, A, looks):
    k = node[0]
    if k == 'chars': return nfa.new('char', chset(node[1], A), nxt)
    if k == 'cat':
        for x in reversed(node[1]): nxt = build(nfa, x, nxt, A, looks)
        return nxt
    if k == 'alt': return nfa.new('split', [build(nfa, b, nxt, A, looks) for b in node[1]])
    if k == 'rep':
        _, x, lo, hi, g = node
        if hi is None:
            L = nfa.new('split', [])
            b = build(nfa, x, L, A, looks)
            nfa.n[L][1] = [b, nxt] if g else [nxt, b]
            tail = L
        else:
            tail = nxt
            for _ in range(hi - lo):
                sp = nfa.new('split', [])
                b = build(nfa, x, tail, A, looks)
                nfa.n[sp][1] = [b, nxt] if g else [nxt, b]
                tail = sp
                # nested optional: x(x(x)?)? -- exit always to nxt
        for _ in range(lo): tail = build(nfa, x, tail, A, looks)
        return tail
    if k == 'look':
        cid = len(looks); looks.append(node)
        return nfa.new('chk', cid, nxt)
    if k == 'eos': return nfa.new('eos', nxt)
    raise ValueError(k)

# ---------------- checker DFAs (minimized, set semantics) ----------------
def eps_close(nfa, S):
    st = list(S); seen = set(S); acc = False
    while st:
        x = st.pop(); t = nfa.n[x]
        if t[0] == 'split':
            for o in t[1]:
                if o not in seen: seen.add(o); st.append(o)
        elif t[0] == 'acc': acc = True
    return frozenset(y for y in seen if nfa.n[y][0] == 'char'), acc

class Checker:
    """minimized complete DFA over alphabet A for body (maybe reversed), form ANCHORED/SUFFIX"""
    def __init__(s, body, reverse, suffix, A):
        if reverse: body = rev_ast(body)
        nfa = NFA(); acc = nfa.new('acc')
        start = build(nfa, body, acc, A, [])
        if suffix:
            L = nfa.new('split', [])
            anyc = nfa.new('char', frozenset(A), L)
            nfa.n[L][1] = [start, anyc]; start = L
        s0 = eps_close(nfa, [start])
        idx = {s0: 0}; Q = [s0]; tr = []
        i = 0
        while i < len(Q):
            S = Q[i]; row = {}
            for a in A:
                T = eps_close(nfa, [nfa.n[x][2] for x in S[0] if a in nfa.n[x][1]])
                if T not in idx: idx[T] = len(Q); Q.append(T)
                row[a] = idx[T]
            tr.append(row); i += 1
        accs = [q[1] for q in Q]
        # Moore minimization
        part = [1 if a else 0 for a in accs]
        while True:
            sig = {}
            newp = []
            for q in range(len(Q)):
                k = (part[q],) + tuple(part[tr[q][a]] for a in A)
                newp.append(sig.setdefault(k, len(sig)))
            if len(set(newp)) == len(set(part)): part = newp; break
            part = newp
        # renumber so start=0
        ren = {}; order = []
        def rn(b):
            if b not in ren: ren[b] = len(ren); order.append(b)
            return ren[b]
        rn(part[0])
        for q in range(len(Q)): rn(part[q])
        s.n = len(ren); s.start = 0
        s.tr = [None] * s.n; s.acc = [False] * s.n
        for q in range(len(Q)):
            b = ren[part[q]]; s.acc[b] = accs[q]
            s.tr[b] = {a: ren[part[tr[q][a]]] for a in A}
        # dead = cannot reach accept
        reach = set(b for b in range(s.n) if s.acc[b]); ch = True
        while ch:
            ch = False
            for b in range(s.n):
                if b not in reach and any(s.tr[b][a] in reach for a in A): reach.add(b); ch = True
        s.dead = [b not in reach for b in range(s.n)]

# ---------------- the machine ----------------
class Opts:
    def __init__(s, **kw):
        s.sub_dist = True         # literal: entries with different tentative dist never subsume
        s.sub_dist_fwd_only = False
        s.subsume = True          # 3.4 subsumption on
        s.rev_accept = 'first'    # reverse state's accept: 'first' certain in priority order (literal) | 'min'
        s.rev_scan = 'last'       # reverse scan: 'last' recorded wins (literal D7) | 'min' of pos+dist
        s.rev_lower = 'from'      # reverse lower bound: 'from' (today's scan; END view not reached) | 'past' (continue to from-reach, END at 0)
        s.prime_reach = True      # 3.6 priming over [from-reach, from)
        s.__dict__.update(kw)

class Machine:
    """direction 'fwd' (unanchored, prune) or 'rev' (anchored at end, no prune)"""
    def __init__(s, ast, A, direction, opts, anchored=False):
        s.A = A; s.opts = opts; s.dir = direction
        nfa = NFA(); acc = nfa.new('acc')
        looks = []
        tree = ast if direction == 'fwd' else rev_ast(ast)
        st = build(nfa, tree, acc, A, looks)
        if direction == 'fwd' and not anchored:  # anchored=True: the unwrapped adfa/nedfa NFA (r133 SEEDS)
            U = nfa.new('split', [])
            anyc = nfa.new('char', frozenset(A), U)
            nfa.n[U][1] = [st, anyc]; st = U
        s.nfa = nfa; s.start = st; s.prune = direction == 'fwd'
        s.chk = []  # per look: (side, pol, Checker, reach)
        s.cons = []  # indices of CONSUMED checkers -> gchk slot
        for i, lk in enumerate(looks):
            _, behind, neg, body = lk
            consumed = behind if direction == 'fwd' else (not behind)
            # consumed side: SUFFIX checker, read in machine direction:
            #   fwd lookbehind: Sigma*.L forward ; rev lookahead: Sigma*.rev(L) on reversed text
            # upcoming side: ANCHORED: fwd lookahead L ; rev lookbehind rev(L)
            reverse = direction == 'rev'
            ck = Checker(body, reverse, consumed, A)
            slot = None
            if consumed: slot = len(s.cons); s.cons.append(i)
            s.chk.append(('C' if consumed else 'U', 'out' if neg else 'in', ck, cwmax(body), slot))
        rs = [c[3] for c in s.chk if c[0] == 'C']
        s.reach = 10**6 if None in rs else max(rs + [0])  # unbounded: not admitted by row 3; modelled as whole-text priming
        us = [c[3] for c in s.chk if c[0] == 'U']
        s.back = 10**6 if None in us else max(us + [0])
        s.admitted = all(c[3] is not None for c in s.chk)

    # obligation helpers -------------------------------------------------
    def resolve(s, obl, at_end):
        """resolution table; returns (alive, frozenset obl)"""
        out = set()
        for (c, q, pol) in obl:
            ck = s.chk[c][2]
            if pol == 'in':
                if ck.acc[q]: continue
                if ck.dead[q]: return False, None
                if at_end: return False, None
                out.add((c, q, pol))
            else:
                if ck.acc[q]: return False, None
                if ck.dead[q]: continue
                if at_end: continue
                out.add((c, q, pol))
        return True, frozenset(out)

    def step_obl(s, obl, a):
        return frozenset((c, s.chk[c][2].tr[q][a], pol) for (c, q, pol) in obl)

    def gstep(s, g, a):
        return tuple(s.chk[c][2].tr[q][a] for c, q in zip(s.cons, g))

    def prime(s, text):
        g = tuple(s.chk[c][2].start for c in s.cons)
        for a in text: g = s.gstep(g, a)
        return g

    # closure / step -------------------------------------------------------
    def close(s, seeds, g, at_end, no_new=False):
        """seeds: list of ('walk', node, obl) or ('tent', obl, dist) in priority order.
        returns (entries tuple, accept_dist or None, certs list)."""
        out = []; seen = set(); certs = []; stop = [False]
        nfa = s.nfa
        def walk(x, obl):
            if stop[0]: return
            key = (x, obl, None)
            if key in seen: return
            seen.add(key)
            t = nfa.n[x]
            if t[0] == 'char': out.append((x, obl, None))
            elif t[0] == 'split':
                for o in t[1]:
                    walk(o, obl)
                    if stop[0]: return
            elif t[0] == 'chk':
                side, pol, ck, _, slot = s.chk[t[1]]
                if side == 'C':
                    if ck.acc[g[slot]] ^ (pol == 'out'): walk(t[2], obl)
                else:
                    ok, o2 = s.resolve(obl | {(t[1], ck.start, pol)}, at_end)
                    if ok: walk(t[2], o2)
            elif t[0] == 'eos':
                if at_end: walk(t[1], obl)
            elif t[0] == 'acc':
                if no_new: return
                if not obl:
                    certs.append(0)
                    if s.prune: stop[0] = True
                else:
                    k2 = ('ACC', obl, 0)
                    if k2 not in seen: seen.add(k2); out.append(('ACC', obl, 0))
        for sd in seeds:
            if stop[0]: break
            if sd[0] == 'walk': walk(sd[1], sd[2])
            else:
                _, obl, d = sd
                if not obl:
                    certs.append(d)
                    if s.prune: stop[0] = True
                    continue
                k2 = ('ACC', obl, d)
                if k2 not in seen: seen.add(k2); out.append(('ACC', obl, d))
        if s.opts.subsume and getattr(s.opts, 'rev1', False):
            # rev 1 (graph_form.md 3.4 [r126 D6]): forward (pruning): a LOWER entry with the same
            # NFA state and an obligation superset of a HIGHER one is dropped, whatever its dist.
            # reverse (prune-off, no priority): order-free min-dist dominance: e is dropped when
            # some other f has the same state, f.obl <= e.obl and f.dist <= e.dist.
            if s.dir == 'fwd':
                keep = []
                for e in out:
                    if any(f[0] == e[0] and f[1] <= e[1] for f in keep): continue
                    keep.append(e)
            else:
                uniq = list(dict.fromkeys(out)); keep = []
                for e in uniq:
                    dom = False
                    for f in uniq:
                        if f is e or f == e: continue
                        if f[0] != e[0] or not (f[1] <= e[1]): continue
                        fd = f[2] if f[2] is not None else 0; ed = e[2] if e[2] is not None else 0
                        if fd > ed: continue
                        if f[1] == e[1] and fd == ed: continue
                        dom = True; break
                    if not dom: keep.append(e)
            out = keep
        elif s.opts.subsume:
            keep = []
            for e in out:
                if any(f[0] == e[0] and f[1] <= e[1] and (f[2] == e[2] or (not s.opts.sub_dist and (s.dir == 'fwd' or not s.opts.sub_dist_fwd_only))) for f in keep): continue
                keep.append(e)
            out = keep
        acc = None
        if certs:
            if s.dir == 'rev' and s.opts.rev_accept == 'min': acc = min(certs)
            else: acc = certs[0]
        return tuple(out), acc

    def init(s, g, at_end):
        return s.close([('walk', s.start, frozenset())], g, at_end)

    def step(s, entries, a, g2, at_end, no_new=False):
        seeds = []
        nfa = s.nfa
        for (x, obl, d) in entries:
            o2 = s.step_obl(obl, a)
            ok, o2 = s.resolve(o2, at_end)
            if not ok: continue
            if x == 'ACC': seeds.append(('tent', o2, d + 1))
            elif a in nfa.n[x][1]: seeds.append(('walk', nfa.n[x][2], o2))
        return s.close(seeds, g2, at_end, no_new)

def model_search(fwd, rev, subj, frm, opts, trace=None):
    n = len(subj)
    # forward: unanchored, prime consumed-side over [from-reach, from)
    lo = max(0, frm - fwd.reach) if opts.prime_reach else max(0, frm - 1)
    g = fwd.prime(subj[lo:frm])
    ent, acc = fwd.init(g, frm == n)
    last = None
    if acc is not None: last = frm - acc
    pos = frm
    while pos < n and ent:
        a = subj[pos]; g = fwd.gstep(g, a); pos += 1
        ent, acc = fwd.step(ent, a, g, pos == n)
        if acc is not None: last = pos - acc
    if last is None: return None, ('fwd', None)
    e = last
    # reverse: anchored at e, prime consumed-side (lookaheads) over [e, e+reach) reversed
    hi = min(n, e + (rev.reach if getattr(opts, 'rev_prime', True) else min(rev.reach, 1)))
    g = rev.prime(subj[e:hi][::-1])
    lower = frm if opts.rev_lower == 'from' else max(0, frm - rev.back)
    best = None
    def rec(p, acc):
        nonlocal best
        if acc is None: return
        st = p + acc
        if st < frm: return
        if opts.rev_scan == 'last': best = st
        else: best = st if best is None else min(best, st)
    ent, acc = rev.init(g, e == 0)
    rec(e, acc)
    pos = e
    while pos > lower and ent:
        pos -= 1; a = subj[pos]; g = rev.gstep(g, a)
        ent, acc = rev.step(ent, a, g, pos == 0, pos < frm and getattr(opts, 'rev_nonew', True))
        rec(pos, acc)
    if best is None: return None, ('rev', e)
    return (best, e), None

def count_states(m, A, cap=20000):
    """BFS the forward machine's reachable (entries, gchk) states over A (non-end views)."""
    g0s = set()
    # all gchk vectors reachable by priming from any text of length <= reach
    texts = [()]
    for L in range(min(m.reach, 4) + 1):
        for t in itertools.product(A, repeat=L): g0s.add(m.prime(t))
    seen = {}; Q = []
    for g in g0s:
        ent, _ = m.init(g, False); k = (ent, g)
        if k not in seen: seen[k] = 1; Q.append(k)
    i = 0; payloads = set()
    while i < len(Q) and len(seen) < cap:
        ent, g = Q[i]; i += 1
        for e in ent: payloads.add((e[1], e[2]))
        for a in A:
            g2 = m.gstep(g, a); e2, _ = m.step(ent, a, g2, False)
            k = (e2, g2)
            if k not in seen: seen[k] = 1; Q.append(k)
    return len(seen), len(payloads), len(seen) >= cap
