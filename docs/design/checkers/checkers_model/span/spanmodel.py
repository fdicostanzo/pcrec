"""spanmodel.py -- the exact-span row (checkers.md U7, span_row.md), three independent answers for one program.

  DEF    the definition (D196 (1)): the host's ends in PCRE's preference order from a backtracking enumerator;
         the first end every operand accepts, the operand judged by python `re.fullmatch` on the EXTRACTED stretch
         (an operand holding an `&` itself: by this same enumerator on the stretch).
  MACH   the machine: an NFA with a START / TEST pair per operand, a per-thread span member (operand, checker
         state), checkers = minimized complete DFAs, forward pruning search + reverse start finding, notempty retry,
         and the WHOLE build with the end anchor inside. Host and operand anchors are resolved before lowering.
  P2     libpcre2: the host as a pattern, each `&` a capture group followed by a callout that judges the operand on
         the captured text (studies/andspike/p2cb.py), the three optimizations that skip callouts off (p2cb.NO_OPT:
         auto-possession, start optimizations, the leading `.*` anchor).
DEF and MACH have ONE author and share readings (rev 0's loop rule was wrong in both, r266 F16): only P2 is independent.
A CALL (r270 G1) is modelled as the later unit would build it, one resolved copy of the callee per call site (`unfold`); the first build
refuses it. An OUTER `^` (r270 G2) is the match split: a floor part at offset 0, and a part for later starts where that `^` is never.
NOT modelled: case flags (no node records one, r270 G3), `\\G`, lookarounds, an outer `$` or `\\z`.

AST: ('c', chars) ('e',) ('cat', a, b..) ('alt', a, b..) ('rep', x, lo, hi|None, greedy) ('^',) ('z',) ('$',)
     ('and', host, ((neg, checker), ...))  ('cap', n, a) a numbered group  ('call', n, a) a call of it, carrying its body.
      '$' is PCRE's `$` and `\\Z` (the end, or before a final newline); 'z' is `\\z`.
Plants (PLANT=): dead-in  the span member takes the lookahead's resolution rows | revnotest  the reverse machine erases
the pair | nodrop  TEST keeps its member | deadswap  the two dead rows exchanged | bodykey  a checker entry keyed by its
body alone, bodypol  by body and polarity | mixevery / mixno  an anchor on some paths resolved as every / none |
oldloop  rev 0's loop rule in DEF and MACH (an empty pass leaves a COUNTED loop too) | dollarend  `$` read as the exact end
(rev 0) | callthrough  a call reuses the callee AS RESOLVED WHERE IT STANDS | derivefirst  the split's later part is derived
before the resolver, so an operand's `^` becomes never too.
"""
import ctypes, os, re, sys
PLANT = os.environ.get("PLANT", "")
SIGMA = "abc"

class Refused(Exception): pass
class Mixed(Refused): pass       # an anchor true on some paths only: not resolvable before lowering

def has_and(a):
    return a[0] == 'and' or any(has_and(x) for x in a[1:] if isinstance(x, tuple) and x and isinstance(x[0], str))
def unfold(a):
    """Groups dropped, each call replaced by its callee's body."""
    if a[0] in ('cap', 'call'): return unfold(a[2])
    return tuple(unfold(x) if isinstance(x, tuple) and x and isinstance(x[0], str) else
                 tuple((n, unfold(c)) for n, c in x) if isinstance(x, tuple) else x for x in a)
def has(a, k):
    """Is there a node of kind `k` in `a`, operands included?"""
    return a[0] == k or any(has(x, k) if isinstance(x[0], str) else any(has(c, k) for _, c in x) for x in a[1:] if isinstance(x, tuple) and x)
def outer_hat(a):
    """Does a `^` stand outside every `&`?"""
    return a[0] == '^' or a[0] != 'and' and any(outer_hat(x) for x in a[1:] if isinstance(x, tuple) and x)
