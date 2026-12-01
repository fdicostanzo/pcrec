"""SEEDS lens (r133) extension of the committed model (copies only): the seed sites the pools never reach.
site=adfa   the match-here entry: the UNWRAPPED forward machine, primed by the shared table (gset), anchored at
            search_from; oracle PCRE2_ANCHORED.
site=nedfa  the find-all retry: unwrapped, notempty start root; oracle PCRE2_ANCHORED|PCRE2_NOTEMPTY_ATSTART.
            ne=zero  : today's Mach.noacc carried (prune off, the view's accept zeroed AFTER the closure; tentatives kept)
            ne=nonew : the start closure does not enter N_ACCEPT (NO_NEW_ACCEPT), the Part 8 field's reading
site=search the forward search + reverse pass (gfmin's own runs), for long random subjects.
gen=exh MAXLEN (every subject, every from)  |  gen=rand N LEN SEED (random subjects, every from)
Answers come from MINIMIZED tables only (gfmin.moore / Min), as gfmin does.
usage: python3 -I -B seeds.py POOL site=.. gen=.. [maxlen=5] [n=..] [len=..] [seed=..] [ne=..] + gfmodel Opts

PROVENANCE: written by r133's SEEDS critic (docs/dev/reviews/2026-12-01-r133-graphform3/seeds.md), adopted by lane
graphdesign4 (2026-12-01) for graph_form.md rev 3; its rules kept as written. Rev 3 additions (defaults reproduce the
critic's runs exactly; each option's first value is the default):
  BORACLE2=<path>      the oracle binary (build boracle2.c into scratch; the critic's copy sat beside the script)
  deadgate=col|s0|off  (adfa/nedfa) SEEDS-2: the scan's dead-entry gate. col = rev 3 (the gate READS the start-index
                       column: any dead root -> `dead_entry`, a dead root answers nomatch); s0 = PLANT, rev 2's
                       reader (`dfa_entry_can_be_dead` from s0 alone; no context atom in the model, so no s1u): a
                       dead root behind a live s0 is installed and read, scored wrong as 'OOB'; off = the critic's
                       run (no gate modelled: the model's dead state answers nomatch by itself)
  cover=none|fix|primed|plant  (search) BOUNDS-9: a LOCATE `cover` reader that takes the end from the walk depth at an
                       accept, ignoring `adist`. fix = rev 3's conjunct (decline when any accept of the forward table
                       has adist != 0); primed = rev 2's conjunct (decline only through `dfa_primed`, a forward
                       consumed-side checker); plant = never declines; none = no cover form (the default)
  revend=none|fix|primed|plant (search) BOUNDS-8: a rev-end form W walk = the reverse machine run WITHOUT its RESOLVE
                       phase (stops at search_from). fix = rev 3's fact (decline when the reverse build has an
                       UPCOMING-side checker); primed = rev 2's text (`dfa_primed` of the reverse build, a lookahead);
                       plant = never declines
  site=whole whole=inside|post  r134 M3: WHOLE mode, oracle PCRE2_ANCHORED|PCRE2_ENDANCHORED. inside = rev 3, the
                       WHOLE build `(?:P)\\z` (the end anchor inside the unwrapped machine, today's idiom);
                       post = PLANT, rev 2's 7.2 (the anchored match-here entry of P, then end == n)
"""
import sys, itertools, subprocess, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfmodel as G
import gfmin as F

HERE = os.path.dirname(os.path.abspath(__file__))

def oracle(pat, cases, flags):
    inp = ''.join('%d\t%s\n' % (f, s) for s, f in cases)
    r = subprocess.run([os.environ.get('BORACLE2', HERE + '/boracle2'), pat, flags or '-'], input=inp, capture_output=True, text=True)
    return [None if l == 'nomatch' else tuple(map(int, l.split())) for l in r.stdout.split('\n')[:len(cases)]]

def start_close(m, g, at_end, ne):
    if ne is None: return m.init(g, at_end)
    sp = m.prune; m.prune = False
    try:
        if ne == 'zero':
            ent, acc = m.close([('walk', m.start, frozenset())], g, at_end)
            return ent, None
        return m.close([('walk', m.start, frozenset())], g, at_end, True)
    finally:
        m.prune = sp

