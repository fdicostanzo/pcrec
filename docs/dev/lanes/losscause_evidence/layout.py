"""question 1: the states' places.   layout.py N KINDS CORE [LAYS]   main and the mend, each with its own text, with the other's places, and with drawn places"""
import sys, random
from lab import *
n, kinds, core = int(sys.argv[1]), sys.argv[2].split(','), sys.argv[3]; lays = int(sys.argv[4]) if sys.argv[4:] else 8
t, m = Walk(rd(n, 'Zt'), 'Zt'), Walk(rd(n, 'Zm'), 'Zm'); wt, wm = where(t.s, t), where(m.s, m); tm = pair(t, m); mt = {v: k for k, v in tm.items()}
def size(w): q = where(w.text({l: 2048 + 128 * i for i, l in enumerate(w.blocks)}), w); return {l: b + 3 - a for l, (a, b) in q.items()}
SZ = {t.p: size(t), m.p: size(m)}
def fit(w, L):
    """places L for w's blocks; a block that no longer fits goes on by 64, and all behind it (said); those without a partner go last"""
    s = SZ[w.p]; e = 0; more = 0; o = {}
    for l, v in sorted(L.items(), key=lambda z: z[1]):
        while v + more < e: more += 64
        o[l] = v + more; e = o[l] + s[l]
    for l in w.blocks:
        if l not in o: e = -(-e // 64) * 64; o[l] = e; e += s[l]
    if more: print('   %s: places moved on by %d in all' % (w.p, more))
    return o
print('states %d; first state: main %s, mend %s; jump behind its label, main %s, mend %s' % (len(tm), wt[t.first], wm[m.first], sorted({b - a for a, b in wt.values()}), sorted({b - a for a, b in wm.values()})))
up = lambda L: {l: v + 64 * max(0, -(-(1024 - min(L.values())) // 64)) for l, v in L.items()}      # room for the code that is no block
Lt = {l: v[0] for l, v in wt.items()}; Lm = {l: v[0] for l, v in wm.items()}
A = {'ta': (t.s, 'Zt'), 'tb': (t.s, 'Zt'), 'ma': (m.s, 'Zm'), 'mb': (m.s, 'Zm')}; W = {'ta': 'main', 'tb': 'main, twin', 'ma': 'mend', 'mb': 'mend, twin'}
def add(k, w, lay, name): A[k] = (w.text(up(fit(w, lay))), w.p); W[k] = name
add('tc', t, Lt, 'main, blocks moved as one'); add('mc', m, Lm, 'mend, blocks moved as one')
add('td', t, {l: Lm[tm[l]] for l in t.blocks if l in tm}, "main, the mend's places"); add('md', m, {l: Lt[mt[l]] for l in m.blocks if l in mt}, "mend, main's places")
add('te', t, {l: v + 8 for l, v in Lt.items()}, 'main, 8 further'); add('me', m, {l: v + 8 for l, v in Lm.items()}, 'mend, 8 further')
step = lambda w, k, o=0: {l: k * i + o for i, l in enumerate(w.blocks)}
add('tf', t, step(t, 64), 'main, a state a line'); add('mf', m, step(m, 64), 'mend, a state a line')
for i in range(6):
    R = random.Random(i); o = t.blocks[:]; R.shuffle(o); L = {l: 48 * k for k, l in enumerate(o)}; add('r%d' % i, t, L, 'main, drawn order %d' % i)
    add('s%d' % i, m, {tm[l]: v for l, v in L.items() if l in tm}, 'mend, drawn order %d' % i)
d, off = program('layout%d' % n, A, lays); D = run(d, off, n, kinds, core) if core != '-' else None
if D: show(D, kinds, W)
