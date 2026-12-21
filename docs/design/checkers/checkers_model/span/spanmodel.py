"""spanmodel.py -- the exact-span row (checkers.md U7, span_row.md), three independent answers for one program.

  DEF    the definition (D196 (1)): the host's ends in PCRE's preference order from a backtracking enumerator;
         the first end every operand accepts, the operand judged by python `re.fullmatch` on the EXTRACTED stretch.
  MACH   the machine: an NFA with a START / TEST pair per operand, a per-thread span member (operand, checker
         state), checkers = minimized complete DFAs, forward pruning search + reverse start finding, notempty retry,
         and the WHOLE build with the end anchor inside. Host and operand anchors are resolved before lowering.
  P2     libpcre2: the host as a pattern, each `&` a capture group followed by a callout that judges the operand on
         the captured text (studies/andspike/p2cb.py), optimizations that skip callouts off.

AST: ('c', chars) ('e',) ('cat', a, b..) ('alt', a, b..) ('rep', x, lo, hi|None, greedy) ('^',) ('$',)
     ('and', host, ((neg, checker), ...))
Plants (PLANT=): dead-in  the span member takes the lookahead's resolution rows; revnotest  the reverse machine
erases the pair.
"""
import os, re, sys
PLANT = os.environ.get("PLANT", "")
SIGMA = "abc"

class Mixed(Exception): pass     # an operand anchor true on some paths only: not resolvable before lowering

# ---- text of a node (python re / PCRE2 syntax) ----
def txt(a, py=False):
    k = a[0]
    if k == 'c': return a[1] if len(a[1]) == 1 else '[' + a[1] + ']'
    if k == 'e': return '(?:)'
    if k == '^': return r'\A'
    if k == '$': return r'\Z' if py else r'\z'
    if k == 'cat': return ''.join('(?:%s)' % txt(x, py) if x[0] == 'alt' else txt(x, py) for x in a[1:])
    if k == 'alt': return '|'.join(txt(x, py) for x in a[1:])
    if k == 'rep':
        lo, hi = a[2], a[3]
        q = {(0, None): '*', (1, None): '+', (0, 1): '?'}.get((lo, hi)) or ('{%d,%s}' % (lo, '' if hi is None else hi))
        return '(?:%s)%s%s' % (txt(a[1], py), q, '' if a[4] else '?')
    if k == 'and':
        return '${%s%s}' % (txt(a[1], py), ''.join(' & %s%s' % ('~' if n else '', txt(c, py)) for n, c in a[2]))
    raise ValueError(k)

# ---- widths and the anchor resolution (span_row.md "Anchors in an operand") ----
def width(a):
    k = a[0]
    if k == 'c': return (1, 1)
    if k in 'e^$': return (0, 0)
    if k == 'and': return width(a[1])
    ws = [width(x) for x in (a[1:] if k in ('cat', 'alt') else a[1:2])]
    inf = float('inf')
    if k == 'cat': return (sum(w[0] for w in ws), sum(w[1] for w in ws))
    if k == 'alt': return (min(w[0] for w in ws), max(w[1] for w in ws))
    hi = inf if a[3] is None else a[3]
    return (ws[0][0] * a[2], 0 if ws[0][1] == 0 else ws[0][1] * hi)

NEVER = ('c', '')
def resolve(a, L='T', R='T'):
    """Replace each `^`/`$` of one operand by empty (always true there) or never; Mixed when paths differ.
    L / R: is the operand's left / right edge at this point on every path (T), on none (F), on some (M)."""
    k = a[0]
    if k in '^$':
        s = L if k == '^' else R
        if s == 'M': raise Mixed(txt(a))
        return ('e',) if s == 'T' else NEVER
    if k in 'ce': return a
    if k == 'and': return a          # an inner `&` was resolved on its own: its operands' world is its own stretch
    if k == 'alt': return ('alt',) + tuple(resolve(x, L, R) for x in a[1:])
    def past(s, w): return s if s == 'F' or w[1] == 0 else ('F' if w[0] > 0 else 'M')
    if k == 'cat':
        xs = a[1:]; ws = [width(x) for x in xs]; out = []
        for i, x in enumerate(xs):
            l, r = L, R
            for w in ws[:i]: l = past(l, w)
            for w in ws[i+1:]: r = past(r, w)
            out.append(resolve(x, l, r))
        return ('cat',) + tuple(out)
    w = width(a[1])
    if a[3] == 1: return ('rep', resolve(a[1], L, R)) + a[2:]
    again = lambda s: s if s == 'F' or w[1] == 0 else 'M'
    return ('rep', resolve(a[1], again(L), again(R))) + a[2:]

