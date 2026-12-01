"""gfmin.py: graph_form.md rev 2's MINIMIZED machines, built from the committed literal model (gfmodel.py).

Written by lane graphdesign3 (2026-12-01) for r129 A1/D1 ("the RESOLVE twin as STATES" and "minimization",
both on rev 1's "Not modelled" list). gfmodel.py is imported unchanged: its Machine closures/steps ARE the
rules; this file only (1) interns them into explicit DFAs, (2) Moore-minimizes them with a declared output
key, (3) runs the emitted loops on the MINIMIZED tables alone (no closure is called at match time), against
libpcre2 (boracle).

Machines:
  forward  states (entries, gchk, acc); outputs: acc (the view's accept value), END-view acc per byte;
           roots: the start-index column gchk -> state (priming, 3.6) and the END-at-start column.
  reverse  JOINT ADMIT + RESOLVE: states (phase, entries, gchk, acc); symbols = bytes + 'SW' (the phase switch
           taken once, at pos == search_from, after recording); outputs: phase, acc, END-view acc per byte.

Options (k=v; gfmodel's own Opts pass through, rev 1/2's rules = rev1=True rev_scan=min rev_accept=min rev_lower=past):
  twin=joint    rev 2 [r129 A1]: 'SW' is a labelled transition refined like a byte (ADMIT and RESOLVE minimized jointly)
  twin=rep      rev 1 as written (the PLANT "twin dropped from the partition"): the partition never sees 'SW';
                a merged class switches through its FIRST member's twin (twinrep=last: its last member's)
  switch=tent   rev 2 [r129 D1]: the twin keeps the TENTATIVE entries only; no tentative -> the empty (dead) state = STOP
  switch=all    rev 1 as written: the twin keeps every entry when some entry carries an obligation, else STOP
  fkey=val      rev 2: the forward partition keys on the accept VALUE (accept_same over (accept, adist))
  fkey=truth    PLANT "the partition keys on accept TRUTH": the class reads its first member's value
  minimize=False  run the interned machines unminimized (the control)
  count=1       print state counts only (no oracle); used for the growth sweep
usage: BORACLE=<path> python3 -I gfmin.py POOL MAXLEN k=v ...
"""
import sys, itertools, subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfmodel as G

HERE = os.path.dirname(os.path.abspath(__file__))
CAP = int(os.environ.get('GFMIN_CAP', '20000'))


class Cap(Exception):
    pass


def oracle(pat, cases):
    inp = ''.join('%d\t%s\n' % (f, s) for s, f in cases)
    r = subprocess.run([os.environ.get('BORACLE', HERE + '/boracle'), pat], input=inp, capture_output=True, text=True)
    return [None if l == 'nomatch' else tuple(map(int, l.split())) for l in r.stdout.split('\n')[:len(cases)]]


def gset(m, A):
    """every gchk tuple reachable by the priming walk (the priming table's rows)."""
    g0 = m.prime(())
    seen = {g0}; Q = [g0]
    while Q:
        g = Q.pop()
        for a in A:
            g2 = m.gstep(g, a)
            if g2 not in seen: seen.add(g2); Q.append(g2)
    return seen


class Dfa:
    def __init__(s):
        s.idx = {}; s.S = []; s.Q = []; s.delta = {}; s.endacc = {}; s.out = []

    def add(s, k, out):
        if k not in s.idx:
            if len(s.S) >= CAP: raise Cap()
            s.idx[k] = len(s.S); s.S.append(k); s.Q.append(k); s.out.append(out)
        return s.idx[k]


def build_fwd(m, A):
    d = Dfa(); d.roots = {}; d.rootend = {}
    for g in gset(m, A):
        ent, acc = m.init(g, False)
        d.roots[g] = d.add((ent, g, acc), acc)
        d.rootend[g] = m.init(g, True)[1]
    i = 0
    while i < len(d.Q):
        ent, g, acc = d.Q[i]; me = d.idx[d.Q[i]]; i += 1
        for a in A:
            g2 = m.gstep(g, a)
            e2, a2 = m.step(ent, a, g2, False)
            d.delta[(me, a)] = d.add((e2, g2, a2), a2)
            d.endacc[(me, a)] = m.step(ent, a, g2, True)[1]
    return d


