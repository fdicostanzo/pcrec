import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from lab import *
from multiprocessing.pool import ThreadPool
C=pickle.load(open(D+'corpus.pkl','rb')); s=lambda c:re.sub(rb'(?m)^.*(FINDINGS|findings).*$',b'',c)
def f(a):
    with ThreadPool(4) as t: r=t.map(lambda p:(lambda x,y:None if x[0] or y[0] else s(x[1])!=s(y[1]))(comp(a,'utf8',p),comp(a,'ub',p)),C,8)
    print(a,'compiled',sum(x is not None for x in r),'table moves',sum(bool(x) for x in r),flush=True)
for a in('N','PAIR','PAIR:G'): f(a)
