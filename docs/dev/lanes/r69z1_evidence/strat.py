import collections, importlib.util, os, sys
sp = importlib.util.spec_from_file_location('j', sys.argv[1]); 
S = '/var/tmp/pcrec-claude/scratch/r69z1'
src = open(sys.argv[1]).read().split('C = collections.Counter()')[0]
sys.argv = ['x', '', '', '', '']; g = {}; exec(src, g)
st = {}
for f in ('fresh69.tsv', 'fresh69z.tsv', 'fresh69b.tsv'):
    for l in open(os.path.join(S, f), encoding='latin-1'):
        c = l.rstrip('\n').split('\t'); st[c[0]] = c[5]
D = S + '/rows/def'; C = collections.Counter()
for f in sorted(os.listdir(D + '/r69z1')):
    O = g['norm'](open(D + '/r69z1-o/' + f, encoding='latin-1').read()); V = g['norm'](open(D + '/r69z1-v/' + f, encoding='latin-1').read())
    vs = g['wl_sites'](V)
    for h, (dd, w, wt) in g['o_sites'](O).items():
        C[(g['cls'](dd, w)[:5], 'V WL' if h in vs else 'V inline', st[f[:-2]])] += 1
for k, v in sorted(C.items()): print(v, *k)