def build_anch(m, A, ne):
    d = F.Dfa(); d.roots = {}; d.rootend = {}
    for g in F.gset(m, A):
        ent, acc = start_close(m, g, False, ne)
        d.roots[g] = d.add((ent, g, acc), acc)
        d.rootend[g] = start_close(m, g, True, ne)[1]
    d.deadroot = {g: d.S[i][0] == () and d.S[i][2] is None for g, i in d.roots.items()}
    i = 0
    while i < len(d.Q):
        ent, g, acc = d.Q[i]; me = d.idx[d.Q[i]]; i += 1
        for a in A:
            g2 = m.gstep(g, a)
            e2, a2 = m.step(ent, a, g2, False)
            d.delta[(me, a)] = d.add((e2, g2, a2), a2)
            d.endacc[(me, a)] = m.step(ent, a, g2, True)[1]
    return d

def anch_run(m, T, subj, frm, gate=None):
    """the emitted anchored scan (emit_anchored_scan): last accept from search_from; answer (from, last).
    gate (rev 3, SEEDS-2): (dead_roots, mode); a dead root behind no gate is the out-of-range read 'OOB'."""
    n = len(subj)
    g = m.prime(subj[max(0, frm - m.reach):frm])
    if gate is not None and frm < n and gate[1] != 'off' and gate[0].get(g):
        g0 = m.prime(())
        fires = any(gate[0].values()) if gate[1] == 'col' else gate[0].get(g0, False)
        return None if fires else 'OOB'
    if frm == n:
        a0 = T.rootend[g]
        return None if a0 is None else (frm, frm - a0)
    cur = T.roots[g]; last = None
    if T.out[cur] is not None: last = frm - T.out[cur]
    pos = frm
    while pos < n:
        a = subj[pos]; pos += 1
        if pos == n: acc = T.endacc[(cur, a)]
        else:
            cur = T.delta[(cur, a)]; acc = T.out[cur]
        if acc is not None: last = pos - acc
    return None if last is None else (frm, last)

def fwd_run_depth(m, T, subj, frm):
    """BOUNDS-9: gfmin.fwd_run with every accept read as distance 0 (the walk depth = the end), as cover's
    cc_width/cc_end read it today (known.c), i.e. an `adist` value reader that never reads `adist`."""
    n = len(subj)
    g = m.prime(subj[max(0, frm - m.reach):frm])
    if frm == n: return None if T.rootend[g] is None else frm
    cur = T.roots[g]; last = frm if T.out[cur] is not None else None
    pos = frm
    while pos < n:
        a = subj[pos]; pos += 1
        if pos == n: acc = T.endacc[(cur, a)]
        else: cur = T.delta[(cur, a)]; acc = T.out[cur]
        if acc is not None: last = pos
    return last

def rev_run_noresolve(m, T, subj, frm, e):
    """BOUNDS-8: gfmin.rev_run with no RESOLVE phase: the walk stops at search_from (rev-end form W's loop)."""
    n = len(subj)
    g = m.prime(subj[e:min(n, e + m.reach)][::-1])
    best = [None]
    def rec(p, acc):
        acc = F.acc_of(acc)
        if acc is not None:
            st = p + acc
            best[0] = st if best[0] is None else min(best[0], st)
    if e == 0: rec(0, T.rootend[g]); return best[0]
    cur = T.roots[g]; rec(e, T.out[cur]); pos = e
    while pos > frm:
        pos -= 1; a = subj[pos]
        if pos == 0: rec(0, T.endacc[(cur, a)]); return best[0]
        cur = T.delta[(cur, a)]; rec(pos, T.out[cur])
    return best[0]

