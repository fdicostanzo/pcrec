import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from lab import *
from multiprocessing.pool import ThreadPool
C=pickle.load(open(D+'corpus.pkl','rb')); base=BASE['N']; BASE['NG']=('PG',base[1])
for c in('byte','utf8','ub'):
    with ThreadPool(3) as t: r=t.map(lambda p:(p,comp('N:G',c,p),comp('NG:G',c,p),comp('N',c,p),comp('NG',c,p)),C,8)
    d=[x[0] for x in r if x[1][:2]!=x[2][:2]]; o=[x[0] for x in r if x[3][:2]!=x[4][:2]]
    print(c,len(r),'with the cure, row form against first form differ',len(d),d[:6],'| cure off differ',len(o),o[:4],'| movers',sum(x[2][1]!=x[3][1] for x in r),flush=True)
