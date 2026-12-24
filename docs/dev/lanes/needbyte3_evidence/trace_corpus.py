#!/usr/bin/env python3
"""trace_corpus.py TREE TRACE_PCREC -- every corpus pattern (five option sets) through a compiler built with
-DPCREC_CAND_TRACE: a selection read the slot graph does not declare aborts (`CANDORACLE`); prints them."""
import sys, subprocess, collections, concurrent.futures as cf
W,T=sys.argv[1:3]; sys.path.insert(0,W+'/scripts')
import emit_sweep as E
pats=sorted({x[2] for x in E.enumerate_corpus(W+'/build/pcrec',W,60)})
V=[('byte',),('utf8',),('byte','--engine=vm'),('utf8','--engine=vm'),('utf8','-fno-landmark-walk')]
def one(a):
    v,p=a
    r=subprocess.run(['nice',T,'-p','rx','--features','all','-e',v[0],*v[1:],'-o','-','--pattern',p],capture_output=True)
    bad=[l for l in r.stderr.decode('latin1').split('\n') if l.startswith('CANDORACLE')]
    return v,r.returncode,(bad[0] if bad else None),p
C=collections.Counter(); B=[]
with cf.ThreadPoolExecutor(3) as ex:
    for v,rc,b,p in ex.map(one,[(v,p) for v in V for p in pats]):
        C[v,'ok' if rc==0 else 'refused' if rc>0 else 'signal']+=1
        if b or rc<0: B.append((b,v,p))
print(len(pats),dict(C)); print(len(B),'bad'); print(*sorted({b[0] for b in B},key=str)+B[:12],sep='\n')
