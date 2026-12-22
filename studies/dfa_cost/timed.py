#!/usr/bin/env python3
"""timed.py MACHINES.tsv ALL.tsv[.gz] -- what analyze.py leaves out of the timed run: rule 2 on the exact steps, rule 6 applied to the cold
calls themselves, the option score over the machines of 20,000 cells or more, and lockstep against the product. Factors are RULE.md's."""
import csv, gzip, statistics as st, sys
from collections import defaultdict
raw = defaultdict(lambda: defaultdict(list))
with (gzip.open if sys.argv[2].endswith('.gz') else open)(sys.argv[2], 'rt') as f:
    for l in f:
        c = l.rstrip('\n').split('\t')
        if c[0] == 'TIME': raw[c[1], c[2].split('.')[1] if '.' in c[2] else 'syn', c[3], c[4]][c[5]].append(tuple(map(float, c[6:9])))
X = {k: [st.median(x[i] for s in 'AB' for x in a[s]) for i in range(3)] for k, a in raw.items()}
V = [{k for k, a in raw.items() if abs(st.median(x[i] for x in a['A']) / st.median(x[i] for x in a['B']) - 1) > .05} for i in range(2)]
print(f'points {len(X)}; void by rule 6: ns per byte {len(V[0])}, cold call {len(V[1])}')
def steps(title, ks, doublings=False):
    v = [X[k][0] for k in ks]; r = [None] + [b / a for a, b in zip(v, v[1:])]
    print('\n' + title); [print('  %-18s %.3f ns/B  step %s  over first %.2f' % (k[0], x, '%.3f' % q if q else '-', x / v[0])) for k, x, q in zip(ks, v, r)]
    if not doublings: return                            # rule 2 is about doublings only
    knee = [ks[i][0] for i in range(3, len(v)) if r[i] >= 1.4 and r[i-1] <= 1.1 and r[i-2] <= 1.1]
    print('  rule 2:', 'KNEE at ' + ', '.join(knee) if knee else 'SLOPE' if v[-1] >= 1.5 * v[0] else 'NO STUTTER')
S = lambda a, b, f: (f'syn_{a}_{b}', 'syn', f, 'asis')
for f in ('P32', 'P32A'): steps(f'footprint = table, {f}', [S(64 << i, 64 << i, f) for i in range(12)], True)
for K in (128, 4096): steps(f'touched fixed at {K * 64} bytes, table grows (rule 3a)', [S(K, n, 'P32A') for n in (K, 512, 2048, 8192, 32768, 131072) if n >= K and S(K, n, 'P32A') in X])
steps('table fixed at 8 MB, touched grows (rule 3a)', [S(k, 131072, 'P32A') for k in (128, 512, 2048, 4096, 8192, 32768, 131072)])
mach = {r['name']: r for r in csv.DictReader(open(sys.argv[1]), delimiter='\t') if r['family'] != 'row'}; cells = lambda n: int(mach[n]['cells'])
today = lambda n: 'P16' if cells(n) <= 65535 else 'I16' if int(mach[n]['states']) <= 32000 else 'P32'
fam = defaultdict(list); [fam[mach[n]['family']].append(n) for n in sorted(mach, key=cells)]
P = []
for ns in fam.values():
    for n in ns:
        for s in ('hot', 'typical', 'adversarial'):
            k, b = (n, s, today(n), 'asis'), (ns[0], s, today(n), 'asis')
            if not {k, b} & V[1]: P.append((n, s, cells(n), X[k][1] / X[b][1]))
w, c = min((sum((p[2] > c) != (p[3] >= 1.5) for p in P), c) for c in [0] + sorted({p[2] for p in P}))
print(f'\ncold call, rule 1: {len(P)} usable points of {3 * len(mach)}; stutter {sum(p[3] >= 1.5 for p in P)}, badly {sum(p[3] >= 3 for p in P)}; best cut on cells > {c}, wrong {w}')
print('  smallest stuttering:', [(p[0], p[1], p[2], round(p[3], 2)) for p in sorted(P, key=lambda p: p[2]) if p[3] >= 1.5][:3])
OPT = [('I32', 'asis'), ('P32', 'asis'), ('P16A', 'asis'), ('P32A', 'asis'), ('COMB', 'asis'), ('RD16', 'asis'), ('RD32', 'asis'), ('', 'shuffled'), ('', 'structure'), ('', 'trained'), ('', 'firstvisit'), ('P32A', 'trained')]
for lo, hi in ((20000, 65535), (65536, 1 << 40), (20000, 1 << 40)):
    print(f'\noptions over today, machines of {lo} cells{" up to " + str(hi) if hi < 1 << 40 else " or more"}, typical and adversarial: pays/ties/loses (min median max)')
    for f, o in OPT:
        t = []
        for i in (0, 1):
            q = [((n, s, f or today(n), o), (n, s, today(n), 'asis')) for n in mach if lo <= cells(n) <= hi for s in ('typical', 'adversarial')]
            v = [X[a][i] / X[b][i] for a, b in q if a in X and not {a, b} & V[i]]
            t.append('%d/%d/%d (%.2f %.2f %.2f)' % (sum(x <= .9 for x in v), sum(.9 < x < 1.1 for x in v), sum(x >= 1.1 for x in v), min(v), st.median(v), max(v)) if v else '-')
        print('  %-5s %-11s per byte %-28s cold call %s' % (f or 'today', o, *t))
print('\nlockstep over product, ns per byte / cold call (hot, typical, adversarial; v = a void cold point)')
for k in range(1, 9):
    r = []
    for s in ('hot', 'typical', 'adversarial'):
        a = next(x for x in X if x[0] == f'lock{k}' and x[1] == s); b = (f'json{k}', s, today(f'json{k}'), 'asis')
        r.append('%.2f / %.2f%s' % (X[a][0] / X[b][0], X[a][1] / X[b][1], 'v' if {a, b} & V[1] else ''))
    print(' ', k, *r, sep='\t')
