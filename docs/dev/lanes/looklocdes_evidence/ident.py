"""ident.py A B cfg,cfg...: C text and --emit-facts of two builds over corpus + generated"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes')
from corp import *; from concurrent.futures import ThreadPoolExecutor
A,B,cf=sys.argv[1:4]; pats=corpus()+GEN
def one(a):
    p,x=a
    c,d=[comp(b,x,p,['-o','-']) for b in (A,B)]; e,f=[comp(b,x,p,['--emit-facts']) for b in (A,B)]
    return p,c[0]==0,c!=d,e!=f,c[0]=='TO',b'internal error' in d[2]+f[2]
for n in cf.split(','):
    with ThreadPoolExecutor(4) as ex: rs=list(ex.map(one,[(p,CFG[n]) for p in pats]))
    print(n,'patterns',len(rs),'compile',sum(r[1] for r in rs),'C diff',sum(r[2] for r in rs),'facts diff',sum(r[3] for r in rs),'timeouts',sum(r[4] for r in rs),'internal',sum(r[5] for r in rs),[r[0] for r in rs if r[2] or r[3] or r[5]][:4],flush=True)