def build_rev(m, A, switch):
    d = Dfa(); d.roots = {}; d.rootend = {}
    for g in gset(m, A):
        ent, acc = m.init(g, False)
        d.roots[g] = d.add(('A', ent, g, acc), ('A', acc))
        d.rootend[g] = m.init(g, True)[1]
    i = 0
    while i < len(d.Q):
        ph, ent, g, acc = d.Q[i]; me = d.idx[d.Q[i]]; i += 1
        nonew = ph == 'R'
        for a in A:
            g2 = m.gstep(g, a)
            e2, a2 = m.step(ent, a, g2, False, nonew)
            d.delta[(me, a)] = d.add((ph, e2, g2, a2), (ph, a2))
            d.endacc[(me, a)] = m.step(ent, a, g2, True, nonew)[1]
        if ph == 'A':
            if switch == 'tent':
                tw = tuple(e for e in ent if e[0] == 'ACC')
            else:
                tw = ent if any(e[1] for e in ent) else ()
            d.delta[(me, 'SW')] = d.add(('R', tw, g, None), ('R', None))
        else:
            d.delta[(me, 'SW')] = me
    return d


def moore(d, A, syms):
    n = len(d.S)
    keys = {}
    part = [keys.setdefault((d.out[i],) + tuple(d.endacc[(i, a)] for a in A), len(keys)) for i in range(n)]
    while True:
        keys = {}
        np_ = [keys.setdefault((part[i],) + tuple(part[d.delta[(i, a)]] for a in syms), len(keys)) for i in range(n)]
        if len(keys) == len(set(part)): return np_
        part = np_


class Min:
    """the emitted tables: per class one output / END row / transition row, taken from a member."""
    def __init__(s, d, A, part, rep_order, sw_from_rep):
        s.cls = part
        rep = {}
        for i in rep_order: rep.setdefault(part[i], i)
        s.rep = rep
        s.out = {c: d.out[i] for c, i in rep.items()}
        s.endacc = {(c, a): d.endacc[(i, a)] for c, i in rep.items() for a in A}
        s.delta = {(c, a): part[d.delta[(i, a)]] for c, i in rep.items() for a in A}
        if (rep[part[0]], 'SW') in d.delta:
            s.delta.update({(c, 'SW'): part[d.delta[(i, 'SW')]] for c, i in rep.items()})
        s.roots = {g: part[i] for g, i in d.roots.items()}
        s.rootend = d.rootend
        s.n = len(rep)


def acc_of(o):
    return o[1] if isinstance(o, tuple) and len(o) == 2 and o[0] in ('A', 'R') else o


def fwd_run(m, T, subj, frm):
    n = len(subj)
    lo = max(0, frm - m.reach)
    g = m.prime(subj[lo:frm])
    if frm == n:
        a0 = T.rootend[g]
        return None if a0 is None else frm - a0
    cur = T.roots[g]; last = None
    if T.out[cur] is not None: last = frm - T.out[cur]
    pos = frm
    while pos < n:
        a = subj[pos]; pos += 1
        if pos == n:
            acc = T.endacc[(cur, a)]
        else:
            cur = T.delta[(cur, a)]; acc = T.out[cur]
        if acc is not None: last = pos - acc
    return last


def rev_run(m, T, subj, frm, e):
    n = len(subj)
    g = m.prime(subj[e:min(n, e + m.reach)][::-1])
    best = [None]

    def rec(p, acc):
        if acc is not None:
            st = p + acc
            best[0] = st if best[0] is None else min(best[0], st)
    if e == 0:
        rec(0, T.rootend[g]); return best[0]
    cur = T.roots[g]; rec(e, acc_of(T.out[cur])); pos = e
    while pos > frm:
        pos -= 1; a = subj[pos]
        if pos == 0:
            rec(0, T.endacc[(cur, a)]); return best[0]
        cur = T.delta[(cur, a)]; rec(pos, acc_of(T.out[cur]))
    cur = T.delta[(cur, 'SW')]
    lower = max(0, frm - m.back)
    while pos > lower:
        pos -= 1; a = subj[pos]
        if pos == 0:
            rec(0, T.endacc[(cur, a)]); break
        cur = T.delta[(cur, a)]; rec(pos, acc_of(T.out[cur]))
    return best[0]