def prep(a):
    """Resolve every operand of every `&`, innermost first."""
    k = a[0]
    if k in ('cat', 'alt'): return (k,) + tuple(prep(x) for x in a[1:])
    if k == 'rep': return ('rep', prep(a[1])) + a[2:]
    if k == 'and': return ('and', resolve(prep(a[1])), tuple((n, resolve(c)) for n, c in a[2]))
    return a

def hostprep(a):
    """Resolve the hosts only (libpcre2 reads a host anchor as the subject's; an operand is judged on its text)."""
    k = a[0]
    if k in ('cat', 'alt'): return (k,) + tuple(hostprep(x) for x in a[1:])
    if k == 'rep': return ('rep', hostprep(a[1])) + a[2:]
    if k == 'and': return ('and', resolve(hostprep(a[1])), a[2])
    return a

# ---- DEF ----
def ends(a, s, i, lo):
    """(end, required end or None) of node `a` from i, PCRE's order; `lo` = the enclosing operand's start."""
    k = a[0]
    if k == 'c':
        if i < len(s) and s[i] in a[1]: yield i + 1, None
    elif k == 'e': yield i, None
    elif k == '^':
        if i == lo: yield i, None
    elif k == '$': yield i, i
    elif k == 'alt':
        for x in a[1:]: yield from ends(x, s, i, lo)
    elif k == 'cat':
        def go(j, p, req):
            if j == len(a): yield p, req; return
            for e, r in ends(a[j], s, p, lo):
                if req is not None and e != req: continue
                yield from go(j + 1, e, r if req is None else req)
        yield from go(1, i, None)
    elif k == 'rep':
        x, mn, mx, greedy = a[1:]
        def it(n, p, req):
            def more():
                if mx is not None and n >= mx: return
                for e, r in ends(x, s, p, lo):
                    if req is not None and e != req: continue
                    q = r if req is None else req
                    if n >= mn and e == p: yield e, q            # an empty optional pass leaves the loop
                    else: yield from it(n + 1, e, q)
            if n < mn: yield from more()
            elif greedy: yield from more(); yield p, req
            else: yield p, req; yield from more()
        yield from it(0, i, None)
    elif k == 'and':
        for e, r in ends(a[1], s, i, i):
            if r is not None and r != e: continue
            t = s[i:e]
            if all(bool(re.fullmatch(txt(c, True), t)) != n for n, c in a[2]): yield e, None

def d_first(a, s, i, ok=lambda e: True):
    for e, r in ends(a, s, i, 0):
        if ok(e): return e
    return None
def d_search(a, s, frm):
    for i in range(frm, len(s) + 1):
        e = d_first(a, s, i)
        if e is not None: return i, e
    return None
def findall(s, search, retry):
    out = []; p = 0
    while p <= len(s):
        m = search(p)
        if m is None: break
        out.append(m); p = m[1]
        while m is not None and m[0] == m[1]:
            e = retry(p)
            if e is not None: m = (p, e); out.append(m); p = e
            else: p += 1; m = None
    return out
def DEF(a, s):
    return (d_first(a, s, 0, lambda e: e == len(s)) is not None, d_search(a, s, 0),
            findall(s, lambda p: d_search(a, s, p), lambda p: d_first(a, s, p, lambda e: e > p)))

# ---- NFA ----
class NFA:
    def __init__(self): self.st = []; self.chk = []
    def add(self, *n): self.st.append(list(n)); return len(self.st) - 1
def rev(a):
    k = a[0]
    if k == 'cat': return ('cat',) + tuple(rev(x) for x in reversed(a[1:]))
    if k == 'alt': return ('alt',) + tuple(rev(x) for x in a[1:])
    if k == 'rep': return ('rep', rev(a[1])) + a[2:]
    if k == 'and': return ('and', rev(a[1]), tuple((n, rev(c)) for n, c in a[2]))
    return a
