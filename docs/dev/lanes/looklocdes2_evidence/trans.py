import sys,re,collections; sys.dont_write_bytecode=True; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2/')
from corp import *; from concurrent.futures import ThreadPoolExecutor
D=lambda c:dict(re.findall(rb'(?m)^#define RX_(\w+)[ \t]+(.*)$',c)); K=[b'VM_RESEED',b'DFA_SCAN',b'MEMFN_LIBC',b'RUN_WORDS',b'ENGINE_WHY',b'DFA_TABLE',b'DFA_START',b'DFA_PREFILTER']
for t in ('u30','uflat'):
    def one(p):
        x,y=comp(S+'N/build/pcrec',CFG['utf8'],p,['-o','-']),comp(S+'N/build/pcrec',CFG[t],p,['-o','-'])
        if x[0] or y[0] or x[1]==y[1]: return []
        d,e=D(x[1]),D(y[1]); return [(k.decode(),d.get(k,b'-').decode()[:40],e.get(k,b'-').decode()[:40],p) for k in K if d.get(k)!=e.get(k)]
    with ThreadPoolExecutor(4) as ex: r=[z for q in ex.map(one,corpus()) for z in q]
    c=collections.Counter(z[:3] for z in r); print('==',t)
    for k,n in sorted(c.items(),key=lambda z:(z[0][0],-z[1])): print(n,*k,'e.g.',next(z[3] for z in r if z[:3]==k)[:50],sep=' | ')
