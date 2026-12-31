"""covchoice2: one site fact for the loop's form, tried on this run's units (a LEAD, chosen on the data it is read from).
python3 -I cut.py SCRATCH gcc|clang    RULE: TA (table, step apart) where the rule says so, today's loop elsewhere; `walk` units."""
import os, sys, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from reading import *
W = form('walk'); RU = {'today': lambda i: False, 'share<0.10': lambda i: stop(i) < .1, 'share<0.10 or compares>=5': lambda i: stop(i) < .1 or ncmp(i) >= 5,
  'share<0.10 or (compares>=5 and share<0.35)': lambda i: stop(i) < .1 or ncmp(i) >= 5 and stop(i) < .35, 'share<0.30': lambda i: stop(i) < .3, 'compares>=3': lambda i: ncmp(i) >= 3,
  'compares>=3 and share<0.10': lambda i: ncmp(i) >= 3 and stop(i) < .1, 'compares>=3 and share<0.35': lambda i: ncmp(i) >= 3 and stop(i) < .35, 'compares>=4': lambda i: ncmp(i) >= 4, 'always': lambda i: True}
sh = lambda L: ', '.join('%+.2f(%.2f) %s' % (d, n, R[i]['pattern_esc'][:24]) for d, n, i in sorted(L, reverse=True)[:4])
for nme, f in RU.items():
    print('%s: %d of %d units take the table' % (nme, sum(map(f, W)), len(W)))
    for t in (NAT,) + tuple((x,) for x in NAT + ('none', 'dense', 'near', 'short')):
        L = [(q[0], q[1], i) for i in W if f(i) for q in [cmp(i, 'TA', 'COV', t)] if q and q[0] > q[1]]; G = [q[0] for i in W if f(i) for q in [cmp(i, 'TA', 'COV', t)] if q and q[0] < -q[1]]
        print('   %-7s against today: slower %2d sum %.2f; faster %2d sum %.2f; worst: %s' % ('natural' if t is NAT else t[0], len(L), sum(x[0] for x in L), len(G), sum(G), sh(L)))
    for t in (NAT, ('none',)):
        L = [(q[0], q[1], i) for i in W for q in [cmp(i, 'TA' if f(i) else 'COV', 'UNA', t)] if q and q[0] > q[1]]
        print('   %-7s against the old scan: slower %2d sum %.2f; worst: %s' % ('natural' if t is NAT else t[0], len(L), sum(x[0] for x in L), sh(L)))
