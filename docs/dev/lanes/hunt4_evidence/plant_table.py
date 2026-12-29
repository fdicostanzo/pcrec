#!/usr/bin/env python3
"""plant_table.py OUTDIR : plant x generator from the DONE files of pr (interrupted round, 12,000 asked) and pr2; cells are wrong/changed
patterns ('-' = changed no C, so nothing was asked). pr2 wins over pr. Also the other-line counts."""
import glob, os, re, sys
G = "seq3 nl3 same3 seq4 two alt rnd utf long edge".split()
c, other = {}, 0
for tag in ('pr', 'pr2'):
    for f in glob.glob(f'{sys.argv[1]}/{tag}/*.txt'):
        p, g = os.path.basename(f)[:-4].split('.')
        t = open(f, errors='replace').read()
        m = re.search(r'^DONE .*planted-C=(\d+)', t, re.M)
        if not m: continue
        w = {l.split('\t')[3] for l in t.split('\n') if l.startswith('WRONG')}
        other += len(re.findall(r'^(SIGNAL|ERROR|INTERNAL|GIVEUP)', t, re.M))
        c[int(p), g] = (len(w), int(m[1]))
print('plant ' + ' '.join(G))
for p in range(1, 19):
    print(p, ' '.join('?' if (p, g) not in c else '-' if not c[p, g][1] else f'{c[p,g][0]}/{c[p,g][1]}' for g in G))
print('cells', len(c), 'other-lines', other)