def build(m, a, nxt):
    """Compile `a` so that it continues at state nxt; returns the entry."""
    k = a[0]
    if k == 'c': return m.add('C', a[1], nxt)
    if k == 'e': return nxt
    if k == 'cat':
        for x in reversed(a[1:]): nxt = build(m, x, nxt)
        return nxt
    if k == 'alt':
        es = [build(m, x, nxt) for x in a[1:]]
        for i in range(len(es) - 2, -1, -1): es[i] = m.add('S', es[i], es[i+1])
        return es[0]
    if k == 'rep':
        x, mn, mx, g = a[1:]
        if mx is None:
            h = m.add('L', None, nxt, g); back = m.add('B', h, nxt); m.st[h][1] = build(m, x, back); nxt = h
        else:
            out = nxt
            for _ in range(mx - mn):
                # one optional copy: an empty pass leaves the loop
                h = m.add('L', None, out, g); back = m.add('X', h, nxt, out); m.st[h][1] = build(m, x, back); nxt = h
        for _ in range(mn): nxt = build(m, x, nxt)
        return nxt
    if k == 'and':
        ids = []
        for n, c in a[2]:
            m.chk.append((n, checker(c))); ids.append(len(m.chk) - 1)
        return m.add('START', tuple(ids), build(m, a[1], m.add('TEST', tuple(ids), nxt)))
    raise ValueError(k)

_cc = {}
def checker(c):
    """The operand's minimized DFA: (start, delta[(q, ch)] or -1, accept set)."""
    if c in _cc: return _cc[c]
    m = NFA(); acc = m.add('ACC'); st = build(m, c, acc)
    def clo(ss):
        seen = set(); w = list(ss)
        while w:
            x = w.pop()
            if x in seen: continue
            seen.add(x); n = m.st[x]
            if n[0] == 'S': w += [n[1], n[2]]
            elif n[0] == 'L': w += [n[1], n[2]]
            elif n[0] == 'B': w += [n[1], n[2]]
            elif n[0] == 'X': w += [n[2], n[3]]      # an optional copy never goes round
        return frozenset(x for x in seen if m.st[x][0] in ('C', 'ACC'))
    s0 = clo([st]); ids = {s0: 0}; order = [s0]; d = {}
    for q in order:
        for ch in SIGMA:
            t = clo([m.st[x][2] for x in q if m.st[x][0] == 'C' and ch in m.st[x][1]])
            if t not in ids: ids[t] = len(ids); order.append(t)
            d[ids[q], ch] = ids[t]
    A = {ids[q] for q in order if acc in q}
    r = _cc[c] = minimize(len(order), d, lambda q: q in A)
    return r
def minimize(n, d, out):
    cls = {q: out(q) for q in range(n)}
    while True:
        key = {q: (cls[q],) + tuple(cls.get(d.get((q, ch), -1), None) for ch in SIGMA) for q in range(n)}
        num = {}
        for q in range(n): num.setdefault(key[q], len(num))
        new = {q: num[key[q]] for q in range(n)}
        if len(set(new.values())) == len(set(cls.values())): break
        cls = new
    cls = new
    D = {(cls[q], ch): cls[t] for (q, ch), t in d.items() if t >= 0}
    A = {cls[q] for q in range(n) if out(q)}
    live = set(A); grow = True
    while grow:
        grow = False
        for (q, ch), t in D.items():
            if t in live and q not in live: live.add(q); grow = True
    return (cls[0] if cls[0] in live else -1,
            {(q, ch): (t if t in live else -1) for (q, ch), t in D.items()}, A, len(live))