def nested(a):
    """Does an operand of some `&` hold an `&`? (Refused by name in the first build; the model answers it.)"""
    if a[0] == 'and' and any(has_and(c) for _, c in a[2]): return True
    return any(nested(x) for x in a[1:] if isinstance(x, tuple) and x and isinstance(x[0], str))

# ---- text of a node (python re / PCRE2 syntax) ----
def txt(a, py=False):
    k = a[0]
    if k == 'c': return a[1] if len(a[1]) == 1 else '[' + a[1] + ']'
    if k == 'e': return '(?:)'
    if k == '^': return r'\A'
    if k == 'z': return r'\Z' if py else r'\z'
    if k == '$': return '$'
    if k == 'cat': return ''.join('(?:%s)' % txt(x, py) if x[0] == 'alt' else txt(x, py) for x in a[1:])
    if k == 'alt': return '|'.join(txt(x, py) for x in a[1:])
    if k == 'rep':
        lo, hi = a[2], a[3]
        q = {(0, None): '*', (1, None): '+', (0, 1): '?'}.get((lo, hi)) or ('{%d,%s}' % (lo, '' if hi is None else hi))
        return '(?:%s)%s%s' % (txt(a[1], py), q, '' if a[4] else '?')
    if k == 'and':
        return '${%s%s}' % (txt(a[1], py), ''.join(' & %s%s' % ('~' if n else '', txt(c, py)) for n, c in a[2]))
    if k == 'cap': return '(%s)' % txt(a[2], py)
    if k == 'call': return '(?%d)' % a[1]
    raise ValueError(k)

# ---- what a piece can match, in three bits, and the anchor resolution (span_row.md "Anchors") ----
E_, NL_, O_ = 1, 2, 4            # the empty text | exactly one newline | anything else; 0 = nothing
def seq(p, q):
    """The bits of a text of `p` followed by a text of `q`."""
    if not p or not q: return 0
    r = (q if p & E_ else 0) | (p if q & E_ else 0)
    return r | (O_ if p & ~E_ and q & ~E_ else 0)
def bits(a):
    k = a[0]
    if k == 'c': return (NL_ if '\n' in a[1] else 0) | (O_ if set(a[1]) - {'\n'} else 0)
    if k in 'e^$z': return E_
    if k in ('cap', 'call'): return bits(a[2])
    if k == 'and': return bits(a[1])                     # the host alone: a superset, so never a wrong "every"/"none"
    if k == 'cat':
        r = E_
        for x in a[1:]: r = seq(r, bits(x))
        return r
    if k == 'alt':
        r = 0
        for x in a[1:]: r |= bits(x)
        return r
    w = bits(a[1]); p = E_; r = 0                         # more than three copies add no new bit
    for n in range(min(a[2], 3) + 4):
        if n >= min(a[2], 3) and (a[3] is None or n <= a[3]): r |= p
        p = seq(p, w)
    return r

NEVER = ('c', '')
def resolve(a, L=E_, R=E_):
    """Replace each anchor of one operand (or host) by empty (always true there) or never, or refuse.
    L / R: the bits of the text between the stretch's left / right edge and this point, over every path."""
    k = a[0]
    if k in '^$z':
        s = L if k == '^' else R
        # `$` is true at the end and before one final newline: there the two are one case (r270 G8)
        if k == '$' and s & NL_ and PLANT != 'dollarend': s = s & ~NL_ | E_
        if s == E_: return ('e',)
        if not s & E_: return NEVER
        if PLANT == 'mixevery': return ('e',)
        if PLANT == 'mixno': return NEVER
        raise Mixed(txt(a))
    if k in 'ce' or k == 'call': return a
    if k == 'cap': return ('cap', a[1], resolve(a[2], L, R))
    if k == 'and': return a          # an inner `&` was resolved on its own: its operands' world is its own stretch
    if k == 'alt': return ('alt',) + tuple(resolve(x, L, R) for x in a[1:])
    if k == 'cat':
        xs = a[1:]; ls = [L]; rs = [R]
        for x in xs: ls.append(seq(ls[-1], bits(x)))
        for x in reversed(xs): rs.append(seq(bits(x), rs[-1]))
        rs.reverse()
        return ('cat',) + tuple(resolve(x, ls[i], rs[i + 1]) for i, x in enumerate(xs))
    if a[3] == 1: return ('rep', resolve(a[1], L, R)) + a[2:]
    w = bits(a[1])
    def again(s, left):
        r = p = s
        for _ in range(3): p = seq(p, w) if left else seq(w, p); r |= p
        return r
    return ('rep', resolve(a[1], again(L, True), again(R, False))) + a[2:]

