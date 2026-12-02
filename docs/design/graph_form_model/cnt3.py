"""cnt3.py: BUILT (interned, roots included) and minimized state counts per machine, as the caps count them.

Adopted by lane graphdesign4 (2026-12-01, graph_form.md rev 3) from r133's BOUNDS critic's `cnt.py` (r133 BOUNDS-1/-2/-11
(c): "binds at" figures are derived from counts PRINTED per machine, never hand arithmetic); the critic's logic kept,
made to run from this directory, a `switch=` option added for r133 BOUNDS-6's re-aimed count plant.
usage: python3 -I -B cnt3.py fwd|rev|both [switch=tent|all] PAT ...   (GFMIN_CAP defaults to 200000 here)
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('GFMIN_CAP', '200000')
import gfmin as M, gfmodel as G
opts = G.Opts(rev1=True, rev_scan='min', rev_accept='min', rev_lower='past')
mode = sys.argv[1]; args = sys.argv[2:]; switch = 'tent'
if args and args[0].startswith('switch='): switch = args.pop(0).split('=', 1)[1]
for pat in args:
    L = M.letters(pat)
    sub = L if 3 <= len(L) <= 5 else ((L + [c for c in 'abc' if c not in L])[:3] if len(L) < 3 else L[:5])
    A = sorted(set(sub) | set(L) | {'#'})
    ast = G.parse(pat)
    t0 = time.time(); out = [pat]
    try:
        if mode in ('fwd', 'both'):
            m = G.Machine(ast, A, 'fwd', opts); d = M.build_fwd(m, A)
            ent = sum(len(k[0]) for k in d.S); t1 = time.time()
            p = M.moore(d, A, A); out.append('fwd built %d ent %d min %d gtuples %d build %.2fs' % (len(d.S), ent, len(set(p)), len(M.gset(m, A)), t1 - t0))
        if mode in ('rev', 'both'):
            t0 = time.time()
            m = G.Machine(ast, A, 'rev', opts); d = M.build_rev(m, A, switch)
            nA = sum(1 for k in d.S if k[0] == 'A'); entA = sum(len(k[1]) for k in d.S if k[0] == 'A'); entR = sum(len(k[1]) for k in d.S if k[0] == 'R')
            t1 = time.time(); p = M.moore(d, A, list(A) + ['SW'])
            out.append('rev(switch=%s) ADMIT %d RESOLVE %d built %d entA %d entR %d jointmin %d build %.2fs min %.2fs' % (switch, nA, len(d.S) - nA, len(d.S), entA, entR, len(set(p)), t1 - t0, time.time() - t1))
    except M.Cap:
        out.append('CAP')
    print(' | '.join(out), flush=True)
