"""count PROTO TRAP (the dropped half of no-landmark) and the row of every pattern over corpus '(?' + GEN + CL-like shapes, byte and u30"""
import sys,collections,re,os; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2'); from corp import *
E=dict(os.environ,PROTO_ROW='1'); T=0;n=0;ie=0;c=collections.Counter()
for cfg in ('byte','uflat'):
    for p in [q for q in corpus() if (b'(?' if isinstance(q,bytes) else '(?') in q]+GEN:
        r=comp(S+'S3/build/pcrec',CFG[cfg],p,['-o','-'],E)
        if r[0]==0: n+=1
        T+=b'PROTO TRAP' in r[2]; ie+=b'internal' in r[2]
        c[cfg,(re.findall(rb'PROTO row (\S+)',r[2]) or [b'-'])[-1].decode()]+=1
print('compiled',n,'trap',T,'internal errors',ie,dict(c))