def prep(a):
    """Resolve every operand of every `&`, innermost first."""
    k = a[0]
    if k in ('cat', 'alt'): return (k,) + tuple(prep(x) for x in a[1:])
    if k == 'rep': return ('rep', prep(a[1])) + a[2:]
    if k == 'and': return ('and', resolve(prep(a[1])), tuple((n, resolve(prep(c))) for n, c in a[2]))
    if k == 'cap': return ('cap', a[1], prep(a[2]))
    return a
def link(a, caps=None):
    """PLANT callthrough: every call becomes the callee's body as the tree now holds it (pcrec binds a call after the passes)."""
    if caps is None:
        caps = {}
        def walk(x):
            if x[0] == 'cap': caps[x[1]] = x[2]
            for y in x[1:]:
                if isinstance(y, tuple) and y: walk(y) if isinstance(y[0], str) else [walk(c) for _, c in y]
        walk(a)
    if a[0] == 'cap': return link(a[2], caps)
    if a[0] == 'call': return link(caps.get(a[1], a[2]), caps)
    return tuple(link(x, caps) if isinstance(x, tuple) and x and isinstance(x[0], str) else
                 tuple((n, link(c, caps)) for n, c in x) if isinstance(x, tuple) else x for x in a)
def kill(a):
    """PLANT derivefirst: today's derivation with an arm that descends into an `&` as it does into a group."""
    if a[0] == '^': return NEVER
    return tuple(kill(x) if isinstance(x, tuple) and x and isinstance(x[0], str) else
                 tuple((n, kill(c)) for n, c in x) if isinstance(x, tuple) else x for x in a)

def hostprep(a):
    """Resolve the hosts only (libpcre2 reads a host anchor as the subject's; an operand is judged on its text)."""
    k = a[0]
    if k in ('cat', 'alt'): return (k,) + tuple(hostprep(x) for x in a[1:])
    if k == 'rep': return ('rep', hostprep(a[1])) + a[2:]
    if k == 'and':
        h = a[1]
        if has(h, 'call') and any(has(h, x) for x in '^$z'): h = unfold(h)     # one resolution per call site
        return ('and', resolve(hostprep(h)), a[2])
    if k in ('cap', 'call'): return (k, a[1], hostprep(a[2]))
    return a

# ---- DEF ----
def meet(p, q): return p if q is None else q if p is None else p & q
def ends(a, s, i, lo):
    """(end, the ends allowed or None) of node `a` from i, PCRE's order; `lo` = the enclosing operand's start."""
    k = a[0]
    if k == 'c':
        if i < len(s) and s[i] in a[1]: yield i + 1, None
    elif k == 'e': yield i, None
    elif k == '^':
        if i == lo: yield i, None
    elif k == 'z': yield i, frozenset([i])
    elif k == '$': yield i, frozenset([i, i + 1] if s[i:i+1] == '\n' else [i])
    elif k == 'alt':
        for x in a[1:]: yield from ends(x, s, i, lo)
    elif k == 'cat':
        def go(j, p, req):
            if j == len(a): yield p, req; return
            for e, r in ends(a[j], s, p, lo):
                q = meet(req, r)
                if q is None or any(x >= e for x in q): yield from go(j + 1, e, q)
        yield from go(1, i, None)
    elif k == 'rep':
        x, mn, mx, greedy = a[1:]
        def it(n, p, req):
            def more():
                if mx is not None and n >= mx: return
                for e, r in ends(x, s, p, lo):
                    q = meet(req, r)
                    if q is not None and not any(y >= e for y in q): continue
                    # an empty pass leaves an UNBOUNDED loop only; a counted one goes on to its next copy (r266 F16)
                    if n >= mn and e == p and (mx is None or PLANT == 'oldloop'): yield e, q
                    else: yield from it(n + 1, e, q)
            if n < mn: yield from more()
            elif greedy: yield from more(); yield p, req
            else: yield p, req; yield from more()
        yield from it(0, i, None)
    elif k == 'and':
        for e, r in ends(a[1], s, i, i):
            if r is not None and e not in r: continue
            t = s[i:e]
            if all(judge(c, t) != n for n, c in a[2]): yield e, None
