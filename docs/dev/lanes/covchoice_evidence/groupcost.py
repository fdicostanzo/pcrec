"""covchoice2: the fixed-place patterns whose search is a byte loop or a hop, cycles a byte.  python3 -I groupcost.py SCRATCH gcc|clang
OFF is timed for c12-c23 and n1 only; for the rest UNA (the forward scan on the DFA) stands in for it: first the table that says how near they are."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from reading import *
G = [i for i in R if has(i, 'OFF')]
print('OFF against UNA and today (COV) against OFF: natural mean, no match, dense; diff (noise)')
for i in G: print('  %-4s %-26s' % (i, R[i]['pattern_esc'][:26]), ' '.join('%s %s' % (a + '-' + b, ' '.join('%+.2f(%.2f)' % cmp(i, a, b, t) for t in (NAT, ('none',), ('dense',)))) for a, b in (('OFF', 'UNA'), ('COV', 'OFF')) ))
Y = [r for r in csv.DictReader(open(D + '/groups.tsv', encoding='latin-1'), delimiter='\t', quoting=3) if r['free_form'] in ('walk', 'walk-table', 'hop')]
near = {'\\\\b(\\\\d{4})\\\\b': 'n1', '\\\\b(\\\\w\\\\w)\\\\b': 'c15'}
for r in Y:
    u = near.get(r['pattern_esc'], r['unit']); 
    if u == '-': print('  not timed here: %-11s %s' % (r['free_form'], r['pattern_esc'][:60])); continue
    b = 'OFF' if has(u, 'OFF') else 'UNA'
    print('  %-34s %-10s unit %s share %.3f base %s' % (r['pattern_esc'][:34], r['free_form'], u, stop(u) if R[u]['m_stop'] != '-' else -1, b), '| nat, none, dense:', ' ; '.join('%s %s' % (a, ' '.join('%.2f' % (nm(u, a) if t is NAT else F[u, t[0], a]) + ('(%+.2f)' % cmp(u, a, b, t)[0]) for t in (NAT, ('none',), ('dense',)) if t is NAT or (u, t[0], a) in F)) for a in (b, 'COV', 'UNA', 'TA', 'HBR', 'NOH', 'C67') if has(u, a)))
print('two memchr: units slower today than UNA'); 
for t in (NAT, ('none',), ('dense',), ('near',)): print('  ', t, [('%+.2f(%.2f)' % q, R[i]['pattern_esc'][:30], R[i]['weight']) for i in form('two-memchr') for q in [cmp(i, 'COV', 'UNA', t)] if q and q[0] > q[1]])
for f in ('memchr+test', 'memchr+literal'):
    for t in (NAT, ('none',), ('dense',), ('near',)): print('  ', f, t, [('%+.2f(%.2f)' % q, R[i]['pattern_esc'][:30]) for i in form(f) for q in [cmp(i, 'COV', 'UNA', t)] if q and q[0] > q[1]])
