#!/usr/bin/env python3
"""census.py PCREC EVIDENCE_DIR : how many walks carry the shape. Writes nothing but its counts and the named patterns.
Shape: fully ^-anchored (start_max is the constant 0), steps written as `switch`, and a state that writes `last` and goes on."""
import sys,re,time
sys.dont_write_bytecode=True; sys.path[:0]=[sys.argv[2]]
import ways, kinds as K
from concurrent.futures import ThreadPoolExecutor
exe=sys.argv[1]; P=list(ways.population())
Q=[(k,[]) for k in P]+[((k[0].replace('u',''),k[1]),['-e','utf8']) for k in P]
def one(a):
    k,o=a; r=K.emit(exe,k,'rx',o)
    if not r: return None
    sw=r.count('switch (rx__walk_class') + r.count('switch (subject')
    anch='start_max = 0 /* fully' in r
    free=len(re.findall(r'\n    last = at;\n',r))
    return k,o,sw,anch,free,r
t=time.time(); n=c=0; out=[]; cnt=dict(sw1=0,sw1_anch=0,shape=0,shape14=0)
with ThreadPoolExecutor(2) as X:
    for r in X.map(one,Q):
        if not r: continue
        n+=1; k,o,sw,an,fr,txt=r
        if sw: cnt['sw1']+=1; cnt['sw1_anch']+=an
        if sw and an and fr:
            cnt['shape']+=1
            if sw>=14: cnt['shape14']+=1
            out.append((sw,fr,o,k)); open('/var/tmp/pcrec-pcrec/scratch/gcchang/hits/%d.c'%len(out),'w').write(txt)
print('asked',len(Q),'written',n,cnt,'%.0f s'%(time.time()-t))
for i,x in enumerate(out,1): print(i,x[0],x[1],' '.join(x[2]) or '-',ascii(x[3]))