def make_tables(fwd, rev, A, kw):
    minimize = kw.get('minimize', True)
    df = build_fwd(fwd, A); dr = build_rev(rev, A, kw.get('switch', 'tent'))
    if minimize:
        if kw.get('fkey', 'val') == 'truth':
            saved = df.out; df.out = [o is not None for o in saved]
            saved_end = df.endacc; df.endacc = {k: v is not None for k, v in saved_end.items()}
            pf = moore(df, A, A)
            df.out = saved; df.endacc = saved_end
        else:
            pf = moore(df, A, A)
        joint = kw.get('twin', 'joint') == 'joint'
        pr = moore(dr, A, list(A) + (['SW'] if joint else []))
    else:
        pf = list(range(len(df.S))); pr = list(range(len(dr.S)))
    Tf = Min(df, A, pf, range(len(df.S)), False)
    order = range(len(dr.S)) if kw.get('twinrep', 'first') == 'first' else range(len(dr.S) - 1, -1, -1)
    Tr = Min(dr, A, pr, order, True)
    nA = sum(1 for k in dr.S if k[0] == 'A'); nR = len(dr.S) - nA
    return Tf, Tr, (len(df.S), Tf.n, nA, nR, Tr.n)


def letters(p):
    return sorted(set(ch for ch in p if ch.isalpha()))


def main():
    pf, maxlen = sys.argv[1], int(sys.argv[2])
    kw = {}
    for a in sys.argv[3:]:
        k, v = a.split('='); kw[k] = {'True': True, 'False': False}.get(v, v)
    gkw = {k: v for k, v in kw.items() if k not in ('twin', 'switch', 'fkey', 'minimize', 'count', 'twinrep')}
    opts = G.Opts(**gkw)
    pats = [l.rstrip('\n') for l in open(pf) if l.strip() and not l.startswith('#')]
    tot = bad_total = skipped = 0
    for pat in pats:
        L = letters(pat)
        sub_alpha = L if 3 <= len(L) <= 5 else ((L + [c for c in 'abc' if c not in L])[:3] if len(L) < 3 else L[:5])
        A = sorted(set(sub_alpha) | set(L) | {'#'})
        ast = G.parse(pat)
        fwd = G.Machine(ast, A, 'fwd', opts); rev = G.Machine(ast, A, 'rev', opts)
        if not (fwd.admitted and rev.admitted):
            print('%-28s SKIP not admitted (unbounded body)' % pat, flush=True); skipped += 1; continue
        try:
            Tf, Tr, cnt = make_tables(fwd, rev, A, kw)
        except Cap:
            print('%-28s SKIP cap %d' % (pat, CAP), flush=True); skipped += 1; continue
        cs = 'fwd %d->%d rev ADMIT %d RESOLVE %d ->%d' % cnt
        if kw.get('count'):
            print('%-28s %s' % (pat, cs), flush=True); continue
        cases = []
        for n in range(maxlen + 1):
            for t in itertools.product(sub_alpha, repeat=n):
                s = ''.join(t)
                froms = range(n + 1) if n <= min(maxlen, 5) else [0]
                for f in froms: cases.append((s, f))
        want = oracle(pat, cases)
        bad = []
        for (s, f), w in zip(cases, want):
            e = fwd_run(fwd, Tf, s, f)
            if e is None:
                got = None
            else:
                st = rev_run(rev, Tr, s, f, e)
                got = None if st is None else (st, e)
            if got != w: bad.append((len(s), s, f, got, w))
        tot += len(cases); bad_total += len(bad)
        print('%-28s cases=%6d wrong=%5d %s minwit=%s' % (pat, len(cases), len(bad), cs, min(bad) if bad else '-'), flush=True)
    print('TOTAL cases=%d wrong=%d skipped=%d opts=%s' % (tot, bad_total, skipped, kw))


if __name__ == '__main__':
    main()
