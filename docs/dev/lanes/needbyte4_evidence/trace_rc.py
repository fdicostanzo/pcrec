#!/usr/bin/env python3
"""trace_rc.py TREE PRODUCT TRACE LIST.tsv -- every corpus pattern (five option sets) and every pattern of LIST (its
second column, utf8) through the product compiler and one built with -DPCREC_CAND_TRACE: the two must accept the same patterns
and write the same C, and no selection may read the slot graph undeclared (`CANDORACLE`)."""
import sys, json, subprocess, collections, concurrent.futures as cf
W,P,T,L=sys.argv[1:5]; sys.path.insert(0,W+'/scripts')
import emit_sweep as E
pats=sorted({x[2] for x in E.enumerate_corpus(P,W,60)})
V=[('byte',),('utf8',),('byte','--engine=vm'),('utf8','--engine=vm'),('utf8','-fno-landmark-walk')]
work=[(v,p) for v in V for p in pats]+[(('utf8',),json.loads(l.split('\t')[1])) for l in open(L,encoding='utf8')]
def run(b,v,p):
    return subprocess.run(['nice',b,'-p','rx','--features','all','-e',v[0],*v[1:],'-o','-','--pattern',p],capture_output=True)
def one(a):
    v,p=a; x,y=run(P,v,p),run(T,v,p)
    o=[l for l in y.stderr.decode('latin1').split('\n') if l.startswith('CANDORACLE')]
    return v,p,x.returncode,x.returncode==y.returncode and x.stdout==y.stdout and not o,(o or y.stderr.decode('latin1').strip().split('\n'))[-1][:200]
C=collections.Counter(); B=[]
with cf.ThreadPoolExecutor(3) as ex:
    for v,p,rc,ok,m in ex.map(one,work):
        C['compiled' if rc==0 else 'refused']+=1
        if not ok: B.append((v,p,m))
print(len(pats),'corpus patterns,',len(work),'compiles',dict(C),len(B),'bad'); print(*B[:12],sep='\n')
