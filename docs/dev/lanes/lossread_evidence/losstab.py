import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/lossread')
from myratio import D, ratio
import collections
pc=D['pcrec'][2]
rows=[]
for (pid,reg,form) in sorted(pc):
    for e in ['jit','re2','rust','vs']:
        r=ratio(e,pid,reg,form)
        if r and r[1]>1: rows.append((pid,reg,e,r))
byp=collections.defaultdict(list)
for pid,reg,e,r in rows: byp[(pid,reg)].append((e,r))
print(len(rows),'loss engine-cells;',len(byp),'pattern-regime cells')
for (pid,reg),l in sorted(byp.items(), key=lambda x:-max(r[0] for e,r in x[1])):
    print(f"{pid}\t{reg.split('-')[0]}\t"+' '.join(f"{e}:x{r[0]:.3f}" for e,r in sorted(l,key=lambda z:-z[1][0]))+f"\tn={l[0][1][3]} pcrec_ns={l[0][1][4]:.0f}")
