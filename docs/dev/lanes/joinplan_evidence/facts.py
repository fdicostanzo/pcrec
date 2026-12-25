#!/usr/bin/env python3
"""joinplan: over every pattern, the answers of three questions about the scan in front, who fills the groups, and how many artifacts
move when a reader is given the wrong question's answer (facts.diff's JP_SWAP). BASE=<facts probe> TESTS=.. BENCH=.. python3 -B facts.py"""
import os,sys,subprocess,collections as C
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import paths as P
def sh(k,**e):
    r=subprocess.run(P.base(k)+['-o','-','--pattern',k[0]],capture_output=True,env={**os.environ,**e})
    f=[l.split('\t')[1:] for l in r.stderr.decode('latin-1').split('\n') if l.startswith('JPFACT')]
    return r.returncode,P.code(r.stdout.decode('latin-1')),f[-1] if f else None
def one(k):
    rc,t,f=sh(k,JP_FACTS='1')
    if rc or not f:return None
    m={}
    if f[0]=='vm' and f[1]=='1':
        for w in 'ATS':
            q=sh(k,JP_SWAP=w);m[w]=(q[0],q[1])!=(0,t)
    return k[0].decode('latin-1'),f,m
if __name__=='__main__':
    import recount as RC
    with Pool(int(os.environ.get('J','2'))) as p:R=[x for x in p.imap(one,list(RC.population()),chunksize=8) if x]
    print('compile',len(R));cap={'1':'none','2':'dead','3':'fixed','4':'moving'}
    print('groups by finisher:',sorted(C.Counter((f[0],cap[f[2]]) for _,f,_ in R).items()))
    H=[x for x in R if x[2]];print('a scan in front of the VM:',len(H))
    print('(loosened at all, count loosened, same span, proves the needed text):')
    c=C.Counter((f[3]!='0',f[4]=='1',f[5]=='1',f[6]=='1') for _,f,_ in H)
    for k,v in c.most_common():print('   ',v,k,[p for p,f,_ in H if (f[3]!='0',f[4]=='1',f[5]=='1',f[6]=='1')==k][:2])
    for w,n in(('A','who asks "proves the needed text" gets "same span"'),('T','... gets yes'),('S','who asks "same span" gets "proves the needed text"')):
        M=[p for p,_,m in H if m[w]];print('artifacts that move when',n,':',len(M),M[:4])
