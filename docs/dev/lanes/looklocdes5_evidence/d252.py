import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
import difflib
s=open(D+'span5cost.py').read(); i=s.index("L=['(?<=key"); exec(s[i:s.index('G=[')])
for c in('byte','ub'):
    f=movers('SK','S4',c,P); print(c,len(f),collections.Counter((st(comp('SK',c,p))['row'],st(comp('S4',c,p))['row']) for p in f),'S4 = today',sum(comp('S4',c,p)[1]==comp('PK',c,p)[1] for p in f),collections.Counter(p[p.index(')')+1:][:6] for p in f).most_common(8))
    if c=='ub': continue
    for p in f[:1]+f[100:101]+f[200:201]:
        for a in('PK','SK','S4'): print(repr(p),a,st(comp(a,c,p)))