# ---- the machine ----
class Mach:
    """mode: 'search' (unanchored loop, prune), 'here' (anchored, prune), 'notempty', 'whole', 'reverse' (no prune)."""
    def __init__(self, a, mode):
        self.mode = mode; m = self.m = NFA()
        self.acc = m.add('Z') if mode == 'whole' else m.add('ACC')
        self.start = build(m, rev(a) if mode == 'reverse' else a, self.acc)
        self.prune = mode != 'reverse'
        self.memo = {}; self.ids = {}; self.states = []
        self.s0 = self.intern(self.close([(self.start, ())], mode == 'notempty'))
    def resolve_member(self, c, q):
        """The span rows of 3.4: dead + holds-in kills, dead + holds-out discharges, any other is kept."""
        n, (s, d, A, _) = self.m.chk[c]
        if PLANT == 'dead-in' and q in A: return 'kill' if n else 'drop'     # the non-span rows
        if q < 0: return 'drop' if n else 'kill'
        return 'keep'
    def close(self, pre, noacc=False):
        """Ordered (class state, payload) list, plus accept flags (now, at the end of the subject)."""
        out = []; emitted = set(); seen = set(); acc = accend = False
        stk = [(s, frozenset(), p) for s, p in reversed(pre)]
        while stk:
            s, ctx, p = stk.pop()
            if (s, ctx, p) in seen: continue
            seen.add((s, ctx, p)); n = self.m.st[s]; k = n[0]
            if k == 'C':
                if (s, p) not in emitted: emitted.add((s, p)); out.append((s, p))
            elif k == 'ACC':
                assert not p or PLANT, 'a span member at ACCEPT'
                if noacc: continue
                acc = True
                if self.prune: break
            elif k == 'Z': accend = True
            elif k == 'S': stk += [(n[2], ctx, p), (n[1], ctx, p)]
            elif k == 'L':
                if s in ctx: stk.append((n[2], ctx - {s}, p)); continue
                body, ex = (n[1], ctx | {s}, p), (n[2], ctx, p)
                stk += [ex, body] if n[3] else [body, ex]
            elif k == 'B':                       # end of a pass: empty -> leave, else go round
                h = n[1]
                stk.append((n[2], ctx - {h}, p) if h in ctx else (h, ctx, p))
            elif k == 'X':
                h = n[1]
                stk.append((n[3], ctx - {h}, p) if h in ctx else (n[2], ctx, p))
            elif k == 'START':
                if self.mode == 'reverse' and PLANT == 'revnotest': stk.append((n[2], ctx, p)); continue
                np = [x for x in p if x[0] not in n[1]]; dead = False
                for c in n[1]:
                    q = self.m.chk[c][1][0]; r = self.resolve_member(c, q)
                    if r == 'kill': dead = True
                    elif r == 'keep': np.append((c, q))
                if not dead: stk.append((n[2], ctx, tuple(sorted(np))))
            elif k == 'TEST':
                have = dict(p); ok = True
                for c in n[1]:
                    if c in have and not (self.mode == 'reverse' and PLANT == 'revnotest'):
                        neg, (_, _, A, _) = self.m.chk[c]; ok = ok and ((have[c] in A) != neg)
                if ok: stk.append((n[2], ctx, tuple(x for x in p if x[0] not in n[1])))
        return tuple(out), acc, accend
    def intern(self, st):
        if st not in self.ids: self.ids[st] = len(self.states); self.states.append(st)
        return self.ids[st]
    def step(self, i, ch):
        if (i, ch) in self.memo: return self.memo[i, ch]
        lst, acc, _ = self.states[i]; pre = []
        for s, p in lst:
            n = self.m.st[s]
            if ch not in n[1]: continue
            np = []; dead = False
            for c, q in p:
                q2 = self.m.chk[c][1][1].get((q, ch), -1); r = self.resolve_member(c, q2)
                if r == 'kill': dead = True; break
                if r == 'keep': np.append((c, q2))
            if not dead: pre.append((n[2], tuple(np)))
        t = self.memo[i, ch] = self.intern(self.close(pre))
        return t
    def explore(self, cap=4000):
        """Every reachable state; returns (states, minimized states)."""
        d = {}; i = 0
        while i < len(self.states):
            if i >= cap: return None
            for ch in SIGMA: d[i, ch] = self.step(i, ch)
            i += 1
        built = sum(1 for x in self.states if x[0] or x[1] or x[2] or x[3:] == (True,))
        r = minimize(len(self.states), d, lambda q: self.states[q][1] or self.states[q][2])
        return built, r[3]
