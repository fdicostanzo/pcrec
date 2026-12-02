"""SEEDS lens: 3.2 item 4's PROJECTION + 3.6's priming table (unprojected rows, projected start-index column), built
literally over the committed model's machines (copies), for the search (forward + joint reverse), adfa and nedfa.
proj=exact   reset slot c when every entry's byte distance to c's N_CHK is >= w_c (the anyc wrapper thread is an entry)
proj=design  as exact, plus the text's extra 'start thread' condition (distance from the root >= w_c) on wrapped machines
proj=off1    PLANT: reset at distance >= w_c - 1
proj=noany   PLANT: the wrapper's any-byte thread is not counted (start thread ignored)
proj=none    no projection (the committed model)
PROVENANCE: written by r133's SEEDS critic, adopted unchanged by lane graphdesign4 (2026-12-01) for graph_form.md rev 3;
it uses seeds.py's oracle, so set BORACLE2=<path>. usage: BORACLE2=... python3 -I -B proj.py POOL site=search|adfa|nedfa proj=.. gen=.. [maxlen=5]
"""
import sys, os, itertools, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfmodel as G
import gfmin as F
import seeds as SD

INF = 10**9

def dists(m):
    nfa = m.nfa.n; out = {}
    for cid, (side, pol, ck, w, slot) in enumerate(m.chk):
        if side != 'C': continue
        cn = [i for i, t in enumerate(nfa) if t[0] == 'chk' and t[1] == cid][0]
        D = [INF] * len(nfa); D[cn] = 0; ch = True
        while ch:
            ch = False
            for i, t in enumerate(nfa):
                if i == cn: continue
                if t[0] == 'split': v = min([D[o] for o in t[1]] + [INF])
                elif t[0] == 'chk': v = D[t[2]]
                elif t[0] == 'char': v = 1 + D[t[2]] if D[t[2]] < INF else INF
                else: v = INF
                if v < D[i]: D[i] = v; ch = True
        out[slot] = (D, w)
    return out

def mk_project(m, mode, wrapped):
    DS = dists(m)
    anyc = None
    if wrapped:
        anyc = [i for i, t in enumerate(m.nfa.n) if t[0] == 'char' and t[2] == m.start][0]
    def project(g, ent):
        if mode == 'none' or not g: return g
        g = list(g)
        for slot, (D, w) in DS.items():
            thr = w - 1 if mode == 'off1' else w
            ok = True
            for e in ent:
                x = e[0]
                if x == 'ACC': continue
                if mode == 'noany' and x == anyc: continue
                if D[x] < thr: ok = False; break
            if ok and mode == 'design' and wrapped and D[m.start] < thr: ok = False
            if ok: g[slot] = m.chk[m.cons[slot]][2].start
        return tuple(g)
    return project

def build_f(m, A, project, ne=None):
    d = F.Dfa(); d.roots = {}; d.rootend = {}
    for g in F.gset(m, A):
        ent, acc = SD.start_close(m, g, False, ne)
        d.roots[g] = d.add((ent, project(g, ent), acc), acc)
        d.rootend[g] = SD.start_close(m, g, True, ne)[1]
    i = 0
    while i < len(d.Q):
        ent, g, acc = d.Q[i]; me = d.idx[d.Q[i]]; i += 1
        for a in A:
            g2 = m.gstep(g, a)
            e2, a2 = m.step(ent, a, g2, False)
            d.delta[(me, a)] = d.add((e2, project(g2, e2), a2), a2)
            d.endacc[(me, a)] = m.step(ent, a, g2, True)[1]
    return d

def build_r(m, A, project):
    d = F.Dfa(); d.roots = {}; d.rootend = {}
    for g in F.gset(m, A):
        ent, acc = m.init(g, False)
        d.roots[g] = d.add(('A', ent, project(g, ent), acc), ('A', acc))
        d.rootend[g] = m.init(g, True)[1]
    i = 0
    while i < len(d.Q):
        ph, ent, g, acc = d.Q[i]; me = d.idx[d.Q[i]]; i += 1
        nonew = ph == 'R'
        for a in A:
            g2 = m.gstep(g, a)
            e2, a2 = m.step(ent, a, g2, False, nonew)
            d.delta[(me, a)] = d.add((ph, e2, project(g2, e2), a2), (ph, a2))
            d.endacc[(me, a)] = m.step(ent, a, g2, True, nonew)[1]
        if ph == 'A':
            tw = tuple(e for e in ent if e[0] == 'ACC')
            d.delta[(me, 'SW')] = d.add(('R', tw, project(g, tw), None), ('R', None))
        else:
            d.delta[(me, 'SW')] = me
    return d

def main():
    pf = sys.argv[1]
    kw = dict(a.split('=', 1) for a in sys.argv[2:])
    kw = {k: {'True': True, 'False': False}.get(v, v) for k, v in kw.items()}
    site = kw.pop('site'); gen = kw.pop('gen', 'exh'); mode = kw.pop('proj', 'exact')
    maxlen = int(kw.pop('maxlen', 5)); N = int(kw.pop('n', 100)); LEN = int(kw.pop('len', 12)); seed = int(kw.pop('seed', 1))
    kwp = {'prime1': kw.pop('prime1', False)}
    opts = G.Opts(**kw)
    pats = [l.rstrip('\n') for l in open(pf) if l.strip() and not l.startswith('#')]
    tot = badt = 0; rnd = random.Random(seed); cnts = [0, 0]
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
                df = build_f(fwd, A, mk_project(fwd, mode, True))
                dr = build_r(rev, A, mk_project(rev, mode, False))
                Tf = F.Min(df, A, F.moore(df, A, A), range(len(df.S)), False)
                Tr = F.Min(dr, A, F.moore(dr, A, list(A) + ['SW']), range(len(dr.S)), True)
                cnt = (len(df.S), Tf.n, len(dr.S), Tr.n)
                def run(s, f):
                    e = F.fwd_run(fwd, Tf, s, f)
                    if e is None: return None
                    st = F.rev_run(rev, Tr, s, f, e)
                    return None if st is None else (st, e)
                flags = ''
            else:
                m = G.Machine(ast, A, 'fwd', opts, anchored=True)
                if not m.admitted: raise F.Cap()
                d = build_f(m, A, mk_project(m, mode, False), 'nonew' if site == 'nedfa' else None)
                T = F.Min(d, A, F.moore(d, A, A), range(len(d.S)), False)
                cnt = (len(d.S), T.n)
                if kwp.get('prime1'): m.reach = min(m.reach, 1)   # PLANT: today's one-byte seed at the PRIME site
                run = lambda s, f: SD.anch_run(m, T, s, f)
                flags = 'AN' if site == 'nedfa' else 'A'
        except F.Cap:
            print('%-30s SKIP' % pat, flush=True); continue
        want = SD.oracle(pat, cases, flags)
        bad = [(len(s), s, f, run(s, f), w) for (s, f), w in zip(cases, want) if run(s, f) != w]
        tot += len(cases); badt += len(bad)
        print('%-30s cases=%6d wrong=%5d states=%s minwit=%s' % (pat, len(cases), len(bad), cnt, min(bad) if bad else '-'), flush=True)
    print('TOTAL site=%s proj=%s gen=%s cases=%d wrong=%d %s' % (site, mode, gen, tot, badt, kw))

if __name__ == '__main__':
    main()