def judge(c, t):
    """Does operand `c` match the whole text `t`?"""
    if not has_and(c): return bool(re.fullmatch(txt(c, True), t))
    return any(e == len(t) and (r is None or e in r) for e, r in ends(c, t, 0, 0))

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
    a = unfold(a)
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
                # one optional copy; X = the end of its pass: on to the next copy, empty or not
                h = m.add('L', None, out, g); back = m.add('X', h, nxt, out); m.st[h][1] = build(m, x, back); nxt = h
        for _ in range(mn): nxt = build(m, x, nxt)
        return nxt
    if k == 'and':
        ids = []
        for n, c in a[2]:
            if PLANT.startswith('body'):
                key = c if PLANT == 'bodykey' else (c, n); m.bk = getattr(m, 'bk', {})
                if key in m.bk: ids.append(m.bk[key]); continue
                m.bk[key] = len(m.chk)
            m.chk.append((n, checker(c))); ids.append(len(m.chk) - 1)
        return m.add('START', tuple(ids), build(m, a[1], m.add('TEST', tuple(ids), nxt)))
    raise ValueError(k)

_cc = {}
def checker(c):
    """The operand's minimized DFA: (start, delta[(q, ch)] or -1, accept set)."""
    if c in _cc: return _cc[c]
    if has_and(c):                       # an operand that is itself a product: its machine as a plain language DFA
        m = Mach(c, 'lang'); d = m.table()
        r = _cc[c] = minimize(len(m.states), d, lambda q: m.states[q][1]); return r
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
        self.prune = mode not in ('reverse', 'lang')
        self.memo = {}; self.ids = {}; self.states = []
        self.s0 = self.intern(self.close([(self.start, ())], mode == 'notempty'))
    def resolve_member(self, c, q):
        """The span rows of 3.4: dead + holds-in kills, dead + holds-out discharges, any other is kept."""
        n, (s, d, A, _) = self.m.chk[c]
        if PLANT == 'dead-in' and q in A: return 'kill' if n else 'drop'     # the non-span rows
        if q < 0: return ('drop' if n else 'kill') if PLANT != 'deadswap' else ('kill' if n else 'drop')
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
                stk.append((n[3] if h in ctx and PLANT == 'oldloop' else n[2], ctx - {h}, p))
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
                    neg, (_, _, A, _) = self.m.chk[c]
                    if c not in have: assert neg or PLANT, 'TEST: an `&` member is absent'
                    elif not (self.mode == 'reverse' and PLANT == 'revnotest'): ok = ok and ((have[c] in A) != neg)
                if ok: stk.append((n[2], ctx, p if PLANT == 'nodrop' else tuple(x for x in p if x[0] not in n[1])))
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
    def table(self, cap=None):
        """Every reachable state's transitions, or None past `cap` states."""
        d = {}; i = 0
        while i < len(self.states):
            if cap is not None and i >= cap: return None
            for ch in SIGMA: d[i, ch] = self.step(i, ch)
            i += 1
        return d
    def explore(self, cap=4000):
        """(states, minimized states), or None past `cap`."""
        d = self.table(cap)
        if d is None: return None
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
    if 'here0' in ms:                   # the split: offset 0 by the floor part, later starts by the other
        def search2(p):
            if p: return search(p)
            e = last(ms['here0'], [(j, j + 1) for j in range(len(s))], 0)[0]
            return (0, e) if e is not None else search(1) if s else None
        def retry2(p): return retry(p) if p else last(ms['notempty0'], [(j, j + 1) for j in range(len(s))], None)[0]
        return w.states[q][2], search2(0), findall(s, search2, retry2)
    return w.states[q][2], search(0), findall(s, search, retry)
