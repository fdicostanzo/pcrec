#!/usr/bin/env python3
"""Pivot results.tsv: one line a (pattern, encoding, text): instructions a byte at the two sizes, default | no prefilter."""
import sys, collections
d = collections.defaultdict(dict)
for l in open(sys.argv[1]):
    f = l.rstrip('\n').split('\t')
    if f[3] in ('NOBUILD', 'NOGCC'): continue
    d[(int(f[0]), f[1], f[4])][(f[2], int(f[5]))] = (f[7], f[8])
print('id\tenc\ttext\tdef_small\tdef_big\tnopf_small\tnopf_big\tnote')
for k in sorted(d):
    v = d[k]; ns = sorted({n for _, n in v})
    cells = [v.get((a, n), ('?', ''))[0] for a in ('def', 'nopf') for n in ns]
    note = ['%s differs %s/%s' % (n, v[('def', n)][1], v[('nopf', n)][1]) for n in ns if v[('def', n)][1] != v[('nopf', n)][1]]
    print('\t'.join(map(str, k)) + '\t' + '\t'.join(cells) + '\t' + ';'.join(note))
