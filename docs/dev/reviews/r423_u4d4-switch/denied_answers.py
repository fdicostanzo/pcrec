import sys,time; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-u4d4-switch/kit'); import kit,collections
from concurrent.futures import ThreadPoolExecutor
S,F=kit.S,kit.F; t=kit.tools('subject'); t0=time.time()
def f(ix):
    i,(o,p,s)=ix
    try:
        b=t.art(t.pcrec,o,p,[])
        if not isinstance(b,S.Art) or not b.split: return None
        d=t.art(t.pcrec,o,p,[S.DENY]); subs=F.near(s,o,p)
        got=t.drive('d%d'%i,d,o,subs); want=F.libpcre2(t,o,p,subs)
    except Exception as e: return (o,p,repr(e)[:200])
    if isinstance(got,str) or isinstance(want,str): return (o,p,(got if isinstance(got,str) else want)[:200])
    v=F.compare((got,False,None),want,subs); return (o,p,v.why)
with ThreadPoolExecutor(3) as ex: r=[x for x in ex.map(f,enumerate(F.corpus(t))) if x]
bad=[x for x in r if x[2]]
print('denied answers:',len(r),'split patterns, wrong or unbuilt',len(bad),'%.0fs at 3 jobs'%(time.time()-t0))
for x in bad[:10]: print(x)
