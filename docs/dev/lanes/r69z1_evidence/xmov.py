import os, re, sys, collections
S = '/var/tmp/pcrec-claude/scratch/r69z1'
ix = {}
for l in open(S + '/corpus/index.tsv'):
    n, f, k, p, feat = l.rstrip('\n').split('\t'); ix.setdefault(p, set()).add(n)
def wl(n, t): 
    p = '%s/corpus/%s/%s.c' % (S, t, n)
    return set(re.findall(r'^#define RX_MF(\d+)_WL\(', open(p, encoding='latin-1').read(), re.M)) if os.path.exists(p) else None
zN = {n for ns in ix.values() for n in ns if wl(n, 'r69z1')}
vW = {n for ns in ix.values() for n in ns if wl(n, 'r69z1-v')}
for side, want in (('o', zN), ('v', vW - zN)):
    keys = [l.rstrip('\n').split('\t')[2] for l in open(S + '/movers-%s.txt' % side) if not l.startswith('#')]
    got = set(); miss = []
    for k in keys:
        p = k.split(':pattern:', 1)[1]
        ns = ix.get(p)
        if not ns: miss.append(k)
        else: got |= ns
    print(side, 'mover keys', len(keys), 'unique patterns', len(got), 'unmapped', len(miss), 'expected set', len(want), 'equal', got == want, 'extra', sorted(got - want)[:5], 'missing', sorted(want - got)[:5])