def main():
    pf = sys.argv[1]
    kw = dict(a.split('=', 1) for a in sys.argv[2:])
    kw = {k: {'True': True, 'False': False}.get(v, v) for k, v in kw.items()}
    site = kw.pop('site'); gen = kw.pop('gen', 'exh')
    maxlen = int(kw.pop('maxlen', 5)); N = int(kw.pop('n', 200)); LEN = int(kw.pop('len', 12)); seed = int(kw.pop('seed', 1))
    ne = kw.pop('ne', 'nonew')
    deadgate = kw.pop('deadgate', 'col'); cover = kw.pop('cover', 'none'); revend = kw.pop('revend', 'none')
    whole = kw.pop('whole', 'inside'); declined = {'cover': 0, 'revend': 0}
    fkw = {k: kw.pop(k) for k in ('twin', 'switch', 'fkey', 'minimize') if k in kw}
    opts = G.Opts(**kw)
    pats = [l.rstrip('\n') for l in open(pf) if l.strip() and not l.startswith('#')]
    tot = badt = skipped = 0
    rnd = random.Random(seed)
    for pat in pats:
        L = F.letters(pat)
        sub_alpha = L if 3 <= len(L) <= 5 else ((L + [c for c in 'abc' if c not in L])[:3] if len(L) < 3 else L[:5])
        A = sorted(set(sub_alpha) | set(L) | {'#'})
        ast = G.parse(pat)
        cases = []
        if gen == 'exh':
            for k in range(maxlen + 1):
                for t in itertools.product(sub_alpha, repeat=k):
                    s = ''.join(t)
                    for f in range(k + 1): cases.append((s, f))
        else:
            for _ in range(N):
                s = ''.join(rnd.choice(sub_alpha) for _ in range(rnd.randint(0, LEN)))
                for f in range(len(s) + 1): cases.append((s, f))
        try:
            if site == 'search':
                fwd = G.Machine(ast, A, 'fwd', opts); rev = G.Machine(ast, A, 'rev', opts)
                if not (fwd.admitted and rev.admitted): raise F.Cap()
                Tf, Tr, cnt = F.make_tables(fwd, rev, A, fkw)
                anyd = lambda T: any(v not in (None, 0) for v in list(T.out.values()) + list(T.endacc.values()) + list(T.rootend.values()))
                cov_dec = {'none': True, 'fix': anyd(Tf), 'primed': bool(fwd.cons), 'plant': False}[cover]
                rv_dec = {'none': True, 'fix': any(c[0] == 'U' for c in rev.chk), 'primed': bool(rev.cons), 'plant': False}[revend]
                declined['cover'] += cover != 'none' and cov_dec; declined['revend'] += revend != 'none' and rv_dec
                def run(s, f):
                    e = F.fwd_run(fwd, Tf, s, f) if cov_dec else fwd_run_depth(fwd, Tf, s, f)
                    if e is None: return None
                    st = F.rev_run(rev, Tr, s, f, e) if rv_dec else rev_run_noresolve(rev, Tr, s, f, e)
                    return None if st is None else (st, e)
                flags = ''
            elif site == 'whole':
                if whole == 'inside':
                    m = G.Machine(G.parse('(?:%s)\\z' % pat), A, 'fwd', opts, anchored=True)
                else:
                    m = G.Machine(ast, A, 'fwd', opts, anchored=True)
                if not m.admitted: raise F.Cap()
                d = build_anch(m, A, None)
                T = F.Min(d, A, F.moore(d, A, A), range(len(d.S)), False)
                cnt = (len(d.S), T.n)
                def run(s, f, m=m, T=T):
                    r = anch_run(m, T, s, f)
                    return r if r is None or r[1] == len(s) else None
                flags = 'AE'
            else:
                m = G.Machine(ast, A, 'fwd', opts, anchored=True)
                if not m.admitted: raise F.Cap()
                d = build_anch(m, A, ne if site == 'nedfa' else None)
                part = F.moore(d, A, A) if fkw.get('minimize', True) else list(range(len(d.S)))
                T = F.Min(d, A, part, range(len(d.S)), False)
                cnt = (len(d.S), T.n)
                gate = (d.deadroot, deadgate)
                run = lambda s, f: anch_run(m, T, s, f, gate)
                flags = 'AN' if site == 'nedfa' else 'A'
        except F.Cap:
            print('%-30s SKIP' % pat, flush=True); skipped += 1; continue
        want = oracle(pat, cases, flags)
        bad = [(len(s), s, f, run(s, f), w) for (s, f), w in zip(cases, want) if run(s, f) != w]
        tot += len(cases); badt += len(bad)
        print('%-30s cases=%6d wrong=%5d states=%s minwit=%s' % (pat, len(cases), len(bad), cnt, min(bad) if bad else '-'), flush=True)
    extra = ''
    if site in ('adfa', 'nedfa'): extra = ' deadgate=%s' % deadgate
    if site == 'search' and (cover != 'none' or revend != 'none'):
        extra = ' cover=%s revend=%s declined=%s' % (cover, revend, declined)
    if site == 'whole': extra = ' whole=%s' % whole
    print('TOTAL site=%s gen=%s cases=%d wrong=%d skipped=%d ne=%s %s %s%s' % (site, gen, tot, badt, skipped, ne, fkw, kw, extra))

if __name__ == '__main__':
    main()
