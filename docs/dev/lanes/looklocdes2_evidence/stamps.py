"""stamps.py CFGA CFGB: utf8 corpus patterns whose C moves between two tables of tree N, and which stamps move with them (F18)."""
import sys,re,collections; sys.dont_write_bytecode=True; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2/')
from corp import *; from concurrent.futures import ThreadPoolExecutor
a,b=sys.argv[1:3]; N=S+'N/build/pcrec'
D=lambda c:dict(re.findall(rb'(?m)^#define RX_(\w+)[ \t]+(.*)$',c))
strip=lambda c:re.sub(rb'(?m)^.*(FINDINGS|findings|ANALYSIS|analysis|REQ_WHY).*$',b'',c)
mc=lambda c:re.findall(rb'memchr\([^;]*?, *(\d+),',c)
def one(p):
    x,y=comp(N,CFG[a],p,['-o','-']),comp(N,CFG[b],p,['-o','-'])
    if x[0] or y[0]: return None if x[0]==y[0] else (p,['VERDICT'],0)
    if strip(x[1])==strip(y[1]): return 0
    d,e=D(x[1]),D(y[1]); return p,sorted(k.decode() for k in set(d)|set(e) if d.get(k)!=e.get(k) and k!=b'FINDINGS'),mc(x[1])!=mc(y[1])
with ThreadPoolExecutor(2) as ex: r=list(ex.map(one,corpus()))
m=[x for x in r if x]; c=collections.Counter(k for x in m for k in x[1])
print(a,b,'compiled',sum(x is not None for x in r),'C moves',len(m),'memchr bytes move',sum(bool(x[2]) for x in m),'stamps',c.most_common())
o=[x for x in m if any(not k.startswith('REQ_') for k in x[1])]; print(' movers with a stamp outside REQ_*:',len(o)); [print('  ',x[0],[k for k in x[1] if k[:4]!='REQ_']) for x in o[:25]]
