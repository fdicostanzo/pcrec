"""loopstep read: the tables.   python3 -B read.py OUT gcc|clang [premise|direct]     by loopstep_rule.md; every loss and undecided cell is listed"""
import collections, os, statistics as st, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import run as X
out, cc = sys.argv[1:3]; src = sys.argv[3] if len(sys.argv) > 3 else 'times'; med = st.median
U = {u['id']: u for u in X.units(True)}; D = collections.defaultdict(lambda: collections.defaultdict(dict)); M = {}
for l in open(f'{out}/{src}.{cc}.tsv'): i, j, g, m, a, ns, cy = l.rstrip('\n').split('\t'); D[i, g][a][int(j)] = float(cy) / os.path.getsize(f'{out}/{cc}/{i}/{g}.txt'); M[i, g] = int(m)
G = X.NAT + ('none', 'dense', 'shfox', 'shmix', 'shdense'); grp = lambda d, k: [d[j] for j in d if j // 4 == k]
def cell(i, g, a):
    d = D[i, g]; o, n = med(d['ta'].values()), med(d[a].values()); ks = [k for k in range(4) if grp(d['ta'], k)]; z = max(abs(med(grp(d['ta'], k)) - med(grp(d['tb'], k))) for k in ks); e = n - o
    same = sum((med(grp(d[a], k)) > med(grp(d['ta'], k))) == (e > 0) for k in ks)
    v = 'even' if abs(e) <= .10 or abs(e) <= .05 * o else 'UNDECIDED' if abs(e) <= z else 'LOSS' if e > 0 else 'gain'
    return o, n, e, z, same, v + (' placement' if v == 'LOSS' and same < 3 else '')
if src == 'premise':
    for (i, g), d in sorted(D.items()): b = os.path.getsize(f'{out}/{cc}/{i}/{g}.txt'); print(i, U[i]['pattern_esc'], g, M[i, g], '  '.join('%s %.2f (%.0f a call)' % (a, med(v.values()), med(v.values()) * b) for a, v in d.items()))
    sys.exit()
for pop, name in (('J', 'FAULT J'), ('T', 'FAULT T, the blind draw'), ('p', "FAULT T and J, grouprest's 17, the old scan on the DFA"), ('q', 'the two named patterns')):
    ids = sorted(i for i in U if i[0] == pop and (i, 'prose') in D); arms = [a for a in ('j1', 'j2', 'j3', 'j4', 't1', 't2', 't3', 't4') if any(a in D[i, 'prose'] for i in ids)]; print('\n#### %s (%s): %d programs' % (name, cc, len(ids))); L = []
    for sh in sorted({U[i].get('shape') or '-' for i in ids}):
        I = [i for i in ids if (U[i].get('shape') or '-') == sh]; print('\n== %s: %d programs. LOSS / gain / undecided / even; summed difference in cycles a byte; median, worst, best' % (sh, len(I)))
        for a in arms:
            for g in G:
                C = [(i, *cell(i, g, a)) for i in I if (i, g) in D and a in D[i, g]]
                if not C: continue
                n = collections.Counter(c[6].split()[0] for c in C); e = [c[3] for c in C]; print('  %s %-8s n %3d  %3d / %3d / %3d / %3d   sum %+8.2f  loss %+7.2f gain %+7.2f  median %+.3f  worst %+.2f  best %+.2f   today %.2f' % (a, g, len(C), n['LOSS'], n['gain'], n['UNDECIDED'], n['even'], sum(e), sum(c[3] for c in C if c[6][:4] == 'LOSS'), sum(c[3] for c in C if c[6] == 'gain'), med(e), max(e), min(e), med(c[1] for c in C)))
                L += [(a, c[6], g, c) for c in C if c[6] in ('UNDECIDED',) or c[6][:4] == 'LOSS']
    print('\n-- every LOSS and UNDECIDED cell')
    for a, v, g, (i, o, n, e, z, same, _) in sorted(L, key=lambda x: (x[0], x[1], -x[3][3])): print('  %s %-10s %-8s %s  %.2f -> %.2f  %+.2f  noise %.2f  %d of 4  matches %d  %s  %s' % (a, v, g, i, o, n, e, z, same, M[i, g], U[i].get('shape') or '-', U[i]['pattern_esc'][:60]))
    print('\n-- every unit, today and form minus today'); 
    for i in ids: print('  ' + i, (U[i].get('shape') or '-'), U[i]['pattern_esc'][:60]); [print('      %-8s %7.2f  ' % (g, cell(i, g, arms[0] if arms[0] in D[i, g] else [a for a in D[i, g] if a not in ('ta', 'tb')][0])[0]) + '  '.join('%s %+.2f' % (a, cell(i, g, a)[2]) for a in arms if a in D[i, g]) + '   noise %.2f' % cell(i, g, [a for a in D[i, g] if a not in ('ta', 'tb')][0])[3]) for g in G if (i, g) in D]
print('read.py', cc, 'COMPLETE')
