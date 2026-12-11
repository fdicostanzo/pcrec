"""tables.py -- the study's tables from time.sh outputs (NON-BINDING; classscan.md §4).

usage: python3 -I tables.py OUT.txt [OUT2.txt ...]
Per (cell, regime): each arm's median ns/B and its ratio to A; checks that every arm's match
count agrees within a (file, cell, regime) (exit 1 if not). With two files of the same TAG
it also prints the round-to-round spread of each cell's ratio (max |r1/r2 - 1|).
"""
import collections
import sys

ORDER = ['dflt', 'a', 'hors', 'b0t', 'b', 'bt', 'c', 'ct', 'c2', 'ref', 'nv_neon2']
CELLS = ['d16', 'd20', 'd32', 'd64', 'd1000', 'h32', 'w40']
MODES = ['rand', 'eng', 'dlog', 'nmi_short', 'hitdense', 'nearmiss']

runs = collections.OrderedDict()
bad = 0
for fn in sys.argv[1:]:
    data = collections.defaultdict(dict)
    counts = collections.defaultdict(set)
    tag = None
    for line in open(fn):
        f = line.split()
        if 'ns/B' not in line:
            continue
        rnd, tag, cell, arm, mode, ns = f[0], f[1], f[2], f[3], f[4], float(f[5])
        lo, hi = float(f[8]), float(f[10].rstrip(')'))
        data[(cell, mode)][arm] = (ns, lo, hi)
        counts[(cell, mode)].add(f[12])
    for k, v in counts.items():
        if len(v) != 1:
            print('MATCH COUNT DISAGREES', fn, k, v)
            bad += 1
    runs['%s r%s' % (tag, rnd)] = data

for name, data in runs.items():
    print('## %s: ns/B (median of 7) and ratio to A' % name)
    for cell in CELLS:
        arms = [a for a in ORDER if any(a in data[(cell, m)] for m in MODES if (cell, m) in data)]
        print('\n%s | %s' % (cell, ' | '.join(arms)))
        for m in MODES:
            if (cell, m) not in data:
                continue
            d = data[(cell, m)]
            A = d['a'][0]
            print('%-9s | %s' % (m, ' | '.join('%.4g (%.3g)' % (d[a][0], d[a][0] / A) if a in d else '-' for a in arms)))
    print()

# round-to-round spread for repeated tags
tags = collections.defaultdict(list)
for name in runs:
    tags[name.split()[0]].append(name)
for tag, names in tags.items():
    if len(names) < 2:
        continue
    r1, r2 = runs[names[0]], runs[names[1]]
    worst = []
    for k in r1:
        if k not in r2 or 'a' not in r1[k] or 'a' not in r2[k]:
            continue
        for a in r1[k]:
            if a in r2[k]:
                x = (r1[k][a][0] / r1[k]['a'][0]) / (r2[k][a][0] / r2[k]['a'][0]) - 1
                worst.append((abs(x), k, a, x))
    worst.sort(reverse=True)
    print('## %s: ratio-to-A spread between %s and %s: median |d| %.3f; the 8 worst:' % (
        tag, names[0], names[1], sorted(w[0] for w in worst)[len(worst) // 2]))
    for w in worst[:8]:
        print('  %s %s %s %+.3f' % (w[1][0], w[1][1], w[2], w[3]))
sys.exit(1 if bad else 0)
