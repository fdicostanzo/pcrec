"""fefe435e8 vs tip: which rows' texts move (default and deny), and is each mover a RAISE site.
argv: W OLDPCREC NEWPCREC OUTDIR POP.tsv..."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
W, OP, NP, OUT = sys.argv[1:5]
sys.path[:0] = [W + '/tests/memfn/timing', W + '/tests/memfn']
import u2time_lib as L, wrap_shape_check as WS
rows = []
for f in sys.argv[5:]:
    for r in L.read_pop(f) if 'u2time' in f else []:
        rows.append((os.path.basename(f), r['id'], r['args'], L.unesc(r['pattern_esc'])))
    if 'fresh3' in f:
        for ln in open(f, encoding='latin-1').read().splitlines():
            t = ln.split('\t')
            if len(t) > 4 and re.match(r'g\d{4}$', t[0]):
                rows.append(('fresh3', t[0], t[4], L.unesc(t[3])))
def one(x):
    src, i, a, p = x
    res = {}
    for arm, ex in (('dflt', []), ('deny', ['--memfn=no-walk-loop'])):
        t = []
        for tag, pc in (('o', OP), ('n', NP)):
            d = os.path.join(OUT, src, i, arm, tag); os.makedirs(d, exist_ok=True)
            rc, _ = L.compile_c(pc, a, p, d + '/a.c', ex)
            t.append(open(d + '/a.c', 'rb').read() + (open(d + '/a.h', 'rb').read() if os.path.exists(d + '/a.h') else b'') if rc == 0 else b'REFUSED')
        res[arm] = t[0] != t[1]
        if arm == 'dflt':
            res['raise'] = bool(WS.WL_RAISED.search(t[1])); res['wl'] = b'_WL(' in t[1]
            res['clamp'] = b'_c < rx_mf1_n ? rx_mf1_c : rx_mf1_n)' in t[1]
    return src, i, res
with ThreadPoolExecutor(8) as P:
    R = list(P.map(one, rows))
mv = [(s, i, r) for s, i, r in R if r['dflt'] or r['deny']]
print('rows %d; default movers %d; deny movers %d' % (len(R), sum(r['dflt'] for _, _, r in R), sum(r['deny'] for _, _, r in R)))
print('RAISE sites with WL (tip): %d; clamp present: %d' % (sum(r['raise'] and r['wl'] for _, _, r in R), sum(r['clamp'] for _, _, r in R)))
bad = [(s, i) for s, i, r in R if r['dflt'] != (r['raise'] and r['wl']) or r['deny'] or r['clamp'] != (r['raise'] and r['wl'])]
print('movers that are not RAISE sites, or RAISE sites that did not move, or deny movers: %d %s' % (len(bad), bad[:20]))
for s, i, r in mv:
    print('MOVER %s %s raise=%s' % (s, i, r['raise']))