def mach(a):
    if PLANT == 'callthrough':
        a = link(prep(a))
        if any(has(a, x) for x in '^$z'): raise Mixed('the callee stands outside the operand, its anchor never resolved: not run under this plant')
    else: a = unfold(a)
    if outer_hat(a):
        f = resolve(prep(a)); q = resolve(prep(kill(a) if PLANT == 'derivefirst' else a), O_)
        ms = {k: Mach(q, k) for k in ('notempty', 'reverse')}; ms['search'] = Search(q)
        ms.update(whole=Mach(f, 'whole'), here0=Mach(f, 'here'), notempty0=Mach(f, 'notempty'))
        return a, ms
    a = prep(a) if PLANT != 'callthrough' else a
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
    def compiled(a):
        if a in cache: return cache[a]
        ops = []; ng = [0]  # groups are numbered by their open: the `&` nodes and the named groups, in text order
        def called(x, kind):
            """The groups `x` calls (or holds), outside filter operands."""
            r = {x[1]: x[2]} if x[0] == kind else {}
            for y in x[1:]:
                if isinstance(y, tuple) and y and isinstance(y[0], str): r.update(called(y, kind))
            return r
        def render(x):
            k = x[0]
            if k == 'and':
                ng[0] += 1; i = len(ops); ops.append((ng[0], [(n, compiled(c)) for n, c in x[2]]))
                return '(%s)(?C%d)' % (render(x[1]), i + 1)
            if k == 'cap': ng[0] += 1; return '(?<g%d>%s)' % (x[1], render(x[2]))
            if k == 'call': return '(?&g%d)' % x[1]
            if k == 'cat': return ''.join('(?:%s)' % render(y) for y in x[1:])
            if k == 'alt': return '|'.join(render(y) for y in x[1:])
            if k == 'rep':
                return txt(('rep', ('c', 'Q')) + x[2:]).replace('Q', render(x[1]), 1)
            if x == NEVER: return '(?!)'
            return txt(x)
        h = hostprep(a); far = {n: b for n, b in called(h, 'call').items() if n not in called(h, 'cap')}
        t = ''.join('(?(DEFINE)%s)' % render(('cap', n, b)) for n, b in far.items())
        r = cache[a] = (p.Code('%s(?:%s)' % (t, render(h)), p.NO_OPT), ops)
        return r
    def caller(ops):
        def cb(blk):
            g, fs = ops[blk.callout_number - 1]; ov = blk.offset_vector
            t = blk_subject(blk)[ov[2*g]:ov[2*g+1]]
            for n, (code, o2) in fs:
                if (code.match(t, 0, p.ANCHORED | 0x20000000, caller(o2))[0] > 0) == n: return 1
            return 0
        return cb if ops else None
    def blk_subject(blk): return ctypes.string_at(blk.subject, blk.subject_length)
    code, ops = compiled(a)
    b = s.encode()
    cb = caller(ops)
    def run(frm, o):
        rc, ov = code.match(b, frm, o, cb)
        return ov[0] if rc > 0 else None
    r = lambda q: run(q, p.ANCHORED | 0x00000008)            # PCRE2_NOTEMPTY_ATSTART
    def retry(q):
        m = r(q); return m[1] if m else None
    return run(0, p.ANCHORED | 0x20000000) is not None, run(0, 0), findall(s, lambda q: run(q, 0), retry)