class Search(Mach):
    """The unanchored search: a state also says whether the lowest-priority start loop is still running."""
    def __init__(self, a):
        super().__init__(a, 'here'); self.mode = 'search'; self.states = []; self.ids = {}; self.memo = {}
        self.s0 = self.sintern(self.close([(self.start, ())]), True)
    def sintern(self, c, loop):
        return self.intern(c + (loop and not c[1],))
    def step(self, i, ch):
        if (i, ch) in self.memo: return self.memo[i, ch]
        lst, acc, _, loop = self.states[i]; pre = []
        for s, p in lst:
            n = self.m.st[s]
            if ch not in n[1]: continue
            np = []; dead = False
            for c, q in p:
                q2 = self.m.chk[c][1][1].get((q, ch), -1); r = self.resolve_member(c, q2)
                if r == 'kill': dead = True; break
                if r == 'keep': np.append((c, q2))
            if not dead: pre.append((n[2], tuple(np)))
        if loop: pre.append((self.start, ()))
        t = self.memo[i, ch] = self.sintern(self.close(pre), loop)
        return t
def MACH(a, s, ms=None):
    a, ms = ms if ms else mach(a)
    def last(m, rng, i0):
        q = m.s0; best = i0 if m.states[q][1] else None
        for j, nxt in rng:
            q = m.step(q, s[j])
            if m.states[q][1]: best = nxt
        return best, q
    def search(p):
        e, _ = last(ms['search'], [(j, j + 1) for j in range(p, len(s))], p)
        if e is None: return None
        b, _ = last(ms['reverse'], [(j, j) for j in range(e - 1, p - 1, -1)], e)
        return b, e
    def retry(p): return last(ms['notempty'], [(j, j + 1) for j in range(p, len(s))], None)[0]
    w = ms['whole']; q = w.s0
    for ch in s: q = w.step(q, ch)
    return w.states[q][2], search(0), findall(s, search, retry)
def mach(a):
    a = prep(a)
    ms = {k: Mach(a, k) for k in ('notempty', 'whole', 'reverse')}; ms['search'] = Search(a)
    return a, ms

# ---- P2 ----
_p = None
def P2(a, s, cache={}):
    global _p
    if _p is None:
        root = os.path.abspath(__file__).split('/docs/')[0]
        sys.path.insert(0, os.path.join(root, 'studies/andspike'))
        os.environ.setdefault('ANDSPIKE_PCRE2', 'libpcre2-8.so.0')
        import p2cb; _p = p2cb
    p = _p
    if a not in cache:
        ops = []            # groups are numbered by their open: the `&` nodes in preorder
        def render(x):
            k = x[0]
            if k == 'and':
                g = len(ops) + 1; ops.append([(n, p.Code('(?:%s)' % (txt(c) or '(?:)'), p.NO_OPT)) for n, c in x[2]])
                return '(%s)(?C%d)' % (render(x[1]), g)
            if k == 'cat': return ''.join('(?:%s)' % render(y) for y in x[1:])
            if k == 'alt': return '|'.join(render(y) for y in x[1:])
            if k == 'rep':
                return txt(('rep', ('c', 'Q')) + x[2:]).replace('Q', render(x[1]), 1)
            if x == NEVER: return '(?!)'
            return txt(x)
        cache[a] = (p.Code('(?:%s)' % render(hostprep(a)), p.NO_OPT), ops)
    code, ops = cache[a]
    b = s.encode()
    def cb(blk):
        g = blk.callout_number; ov = blk.offset_vector
        t = b[ov[2*g]:ov[2*g+1]]
        for n, c in ops[g-1]:
            if (c.match(t, 0, p.ANCHORED | 0x20000000)[0] > 0) == n: return 1
        return 0
    def run(frm, o):
        rc, ov = code.match(b, frm, o, cb if ops else None)
        return ov[0] if rc > 0 else None
    r = lambda q: run(q, p.ANCHORED | 0x00000008)            # PCRE2_NOTEMPTY_ATSTART
    def retry(q):
        m = r(q); return m[1] if m else None
    return run(0, p.ANCHORED | 0x20000000) is not None, run(0, 0), findall(s, lambda q: run(q, 0), retry)
