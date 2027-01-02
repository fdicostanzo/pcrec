import os, re, sys, collections
src = open(sys.argv[1]).read().split('C = collections.Counter()')[0]; sys.argv = ['x'] * 5; g = {}; exec(src, g)
D = sys.argv and '/var/tmp/pcrec-claude/scratch/r69z1/corpus'
C = collections.Counter()
for f in sorted(os.listdir(D + '/r69z1-o')):
    O = g['norm'](open(D + '/r69z1-o/' + f, encoding='latin-1').read()); V = g['norm'](open(D + '/r69z1-v/' + f, encoding='latin-1').read())
    vs = g['wl_sites'](V)
    for h, (dd, w, wt) in g['o_sites'](O).items():
        if h in vs or g['cls'](dd, w) != 'z': continue
        m = re.search(r'^#define RX_MF%s_WV\([^)]*\) (.*)$' % h, O, re.M)
        k = len(re.findall(r'<=|>=|==', m[1].split(')) ')[0])) if m else -1
        C[(k, 'rx_mf%s_st[' % h in m[1] if m else '?')] += 1
print(sorted(C.items()))
