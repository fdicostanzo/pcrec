"""question 1, further: what in main's places makes them good.   places.py N KINDS CORE SET   all arms hold main's own text; only the places differ. SET: a key of S"""
import sys, random
from lab import *
n, kinds, core, what = int(sys.argv[1]), sys.argv[2].split(','), sys.argv[3], sys.argv[4]
t, m = Walk(rd(n, 'Zt'), 'Zt'), Walk(rd(n, 'Zm'), 'Zm'); wt, wm = where(t.s, t), where(m.s, m); tm = pair(t, m); f = t.first
q = where(t.text({l: 2048 + 128 * i for i, l in enumerate(t.blocks)}), t); SZ = {l: b + 3 - a for l, (a, b) in q.items()}
Lt = {l: wt[l][0] for l in t.blocks}; Lm = {l: wm[tm[l]][0] for l in t.blocks if l in tm}; rest = [l for l in t.blocks if l not in tm]
B = 1024
def fit(L):
    e = 0; o = {}
    for l, v in sorted(L.items(), key=lambda z: z[1]):
        while v < e: v += 64
        o[l] = v; e = v + SZ[l]
    for l in t.blocks:
        if l not in o: e = -(-e // 64) * 64; o[l] = e; e += SZ[l]
    return o
def row(order, step=48): return {l: step * i for i, l in enumerate(order)}
mo = sorted(Lm, key=Lm.get); to = sorted(Lt, key=Lt.get); end = max(Lt.values()) + 64
def moved(L, l, to_): L = dict(L); L[l] = to_; return L
S = {}
S['ends'] = {'main, its own places': Lt, "the mend's places": Lm,
  "the mend's, first state in front": moved({l: v + 64 for l, v in Lm.items()}, f, 64), "main's, first state last": moved(Lt, f, end), "main's order, 48 apart": row(to), "the mend's order, 48 apart": row(mo),
  "main's order, 64 apart": row(to, 64), "the mend's order, first in front, 48 apart": row([f] + [l for l in mo if l != f]), "main's, first state 16 on": None, "main's, the others 16 on": {l: v + (16 if l != f else 0) for l, v in Lt.items()}, "main's, the others 64 on": {l: v + (64 if l != f else 0) for l, v in Lt.items()}, "main's, the others 256 on": {l: v + (256 if l != f else 0) for l, v in Lt.items()}}
S['ends']["main's, first state 16 on"] = {l: v - (16 if l == f else 0) for l, v in Lt.items()}
r64 = lambda d: {l: 64 * i + (d if l == f else 0) for i, l in enumerate(mo)}
S['bits'] = {"the mend's places": Lm, **{"the mend's, first state %d on" % d: {l: v + (d if l == f else 0) for l, v in Lm.items()} for d in (4, 8, 12, 16, 24, 40)}, 'main, its own places': Lt, "main's, first state 8 on": {l: v - (8 if l == f else 0) for l, v in Lt.items()},
  **{'64 apart, first state %d on' % d: r64(d) for d in (0, 8, 16, 32, 48, 56)}}
if __name__ == '__main__':
    A = {}; W = {}
    for i, (name, L) in enumerate(S[what].items()): k = 'a' + chr(97 + i); o = fit(L); A[k] = (t.text({l: v + B for l, v in o.items()}), 'Zt'); W[k] = name
    d, off = program('bisect%d' % n, A); D = run(d, off, n, kinds, core); show(D, kinds, W)
